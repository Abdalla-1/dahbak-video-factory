# Dahbak Video Factory

A free-first production workspace for the Dahbak YouTube channel.

## Goals
- Prepare researched Egyptian-Arabic Shorts scripts and publishing metadata.
- Keep production assets and automation workflows organized.
- Prefer free and openly licensed tools; never spend paid credits without explicit approval.
- Never publish public content before reviewing the exact final video and metadata.

## Current production workflow
The GitHub Actions workflow **Render YouTube Short** builds a vertical 9:16 MP4 from a script in `content/shorts/<short_id>/script.json`. It generates Egyptian Arabic narration with Edge TTS, creates illustrated scenes and timed captions, and assembles the video with FFmpeg.

No `voice.mp3`, Azure key, or paid generation credit is required for the current renderer. Edge TTS is an unofficial upstream service and its availability and usage terms can change; verify applicable rights before monetized publication.

To render: open **Actions → Render YouTube Short → Run workflow**, then enter the folder name as `short_id`. The MP4 and timing report are saved as artifacts for seven days. Changes to any `content/shorts/**/script.json` file also trigger the render workflow using the default Short.

See `content/shorts/README.md` for the supported script format and `content/shorts/QUEUE.md` for readiness status.

## Current limitations
- Only scripts using the current `segments` format are render-ready.
- The workflow renders and stores MP4 files; it does not upload, schedule, or publish to YouTube.
- There is no automatic topic research, script generation, or analytics feedback loop yet.
- The daily five-Short plan (Egypt time: 10:00, 13:00, 16:00, 19:00, 22:00) is a target, not an active schedule.

## Editorial checklist
For every Short, prepare:
1. A strong first-two-seconds hook.
2. A clear, accurate Egyptian-Arabic script.
3. Scene-by-scene visual directions and on-screen text.
4. Title, description, hashtags, and pinned comment.
5. Source links for changing facts, prices, and claims.

## Safety and publishing rules
- Do not invent facts, prices, sources, or production status.
- Verify changing claims against current reliable sources.
- Use only assets with suitable reuse licenses and keep attribution/source records.
- Do not commit secrets, tokens, or personal data.
- A prepared plan is not a rendered, uploaded, scheduled, or published video.
