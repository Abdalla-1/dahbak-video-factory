# Dahbak Video Factory

A manual render pipeline for Arabic YouTube Shorts.

## Current production contract

The renderer does **not** generate speech. Each approved Short must provide:
- `content/shorts/<short_id>/script.json` with continuous timed scenes and timed captions.
- `content/shorts/<short_id>/voice.wav` containing the approved Gemini TTS voice track, used unchanged.
- One relevant, high-quality JPG, PNG or WEBP image per scene in the same Short folder.

The renderer applies restrained camera movement to each image, cuts between scenes, burns in Arabic captions and muxes the approved WAV. Missing assets or invalid timing stop the render; no placeholder video or synthetic speech is produced.

## Tests and publishing

- `scripts/test_renderer.py` and **Test Dahbak renderer (offline)** provide a manual smoke test using synthetic test media only. It does not use Gemini quota.
- **Render approved YouTube Short** is manually triggered from GitHub Actions and produces an MP4 artifact.
- Neither workflow publishes or schedules content on YouTube.

See [content/shorts/README.md](content/shorts/README.md) for the full asset format and visual quality requirements.
