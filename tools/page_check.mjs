// Opens the tracker page in Chromium and checks what a visitor sees. Prints one PASS or FAIL line per check.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { serve } from './serve.mjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'site');
const data = JSON.parse(fs.readFileSync(path.join(root, 'data', 'issues.json'), 'utf8'));
let failed = 0;
const check = (name, ok, detail = '') => { if (!ok) failed++; console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? `  (${detail})` : ''}`); };

const { server, url } = await serve(root);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
const errors = [];
page.on('pageerror', e => errors.push(e.message));
page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
try {
  await page.goto(url);
  await page.waitForSelector('body[data-ready="10"]', { timeout: 10000 });
  const cards = await page.locator('details.issue').count();
  check('page lists one card for each of the 10 issues', cards === data.issues.length, `${cards} cards`);
  const prepared = await page.locator('.status.prepared', { hasText: 'prepared, not opened yet' }).count();
  check('each card shows the status "prepared, not opened yet"', prepared === data.issues.filter(i => i.status === 'prepared').length, `${prepared}`);
  const links = await page.locator('details.issue a', { hasText: 'Issue on GitHub' }).evaluateAll(as => as.map(a => a.href));
  check('each card links to its issue on GitHub', links.length === 10 && links.every((h, i) => h === data.issues[i].url));
  await page.locator('details.issue').first().locator('summary').click();
  const rows = await page.locator('details.issue').first().locator('table.runs tr').count();
  check('opening a card shows its checks with commands and results', rows === data.issues[0].runs.length + 1, `${rows - 1} checks`);
  await page.locator('details.issue').first().getByRole('button', { name: 'View patch' }).click();
  await page.waitForFunction(() => document.getElementById('patch-body').textContent.includes('diff --git'));
  const added = await page.locator('#patch-body .d-add').count();
  check('"View patch" opens the patch with added lines marked', added > 0, `${added} added lines`);
  await page.getByRole('button', { name: 'Close' }).click();
  await page.getByRole('button', { name: 'Godot', exact: true }).click();
  const visible = await page.locator('details.issue:visible').count();
  check('the Godot filter shows only the 6 Godot cards', visible === 6, `${visible}`);
  check('all 10 patch files and pull request texts are served by the static site',
    (await Promise.all(data.issues.flatMap(i => [i.patch, i.pr_text]).map(p => page.request.get(url + p).then(r => r.ok())))).every(Boolean));
  check('no script errors in the page', errors.length === 0, errors.join(' | '));
} finally {
  await browser.close();
  server.close();
}
process.exit(failed ? 1 : 0);
