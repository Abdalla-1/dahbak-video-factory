import {readFile} from 'node:fs/promises';
import assert from 'node:assert/strict';

const packageJson = JSON.parse(await readFile(new URL('../package.json', import.meta.url), 'utf8'));
const viteConfig = await readFile(new URL('../vite.config.js', import.meta.url), 'utf8');
const project = await readFile(new URL('../src/project.ts', import.meta.url), 'utf8');

assert.ok(packageJson.dependencies?.['@motion-canvas/ffmpeg'], 'Missing pinned @motion-canvas/ffmpeg dependency.');
assert.match(viteConfig, /require\(['"]@motion-canvas\/ffmpeg['"]\)/, 'Vite config must load the Motion Canvas FFmpeg exporter.');
assert.match(viteConfig, /ffmpeg\(\)/, 'Vite config must register ffmpeg() as a plugin.');
assert.match(viteConfig, /motionCanvas\(/, 'Vite config must register the Motion Canvas plugin.');
assert.match(project, /makeProject\(/, 'Motion Canvas project entry point is missing.');

console.log(JSON.stringify({
  status: 'PASS',
  checks: [
    'Pinned @motion-canvas/ffmpeg dependency exists',
    'Vite config loads and registers the FFmpeg exporter',
    'Motion Canvas Vite plugin is registered',
    'Motion Canvas project entry point exists'
  ],
  limitation: 'This is exporter-wiring preflight only; it does not render or approve an MP4.'
}, null, 2));
