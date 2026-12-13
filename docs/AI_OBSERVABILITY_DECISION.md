# AI observability plan for Dahbak

## Decision

Do not add all ten platforms. The current production path is a GitHub Actions + Python/FFmpeg pipeline. Most failures are media QA failures, not LLM request failures. Adding Opik/Helicone before the pipeline has stable, measurable model calls would add setup and secrets without fixing repeated imagery, Arabic typography, caption timing, or end-card layout.

## Current verified baseline (2026-12-13)

- Artwork workflow run: [49153204749](https://github.com/Abdalla-1/dahbak-video-factory/actions/runs/49153204749) — success.
- Render workflow run: [49153228078](https://github.com/Abdalla-1/dahbak-video-factory/actions/runs/49153228078) — success.
- Output: 1080x1920, 30 fps, H.264 + AAC, 39.8 seconds.
- Arabic ASR: 82 timed words, 28 caption groups, 98.7% agreement with approved narration.
- Six separate bullion photographs passed the final-crop perceptual-hash duplicate check.
- Manual review still required: scene variety, end-card legibility, caption safe areas, and full playback/audio synchronization.
- The current output is a technical pass, not yet approved for publication.

## Recommended order

### P0 — Media QA before observability platforms

Create a deterministic quality report for every render with:
- ffprobe stream checks: 1080x1920, 30 fps, H.264, AAC, duration and audio/video duration delta.
- Scene manifest: source page, attribution/license, start/end, image SHA-256 and perceptual hash.
- Caption checks: non-empty Arabic text, timed coverage, ASR agreement, safe-area constraints.
- Visual checks: duplicate source bytes, similar final vertical crops, scene count and scene duration.
- Manual-review flags: image subject mismatch, low visual variety, typography clipping, end-card readability, and motion quality.

A technical pass must never be described as a publication approval. Human visual review remains a required release gate until reliable automated visual checks are proven.

### P1 — Lightweight trace records

For each pipeline stage, write a small JSON record with:
- run ID, commit SHA, short ID, stage name, status, duration, model/provider name when applicable.
- input/output hashes and artifact references.
- failure category and concise error message.

Do not store API keys, private account data, raw audio, or full transcripts in telemetry. Keep the approved media in the existing GitHub artifact flow.

### P2 — Opik pilot

Pilot Opik only when there are repeatable LLM calls for topic research, script drafting, or script review. Track prompt version, model, latency, token/cost metadata, and structured evaluation scores (factuality, Egypt relevance, hook clarity, spoken-naturalness, and unsupported claims).

Use a self-hosted/local deployment or a reviewed data policy before sending prompts or outputs to a hosted service. Keep media QA independent of Opik.

### P3 — Other tools

- Invariant: add only when an agent is permitted to take external actions; define allowlists and approval boundaries first.
- Helicone: consider only when several paid model providers are active and per-provider cost attribution is needed.
- LangWatch or Agenta: alternatives to the Opik pilot, not additional simultaneous platforms.
- OpenLLMetry: defer unless a broader OpenTelemetry backend is adopted.
- Oxylabs MCP: evaluate only if a documented research need requires a paid search/scraping API.
- Portkey, MCP-Agent, TensorZero: defer until model routing or multi-agent orchestration becomes a real bottleneck.

## Acceptance rule

No observability integration is accepted merely because it installs. It must answer a named operational question, add a test, and produce a report that can be inspected from a failed or successful GitHub Actions run.
