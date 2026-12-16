// Takes the 1280x800 screenshots in shots/ from the real page served locally.
import { chromium } from 'playwright';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { serve } from './serve.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const { server, url } = await serve(path.resolve(here, '..', 'site'));
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 800 }, colorScheme: 'light' });
const out = name => path.resolve(here, '..', 'shots', name);
await page.goto(url);
await page.waitForSelector('body[data-ready="10"]');
await page.screenshot({ path: out('open-source-patches-1.png') });

const card = page.locator('details.issue', { hasText: 'toHaveJSProperty' });
await card.locator('summary').click();
await card.scrollIntoViewIfNeeded();
await card.evaluate(e => window.scrollTo(0, e.getBoundingClientRect().top + window.scrollY - 16));
await page.screenshot({ path: out('open-source-patches-2.png') });

await card.getByRole('button', { name: 'View patch' }).click();
await page.waitForFunction(() => document.getElementById('patch-body').textContent.includes('diff --git'));
await page.evaluate(() => { const b = document.getElementById('patch-body'); const t = [...b.children].find(s => s.textContent.startsWith('diff --git')); b.scrollTop = t.offsetTop - 10; });
await page.screenshot({ path: out('open-source-patches-3.png') });
await page.getByRole('button', { name: 'Close' }).click();
await card.locator('summary').click();

await page.getByRole('button', { name: 'Godot', exact: true }).click();
const g = page.locator('details.issue', { hasText: 'RegEx' });
await g.locator('summary').click();
await g.evaluate(e => window.scrollTo(0, e.getBoundingClientRect().top + window.scrollY - 16));
await page.screenshot({ path: out('open-source-patches-4.png') });
await browser.close();
server.close();
console.log('4 screenshots in shots/');
