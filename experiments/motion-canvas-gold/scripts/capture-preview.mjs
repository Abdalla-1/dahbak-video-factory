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
  const page = await browser.newPage({deviceScaleFactor: 1});
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', message => { if (message.type() === 'error') errors.push(message.text()); });
  await page.goto(base, {waitUntil: 'networkidle', timeout: 60000});
  await page.evaluate(() => document.fonts.ready);
  await page.waitForSelector('canvas', {timeout: 30000});
  await page.waitForTimeout(2000);

  const canvasInfo = await page.locator('canvas').evaluateAll(nodes => nodes.map(node => ({
    width: node.width, height: node.height,
    rect: (() => { const r = node.getBoundingClientRect(); return {width:r.width,height:r.height}; })()
  })));
  const controls = await page.locator('button').evaluateAll(nodes => nodes.map(node => ({
    text: (node.innerText || '').trim().slice(0,80),
    ariaLabel: node.getAttribute('aria-label'),
    title: node.getAttribute('title'),
    disabled: node.disabled
  })));
  const inputInfo = await page.locator('input').evaluateAll(nodes => nodes.map(node => ({
    type: node.type, value: node.value, ariaLabel: node.getAttribute('aria-label'),
    title: node.title, placeholder: node.placeholder
  })));

  await page.setViewportSize({width: 1440, height: 900});
  await page.waitForTimeout(500);
  await page.screenshot({path: `${output}/editor-desktop-1440x900.png`, fullPage: true});

  await page.setViewportSize({width: 390, height: 844});
  await page.waitForTimeout(500);
  await page.screenshot({path: `${output}/editor-mobile-390x844.png`, fullPage: true});

  const report = {
    screenshots: ['editor-desktop-1440x900.png', 'editor-mobile-390x844.png'],
    canvasInfo, controls, inputInfo, pageErrors: errors,
    assessment: 'The screenshots capture the Motion Canvas editor shell. They do not yet prove that the scene preview is playing or that the output composition is vertical 1080x1920.',
    note: 'No MP4 render or visual approval was performed.'
  };
  await writeFile(`${output}/report.json`, JSON.stringify(report, null, 2));
  if (errors.length) throw new Error(`Browser reported ${errors.length} console/page errors; inspect report.json.`);
  console.log(JSON.stringify(report, null, 2));
} finally {
  if (browser) await browser.close();
  server.kill('SIGTERM');
}
