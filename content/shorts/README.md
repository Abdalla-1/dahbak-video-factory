# Rendering a Dahbak Short

This workflow renders only after an approved voice and visual asset have been supplied. It does not generate speech and does not publish to YouTube.

## Required files

For each short folder under `content/shorts/<short_id>/`:

- `script.json`: a `captions` array (or `segments` array), each item containing `start`, `end` (seconds) and `text` or `caption`.
- `voice.wav`: the approved Gemini TTS WAV. Keep this file unchanged; the renderer never calls a TTS service.
- `background.mp4`: the approved vertical visual edit/background. It is looped and cropped to 1080x1920 to match the voice duration.

Example caption timing:

```json
{
  "captions": [
    {"start": 0.0, "end": 2.8, "text": "بص، قبل ما تشتري دهب…"},
    {"start": 2.8, "end": 6.1, "text": "في فرق مهم لازم تعرفه"}
  ]
}
```

Times must match the actual WAV duration. Captions may not overlap. The render fails clearly if any required asset is missing or timing is invalid; it will not create a blank or placeholder video.

## Run

Open **Actions → Render approved YouTube Short → Run workflow**, enter the folder name as `short_id`, then download the MP4 artifact.

## Quality gate

Review the exported MP4 for Egyptian Arabic pronunciation, sync, readable captions, visual relevance, safe margins, and pacing before publishing. This workflow only renders and stores an artifact; it does not upload or schedule on YouTube.
