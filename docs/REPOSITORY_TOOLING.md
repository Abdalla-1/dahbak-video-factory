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


## New studio-grade candidates (reviewed from their repository READMEs)

### Best fit for Dahbak motion graphics

- [Motion Canvas](https://github.com/motion-canvas/motion-canvas) — **first prototype candidate** for animated data cards, gold-price comparisons, labels, timelines, and controlled 2D motion. Its TypeScript animation library/editor is a better fit than adding another AI-video model. Build one isolated 5–8 second test scene; keep FFmpeg as the final mux/render gate until output quality and CI rendering are proven.
- [Remotion](https://github.com/remotion-dev/remotion) — strong option for repeatable React/TypeScript templates and data-driven batches. Evaluate after Motion Canvas or as an alternative, not alongside it initially. Review the current company/usage license before any commercial rollout; do not assume the free tier applies to every team or deployment.
- [Manim Community](https://github.com/ManimCommunity/manim) — reserve for mathematical/scientific explainers (purity, karat calculations, compound growth). Not a general-purpose replacement for the Short renderer.

### Future visual-generation experiments (not part of the current CI pipeline)

- [ComfyUI](https://github.com/comfyanonymous/ComfyUI) + [Wan 2.2](https://github.com/Wan-Video/Wan2.2) — a possible GPU workstation workflow for bespoke cinematic B-roll. Do not install on the current Actions runner or the user's older laptop; model weights and GPU requirements make it unsuitable for this production path. Confirm the exact model variant, license, VRAM and commercial-use terms before generating publishable assets.
- [LTX](https://github.com/Lightricks/LTX-Video) — the supplied LTX-Video repository now labels itself legacy and points new projects to LTX-2 / LTX-2.5. Treat the old repository as maintenance/reference only; re-check the new model's license and hardware requirements before testing.
- [HunyuanVideo](https://github.com/Tencent-Hunyuan/HunyuanVideo) — separate model/license review required; do not rely on a blanket claim that its terms are unrestricted worldwide.

### Audio and caption experiments

- [WhisperX](https://github.com/m-bain/whisperX) — candidate for a later alignment benchmark, especially if word-level timing or speaker alignment proves inadequate. Current faster-whisper pipeline already provides word timestamps; avoid adding WhisperX until a measured Arabic timing test shows a clear gain.
- [Kokoro](https://github.com/hexgrad/kokoro) — interesting lightweight open-weight TTS candidate, but Arabic voice quality/language support must be tested with native-speaker listening before adoption. No claim of natural Arabic output is accepted without an audition.
- [Coqui TTS](https://github.com/coqui-ai/TTS) — possible separate TTS experiment, not a dependency in the render stage. Check model-specific licenses and Arabic voice availability individually.

### Reviewed but not selected for the current factory

- [GhostCut AI](https://github.com/himuvai47/ghostcut-ai) — conceptually relevant for local B-roll selection, but it overlaps with the existing scene/timing pipeline and needs an independent security, dependency, and output-quality audit before running on production material.
- [OpenScript](https://github.com/openscript/openscript) — the supplied repository README did not substantiate the claimed 43-tool video-editing MCP pipeline; do not treat the claim as verified. Reassess only with a specific working demo and documented tool schemas.
- [FFmpeg Forge Desktop](https://github.com/Aaronstanley78/FFmpeg-Forge-Desktop) — a Windows desktop GUI, not a headless GitHub Actions renderer. Potentially useful for manual inspection/restoration, not as a CI dependency.
- [video-autopilot-kit](https://github.com/dekdee/video-autopilot-kit) — template/framework with FFmpeg examples; useful for ideas and isolated demos, but the existing Dahbak pipeline already has explicit narration, image, caption, and review gates.

## Current implementation decision

1. Keep the working FFmpeg + faster-whisper pipeline as the production backbone.
2. Prototype Motion Canvas as a separate motion-graphics layer for a single gold explainer scene.
3. Do not add GPU video-generation models, desktop GUIs, or another speech stack to GitHub Actions.
4. Keep Quran-channel work separate: Remotion + Khatt may be tested there for a reusable verse template, with strict Quran text/audio verification.

## Acceptance rule

Any new library must have a reproducible test, a clear quality improvement, pinned/versioned installation, and a rollback path. No automatic publishing is implied by a successful render.
