# Video Editing Tools Evaluation for Dahbak

Date: 2026-12-13

## Decision

Do not install all seven tools into the production pipeline. Dahbak already has a Python + FFmpeg render path, caption generation from the approved voice track, scene motion, transitions, and automated image checks. The priority is to improve that pipeline without introducing a second editor or breaking audio/caption synchronization.

## Tool-by-tool assessment

| Tool | Role | Decision for Dahbak |
|---|---|---|
| MakeMyClip Editor | Transcript-based editor, silence/repeated-take removal, Whisper, exports to NLEs | Optional human editing workstation. Do not add to CI: it overlaps with transcription/cutting and is aimed at recorded talking-head footage. |
| FFmpeg Skill | Curated FFmpeg recipes for trimming, audio, subtitles, transitions, encoding | Adopt as a developer reference/skill, not a runtime dependency. Keep the tested FFmpeg commands in this repository as the source of truth. |
| EditorVideo AI / vedit | Browser NLE with MCP tools and timeline preview | Sandbox evaluation only. Powerful but duplicates the current render engine and adds a separate project/timeline state. |
| Cut-as-Code | Agent-driven, reviewable edit decisions and browser review | Candidate for a future human approval/review layer. Do not replace the deterministic renderer yet. |
| HyperFrames | HTML/CSS/JS motion graphics rendered to MP4 | Best candidate for a contained motion-graphics prototype (titles, animated numbers, charts). Keep existing FFmpeg renderer as fallback. |
| Auto-Editor | Audio-loudness-based silence cutting and NLE exports | Optional preprocessing experiment for long raw narration/recordings only. Do not run on finished narration or final Shorts by default. |
| Video Studio | Claude Code workflow orchestrating transcription, cuts, graphics and FFmpeg | Reference architecture only. It composes several tools already used or evaluated here; adopting it wholesale would duplicate the pipeline. |

## Why Auto-Editor is not enabled by default

Silence is not always unwanted. Pauses can be deliberate in financial explainers, and automatic cuts can shorten breathing room or shift the intended rhythm. A cut can also change timing assumptions used by subtitles and voiceover. If tested, it must create a separate candidate file and edit decision list; it must never overwrite the source or approved narration.

## Proposed controlled experiments

### Experiment A — silence detection (optional)
1. Use a copy of a raw narration track, never the approved final mix.
2. Run Auto-Editor with conservative margins.
3. Compare detected cuts against the original transcript and listen around every join.
4. Reject if words are clipped, breaths sound unnatural, or subtitle timing would need untracked correction.
5. Keep the original as the fallback.

### Experiment B — motion graphics prototype
1. Build one 5–8 second animated gold-price explainer card in HyperFrames.
2. Use only verified values from the research evidence records; include a visible observation time and market/karat context.
3. Use Arabic fonts with verified glyph coverage and test shaping/RTL rendering. Never ship if Arabic letters appear as boxes or disconnected glyphs.
4. Render locally/in an isolated workflow and compare against the current FFmpeg output for visual quality, render time, file size, and reproducibility.
5. Do not integrate into production unless the prototype passes all checks and has a deterministic fallback.

### Experiment C — visual review
Evaluate Cut-as-Code or EditorVideo AI only on a disposable copy of an already rendered sample. The goal is to learn whether timeline/contact-sheet review catches issues that the current automated checks miss. Do not allow the agent to publish or modify source media.

## Acceptance gates for any production integration

- Voiceover remains the approved source of truth.
- Captions are generated or retimed from the final approved audio, not from a stale script.
- No clipping of Arabic words; RTL shaping and glyph coverage are verified.
- No prohibited human/body imagery; gold imagery remains relevant and photographic.
- Every financial number carries source, market, unit, karat (where applicable), and observation timestamp.
- Video passes technical checks: portrait 1080x1920, target frame rate, playable H.264/AAC, expected duration, and non-empty audio/video streams.
- Human visual/audio review is still required before publication.
- The source file is never overwritten; each experiment writes to a separate candidate path.

## Upstream references

- MakeMyClip Editor: https://github.com/MakeMyClip/editor
- FFmpeg Agent Skill: https://github.com/n0an/ffmpeg-skill
- EditorVideo AI: https://github.com/metiutek/editorvideo-ai
- Cut-as-Code: https://github.com/WhiteTowerAI/cut-as-code
- HyperFrames: https://github.com/heygen-com/hyperframes
- Auto-Editor: https://github.com/WyattBlue/auto-editor
- Video Studio: https://github.com/kbanc85/video-studio

## Next step

Run Experiment B as a separate proof of concept only after inspecting the repository's current font and rendering setup. Keep Auto-Editor as an optional experiment, not a default stage.
