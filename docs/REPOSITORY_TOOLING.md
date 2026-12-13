# Evaluated production tools

This file records selective reuse decisions for Dahbak Video Factory. Repositories are not installed wholesale: production dependencies must solve a measured problem and pass an offline/CI test before adoption.

## Adopt for targeted evaluation

- [Khatt](https://github.com/DrEssam97/khatt) — Arabic text shaping/rendering. Evaluate against the existing FFmpeg/libass + Noto Sans Arabic pipeline using a fixed RTL test corpus (connected letters, punctuation, numerals, mixed Arabic/Latin, and long captions). Do not replace the current renderer until output is demonstrably better.
- [faster-whisper / Whisper](https://github.com/SYSTRAN/faster-whisper) — already used for word-level Arabic timing and narration/caption agreement. Keep this as the speech-alignment gate; do not add a second ASR stack.
  
## Reuse as design references, not runtime dependencies

- [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) — useful workflow patterns for script-to-scenes and production orchestration. Dahbak keeps its own approved narration, licensed-photo, caption-validation, and human-review gates.
- [OpenShorts](https://github.com/mutonby/openshorts) — retain for a future long-video-to-Shorts repurposing workflow; not needed for the current single-Short renderer.

## Not adopted

- MoneyPrinterV2 and YouTube Autopilot overlap with the existing pipeline and add operational complexity.
- MoviePy is unnecessary while FFmpeg already handles rendering.
- yt-dlp is only appropriate for user-owned or explicitly licensed source material.
- quran-video-maker-ffmpeg is a separate Quran-channel candidate, not a Dahbak dependency; its README describes it as work in progress.

## Acceptance rule

Any new library must have a reproducible test, a clear quality improvement, pinned/versioned installation, and a rollback path. No automatic publishing is implied by a successful render.
