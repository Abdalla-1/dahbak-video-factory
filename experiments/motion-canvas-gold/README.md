# Dahbak Motion Canvas prototype

An isolated 6–8 second vertical motion-graphics experiment. It does not alter the FFmpeg production renderer.

## Scene intent
- 9:16 comparison: 24K (99.9% purity) versus 21K (87.5% purity).
- Animated fill bars, count labels, restrained card reveals, no camera movement or shake.
- Arabic copy is authored in Arabic; validate shaping, direction, font fallback and legibility in the rendered frames before reuse.

## Local preview

```bash
npm install
npm run serve
```

Open the Vite URL (normally http://localhost:5173). Set the Motion Canvas project video settings to 1080×1920 at 30 fps. The FFmpeg exporter is configured for MP4 output in the editor's Video Settings.

## Acceptance gate

Do not merge into production until a real MP4 has been rendered and inspected for Arabic RTL shaping, clipping, timing, 1080×1920 dimensions, 30 fps, and stable motion. The CI check currently validates dependency installation and the Vite production build only; it is not a rendered-video approval.

Official docs: https://motioncanvas.io/docs/quickstart/ and https://motioncanvas.io/docs/rendering/video/.
