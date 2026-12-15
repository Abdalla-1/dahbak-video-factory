# Dahbak A/B Video Pipeline Test

## Purpose
Compare two independent production paths using the same approved narration, WAV, duration, and output specifications.

## Track A — Existing pipeline
- Branch: prototype/clean-motion-v1
- Preserve existing renderer and assets.
- Improve only within this isolated branch.
- Do not merge to main or publish.

## Track B — FFmpeg-first cinematic pipeline
- Branch: prototype/ffmpeg-cinematic-v1
- FFmpeg is the rendering engine; do not fork or modify FFmpeg source.
- Build a separate JavaScript-driven scene compositor and FFmpeg render path.
- Keep the existing approved narration script and voice WAV unchanged.
- Use verified, authentic gold bullion/coin footage or photography; do not present generated imagery as real.
- Scene visuals must match the spoken line, with deliberate motion, light, depth, and transitions; avoid jitter and repetitive zoom-only scenes.
- Arabic typography must be large, right-to-left, correctly shaped, and timed to the narration.
- End with a clean Dahbak subscribe card.
- No women’s bodies or worn jewelry; hands or men may appear only when relevant.
- No paid services and no Creative Claw.

## Shared source material
- Script: content/shorts/karat-24-vs-21/script.json
- Voice: content/shorts/karat-24-vs-21/voice.wav

## Acceptance gates
1. Both outputs are 1080x1920, H.264, 30 fps, with audio.
2. Narration and script remain unchanged.
3. Captions are synchronized and readable in Arabic RTL.
4. Each scene clearly corresponds to the spoken content.
5. No obvious fake gold, repeated stills, black frames, random shake, or misplaced text.
6. Inspect the actual MP4s before judging.
7. Compare visual quality, voice/text sync, render reliability, and maintainability.

## Safety and release
- This is an experiment only.
- Do not merge to main.
- Do not publish to YouTube.
- Do not delete or overwrite the existing pipeline or assets.
- Keep both candidates until the user chooses a winner.
