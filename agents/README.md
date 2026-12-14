# Dahbak AI Studio — Agent Pack

Status: prompts and operating contracts only. These files do not launch agents.

## OpenAI resource adoption
See [OPENAI_RESOURCES_ADOPTION.md](OPENAI_RESOURCES_ADOPTION.md) for the verified OpenAI repository map, current deprecation notes, and a zero-cost adoption plan for Dahbak. The plan deliberately separates open-source code from paid API inference and hosted execution.

## Frontend design skill
The project includes Google's Gemini Frontend Design skill at
`.agents/skills/gemini-frontend-design/SKILL.md`. Antigravity discovers
workspace skills from this location when the repository is opened as a
workspace. It is tailored for Dahbak's Arabic-first RTL production dashboard,
with explicit protection for approved media and release boundaries.

Upstream source: https://github.com/google-gemini/demolab/tree/main/skills/gemini-frontend-design
Upstream metadata identifies Google Gemini as author origin, version 1.0.0,
and Apache-2.0 as the declared license.

## Video QA standard
Use [VIDEO_QA_STANDARD.md](VIDEO_QA_STANDARD.md) for the 100-point editorial scorecard, severity definitions, and timestamped evidence rules. Run the free technical preflight with `python3 scripts/video_qa_preflight.py input.mp4 --out qa-report`; it requires FFmpeg/FFprobe and does not claim to judge creative quality.

For an AI-assisted visual/audio review, use [multimodal-review-prompt.md](templates/multimodal-review-prompt.md) with the actual rendered MP4 and its audio. The reviewer must watch/listen to the asset, cite timestamped evidence, and mark unavailable checks as `not_checked`. This prompt is a reusable review protocol, not an executing AI agent. A green CI check is not video approval.

Store the machine-readable result as JSON using [video-qa-report.schema.json](templates/video-qa-report.schema.json). Validate it with:
```bash
python3 scripts/validate_video_qa_report.py qa-report.json
```
Run the validator's built-in positive/negative tests with `python3 scripts/validate_video_qa_report.py --self-test`. It checks score totals, timestamp ranges, finding evidence, severity/decision consistency, and prevents QA from marking human release approval as complete.

## Local speech transcription
For an optional timestamped draft transcript, see [LOCAL_TRANSCRIPTION.md](LOCAL_TRANSCRIPTION.md) and run `python scripts/transcribe_video_audio.py input.mp4 --out qa-transcript --model small --language ar`. It uses local faster-whisper plus FFmpeg; no paid API or media upload is involved. Transcription is not wired into CI, and machine output does not count as verified listening or final audio QA.

## How to use
A compatible cloud agent runner (for example, a configured Codex multi-agent workflow) can load one role file per task. Start with the producer, then delegate independent research and visual review. Never imply that a role ran unless an execution log and deliverable exist.

## Shared rules
- Project: Arabic gold-education channel «دهبك»; audience primarily Egyptian.
- Use clear Egyptian Arabic for spoken copy; keep technical documentation concise.
- Never use Creative Claw in this project.
- Treat approved script and narration WAV as immutable. Draft alternatives separately; require explicit user approval before replacing either.
- No YouTube upload, scheduling, publishing, channel edits, or external account actions.
- No merge to main, secrets access, workflow changes, or paid/quota-consuming generation unless a task explicitly authorizes it.
- Research current claims from primary/credible sources. Record source URL, publication/access date, units, geographic scope, and uncertainty.
- Never invent prices, sources, assets, test results, agent execution, or approval.
- Keep all changes isolated to the assigned branch and report exact paths/commit.
- If blocked, state the missing capability/input; do not fabricate a completion.

## Handoff contract
Every agent returns:
1. Status: complete, blocked, or needs-review.
2. Task and scope.
3. Findings / decisions with evidence.
4. Files created or changed (exact paths).
5. Risks, unresolved questions, and next owner.
6. Explicit statement of what was not done.

The Producer owns sequencing. Researcher owns factual evidence. QA is independent and may block delivery. Human approval is required for locked assets and release.

## Templates
- [Standard agent handoff](templates/agent-handoff.md)
- [Pilot review and acceptance checklist](templates/pilot-review.md)

Use the templates for real runs only. A completed template is not evidence that an agent executed; attach the runner log and actual deliverables.
