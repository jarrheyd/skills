// node --test ship-check.test.mjs
import { test } from 'node:test';
import assert from 'node:assert';
import { execFileSync, spawnSync } from 'node:child_process';
import { mkdtempSync, mkdirSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const S = join(dirname(fileURLToPath(import.meta.url)), 'ship-check.mjs');
const repo = (files) => {
  const d = mkdtempSync(join(tmpdir(), 'ship-'));
  for (const [f, t] of Object.entries(files)) { mkdirSync(dirname(join(d, f)), { recursive: true }); writeFileSync(join(d, f), t); }
  execFileSync('git', ['init', '-q'], { cwd: d }); execFileSync('git', ['add', '-A'], { cwd: d });
  return d;
};
const run = (d) => { const r = spawnSync('node', [S, '--repo', d, '--json'], { encoding: 'utf8' }); return { code: r.status, ...JSON.parse(r.stdout) }; };
const row = (r, item) => r.checks.find((c) => c.item === item);

test('tracked .env and a live key fail the scan', () => {
  const r = run(repo({ '.env': 'K=1', 'package.json': '{"dependencies":{"next":"14"}}', 'app/api/x/route.ts': `const k = "sk-ant-api03-${'a'.repeat(30)}"; export async function GET(){}` }));
  assert.equal(r.code, 1);
  assert.equal(row(r, 'Secrets out of the repo').status, 'FAIL');
  assert.equal(row(r, 'No live keys in source').status, 'FAIL');
  assert.match(row(r, 'Auth on every endpoint').detail, /1 with no guard/);
});

test('a guarded route, an example env and a Google browser key pass', () => {
  const r = run(repo({ '.env.example': 'K=', 'package.json': '{"dependencies":{"next":"14"}}', 'app/api/x/route.ts': 'export async function GET(req){ const c = await requireApi(req); }', 'lib/fb.ts': `export const k = "AIza${'b'.repeat(35)}";` }));
  assert.equal(r.code, 0);
  assert.equal(row(r, 'Secrets out of the repo').status, 'OK');
  assert.equal(row(r, 'Auth on every endpoint').status, 'OK');
  assert.equal(row(r, 'Google browser keys').status, 'WARN');
});

test('AI apps get the eval, fallback and token checks', () => {
  const r = run(repo({ 'package.json': '{"dependencies":{"@anthropic-ai/sdk":"1"}}', 'evals/a.eval.ts': 'x', 'src/a.ts': 'maxRetries: 3; max_tokens: 100' }));
  assert.equal(row(r, 'Evals').status, 'OK');
  assert.equal(row(r, 'Model API fallback').status, 'OK');
  assert.equal(row(r, 'Prompt injection tests').status, 'WARN');
});

test('blocked zoom and blocked paste warn, theme-color passes', () => {
  const r = run(repo({ 'package.json': '{"dependencies":{"next":"14"}}', 'app/layout.tsx': '<meta name="viewport" content="width=device-width, maximum-scale=1"/><meta name="theme-color" content="#fff"/>', 'app/pw.tsx': '<input onPaste={(e) => e.preventDefault()} />' }));
  assert.equal(row(r, 'Zoom allowed').status, 'WARN');
  assert.equal(row(r, 'Paste allowed').status, 'WARN');
  assert.equal(row(r, 'Browser bar color').status, 'OK');
});

// is a vibe-coded app open to the softwarebyjoe attacks a repo can show? (11-15)
test('a public secret, open Firebase rules and an unsigned payment webhook are caught', () => {
  const r = run(repo({
    'package.json': '{"dependencies":{"next":"14"}}',
    'lib/ai.ts': 'const k = process.env.NEXT_PUBLIC_OPENAI_KEY;',
    'firestore.rules': 'match /{d=**} { allow read, write: if true; }',
    'app/login/page.tsx': 'export default () => <input type="password" />',
    'app/api/pay/route.ts': 'export async function handleWebhook(req){ const b = await req.json(); /* stripe */ markPaid(b.id) }',
    'app/page.tsx': 'export default () => <div dangerouslySetInnerHTML={{__html: bio}} />',
  }));
  assert.equal(r.code, 1);
  assert.equal(row(r, 'No secret in the browser bundle').status, 'FAIL');
  assert.equal(row(r, 'Firebase rules locked').status, 'FAIL');
  assert.equal(row(r, 'Payment webhooks verify the signature').status, 'WARN');
  assert.equal(row(r, 'User text rendered as HTML').status, 'WARN');
  assert.ok(r.manual.some((m) => /role=admin/.test(m)));
});

test('a signed webhook and a sanitizer pass', () => {
  const r = run(repo({
    'package.json': '{"dependencies":{"next":"14","dompurify":"3"}}',
    'app/api/pay/route.ts': 'export async function handleWebhook(req){ stripe.webhooks.constructEvent(body, sig, secret) }',
    'app/page.tsx': 'export default () => <div dangerouslySetInnerHTML={{__html: DOMPurify.sanitize(bio)}} />',
  }));
  assert.equal(row(r, 'Payment webhooks verify the signature').status, 'OK');
  assert.equal(row(r, 'User text rendered as HTML').status, 'OK');
  assert.equal(row(r, 'No secret in the browser bundle').status, 'OK');
});

test('a public model name or base URL is not a secret', () => {
  const r = run(repo({ 'package.json': '{"dependencies":{"next":"14"}}', 'lib/ai.ts': 'const m = process.env.NEXT_PUBLIC_OPENAI_MODEL; const u = process.env.VITE_ANTHROPIC_BASE_URL;' }));
  assert.equal(row(r, 'No secret in the browser bundle').status, 'OK');
});

test('Firebase rules with public reads and signed-in writes warn, open writes fail', () => {
  const r = run(repo({ 'package.json': '{}', 'firestore.rules': 'match /catalog/{d} { allow read: if true; allow write: if request.auth != null; }' }));
  assert.equal(row(r, 'Firebase rules locked').status, 'WARN');
  const w = run(repo({ 'package.json': '{}', 'firestore.rules': 'match /x/{d} { allow create: if true; }' }));
  assert.equal(row(w, 'Firebase rules locked').status, 'FAIL');
});
