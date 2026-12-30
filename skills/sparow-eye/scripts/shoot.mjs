// Opens a page in several situations and saves a picture, the same picture without words, and the list of what is there.
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
const require = createRequire(path.join(process.cwd(), 'x.js'));
let pw; for (const n of ['playwright', '@playwright/test', 'playwright-core']) { try { pw = require(n); break; } catch {} }
if (!pw) { console.error('NO_PLAYWRIGHT'); process.exit(3); }
const job = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const probe = fs.readFileSync(new URL('./probe.js', import.meta.url), 'utf8');
const exe = process.env.CHROME_PATH || undefined;
const browser = await pw.chromium.launch({ executablePath: exe });
await Promise.all(job.views.map(async v => {
  const ctx = await browser.newContext({ viewport: { width: v.w, height: v.h }, deviceScaleFactor: job.scale, colorScheme: v.dark ? 'dark' : 'light', hasTouch: true, reducedMotion: 'reduce' });
  const page = await ctx.newPage(); const errors = [];
  page.on('pageerror', e => errors.push(String(e).slice(0, 200)));
  await page.goto(job.url, { waitUntil: 'load', timeout: 30000 });
  if (v.dark !== undefined) await page.evaluate(d => { const r = document.documentElement; if (r.dataset.theme) r.dataset.theme = d ? 'dark' : 'light'; }, v.dark);
  if (v.text) await page.evaluate(k => { const s = [...document.querySelectorAll('body, body *')].map(e => [e, parseFloat(getComputedStyle(e).fontSize), parseFloat(getComputedStyle(e).lineHeight)]); for (const [e, f, l] of s) { e.style.fontSize = f * k + 'px'; if (l) e.style.lineHeight = l * k + 'px'; } }, v.text);
  await page.evaluate(() => document.fonts.ready); await page.waitForTimeout(job.wait);
  if (job.scroll) { await page.evaluate(y => { const big = [document.scrollingElement, ...document.querySelectorAll('*')].filter(e => e.scrollHeight > e.clientHeight + 40 && (e === document.scrollingElement || /auto|scroll/.test(getComputedStyle(e).overflowY))).sort((a, b) => b.clientHeight * b.clientWidth - a.clientHeight * a.clientWidth)[0]; if (big) big.scrollTop = y; }, job.scroll); await page.waitForTimeout(200); }
  const data = await page.evaluate(`(${probe})()`); data.errors = errors; data.view = v.name; data.scale = job.scale; data.dark = !!v.dark;
  const f = path.join(job.out, v.name);
  await page.screenshot({ path: f + '.png' });
  if (!v.text) { await page.addStyleTag({ content: '*{color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important;caret-color:transparent!important}::placeholder{color:transparent!important}svg text,svg tspan{fill:transparent!important;stroke:none!important}' }); await page.waitForTimeout(350); await page.screenshot({ path: f + '.bare.png' }); data.bare = v.name + '.bare.png'; }
  data.shot = v.name + '.png'; fs.writeFileSync(f + '.json', JSON.stringify(data)); await ctx.close();
}));
await browser.close();
