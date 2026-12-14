# Dahbak AI video review rubric

## Purpose
A repeatable, evidence-led review of every candidate export. This rubric is a decision aid, not a substitute for a human release decision.

## Review layers

### A. Automated technical preflight (free)
Run:
```bash
python3 scripts/video_qa_preflight.py /path/to/candidate.mp4 --out /path/to/qa-report
```
Requires FFmpeg + FFprobe. It reports stream metadata, resolution, frame rate, duration, black intervals, long freezes, long silence, and a contact sheet. It does not judge creative quality or truth.

### B. Visual/audio editorial review
Inspect the actual MP4, not only the storyboard or project source. Review the full video and sample frames at scene boundaries. Listen to the full narration. Compare captions and scene content against the exact spoken words.

### C. Independent factual review
Check every material factual claim against dated, credible sources. Gold prices, premiums, fees, buyback spreads, and Egypt-specific market statements must be dated and scoped. No unsupported promise or prediction.

## Scorecard (100 points)

| Dimension | Weight | What earns full marks |
|---|---:|---|
| Speech-to-visual match | 20 | Every scene illustrates the exact spoken beat; no semantic mismatch |
| Arabic typography & readability | 15 | Correct RTL, connected glyphs, no boxes/clipping, readable on phone |
| Audio, captions & timing | 15 | Clear narration, captions aligned, no clipped words or awkward pauses |
| Visual quality & variety | 15 | Realistic, purposeful, varied imagery; controlled lighting and contrast |
| Motion & pacing | 10 | Smooth, purposeful animation; no distracting effects or dead sections |
| Factual accuracy & trust | 15 | Claims verified, current context dated, caveats clear |
| CTA & retention | 5 | Clear, legible, well-timed close |
| Technical integrity | 5 | Correct format, clean render, no corrupt/black/frozen segments |

For each dimension record score, timestamp evidence, and explanation. Do not award points without inspecting the relevant part.

## Severity rules
- **Blocker:** incorrect or misleading factual claim; narration/script changed without approval; missing/corrupt audio; wrong master; unreadable Arabic that changes meaning; severe speech/visual mismatch.
- **Major:** scene mismatch, repeated irrelevant visuals, clipping, persistent poor contrast, broken motion, black/frozen/silent segment, CTA too brief to read.
- **Minor:** small spacing inconsistency, subtle transition roughness, non-critical typo, minor sound-level variation.
- **Suggestion:** optional polish that does not currently reduce comprehension or trust.

## Required finding format
Every finding must contain:
- ID and severity
- Start/end timestamp (or exact frame)
- What the viewer sees/hears
- What should have appeared/been heard
- Why it is a problem
- Specific proposed fix
- Evidence (frame, waveform, transcript line, source URL, or FFmpeg event)
- Whether the fix touches locked script/audio/master (if yes, stop and request explicit approval)

## Decision
- **BLOCKED:** missing media/evidence or any blocker.
- **REVISE:** one or more major issues.
- **PASS WITH NOTES:** no blockers/majors; only minor issues or suggestions.
- **PASS:** all checks complete, no material defects.
- **HUMAN RELEASE APPROVAL:** separate final step. A score alone never publishes or replaces the master.

## Independence and honesty
The reviewer must not simply repeat the creator's self-assessment. State which checks were not performed. A green GitHub workflow means only that its configured tests passed; it does not mean the video is creatively approved.
