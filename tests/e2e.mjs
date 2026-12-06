// End-to-end browser test: fill the trial form, submit, assert the result renders.
import { chromium } from 'file:///C:/Users/Administrator/AppData/Roaming/npm/node_modules/rea-agents/node_modules/playwright-core/index.mjs';

const browser = await chromium.launch({
  executablePath: 'C:/Users/Administrator/AppData/Local/ms-playwright/chromium-1234/chrome-win64/chrome.exe',
  headless: true,
  args: ['--disable-async-dns', '--no-sandbox']
});
const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
const errors = [];
page.on('pageerror', e => errors.push(e.message));

await page.goto('http://127.0.0.1:8900/app.html', { waitUntil: 'networkidle' });
await page.fill('#resume', 'Senior PM. Led a 12-person team. Shipped B2B SaaS from 0 to 3M ARR. Managed stakeholders. Did A/B testing.');
await page.fill('#jd', 'We need a Product Leader with product-led growth, B2B SaaS, SQL analytics, and cross-functional leadership.');
await page.click('#tailorBtn');

// Wait for the result panel to become visible (real LLM call can take ~10-30s).
await page.waitForSelector('#resultPanel.show', { timeout: 90000 });

const score = await page.textContent('#scorePill');
const result = await page.textContent('#resultBody');
const verifyShown = await page.locator('#verifyNote.show').count();
const matchSummary = await page.textContent('#matchSummary');
const actionsVisible = await page.locator('#resultActions').isVisible();
const copyText = await page.evaluate(() => window.__rawCheck = document.getElementById('resultBody').textContent.length);

console.log('SCORE:', score);
console.log('ACTIONS_VISIBLE:', actionsVisible);
console.log('MATCH_SUMMARY:', matchSummary);
console.log('RESULT_LEN:', result.length);
console.log('RESULT_HEAD:', result.slice(0, 200).replace(/\n/g, ' | '));
console.log('VERIFY_WARNING_SHOWN:', verifyShown > 0);
console.log('PAGE_ERRORS:', errors.length ? errors.join('; ') : 'none');

await page.screenshot({ path: 'C:/Users/Administrator/Documents/DSH/rolefit/e2e-result.png', fullPage: true });
await browser.close();

// Assertions
if (!score.includes('Match:')) throw new Error('No match score rendered');
if (!matchSummary || matchSummary.length < 10) throw new Error('No match summary rendered');
if (!actionsVisible) throw new Error('Copy/download actions not visible');
if (result.length < 100) throw new Error('Tailored result too short');
if (errors.length) throw new Error('Page errors: ' + errors.join('; '));
console.log('E2E PASS');
