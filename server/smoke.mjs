import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createApp, loadEnvFile } from './index.mjs';

loadEnvFile(path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '.env'));

if (!process.env.LLMFOUNDRY_TOKEN) {
  console.error('Set LLMFOUNDRY_TOKEN (env or .env) to run the smoke test.');
  process.exit(1);
}

const app = createApp({ env: process.env });
const server = app.server();
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const port = server.address().port;

const res = await fetch(`http://127.0.0.1:${port}/api/guide`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    subject: 'plane',
    mode: 'tour',
    messages: [],
    state: { selectedId: null, explode: 0, peel: 0, hiddenGroups: [] },
  }),
});
const json = await res.json();
server.close();
console.log('status', res.status);
if (!res.ok) {
  console.error(json);
  process.exit(1);
}
console.log('model', json.model);
json.steps.forEach((s, i) => {
  console.log(`\n${i + 1}. ${s.say}`);
  console.log('   ', JSON.stringify(s.actions));
});
