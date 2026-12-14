# Dahbak Three.js Gold — isolated 3D proof of concept

A free, browser-rendered 3D scene: a beveled gold ingot with a custom canvas stamp, metallic materials, cinematic lights, floating dust, and a slow camera/object move. This is a visual prototype only.

## Run
`npm install`
`npm run dev`

## Design and safety boundaries
- Standalone Three.js scene; it does not replace Motion Canvas or the approved video pipeline.
- Uses procedural geometry and a generated stamp; no paid asset or generation service.
- The 24K marking is a visual prop, not a claim that a specific physical bar has been certified or hallmarked.
- Arabic text is HTML overlay to preserve RTL shaping and phone readability.
- Before production use: inspect on physical phones, replace the remote Google Fonts import with bundled Arabic font files, tune performance on low-end devices, and render a video capture with synchronized narration.
- No approved script, WAV, production MP4, YouTube settings, or main branch are touched.
