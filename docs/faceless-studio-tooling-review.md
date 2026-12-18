# Faceless YouTube studio tooling review

Reviewed against the current Dahbak Video Factory on 2026-12-18. This is an evaluation and integration plan; listing a project here does not mean it has been installed, configured, or granted credentials.

## Current Dahbak production constraints

- Gold-focused Arabic YouTube Shorts, portrait 9:16 (1080×1920).
- Egyptian Arabic narration; captions must be correct RTL Arabic, connected glyphs, and synchronized to the approved voice.
- Photographic/editorial gold imagery matched to the exact spoken scene; no generic stick figures as the default visual language.
- Calm, purposeful movement, elegant gold lighting/glints, no distracting camera shake.
- Keep existing Python + FFmpeg renderer, voice workflow, transcription/timing checks, scene image library, and manual review gate.
- GitHub Actions is the production home. Do not run large AI models on the older local ProBook.
- No Creative Claw. Avoid paid hosted APIs and do not assume GPU quotas are unlimited/free.
- Never publish or schedule a public video without the explicit approval/review gate.

## Decision summary

| # | Repository | Best role | Dahbak decision |
|---|---|---|---|
| 1 | [stickman-video-director](https://github.com/doorlessai/stickman-video-director) | Script-to-stickman videos with narration, captions and SFX; MIT | **Do not add to the main visual pipeline.** Stickman art conflicts with the channel's photographic gold direction. Keep as a possible one-off format only. |
| 2 | [explainer-video](https://github.com/doorlessai/explainer-video) | Three.js/WebGL/Canvas explainers and many code-based visual styles; MIT | **Evaluate selected styles only.** Useful for a gold-price explainer, chart, or infographic; do not copy a named channel's exact identity. |
| 3 | [BB-Video](https://github.com/BubbleBrainBB/BB-Video) | Code-drawn narrated explainers, 9:16 and 16:9, edge-tts, FFmpeg; MIT | **Best optional experiment for a single infographic Short.** Check Arabic voice and RTL rendering before adoption; its own README says English and Chinese are most tuned. |
| 4 | [bang-motion](https://github.com/bangtutorial/bang-motion) | Agent skill for art direction and motion design; MIT | **Use as a design reference/skill candidate** for title animation, transitions and pacing. Avoid optional After Effects/Higgsfield bridge. |
| 5 | [motion-skills](https://github.com/iart-ai/motion-skills) | Collection of motion, chart, typography and Remotion skills | **High-priority skill evaluation.** Select local/code-only skills for motion art direction, animated charts, kinetic type and Remotion. Do not connect the paid iArt remote MCP or rely on its hosted service. |
| 6 | [HyperFrames](https://github.com/heygen-com/hyperframes) | HTML/CSS/JS to deterministic MP4; Apache-2.0 | **Top candidate for a controlled renderer comparison.** It overlaps the current FFmpeg/Python renderer; test one 15–30 second gold Short as a separate branch before considering migration. Current docs require Node.js 22.19+ and FFmpeg. |
| 7 | [Remotion](https://github.com/remotion-dev/remotion) | React-based programmatic video rendering | **Do not add as a second renderer now.** It overlaps HyperFrames and carries a special licensing model; read its current license terms before commercial use. |
| 8 | [ManimCommunity/manim](https://github.com/ManimCommunity/manim) | Precise mathematical/scientific animations | **Optional specialist only** for explaining gold price calculations, karat/purity, spreads or charts. Not a general-purpose image/video engine. |
| 9 | [blender-mcp](https://github.com/ahujasid/blender-mcp) | Agent control of Blender for 3D scenes | **Defer.** Adds Blender/MCP setup and 3D production complexity; no need for current photo-led Shorts. Reassess for a deliberate 3D gold-bar sequence. |
| 10 | [ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) | 41 local FFmpeg editing/measurement tools; MIT | **High-priority QA evaluation, not a replacement renderer.** It overlaps existing FFmpeg operations but may add measured edits, sync checks, loudness and delivery validation. Review its path/scope protections and install only a pinned release. |
| 11 | [yutu](https://github.com/eat-pray-ai/yutu) | YouTube CLI/MCP/agent for uploads, comments and channel management; Apache-2.0 | **Do not enable yet.** It requires a Google Cloud project, YouTube Data API and OAuth credentials. Start with read-only/channel metadata or draft upload tests; require a human confirmation before public upload, scheduling, deletion or comment replies. Keep tokens out of Git. |

## Recommended integration order

### Phase A — low-risk quality improvements
1. Evaluate the local `ffmpeg-skill` checks against the existing renderer without replacing its scripts.
2. Select a small subset of `motion-skills` (motion art direction, animation principles, chart animation, kinetic typography) as production guidance.
3. Borrow selected art-direction concepts from `bang-motion`; keep gold photos and the current brand style as the visual source of truth.

### Phase B — renderer bake-off
4. Build one isolated 15–30 second test in HyperFrames using the same approved narration and storyboard as the existing renderer.
5. Compare both MP4s for Arabic RTL, caption timing, scene relevance, smooth motion, render time, file size and repeatability.
6. Keep the existing renderer unless HyperFrames wins on measurable quality without breaking the Arabic/audio checks. Do not add Remotion as a competing renderer during this test.

### Phase C — optional specialist tools
7. Try BB-Video or Explainer Video only for a data/infographic episode.
8. Use Manim only when a mathematical animation materially improves understanding.
9. Revisit Blender MCP only if a 3D scene is actually needed.
10. Treat yutu as a separate account-permission project; no automatic public publishing without an explicit approval step.

## Required acceptance checks for every candidate

- Exact spoken meaning is represented by each scene; no unrelated stock visuals.
- Arabic is genuinely RTL, ligatures are correct, no missing-glyph boxes, and text stays in safe areas.
- Captions are timed against the approved WAV, not merely against estimated script duration.
- Output is 1080×1920, stable, readable on a phone, with no distracting shake.
- Audio loudness, clipping, black frames, frozen frames, duration and encoding are checked.
- Source images, fonts, music and sound effects have recorded licenses and attribution.
- All generated assets remain candidates until visual approval.
- No public upload or channel action occurs without explicit human confirmation.

## License and cost cautions

Open-source code does not make every model, font, soundtrack, sample asset or hosted service free for commercial use. Verify the exact repository license, model license, third-party asset terms and current hosted-service quotas before production. The star count is not a quality, safety, compatibility or license guarantee.

## Official project links

- [stickman-video-director](https://github.com/doorlessai/stickman-video-director)
- [explainer-video](https://github.com/doorlessai/explainer-video)
- [BB-Video](https://github.com/BubbleBrainBB/BB-Video)
- [bang-motion](https://github.com/bangtutorial/bang-motion)
- [motion-skills](https://github.com/iart-ai/motion-skills)
- [HyperFrames](https://github.com/heygen-com/hyperframes)
- [Remotion](https://github.com/remotion-dev/remotion)
- [Manim](https://github.com/ManimCommunity/manim)
- [Blender MCP](https://github.com/ahujasid/blender-mcp)
- [ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill)
- [yutu](https://github.com/eat-pray-ai/yutu)
