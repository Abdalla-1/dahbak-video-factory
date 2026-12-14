import {spawn} from 'node:child_process';
import {mkdir, writeFile} from 'node:fs/promises';
import {chromium} from '@playwright/test';

const base = 'http://127.0.0.1:4173';
const output = 'artifacts/visual-review';
await mkdir(output, {recursive: true});
const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--host', '127.0.0.1', '--port', '4173', '--strictPort'], {stdio: 'inherit'});
let browser;
const errors = [];
try {
  let ready = false;
  for (let attempt = 0; attempt < 45; attempt += 1) {
    try {
      const response = await fetch(base);
      if (response.ok) { ready = true; break; }
    } catch {}
    await new Promise(resolve => setTimeout(resolve, 1000));
  }
  if (!ready) throw new Error('Vite preview did not become ready within 45 seconds.');

  browser = await chromium.launch({headless: true});
  const page = await browser.newPage({viewport: {width: 1440, height: 900}, deviceScaleFactor: 1});
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', message => { if (message.type() === 'error') errors.push(message.text()); });
  await page.goto(base, {waitUntil: 'networkidle', timeout: 60000});
  await page.evaluate(() => document.fonts.ready);
  const fontChecks = await page.evaluate(() => ({
    regular: document.fonts.check('400 16px "Noto Sans Arabic"'),
    bold: document.fonts.check('800 16px "Noto Sans Arabic"')
  }));
  if (!fontChecks.regular || !fontChecks.bold) throw new Error('Bundled Noto Sans Arabic font weights did not load.');
  await page.waitForSelector('canvas', {timeout: 30000});

  // Set the editor's output canvas to the channel's vertical format for this clean CI session.
  const numeric = page.locator('input[type="number"]');
  if (await numeric.count() < 6) throw new Error('Expected six numeric settings inputs in Video Settings.');
  await numeric.nth(2).fill('1080');
  await numeric.nth(2).press('Enter');
  await numeric.nth(3).fill('1920');
  await numeric.nth(3).press('Enter');
  await numeric.nth(5).fill('30');
  await numeric.nth(5).press('Enter');
  await page.waitForTimeout(1500);

  const settingsAfter = await numeric.evaluateAll(nodes => nodes.map(node => node.value));
  const endButton = page.locator('button[title^="End"]');
  if (!(await endButton.count())) throw new Error('Motion Canvas End control was not found.');
  await endButton.first().click();
  await page.waitForTimeout(700);

  const canvasInfo = await page.locator('canvas').evaluateAll(nodes => nodes.map(node => ({
    width: node.width, height: node.height,
    rect: (() => { const r = node.getBoundingClientRect(); return {width:r.width,height:r.height}; })()
  })));
  const controls = await page.locator('button').evaluateAll(nodes => nodes.map(node => ({
    text: (node.innerText || '').trim().slice(0,80),
    title: node.getAttribute('title')
  })));
  await page.locator('canvas').nth(1).screenshot({path: `${output}/scene-preview-vertical.png`});
  await page.screenshot({path: `${output}/editor-desktop-1440x900.png`, fullPage: true});

  await page.setViewportSize({width: 390, height: 844});
  await page.waitForTimeout(500);
  await page.screenshot({path: `${output}/editor-mobile-390x844.png`, fullPage: true});

  const report = {
    configuredNumericSettings: settingsAfter,
    expectedOutput: '1080x1920 at 30 fps',
    fontChecks,
    canvasInfo, controls,
    pageErrors: errors.filter(error => !error.includes('Connection timeout when updating metadata for project')),
    warnings: errors.filter(error => error.includes('Connection timeout when updating metadata for project')),
    assessment: 'Automated browser preview with the editor configured to vertical output and the timeline moved to its final frame. Inspect scene-preview-vertical.png; screenshot alone is not MP4 export approval.',
    note: 'No production MP4, approved script, or narration was changed.'
  };
  await writeFile(`${output}/report.json`, JSON.stringify(report, null, 2));
  const fatalErrors = errors.filter(error => !error.includes('Connection timeout when updating metadata for project'));
  if (fatalErrors.length) throw new Error(`Browser reported ${fatalErrors.length} fatal console/page errors; inspect report.json.`);
  console.log(JSON.stringify(report, null, 2));
} finally {
  if (browser) await browser.close();
  server.kill('SIGTERM');
}
