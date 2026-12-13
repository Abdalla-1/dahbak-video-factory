import {defineConfig} from 'vite';
import {createRequire} from 'node:module';

const require = createRequire(import.meta.url);

function unwrapFactory(moduleValue, packageName) {
  let candidate = moduleValue;
  for (let depth = 0; depth < 4; depth += 1) {
    if (typeof candidate === 'function') return candidate;
    if (candidate && typeof candidate.default !== 'undefined') {
      candidate = candidate.default;
      continue;
    }
    break;
  }
  const shape = candidate && typeof candidate === 'object'
    ? Object.keys(candidate).join(', ')
    : typeof candidate;
  throw new TypeError(`Expected ${packageName} to export a plugin factory; received ${shape}`);
}

const motionCanvas = unwrapFactory(
  require('@motion-canvas/vite-plugin'),
  '@motion-canvas/vite-plugin',
);
const ffmpeg = unwrapFactory(
  require('@motion-canvas/ffmpeg'),
  '@motion-canvas/ffmpeg',
);

export default defineConfig({
  plugins: [motionCanvas({project: './src/project.ts'}), ffmpeg()],
  build: {target: 'es2022'},
});
