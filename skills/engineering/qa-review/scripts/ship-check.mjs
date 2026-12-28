#!/usr/bin/env node
// Production-readiness scan for an app we built, before it goes to production (his ask 11-15 on
// paigethepm's reel DeiB4tNhKXR: "specific to apps we build before going production"; 40 items,
// merged with the UX gaps from murphmaxxing De-D3TxhKCs).
//
//   node ship-check.mjs --repo <path> [--domain example.com] [--audit] [--launch] [--json]
//   --launch adds the big-launch checks (e2 reel Dcw3qskOsM4, his 11-15: "maybe just do this before a big launch").
//
// Reads the repo only: package.json deps, tracked files, and source text. No network unless
// --domain (SPF and DMARC via dig) or --audit (npm audit). OK / WARN / FAIL per item, then the
// items no scan can prove, for a person to confirm in the verdict. Exit 1 on any FAIL.
// FAIL is kept for what must never ship: a tracked .env, a live key in the repo, a secret in a public env var,
// open Firebase rules, or a critical audit finding.
import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { join, extname } from 'node:path';

const arg = (k) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : null; };
const flag = (k) => process.argv.includes(k);
const repo = arg('--repo');
if (!repo || !existsSync(repo)) { console.error('usage: ship-check.mjs --repo <path> [--domain d] [--audit] [--json]'); process.exit(2); }

const sh = (cmd, args, opts = {}) => { try { return execFileSync(cmd, args, { cwd: repo, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 64 << 20, ...opts }); } catch (e) { return e.stdout || ''; } };
let files = sh('git', ['ls-files']).split('\n').filter(Boolean);
if (!files.length) files = sh('find', ['.', '-type', 'f', '-not', '-path', '*/node_modules/*', '-not', '-path', '*/.git/*']).split('\n').filter(Boolean).map((f) => f.replace(/^\.\//, ''));
const SRC = new Set(['.js', '.jsx', '.ts', '.tsx', '.mjs', '.cjs', '.vue', '.svelte', '.html', '.css', '.scss', '.py', '.go', '.rb', '.php', '.json', '.yaml', '.yml', '.toml']);
const srcFiles = files.filter((f) => SRC.has(extname(f)) && !/(^|\/)(node_modules|dist|build|\.next|vendor)\//.test(f) && !/(^|\/)(package-lock\.json|yarn\.lock|pnpm-lock\.yaml|bun\.lockb?|composer\.lock|Gemfile\.lock|poetry\.lock|Cargo\.lock)$|\.min\./.test(f));
// test code, fixtures and examples by folder or file suffix, not any path that holds the letters (Testimonials.tsx, latest.ts)
const NOT_LIVE = /(^|\/)(tests?|__tests__|spec|fixtures?|examples?|mocks?|__mocks__)\/|\.(test|spec|stories)\.|\.example$/i;
const text = (f) => { try { const p = join(repo, f); return statSync(p).size < 400_000 ? readFileSync(p, 'utf8') : ''; } catch { return ''; } };
const corpus = srcFiles.map((f) => [f, text(f)]);
const grep = (re) => corpus.filter(([, t]) => re.test(t)).map(([f]) => f);
const has = (re) => files.some((f) => re.test(f));

const deps = {};
for (const f of files.filter((f) => /(^|\/)package\.json$/.test(f) && !f.includes('node_modules'))) {
  try { const j = JSON.parse(text(f)); Object.assign(deps, j.dependencies, j.devDependencies); } catch {}
}
for (const f of files.filter((f) => /(^|\/)(requirements[^/]*\.txt|pyproject\.toml)$/.test(f))) for (const m of text(f).matchAll(/^[\s"]*([A-Za-z0-9_.-]+)/gm)) deps[m[1].toLowerCase()] = '*';
const dep = (re) => Object.keys(deps).find((d) => re.test(d));

const isWeb = !!(dep(/^(next|react-dom|vue|svelte|@sveltejs|astro|nuxt|vite|express|fastify|@nestjs\/core|django|flask|fastapi|hono|wrangler|koa)$/) || has(/\.html$|(^|\/)wrangler\.(toml|jsonc?)$/));
const hasAuth = !!(dep(/auth|clerk|supabase|firebase|passport|lucia|jsonwebtoken|jose|devise/) || grep(/sign ?in|login|password/i).length);
const usesAI = dep(/^(@anthropic-ai\/sdk|openai|@google\/genai|@google\/generative-ai|ai|@ai-sdk\/.+|langchain|@langchain\/.+|anthropic|google-genai)$/);
const usesAnalytics = dep(/posthog|@vercel\/analytics|mixpanel|amplitude|@segment|react-ga|gtag|plausible|umami/) || grep(/gtag\(|googletagmanager/).length;

const out = [];
const add = (status, item, detail, fix = '') => out.push({ status, item, detail, fix: status === 'OK' ? '' : fix });
const check = (ok, item, okDetail, fix, bad = 'WARN') => add(ok ? 'OK' : bad, item, ok ? okDetail : 'not found', ok ? '' : fix);

// Secrets: the two FAILs
const envTracked = files.filter((f) => /(^|\/)\.env(\.[\w-]+)?$/.test(f) && !/\.(example|sample|template|dist)$/.test(f));
add(envTracked.length ? 'FAIL' : 'OK', 'Secrets out of the repo', envTracked.length ? `tracked: ${envTracked.join(', ')}` : 'no .env file tracked', 'git rm --cached the file, add it to .gitignore, rotate every key in it');
const BROWSER_KEY = /AIza[0-9A-Za-z_-]{35}/;
const KEY = /(AKIA[0-9A-Z]{16}|sk_live_[0-9a-zA-Z]{20,}|sk-ant-[A-Za-z0-9_-]{20,}|sk-(proj-)?[A-Za-z0-9]{32,}|-----BEGIN (RSA |EC )?PRIVATE KEY-----|xox[bap]-[0-9A-Za-z-]{20,}|ghp_[0-9A-Za-z]{36})/;
const leaked = corpus.filter(([f, t]) => KEY.test(t) && !NOT_LIVE.test(f)).map(([f]) => f);
add(leaked.length ? 'FAIL' : 'OK', 'No live keys in source', leaked.length ? `key pattern in: ${leaked.slice(0, 5).join(', ')}` : 'no key patterns', 'move to the secret store and rotate the key: once pushed, it is leaked');
const browserKeys = corpus.filter(([f, t]) => BROWSER_KEY.test(t) && !NOT_LIVE.test(f)).map(([f]) => f);
if (browserKeys.length) add('WARN', 'Google browser keys', `AIza key in: ${browserKeys.slice(0, 3).join(', ')}`, 'fine in a web app only if restricted by HTTP referrer and to the APIs it needs; check in Cloud console');

// Attacks a vibe-coded app is open to (softwarebyjoe reel Dfvvp0DtB_W, 11-15). Real question: can a
// stranger with DevTools steal data, money or the AI bill? A repo read only sees the tells below;
// the logic attacks (other users' ids, price, role, races, negative amounts) go to "Needs a person".
const histEnv = sh('git', ['log', '--all', '--diff-filter=A', '--name-only', '--format=']).split('\n').filter((f) => /(^|\/)\.env(\.[\w-]+)?$/.test(f) && !/\.(example|sample|template|dist)$/.test(f));
if (histEnv.length && !envTracked.length) add('WARN', '.env in git history', `once committed: ${[...new Set(histEnv)].slice(0, 3).join(', ')}`, 'anyone with the repo can read it from history: rotate every key that was in it');
const PUBLIC_SECRET = /\b(NEXT_PUBLIC|VITE|EXPO_PUBLIC|REACT_APP|PUBLIC|NUXT_PUBLIC)_\w*(SECRET|SERVICE_ROLE|PRIVATE_?KEY|ADMIN_?(KEY|SECRET|TOKEN|PASSWORD)|_SK\b|STRIPE_SECRET|(?:OPENAI|ANTHROPIC|GEMINI)\w*(?:KEY|SECRET|TOKEN))\w*/;
const pubSecret = corpus.filter(([f, t]) => PUBLIC_SECRET.test(t) && !NOT_LIVE.test(f)).map(([f, t]) => `${f} (${t.match(PUBLIC_SECRET)[0]})`);
add(pubSecret.length ? 'FAIL' : 'OK', 'No secret in the browser bundle', pubSecret.length ? pubSecret.slice(0, 3).join(', ') : 'no secret-named public env var', 'a public env var ships to every visitor: move the call to the server and rotate the key');
const rawHtml = grep(/dangerouslySetInnerHTML|v-html=|\{@html |\.innerHTML\s*=(?!\s*['"`]\s*['"`])/);
if (rawHtml.length) check(!!dep(/dompurify|sanitize-html|xss|isomorphic-dompurify|bleach/), 'User text rendered as HTML', `${rawHtml.length} raw-HTML spots, sanitizer present`, `raw HTML in ${rawHtml.slice(0, 3).join(', ')}: sanitize with DOMPurify, or render as text`);
const hooks = grep(/function\s+\w*webhook\w*\s*\(|\w*webhook\w*\s*=\s*(async\s*)?\(|\.(post|route|all)\(\s*['"`][^'"`]*webhook/i).filter((f) => /stripe|paymongo|xendit|maya|paypal|lemon|paddle|checkout|payment/i.test(text(f)) && !/\.(test|spec)\./.test(f));
if (hooks.length) { const unsigned = hooks.filter((f) => !/constructEvent|verifySignature|signature|hmac|createHmac|timingSafeEqual|verifyWebhook/i.test(text(f))); add(unsigned.length ? 'WARN' : 'OK', 'Payment webhooks verify the signature', unsigned.length ? `no signature check seen in ${unsigned.slice(0, 3).join(', ')}` : `${hooks.length} webhook files check a signature`, 'verify the provider signature before marking anything paid; a fake "payment succeeded" is one curl away'); }
if (dep(/supabase/)) check(corpus.some(([, t]) => /enable row level security/i.test(t)), 'Supabase row level security', 'RLS enabled in migrations', 'turn on RLS for every table: with the anon key anyone can query the whole database from the console');
const fbFiles = files.filter((f) => /(firestore|storage|database)\.rules(\.json)?$/.test(f));
const fbWrite = fbFiles.filter((f) => /allow\s+(?:[\w,\s]*\b)?(?:write|create|update|delete)\b[^;]*:\s*if\s+true|"\.write"\s*:\s*true/.test(text(f)));
const fbRead = fbFiles.filter((f) => !fbWrite.includes(f) && /if\s+true|"\.read"\s*:\s*true/.test(text(f)));
if (fbWrite.length) add('FAIL', 'Firebase rules locked', `open writes in ${fbWrite.join(', ')}`, 'rules that let writes through with "if true" let anyone change or wipe your data from the browser');
else if (fbRead.length) add('WARN', 'Firebase rules locked', `public reads in ${fbRead.join(', ')}`, 'anyone can read these paths from the browser: fine for a public catalog, not for anything personal');
const uploads = grep(/multer|formidable|busboy|upload\(|getSignedUrl|createSignedUploadUrl|UploadFile|request\.files/).filter((f) => !/\.(test|spec)\./.test(f));
if (uploads.length) check(uploads.some((f) => /mimetype|fileFilter|content-?type|allowedTypes|accept=|magic|file-type/i.test(text(f))), 'Upload type checked', 'file type checked on upload', `uploads in ${uploads.slice(0, 3).join(', ')}: check type and size on the server, not only accept= in the form`);

// Build and test
check(has(/^\.github\/workflows\/|^\.gitlab-ci\.yml$|cloudbuild\.ya?ml$|^eas\.json$|^bitbucket-pipelines\.yml$|^\.circleci\//), 'CI/CD', 'pipeline config present', 'add a pipeline that runs lint, tests and the build on every push');
check(has(/\.(test|spec)\.[jt]sx?$|(^|\/)__tests__\/|(^|\/)tests?\/.*\.(py|[cm]?[jt]s)$|_test\.(go|py)$|\.test\.mjs$/), 'Unit tests', 'test files present', 'add tests for the money, auth and data paths first');
check(has(/^\.maestro\/|playwright\.config\.|cypress\.config\./), 'Smoke and regression tests', 'Maestro, Playwright or Cypress suite present', 'qa-review setup builds the flows');
check(has(/(^|\/)(\.env\.staging|staging\.)|eas\.json$/) || grep(/staging/i).length > 0, 'Staging environment', 'staging referenced', 'deploy to a staging target before production');

// Monitoring
check(!!dep(/sentry|bugsnag|rollbar|honeybadger|@datadog|@highlight-run|newrelic/), 'Error tracking', `dep: ${dep(/sentry|bugsnag|rollbar|honeybadger|@datadog|@highlight-run|newrelic/)}`, 'add Sentry (or the client\'s tool) to front end and back end');
check(!!dep(/pino|winston|bunyan|@google-cloud\/logging|loguru|structlog|log4js/), 'Logging', `dep: ${dep(/pino|winston|bunyan|@google-cloud\/logging|loguru|structlog|log4js/)}`, 'structured logs with a request id; never log tokens or personal data');
check(!!usesAnalytics, 'Analytics', 'analytics present', 'add product analytics (PostHog is our default)');

// Security
check(!!dep(/rate-?limit|ratelimit|throttler|slowapi|rack-attack|limiter/) || grep(/rateLimit|RateLimit|rate_limit/).length > 0, 'Rate limiting', 'limiter present', 'limit sign-in, sign-up, password reset, OTP and every AI or email-sending endpoint');
const routeFiles = grep(/\b(app|router)\.(get|post|put|patch|delete)\(|export (async )?function (GET|POST|PUT|PATCH|DELETE)\b|@(app|router)\.(get|post|put|delete)|pathname\s*===?\s*['"`]\/|req\.url\s*===?\s*['"`]\/|case\s+['"`]\/api/);
const guardRe = /middleware|requireAuth|withAuth|isAuthenticated|getServerSession|auth\(\)|currentUser|verifyToken|verifySession|requireUser|getSession|require(Auth|User|Api|Session|Role|Member|Admin|Owner|Login)\w*\(|ensure(Auth|User|Session)\w*\(|authori[sz]e\w*\(|protect(ed)?(Route|Procedure)|CRON_SECRET|Unauthorized|Forbidden|status:\s*40[13]|instanceof Response\) return|[Aa]uthori[sz]ed\(|timingSafeEqual|verifySignature|constructEvent|[Aa]uthorization['"]?\)|Depends\(get_current_user/;
const open = routeFiles.filter((f) => !/\.(test|spec)\.|(^|\/)(tests?|__tests__|dev|mocks?|fixtures?|examples?)\/|sample|mock/i.test(f)).filter((f) => !guardRe.test(text(f)));
add(open.length ? 'WARN' : 'OK', 'Auth on every endpoint', routeFiles.length ? `${routeFiles.length} route files, ${open.length} with no guard the scan recognizes${open.length ? ': ' + open.slice(0, 5).join(', ') : ''}` : 'no route handlers found', 'walk each unguarded route: who can call it signed out, and as another user (site-agents covers the open pages)');
if (hasAuth) {
  check(grep(/forgot.?password|reset.?password|resetPassword|password.?reset/i).length > 0, 'Password reset', 'reset flow present', 'build and test reset end to end on staging');
  check(grep(/verify.?email|email.?verif|emailVerified|email_verified|confirm.?email/i).length > 0, 'Email verification', 'verification present', 'verify the address before it can receive anything');
  check(grep(/delete.?account|deleteAccount|delete_user|deleteUser|account\/delete|close.?account/i).length > 0, 'Users can delete their account and data', 'delete flow present', 'add self-serve deletion (App Store and Data Privacy Act both expect it)');
  const otp = grep(/\botp\b|one.?time.?(code|password)|verification.?code/i).filter((f) => /\.(jsx|tsx|vue|svelte|html)$/.test(f));
  if (otp.length) check(grep(/one-time-code|oneTimeCode/).length > 0, 'OTP autofill', 'autocomplete="one-time-code" set', 'set autocomplete="one-time-code" (web) or textContentType oneTimeCode (iOS) on the code input');
}

// Web surface
if (isWeb) {
  check(has(/(^|\/)(robots\.txt|robots\.[jt]s)$/), 'robots.txt', 'present', 'add robots.txt');
  check(has(/(^|\/)sitemap[\w.-]*\.(xml|[jt]s)$/) || !!dep(/sitemap/), 'Sitemap', 'present', 'generate a sitemap');
  check(grep(/application\/ld\+json/).length > 0, 'Structured data', 'JSON-LD present', 'add JSON-LD for the org and key pages (SEO and AI answers)');
  check(has(/(^|\/)(not-found|404)\.(html|[jt]sx?|vue|svelte)$|\[\.\.\.|\+error\.svelte$/), '404 page', 'present', 'design a 404 with a way back');
  check(has(/(^|\/)(error|global-error|500|_error)\.(html|[jt]sx?|vue|svelte)$|\+error\.svelte$/), '500 and error states', 'present', 'design the error page and write errors that say what to do next');
  check(has(/(^|\/)loading\.[jt]sx$/) || grep(/skeleton|Skeleton|isLoading|loading=/).length > 0, 'Loading states', 'present', 'every async screen needs a loading state, skeletons for lists');
  check(has(/favicon\.(ico|svg|png)$|(^|\/)icon\.(png|svg|ico)$|apple-icon/), 'Favicon', 'present', 'add favicon and apple-touch-icon');
  check(has(/opengraph-image|og-image|og\.(png|jpg)/) || grep(/og:image|openGraph/).length > 0, 'OG image', 'present', 'add an Open Graph image per key page');
  check(grep(/privacy/i).filter((f) => /\.(html|[jt]sx?|md|mdx|vue|svelte)$/.test(f)).length > 0 && grep(/terms/i).length > 0, 'Privacy policy and terms', 'pages present', 'publish both before collecting any personal data');
  if (usesAnalytics) check(grep(/cookie.?consent|consent.?banner|CookieConsent|cookieyes|onetrust|klaro/i).length > 0, 'Cookie consent', 'consent present', 'analytics cookies need consent for EU visitors');
  check(!!dep(/^next$|^sharp$|@nuxt\/image|@astrojs\/image|imagemin/), 'Image optimization', 'image pipeline present', 'serve resized, modern-format images; no raw 3 MB uploads');
  const big = files.filter((f) => /\.(png|jpe?g)$/i.test(f) && !/goldens?|fixtures?|proof|__snapshots__|(^|\/)tests?\/|screenshots?\//i.test(f)).filter((f) => { try { return statSync(join(repo, f)).size > 600_000; } catch { return false; } });
  if (big.length) add('WARN', 'Heavy images', `${big.length} over 600 KB: ${big.slice(0, 3).join(', ')}`, 'compress or convert to AVIF/WebP');
  check(grep(/Cache-Control|revalidate|staleTime|stale-while-revalidate|useSWR|@tanstack\/react-query|cache\(/).length > 0, 'Caching', 'cache headers or a data cache present', 'set Cache-Control on static assets and a data cache on reads');
  check(!!dep(/jsx-a11y|axe|@axe-core|pa11y|vue-a11y/), 'Accessibility check', 'a11y lint or axe present', 'add eslint-plugin-jsx-a11y and an axe pass; impeccable audit covers the rest');
  check(grep(/tabular-nums/).length > 0, 'Tabular numbers', 'tabular-nums used', 'set font-variant-numeric: tabular-nums on tables, prices and counters');
  // Vercel web interface rules none of our skills had (design-system/references/web-interface-rules.md, 11-15)
  const noZoom = grep(/user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0)?\b|userScalable:\s*false|maximumScale:\s*1\b/);
  add(noZoom.length ? 'WARN' : 'OK', 'Zoom allowed', noZoom.length ? `zoom disabled in ${noZoom.slice(0, 3).join(', ')}` : 'viewport leaves zoom on', 'remove user-scalable=no and maximum-scale=1; people with low vision need pinch zoom');
  const noPaste = grep(/onPaste=\{[^}]*preventDefault|addEventListener\(\s*['"]paste['"][^)]*preventDefault|@paste\.prevent|onpaste=["']return false/);
  add(noPaste.length ? 'WARN' : 'OK', 'Paste allowed', noPaste.length ? `paste blocked in ${noPaste.slice(0, 3).join(', ')}` : 'no blocked paste found', 'let people paste into every field, passwords and codes included');
  check(grep(/name=["']theme-color|themeColor/).length > 0, 'Browser bar color', 'theme-color set', 'set <meta name="theme-color"> (Next.js: viewport.themeColor) to the page background');
}

// AI features
if (usesAI) {
  check(has(/(^|\/)evals?\/|\.eval\.[jt]s$|_eval\.py$|promptfoo/), 'Evals', 'eval suite present', 'add evals on real inputs before shipping a prompt change');
  check(grep(/prompt.?injection|injection/i).length > 0, 'Prompt injection tests', 'injection cases present', 'test user text that tries to override the system prompt or leak data');
  check(grep(/fallback|retry|maxRetries|backoff/i).length > 0, 'Model API fallback', 'retry or fallback present', 'retry with backoff, then a fallback model or a clear error when the API is down');
  check(grep(/max_?tokens|maxTokens|countTokens|count_tokens|truncat/i).length > 0, 'Token limits', 'token limits handled', 'cap input size and handle context overflow');
}

// Docs
const readme = files.find((f) => /^readme\.md$/i.test(f));
check(readme && text(readme).split('\n').length > 20, 'README', 'README over 20 lines', 'write how to run, deploy and roll back');

// Network checks, opt in
if (flag('--audit') && files.includes('package.json')) {
  let j = {}; try { j = JSON.parse(sh('npm', ['audit', '--omit=dev', '--json'])); } catch {}
  const v = j.metadata?.vulnerabilities;
  if (!v) add('WARN', 'Dependency audit', 'audit did not run (no package-lock.json, npm missing, or no network)', 'run npm audit --omit=dev yourself, or use the repo\'s own package manager audit');
  else add((v.critical || 0) > 0 ? 'FAIL' : (v.high || 0) > 0 ? 'WARN' : 'OK', 'Dependency audit', `critical ${v.critical || 0}, high ${v.high || 0}`, 'npm audit fix, or upgrade the package');
}
const domain = arg('--domain');
if (domain) {
  const txt = sh('dig', ['+short', 'TXT', domain]); const dmarc = sh('dig', ['+short', 'TXT', `_dmarc.${domain}`]);
  check(/v=spf1/.test(txt), 'SPF', 'SPF record present', `add an SPF TXT record on ${domain}`);
  check(/v=DMARC1/.test(dmarc), 'DMARC', dmarc.trim().slice(0, 60), `add _dmarc.${domain} TXT "v=DMARC1; p=quarantine"`);
}

const manual = [
  'Alerting, uptime and performance monitoring are on, and someone gets paged',
  'Spend caps and billing alerts set (cloud, model APIs, email, SMS)',
  'Database backed up, and a restore was actually tested',
  'Rollback plan for a bad deploy, written and tried once',
  'Any key that ever leaked was rotated',
  'Tested on real devices (small phone, tablet, desktop) and on a slow network',
  'Custom domain and SSL live (site-agents checks https and headers)',
  usesAI ? 'Evals run on real inputs, not only on happy-path samples' : null,
  // the attacks a scan cannot see (softwarebyjoe Dfvvp0DtB_W, 11-15): each one tried by hand on staging
  hasAuth ? 'Attack: signed in as user A, change the id in the URL or request to user B\'s; it must refuse' : null,
  hasAuth ? 'Attack: sign up with role=admin (or isAdmin) added to the request body; it must ignore it' : null,
  'Attack: change the price, total or discount in the checkout request; the server must price from its own data',
  'Attack: send minus one, zero and huge quantities or amounts; refunds and credits must not go negative',
  'Attack: fire the same redeem, vote or payment request 50 times at once; it must count once',

  domain ? 'DKIM signing on (needs the provider selector, so check it in the provider)' : 'SPF, DKIM and DMARC on the sending domain (rerun with --domain)',

  ...(flag('--launch') ? [
    'Big launch (davecto Dcw3qskOsM4, 11-15): terms and conditions written for this business (user content, arbitration, data ownership, privacy), never a competitor\'s template',
    'Big launch: load test reads and writes on the one table everything touches, at several times the expected peak',
    'Big launch: a security audit with P0 and P1 findings fixed (exposed keys, missing auth checks, endpoints nobody meant to be public)',
    'Big launch: a live payment in production that lands in the real bank account, plus one refund',
  ] : []),
].filter(Boolean);

if (flag('--json')) { console.log(JSON.stringify({ repo, isWeb, hasAuth, usesAI: !!usesAI, checks: out, manual }, null, 2)); }
else {
  for (const r of out) console.log(`${r.status.padEnd(4)}  ${r.item}: ${r.detail}${r.fix ? `\n      fix: ${r.fix}` : ''}`);
  console.log('\nNeeds a person (put each in the verdict as confirmed or not):');
  for (const m of manual) console.log(`  - ${m}`);
  const f = out.filter((r) => r.status === 'FAIL').length, w = out.filter((r) => r.status === 'WARN').length;
  console.log(`\n${f} FAIL, ${w} WARN, ${out.length - f - w} OK`);
}
process.exit(out.some((r) => r.status === 'FAIL') ? 1 : 0);
