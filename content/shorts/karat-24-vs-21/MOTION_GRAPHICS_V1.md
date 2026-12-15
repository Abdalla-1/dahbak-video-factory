# Arabic kinetic captions and companion motion graphics

Status: integrated in the isolated renderer; validation passed.

- Caption phrases now use a restrained scale-and-focus entrance while preserving one continuous Arabic RTL text run.
- `scripts/caption_motion.js` adds one topic-specific editorial cue and a vector badge per scene (purity, jewelry, cost, resale, or goal).
- The generator uses ASS vector paths rather than emoji font glyphs, so icon appearance does not depend on Android/iOS emoji fonts.
- `scripts/render_short.py` appends the companion ASS layer after the existing kinetic overlay layer.
- Approved narration WAV, approved script text, and original master MP4 remain unchanged.
- This is a candidate-render enhancement, not a publication approval. Review Arabic layout, safe areas, and visual density on the rendered MP4 before adoption.
