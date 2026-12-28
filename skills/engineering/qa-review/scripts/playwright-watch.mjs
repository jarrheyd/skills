// Eyes behind the screen for Playwright suites (kem_glitch reel DfAIPrAtteM, 11-15).
// Real question: "did this flow work for the person, including what the screen hides?"
// A page can look right while an order request 500s or a script throws. This fixture
// records console errors, uncaught page errors and failed requests (status 400+ or no
// response) for every test, attaches them as behind-the-screen.txt, and fails the test.
//
//   cp <skill>/scripts/playwright-watch.mjs tests/support/   (copy it: @playwright/test resolves from the suite)
//   import { test, expect } from './support/playwright-watch.mjs';
//   test.use({ allowErrors: [/favicon\.ico/, /posthog/] });   // known noise, by regex
//   test.use({ watchAborted: true });   // also fail on requests a navigation cancelled (off by default)
//
// It only sees the browser. Server logs and Sentry stay with whoever owns the backend.
import { test as base, expect } from '@playwright/test';

export const test = base.extend({
  allowErrors: [[], { option: true }],
  watchAborted: [false, { option: true }],
  watch: [async ({ page, allowErrors, watchAborted }, use, testInfo) => {
    const seen = [];
    const keep = (line) => { if (!allowErrors.some((re) => re.test(line))) seen.push(line); };
    page.on('console', (m) => { if (m.type() === 'error') keep(`console: ${m.text()}`); });
    page.on('pageerror', (e) => keep(`page error: ${e.message}`));
    page.on('requestfailed', (r) => {
      const why = r.failure()?.errorText || 'no response';
      // a page that navigates away cancels its pending images and prefetches: Chromium, Firefox and WebKit words for that
      if (!watchAborted && /ERR_ABORTED|NS_BINDING_ABORTED|cancelled/i.test(why)) return;
      keep(`request failed: ${r.method()} ${r.url()} (${why})`);
    });
    page.on('response', (r) => { if (r.status() >= 400) keep(`HTTP ${r.status()}: ${r.request().method()} ${r.url()}`); });
    await use(seen);
    if (seen.length) {
      await testInfo.attach('behind-the-screen', { body: seen.join('\n'), contentType: 'text/plain' });
      if (testInfo.status === 'passed') expect(seen, 'errors behind the screen').toEqual([]);
    }
  }, { auto: true }],
});

export { expect };
