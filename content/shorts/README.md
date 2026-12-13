# Dahbak Shorts: approved asset handoff

The render pipeline is intentionally **manual**. It does not generate speech and does not publish or schedule to YouTube.

## Required folder

For `content/shorts/<short_id>/`, supply:

- `script.json`: continuous timed `scenes` and (unless `transcribe_audio=true`) timed `captions`.
- `voice.wav`: the final approved voice track. The renderer uses it unchanged.
- One high-quality JPG, PNG or WEBP image for every scene, stored in the same folder.
- `sources.md`: source page, creator, license, and required attribution for every externally sourced image.

Example `script.json`:

```json
{
  "title": "مثال",
  "scenes": [
    {"start": 0.0, "end": 3.2, "image": "scene_01.jpg", "graphic_title": "عنوان المشهد", "graphic_subtitle": "تفصيل مختصر"},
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
- Prefer genuine editorial photography: close-up bullion, real weighing/assay activity, contemporary jewelry retail displays, and relevant market or workshop details.
- Reject museum displays when the narration is about current buying/selling; reject certificates, foreign paperwork, unrelated logos, watermarks, baked-in text, and AI-looking product renders.
- Avoid people and unwanted body shots. Keep the subject inside the central 9:16 safe area.
- Use a different, visually distinct composition for each beat.
- The current renderer keeps source photos locked off; perceived motion comes from scene transitions and designed graphics. Do not promise camera motion unless the renderer is deliberately changed and tested.
- Scene timings must be continuous and cover the complete WAV duration. Caption timings must be within the WAV duration.

## License and attribution

Verify the license on the original file page, not from a search thumbnail. Prefer CC0 or public-domain images. For CC BY or CC BY-SA, preserve creator credit, license link, and note modifications; follow ShareAlike requirements where applicable. Put credits in `sources.md` and the final video description.

## Render and approval

Open **Actions → Render approved YouTube Short → Run workflow** and enter the folder name as `short_id`. Download the resulting MP4 artifact.

A successful render is not approval to publish. Watch the complete MP4 and check every scene, Arabic text rendering, spoken-audio/caption agreement, transitions, title placement, and subscription end card. If any scene is mismatched, replace the source image before rendering again.
