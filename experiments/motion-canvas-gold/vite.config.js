import {defineConfig} from 'vite';
import {createRequire} from 'node:module';
import ffmpeg from '@motion-canvas/ffmpeg';

const require = createRequire(import.meta.url);
const motionCanvasModule = require('@motion-canvas/vite-plugin');
const motionCanvas = motionCanvasModule.default || motionCanvasModule;

export default defineConfig({
  plugins: [motionCanvas({project: './src/project.ts'}), ffmpeg()],
  build: {target: 'es2022'},
});
