import test from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import fs from 'node:fs';
import os from 'node:os';
import zlib from 'node:zlib';
import path from 'node:path';
import { createApp } from './index.mjs';
import { encodeWav } from './tts.mjs';

const SECRET = 'sk-secret-123';

function geminiReply(obj, extra = []) {
  const text = typeof obj === 'string' ? obj : JSON.stringify(obj);
  return new Response(
    JSON.stringify({ candidates: [{ content: { parts: [...extra, { text }] } }] }),
    { status: 200, headers: { 'Content-Type': 'application/json' } },
  );
}

async function start(fetcher, env = {}) {
  const app = createApp({ fetcher, env: { LLMFOUNDRY_TOKEN: SECRET, ...env } });
  const server = app.server();
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const base = `http://127.0.0.1:${server.address().port}`;
  const post = async (body, headers = {}) => {
    const res = await fetch(`${base}/api/guide`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...headers },
      body: typeof body === 'string' ? body : JSON.stringify(body),
    });
    const text = await res.text();
    let json = null;
    try {
      json = JSON.parse(text);
    } catch {}
    return { status: res.status, json, text };
  };
  return { base, post, close: () => new Promise((r) => server.close(r)) };
}

const state = { selectedId: null, explode: 0, peel: 0, hiddenGroups: [] };
const tourReq = { subject: 'plane', mode: 'tour', messages: [], state };

test('valid tour returns sanitised steps and calls provider correctly', async () => {
  const calls = [];
  const s = await start(async (url, init) => {
    calls.push({ url, init });
    return geminiReply({
      steps: [
        { say: 'Here is the whole aeroplane.', actions: [{ type: 'home' }, { type: 'explode', value: 0 }] },
        { say: 'Now the nose barrel.', actions: [{ type: 'select', id: 'fuselage-barrel-nose' }, { type: 'focus', id: 'fuselage-barrel-nose' }] },
        { say: 'Only structure.', actions: [{ type: 'soloGroup', group: 'structure' }, { type: 'peel', value: 2 }] },
      ],
    }, [{ thought: true, text: 'secret reasoning' }]);
  });
  const r = await s.post(tourReq);
  await s.close();
  assert.equal(r.status, 200);
  assert.equal(r.json.model, 'gemini-3-flash-preview');
  assert.equal(r.json.steps.length, 3);
  assert.deepEqual(r.json.steps[1].actions, [
    { type: 'select', id: 'fuselage-barrel-nose' },
    { type: 'focus', id: 'fuselage-barrel-nose' },
  ]);
  assert.deepEqual(r.json.steps[2].actions[0], { type: 'soloGroup', group: 'structure' });
  assert.match(calls[0].url, /gemini-3-flash-preview:generateContent$/);
  assert.equal(calls[0].init.headers.Authorization, `Bearer ${SECRET}:anatomica`);
  const sent = JSON.parse(calls[0].init.body);
  assert.equal(sent.generationConfig.responseMimeType, 'application/json');
  assert.ok(sent.generationConfig.responseSchema);
  assert.match(sent.systemInstruction.parts[0].text, /fuselage-barrel-nose \| Nose fuselage barrel \| structure/);
});

test('token containing a colon is used as is', async () => {
  let auth;
  const s = await start(async (_u, init) => {
    auth = init.headers.Authorization;
    return geminiReply({ steps: [{ say: 'Hi.', actions: [] }] });
  }, { LLMFOUNDRY_TOKEN: 'abc:myproj' });
  await s.post(tourReq);
  await s.close();
  assert.equal(auth, 'Bearer abc:myproj');
});

test('chat mode sends history and caps steps at 3', async () => {
  let sent;
  const s = await start(async (_u, init) => {
    sent = JSON.parse(init.body);
    return geminiReply({ steps: [1, 2, 3, 4, 5].map((n) => ({ say: `s${n}`, actions: [] })) });
  });
  const r = await s.post({
    subject: 'body',
    mode: 'chat',
    messages: [
      { role: 'user', content: 'What is the heart?' },
      { role: 'guide', content: 'A pump.' },
      { role: 'user', content: 'Show me it' },
    ],
    state,
  });
  await s.close();
  assert.equal(r.status, 200);
  assert.equal(r.json.steps.length, 3);
  assert.deepEqual(sent.contents.map((c) => c.role), ['user', 'model', 'user']);
  assert.match(sent.systemInstruction.parts[0].text, /FMA7088 \| Heart \| cardiovascular/);
});

test('tour caps at 9 steps', async () => {
  const s = await start(async () =>
    geminiReply({ steps: Array.from({ length: 14 }, (_, i) => ({ say: `s${i}`, actions: [] })) }));
  const r = await s.post(tourReq);
  await s.close();
  assert.equal(r.json.steps.length, 9);
});

test('unknown action types, ids and groups are dropped', async () => {
  const s = await start(async () =>
    geminiReply({
      steps: [
        {
          say: 'ok',
          actions: [
            { type: 'select', id: 'not-a-part' },
            { type: 'soloGroup', group: 'nope' },
            { type: 'teleport', id: 'fuselage-barrel-nose' },
            { type: 'hideGroup', group: 'structure' },
            { type: 'select' },
            { type: 'explode', value: 'abc' },
            'junk',
          ],
        },
        { say: '   ', actions: [] },
      ],
    }));
  const r = await s.post(tourReq);
  await s.close();
  assert.equal(r.status, 200);
  assert.equal(r.json.steps.length, 1);
  assert.deepEqual(r.json.steps[0].actions, [{ type: 'hideGroup', group: 'structure' }]);
});

test('explode and peel are clamped, say is capped', async () => {
  const s = await start(async () =>
    geminiReply({
      steps: [
        { say: 'x'.repeat(5000), actions: [{ type: 'explode', value: 7 }, { type: 'explode', value: -2 }, { type: 'peel', value: 99 }, { type: 'peel', value: -3 }, { type: 'peel', value: 1.6 }] },
      ],
    }));
  const r = await s.post(tourReq);
  await s.close();
  const a = r.json.steps[0].actions;
  assert.equal(a[0].value, 1);
  assert.equal(a[1].value, 0);
  assert.equal(a[2].value, 3);
  assert.equal(a[3].value, 0);
  assert.equal(a[4].value, 2);
  assert.ok(r.json.steps[0].say.length <= 420);
});

test('bad requests return 400/413 and never reach the provider', async () => {
  let called = 0;
  const s = await start(async () => {
    called++;
    return geminiReply({ steps: [] });
  });
  const long = 'a'.repeat(601);
  const cases = [
    [{ ...tourReq, subject: 'moon' }, 400],
    [{ ...tourReq, mode: 'rap' }, 400],
    [{ ...tourReq, messages: 'hi' }, 400],
    [{ ...tourReq, messages: Array.from({ length: 21 }, () => ({ role: 'user', content: 'a' })) }, 400],
    [{ ...tourReq, mode: 'chat', messages: [{ role: 'user', content: long }] }, 400],
    [{ ...tourReq, mode: 'chat', messages: [] }, 400],
    [{ ...tourReq, mode: 'chat', messages: [{ role: 'guide', content: 'hello' }] }, 400],
    [{ ...tourReq, messages: [{ role: 'system', content: 'a' }] }, 400],
    ['{not json', 400],
    [{ ...tourReq, pad: 'z'.repeat(40000) }, 413],
  ];
  for (const [body, status] of cases) {
    const r = await s.post(body);
    assert.equal(r.status, status, JSON.stringify(body).slice(0, 80));
    assert.ok(r.json.error);
  }
  const get = await fetch(`${s.base}/api/guide`);
  assert.equal(get.status, 405);
  await s.close();
  assert.equal(called, 0);
});

test('per-IP rate limit returns 429, other IPs unaffected', async () => {
  const s = await start(async () => geminiReply({ steps: [{ say: 'hi', actions: [] }] }));
  const ip = { 'x-forwarded-for': '9.9.9.9' };
  for (let i = 0; i < 20; i++) assert.equal((await s.post(tourReq, ip)).status, 200);
  assert.equal((await s.post(tourReq, ip)).status, 429);
  assert.equal((await s.post(tourReq, { 'x-forwarded-for': '8.8.8.8' })).status, 200);
  await s.close();
});

test('global daily cap returns 429', async () => {
  const s = await start(async () => geminiReply({ steps: [{ say: 'hi', actions: [] }] }), { GUIDE_DAILY_CAP: '2' });
  assert.equal((await s.post(tourReq, { 'x-forwarded-for': '1.1.1.1' })).status, 200);
  assert.equal((await s.post(tourReq, { 'x-forwarded-for': '1.1.1.2' })).status, 200);
  assert.equal((await s.post(tourReq, { 'x-forwarded-for': '1.1.1.3' })).status, 429);
  await s.close();
});

test('provider error and unparseable output return 502 without leaking the token', async () => {
  const bodies = [];
  const modes = [
    async () => new Response(`upstream says bad token ${SECRET}`, { status: 401 }),
    async () => { throw new Error(`network down ${SECRET}`); },
    async () => geminiReply('this is not json at all'),
    async () => geminiReply({ steps: [{ say: 'x', actions: [] }].slice(1) }),
    async () => new Response(JSON.stringify({ candidates: [] }), { status: 200 }),
  ];
  for (const fetcher of modes) {
    const s = await start(fetcher);
    const r = await s.post(tourReq);
    await s.close();
    assert.equal(r.status, 502);
    assert.ok(r.json.error);
    bodies.push(r.text);
  }
  for (const b of bodies) assert.ok(!b.includes(SECRET));
});

test('falls back without schema when provider answers 400', async () => {
  const seen = [];
  const s = await start(async (_u, init) => {
    const p = JSON.parse(init.body);
    seen.push(Boolean(p.generationConfig.responseSchema));
    if (p.generationConfig.responseSchema) return new Response('bad schema', { status: 400 });
    return geminiReply({ steps: [{ say: 'fine', actions: [] }] });
  });
  const r = await s.post(tourReq);
  await s.close();
  assert.equal(r.status, 200);
  assert.deepEqual(seen, [true, false]);
});

test('token is never echoed by health or success responses', async () => {
  const s = await start(async () => geminiReply({ steps: [{ say: 'hi', actions: [] }] }));
  const h = await fetch(`${s.base}/api/health`);
  const ht = await h.text();
  assert.deepEqual(JSON.parse(ht), { ok: true, model: 'gemini-3-flash-preview', hasKey: true, voice: false });
  const r = await s.post(tourReq);
  await s.close();
  assert.ok(!ht.includes(SECRET) && !r.text.includes(SECRET));
});

test('health reports hasKey false and guide 503 without a token', async () => {
  const s = await start(async () => geminiReply({}), { LLMFOUNDRY_TOKEN: '' });
  const h = await (await fetch(`${s.base}/api/health`)).json();
  assert.equal(h.hasKey, false);
  assert.equal((await s.post(tourReq)).status, 503);
  await s.close();
});

test('static server blocks traversal and serves the built site', async () => {
  const s = await start(async () => geminiReply({}));
  const port = Number(new URL(s.base).port);
  const get = (p) =>
    new Promise((resolve) => {
      http.get({ host: '127.0.0.1', port, path: p }, (r) => {
        let d = '';
        r.on('data', (c) => (d += c));
        r.on('end', () => resolve({ status: r.statusCode, type: r.headers['content-type'], body: d }));
      });
    });
  const t = await get('/..%2f.env.example');
  assert.ok(!t.body.includes('LLMFOUNDRY_TOKEN'));
  assert.ok(t.status === 403 || t.type.startsWith('text/html'));
  const spa = await get('/some/client/route');
  assert.equal(spa.status, 200);
  assert.match(spa.type, /text\/html/);
  await s.close();
});

function levelFixtures() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'levels-'));
  const models = path.join(dir, 'models');
  fs.mkdirSync(models);
  const part = (id, extra = {}) => ({ id, mesh: id, name: `Name ${id}`, group: 'g', parent: null, description: `About ${id}.`, facts: [], center: [0, 0, 0], explode: [0, 0, 0], layer: 0, ...extra });
  const write = (m) => fs.writeFileSync(path.join(models, `${m.subject}.manifest.json`), JSON.stringify({ title: m.subject, model: '', units: 'meters', up: 'y', attribution: '', groups: [{ id: 'g', name: 'G', color: '#fff', description: '' }], ...m }));
  write({ subject: 'body', parts: [part('b1', { drill: 'head' }), part('b2'), part('b3', { drill: 'heart' })] });
  write({ subject: 'head', parentLevel: 'body', scale: 'about 20 cm', parts: [part('h1', { drill: 'eye' }), part('h2')] });
  write({ subject: 'eye', parentLevel: 'head', parts: [part('e1')] });
  return { APP_DIST: path.join(dir, 'nodist'), APP_PUBLIC: dir };
}

test('enter and up switch which level ids are validated against', async () => {
  const s = await start(async () => geminiReply({
    steps: [
      { say: 'Into the head.', actions: [{ type: 'enter', id: 'b1' }, { type: 'select', id: 'h1' }, { type: 'select', id: 'b2' }] },
      { say: 'Deeper.', actions: [{ type: 'enter', id: 'h2' }, { type: 'enter', id: 'h1' }, { type: 'focus', id: 'e1' }] },
      { say: 'Back up twice.', actions: [{ type: 'up' }, { type: 'select', id: 'h2' }, { type: 'up' }, { type: 'select', id: 'b2' }, { type: 'up' }] },
      { say: 'Missing level.', actions: [{ type: 'enter', id: 'b3' }, { type: 'select', id: 'b2' }] },
    ],
  }), levelFixtures());
  const r = await s.post({ subject: 'body', mode: 'tour', messages: [], state });
  await s.close();
  assert.equal(r.status, 200);
  assert.deepEqual(r.json.steps.map((x) => x.actions), [
    [{ type: 'enter', id: 'b1' }, { type: 'select', id: 'h1' }],
    [{ type: 'enter', id: 'h1' }, { type: 'focus', id: 'e1' }],
    [{ type: 'up' }, { type: 'select', id: 'h2' }, { type: 'up' }, { type: 'select', id: 'b2' }],
    [{ type: 'select', id: 'b2' }],
  ]);
});

test('up from a level reached by URL uses its parentLevel', async () => {
  const s = await start(async () => geminiReply({ steps: [{ say: 'Up.', actions: [{ type: 'up' }, { type: 'select', id: 'b2' }, { type: 'select', id: 'h1' }] }] }), levelFixtures());
  const r = await s.post({ subject: 'head', mode: 'tour', messages: [], state: { ...state, path: ['body', 'head'] } });
  await s.close();
  assert.deepEqual(r.json.steps[0].actions, [{ type: 'up' }, { type: 'select', id: 'b2' }]);
});

test('dive validates focusId, sends deeper levels and path, caps at 12 steps', async () => {
  const calls = [];
  const many = Array.from({ length: 15 }, (_, i) => ({ say: `Step ${i}.`, actions: [] }));
  const s = await start(async (url, init) => {
    calls.push(JSON.parse(init.body));
    return geminiReply({ steps: many });
  }, levelFixtures());
  const missing = await s.post({ subject: 'body', mode: 'dive', messages: [], state });
  const unknown = await s.post({ subject: 'body', mode: 'dive', focusId: 'nope', messages: [], state });
  const ok = await s.post({ subject: 'body', mode: 'dive', focusId: 'b1', messages: [], state: { ...state, path: ['body', 'bogus'] } });
  await s.close();
  assert.equal(missing.status, 400);
  assert.equal(unknown.status, 400);
  assert.equal(calls.length, 1);
  assert.equal(ok.status, 200);
  assert.equal(ok.json.steps.length, 12);
  const sys = calls[0].systemInstruction.parts[0].text;
  assert.match(sys, /b1 \| Name b1 \| g \| 0 \| -> head/);
  assert.match(sys, /DEEPER LEVELS[\s\S]*LEVEL: head \(head\), scale: about 20 cm[\s\S]*LEVEL: eye \(eye\)/);
  const user = calls[0].contents[0].parts[0].text;
  assert.match(user, /"Name b1" \(b1\)/);
  assert.match(user, /Level path: body\./);
});

async function startTts(synth, env = {}) {
  const app = createApp({ fetcher: async () => { throw new Error('no provider'); }, env: { LLMFOUNDRY_TOKEN: SECRET, ...env }, tts: synth ? { synth } : null });
  const server = app.server();
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const base = `http://127.0.0.1:${server.address().port}`;
  const say = async (text, headers = {}) => {
    const res = await fetch(`${base}/api/tts`, { method: 'POST', headers: { 'Content-Type': 'application/json', ...headers }, body: JSON.stringify({ text }) });
    return { status: res.status, type: res.headers.get('content-type'), buf: Buffer.from(await res.arrayBuffer()) };
  };
  return { base, say, close: () => new Promise((r) => server.close(r)) };
}

test('tts returns wav, caches repeats, dedupes concurrent requests', async () => {
  const seen = [];
  const s = await startTts(async (text) => {
    seen.push(text);
    await new Promise((r) => setTimeout(r, 30));
    return encodeWav(new Float32Array([0, 0.5, -0.5, 1]), 24000);
  });
  const [a, b] = await Promise.all([s.say('The lens  focuses light.'), s.say('The lens focuses light.')]);
  const c = await s.say('The lens focuses light.');
  await s.close();
  assert.equal(a.status, 200);
  assert.equal(a.type, 'audio/wav');
  assert.equal(a.buf.toString('ascii', 0, 4), 'RIFF');
  assert.equal(a.buf.readUInt32LE(24), 24000);
  assert.equal(a.buf.length, 44 + 8);
  assert.equal(a.buf.readInt16LE(44 + 6), 32767);
  assert.equal(b.status, 200);
  assert.equal(c.status, 200);
  assert.deepEqual(seen, ['The lens focuses light.']);
});

test('tts validates text, rate limits, caps the day and reports failures', async () => {
  let fail = false;
  const s = await startTts(async () => {
    if (fail) throw new Error('boom');
    return encodeWav(new Float32Array(4), 24000);
  }, { TTS_RATE_LIMIT: '3', TTS_DAILY_CAP: '4' });
  assert.equal((await s.say('')).status, 400);
  assert.equal((await s.say('x'.repeat(401))).status, 400);
  const ip = (n) => ({ 'X-Forwarded-For': `10.0.0.${n}` });
  assert.equal((await s.say('one', ip(1))).status, 200);
  assert.equal((await s.say('two', ip(1))).status, 200);
  assert.equal((await s.say('three', ip(1))).status, 200);
  assert.equal((await s.say('four', ip(1))).status, 429);
  assert.equal((await s.say('one', ip(1))).status, 200);
  fail = true;
  assert.equal((await s.say('five', ip(2))).status, 502);
  assert.equal((await s.say('six', ip(2))).status, 429);
  await s.close();
  const off = await startTts(null);
  assert.equal((await off.say('hello')).status, 503);
  const h = await (await fetch(`${off.base}/api/health`)).json();
  assert.equal(h.voice, false);
  await off.close();
});

test('static files are gzipped when accepted and revalidate with 304', async () => {
  const app = createApp({ env: { LLMFOUNDRY_TOKEN: SECRET } });
  const server = app.server();
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const port = server.address().port;
  const get = (p, headers = {}) => new Promise((resolve) => {
    http.get({ host: '127.0.0.1', port, path: p, headers }, (res) => {
      const chunks = [];
      res.on('data', (c) => chunks.push(c));
      res.on('end', () => resolve({ status: res.statusCode, headers: res.headers, body: Buffer.concat(chunks) }));
    });
  });
  const plain = await get('/models/cell.manifest.json');
  const gz = await get('/models/cell.manifest.json', { 'Accept-Encoding': 'gzip, br' });
  const again = await get('/models/cell.manifest.json', { 'If-Modified-Since': plain.headers['last-modified'] });
  const stale = await get('/models/cell.manifest.json', { 'If-Modified-Since': new Date(0).toUTCString() });
  await new Promise((r) => server.close(r));
  assert.equal(plain.status, 200);
  assert.equal(plain.headers['content-encoding'], undefined);
  assert.equal(gz.headers['content-encoding'], 'gzip');
  assert.ok(gz.body.length < plain.body.length);
  assert.deepEqual(zlib.gunzipSync(gz.body), plain.body);
  assert.equal(plain.headers['cache-control'], 'no-cache');
  assert.equal(again.status, 304);
  assert.equal(again.body.length, 0);
  assert.equal(stale.status, 200);
});
