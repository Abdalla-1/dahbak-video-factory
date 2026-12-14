import {spawn} from 'node:child_process';
import {mkdir, writeFile, readdir, stat} from 'node:fs/promises';
import path from 'node:path';
import {chromium} from '@playwright/test';

const base = 'http://127.0.0.1:4174';
const outputDir = 'output';
const evidenceDir = 'artifacts/render-review';
await mkdir(evidenceDir, {recursive: true});
const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--host', '127.0.0.1', '--port', '4174', '--strictPort'], {stdio: 'inherit'});
let browser;
const errors = [];
async function findMp4Files(dir) {
  try {
    const entries = await readdir(dir, {withFileTypes: true});
    const found = [];
    for (const entry of entries) {
      const full = path.join(dir, entry.name);
      if (entry.isDirectory()) found.push(...await findMp4Files(full));
      else if (entry.isFile() && entry.name.toLowerCase().endsWith('.mp4')) found.push(full);
    }
    return found;
  } catch { return []; }
}
try {
  let ready = false;
  for (let i = 0; i < 60; i += 1) {
    try { const response = await fetch(base); if (response.ok) { ready = true; break; } } catch {}
    await new Promise(resolve => setTimeout(resolve, 1000));
  }
  if (!ready) throw new Error('Vite editor did not start.');

  browser = await chromium.launch({headless: true});
  const page = await browser.newPage({viewport: {width: 1440, height: 900}});
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', message => { if (message.type() === 'error') errors.push(message.text()); });
  await page.goto(base, {waitUntil: 'networkidle', timeout: 90000});
  await page.evaluate(() => document.fonts.ready);
  const fonts = await page.evaluate(() => ({
    regular: document.fonts.check('400 16px "Noto Sans Arabic"'),
    bold: document.fonts.check('800 16px "Noto Sans Arabic"')
  }));
  if (!fonts.regular || !fonts.bold) throw new Error('Arabic font checks failed.');

  const numeric = page.locator('input[type="number"]');
  if (await numeric.count() < 6) throw new Error('Expected Video Settings numeric inputs.');
  await numeric.nth(2).fill('1080'); await numeric.nth(2).press('Enter');
  await numeric.nth(3).fill('1920'); await numeric.nth(3).press('Enter');
  await numeric.nth(5).fill('30'); await numeric.nth(5).press('Enter');
  await page.waitForTimeout(1000);

  const exporterSelect = page.locator('select');
  const selectInfo = await exporterSelect.evaluateAll(nodes => nodes.map((node, index) => ({
    index, value: node.value, options: [...node.options].map(option => option.textContent.trim())
  })));
  const exporterIndex = selectInfo.findIndex(item => item.options.some(option => /Video\s*\(FFmpeg\)/i.test(option)));
  if (exporterIndex < 0) throw new Error('Video (FFmpeg) exporter option not found in Video Settings: ' + JSON.stringify(selectInfo));
  const chosenSelect = exporterSelect.nth(exporterIndex);
  const option = (await chosenSelect.locator('option').allTextContents()).find(text => /Video\s*\(FFmpeg\)/i.test(text));
  await chosenSelect.selectOption({label: option.trim()});
  await page.waitForTimeout(1000);

  const selectedExporter = await chosenSelect.locator('option:checked').textContent();
  if (!/Video\s*\(FFmpeg\)/i.test(selectedExporter || '')) throw new Error('FFmpeg exporter selection did not persist: ' + selectedExporter);
  await page.waitForFunction(() => [...document.querySelectorAll('button')].some(button => {
    const rect = button.getBoundingClientRect();
    return (button.innerText || '').trim().replace(/\\s+/g, ' ') === 'RENDER' && rect.width > 0 && rect.height > 0;
  }), {timeout: 30000});
  const renderButtons = await page.locator('button').evaluateAll(nodes => nodes.map((button, index) => {
    const rect = button.getBoundingClientRect();
    return {index, text: (button.innerText || '').trim().replace(/\\s+/g, ' '), visible: rect.width > 0 && rect.height > 0, disabled: button.disabled, html: button.outerHTML.slice(0, 500)};
  }));
  const renderButtonInfo = renderButtons.find(button => button.text === 'RENDER' && button.visible && !button.disabled);
  if (!renderButtonInfo) throw new Error('Visible enabled RENDER button not found. Buttons: ' + JSON.stringify(renderButtons));
  await page.locator('button').nth(renderButtonInfo.index).click();
  const deadline = Date.now() + 8 * 60 * 1000;
  let mp4Files = [];
  let completed = false;
  let previousSignature = '';
  let stablePolls = 0;
  while (Date.now() < deadline) {
    await page.waitForTimeout(2000);
    mp4Files = await findMp4Files(outputDir);
    const current = [];
    for (const file of mp4Files) {
      try { const info = await stat(file); if (info.size > 0) current.push({path: file, size: info.size}); } catch {}
    }
    const signature = JSON.stringify(current);
    if (current.length && signature === previousSignature) stablePolls += 1;
    else stablePolls = 0;
    previousSignature = signature;
    if (stablePolls >= 3) { completed = true; break; }
    if (errors.some(error => !error.includes('Connection timeout when updating metadata for project'))) {
      throw new Error('Browser error during render: ' + errors.join(' | '));
    }
  }
  if (!completed) throw new Error('Timed out waiting for a stable FFmpeg render output. Files found: ' + JSON.stringify(mp4Files));
  const files = [];
  for (const file of mp4Files) {
    const info = await stat(file);
    if (info.size > 0) files.push({path: file, sizeBytes: info.size});
  }
  if (!files.length) throw new Error('Render completed but no non-empty MP4 was found.');
  const report = {
    status: 'RENDERED',
    exporter: selectedExporter.trim(),
    resolution: '1080x1920',
    fps: 30,
    fonts,
    files,
    pageErrors: errors,
    note: 'Experimental Motion Canvas render only. Not a production asset and not approved for publishing.'
  };
  await writeFile(path.join(evidenceDir, 'render-report.json'), JSON.stringify(report, null, 2));
  console.log(JSON.stringify(report, null, 2));
} finally {
  if (browser) await browser.close();
  server.kill('SIGTERM');
}
