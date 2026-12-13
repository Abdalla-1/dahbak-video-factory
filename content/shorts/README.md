# Dahbak Shorts: approved asset handoff

The render pipeline is intentionally **manual**. It never generates speech and never publishes to YouTube.

## Required folder

For `content/shorts/<short_id>/`, supply:

- `script.json`: timed `scenes` and `captions` arrays.
- `voice.wav`: the final approved Gemini TTS WAV. The renderer uses it unchanged.
- One high-quality JPG, PNG or WEBP image for every scene, stored in the same folder.

Example `script.json`:

```json
{
  "title": "مثال",
  "scenes": [
    {"start": 0.0, "end": 3.2, "image": "scene_01.jpg"},
    {"start": 3.2, "end": 7.5, "image": "scene_02.jpg"}
  ],
  "captions": [
    {"start": 0.0, "end": 3.2, "text": "جملة أولى متزامنة مع الصوت"},
    {"start": 3.2, "end": 7.5, "text": "الجملة التالية"}
  ]
}
```

## Visual quality requirements

- Each image must illustrate the specific spoken beat, not repeat a generic gold-bar graphic.
- Prefer real, editorial-quality gold photography, close-up details, shop/scale context, or clean custom infographics when factual labels are needed.
- Keep the main subject inside the central 9:16 safe area. Avoid baked-in text, logos, watermarks and captions; subtitles are rendered separately.
- Use a different composition for each beat. The renderer adds restrained, alternating camera movement and cuts between scenes.
- Scene timings must be continuous and cover the complete WAV duration. Caption timings must be within the WAV duration and must not overlap.

## Render

Open **Actions → Render approved YouTube Short → Run workflow** and enter the folder name as `short_id`. Download the resulting MP4 artifact.

The render fails if the approved WAV, a scene image, or valid timing is missing. It does not create placeholder scenes, synthesize speech, or upload/schedule to YouTube.
