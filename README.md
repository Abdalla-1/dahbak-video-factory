# Dahbak Video Factory

A manual render pipeline for Arabic YouTube Shorts.

## Current production contract

The renderer does **not** generate speech. An explicit Gemini voice workflow can generate the approved Charon WAV from a `voice.request.json` file using the `GEMINI_API_KEY` Actions secret. The request must be deliberately added under `content/shorts/<short_id>/voice.request.json`; this action uses Gemini TTS quota and commits the resulting `voice.wav` back to that Short folder. Do not add a request file until the text and any applicable API cost/quota have been approved. Each approved Short must provide:
- `content/shorts/<short_id>/script.json` with continuous timed scenes and timed captions.
- `content/shorts/<short_id>/voice.wav` containing the approved Gemini TTS voice track, used unchanged.
- One relevant, high-quality JPG, PNG or WEBP image per scene in the same Short folder.

The renderer applies restrained camera movement to each image, cuts between scenes, burns in Arabic captions and muxes the approved WAV. Missing assets or invalid timing stop the render; no placeholder video or synthetic speech is produced.

## Tests and publishing

- `scripts/test_renderer.py` and **Test Dahbak renderer (offline)** provide a manual smoke test using synthetic test media only. It does not use Gemini quota.
- **Generate approved Gemini Charon voice** runs only when a `voice.request.json` is explicitly added or manually dispatched with a request path. It generates speech and therefore uses Gemini TTS quota; it does not publish to YouTube.
- **Render approved YouTube Short** is manually triggered from GitHub Actions and produces an MP4 artifact.
- Neither workflow publishes or schedules content on YouTube.

See [content/shorts/README.md](content/shorts/README.md) for the full asset format and visual quality requirements.
