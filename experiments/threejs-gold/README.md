# Dahbak Three.js Gold — isolated 3D proof of concept

Free browser-rendered gold ingot scene with procedural beveled geometry, reflective metal, studio lighting, floating dust and slow motion.

## Build and render
`npm install`
`npm run build`
`npx playwright install chromium`
Install FFmpeg, then `npm run render`.

The render script records an 8-second 1080×1920 scene, converts it to H.264 MP4, captures opening/middle/ending stills, and writes a report. This is a silent visual test, not a narrated Short.

## Guardrails
- No paid assets or generation services.
- Cairo font is bundled locally; Arabic HTML overlay preserves RTL shaping.
- 24K is a visual prop, not a physical certification claim.
- This does not replace Motion Canvas or the approved pipeline.
- Physical-phone QA and final integration remain required.
- Approved script, WAV, production MP4, YouTube settings and main branch remain untouched.
