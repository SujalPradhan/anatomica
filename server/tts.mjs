import { fork } from 'node:child_process';
import { fileURLToPath } from 'node:url';

export function encodeWav(samples, rate) {
  const n = samples.length;
  const buf = Buffer.alloc(44 + n * 2);
  buf.write('RIFF', 0);
  buf.writeUInt32LE(36 + n * 2, 4);
  buf.write('WAVE', 8);
  buf.write('fmt ', 12);
  buf.writeUInt32LE(16, 16);
  buf.writeUInt16LE(1, 20);
  buf.writeUInt16LE(1, 22);
  buf.writeUInt32LE(rate, 24);
  buf.writeUInt32LE(rate * 2, 28);
  buf.writeUInt16LE(2, 32);
  buf.writeUInt16LE(16, 34);
  buf.write('data', 36);
  buf.writeUInt32LE(n * 2, 40);
  for (let i = 0; i < n; i++) {
    const v = Math.max(-1, Math.min(1, samples[i]));
    buf.writeInt16LE(Math.round(v < 0 ? v * 0x8000 : v * 0x7fff), 44 + i * 2);
  }
  return buf;
}

export function createKokoro({ voice = 'af_heart', dtype = 'fp32', workers = 1 } = {}) {
  const pool = [];
  let seq = 0;

  function spawn() {
    const child = fork(fileURLToPath(import.meta.url), [], {
      env: { ...process.env, KOKORO_CHILD: '1', KOKORO_VOICE: voice, KOKORO_DTYPE: dtype },
      serialization: 'advanced',
      stdio: ['ignore', 'inherit', 'inherit', 'ipc'],
    });
    const w = { child, pending: new Map(), ready: null };
    const drop = (err) => {
      const i = pool.indexOf(w);
      if (i >= 0) pool.splice(i, 1);
      for (const p of w.pending.values()) p.reject(err);
      w.pending.clear();
    };
    w.ready = new Promise((resolve, reject) => {
      child.on('message', (m) => {
        if (m.type === 'ready') return resolve();
        if (m.type === 'fail') {
          drop(new Error(m.message));
          child.kill();
          return reject(new Error(m.message));
        }
        const p = w.pending.get(m.id);
        if (!p) return;
        w.pending.delete(m.id);
        if (m.error) p.reject(new Error(m.error));
        else p.resolve(encodeWav(m.samples, m.rate));
      });
      child.on('exit', (code) => {
        const err = new Error(`voice process exited ${code}`);
        drop(err);
        reject(err);
      });
    });
    w.ready.catch(() => {});
    pool.push(w);
    return w;
  }

  function pick() {
    while (pool.length < workers) spawn();
    return pool.reduce((a, b) => (b.pending.size < a.pending.size ? b : a));
  }

  async function synth(text) {
    const w = pick();
    const id = ++seq;
    const job = new Promise((resolve, reject) => w.pending.set(id, { resolve, reject }));
    await w.ready;
    w.child.send({ id, text });
    return job;
  }

  return {
    synth,
    warm: () => {
      while (pool.length < workers) spawn();
    },
  };
}

if (process.env.KOKORO_CHILD === '1' && process.send) {
  const voice = process.env.KOKORO_VOICE || 'af_heart';
  const dtype = process.env.KOKORO_DTYPE || 'fp32';
  try {
    const { KokoroTTS } = await import('kokoro-js');
    const tts = await KokoroTTS.from_pretrained('onnx-community/Kokoro-82M-v1.0-ONNX', { dtype, device: 'cpu' });
    process.send({ type: 'ready' });
    let chain = Promise.resolve();
    process.on('message', ({ id, text }) => {
      chain = chain.then(async () => {
        try {
          const audio = await tts.generate(text, { voice });
          process.send({ id, samples: audio.audio, rate: audio.sampling_rate });
        } catch (e) {
          process.send({ id, error: e instanceof Error ? e.message : 'synthesis failed' });
        }
      });
    });
    process.on('disconnect', () => process.exit(0));
  } catch (e) {
    process.send({ type: 'fail', message: e instanceof Error ? e.message : 'load failed' });
  }
}
