# Dahbak unattended daily publishing plan

## Target
- Two YouTube Shorts per Cairo calendar day.
- Planned public times: 13:00 and 19:00 Africa/Cairo.
- Generate and upload ahead of time; set each video's YouTube `publishAt` so YouTube performs the public release even when GitHub is idle.

## Current verified state (2026-12-16)
- The repository has working render components and manual GitHub Actions workflows.
- Existing render workflows consume pre-existing scripts, voice WAVs, scene images and timed script JSON; they do not yet implement a complete topic-to-published-video pipeline.
- The connected YouTube channel `@دهبك` is active and reports publishing permission through vidIQ.
- The repository README and queue explicitly say there is no unattended daily pipeline and no YouTube upload/scheduling workflow.
- The voice-generation workflow is now verified: it generated and committed a 45.02-second Charon WAV for the workmanship-cost Short, and uploaded a successful workflow artifact.
- The approved studio-motion-v2 video is the permanent quality baseline, recorded in `config/quality-baseline.json`. New videos must meet or exceed it; a failed QA result means repair/rerender or hold, never downgrade.
- The new generic `scripts/quality_gate.py` and `render-and-quality-check.yml` have been added. They require at least six unique scene images, source notes, 1080x1920 at 30fps, an audio stream, and captions derived from the final WAV. This gate is technical; visual relevance still needs a human review.\n- A generic storyboard-driven Gemini image workflow and a private-only YouTube upload client/workflow have been added. The private uploader verifies the channel and confirms the uploaded video remains private.\n- The first storyboard image-generation attempt failed because the Gemini image model returned HTTP 429 with free-tier request quota set to zero; no scene images were generated. Do not retry this model until its quota is available or an alternative licensed-image source is configured.\n- Public scheduling remains disabled. No video should be published until the first complete pipeline passes end-to-end review and the channel owner explicitly enables Phase B.

## Operating principle\nThe owner does not produce or hand off each video manually. The factory owns topic selection, script, assets, narration, rendering, repeated automated QA, repair, upload, and scheduling. The owner only inspects the YouTube scheduled queue at the end and reports defects in the factory. The approved studio-motion-v2 video is the non-negotiable visual and technical reference.\n\n## Required pipeline
1. At a scheduled run, acquire two distinct topic briefs from a maintained topic queue; avoid repeating recent topics.
2. Research factual claims and store source URLs, access dates, and image licenses in each Short's `sources.md`.
3. Produce Egyptian Arabic narration text, validate it, and generate the WAV.
4. Generate/select distinct licensed scene images; reject watermarks, unrelated text, people/body shots, and repeated imagery.
5. Derive Arabic word timings from the final WAV; render 9:16 MP4 with synced captions and the Dahbak end card.
6. Run automated checks: duration, audio stream, resolution, caption timing/coverage, scene count, image uniqueness, and required metadata.
7. Upload as private to YouTube, then set YouTube `status.publishAt` to the next 13:00 or 19:00 Cairo slot. Confirm the returned video ID and scheduled state.
8. Persist an idempotency record so retries cannot upload the same Short twice. Notify on failures and never silently skip a slot.

## Credentials and one-time setup
Store these as GitHub Actions secrets; never commit credentials:
- `GEMINI_API_KEY` (or another approved voice/image provider key within its free quota).
- `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, and `YOUTUBE_REFRESH_TOKEN` for a YouTube Data API OAuth client with channel upload permission.
- Optional: `YOUTUBE_CHANNEL_ID` as an assertion to prevent publishing to the wrong channel.

The connected vidIQ channel is confirmed publish-capable, but its draft/publish connector requires a separate explicit approval for each post; it is not a hands-off recurring scheduler. For unattended publishing, use the channel owner's YouTube OAuth refresh token in the GitHub workflow, or another scheduler with an explicitly authorized recurring publishing capability.

## Scheduling and reliability
- Use a UTC hourly GitHub cron as a wake-up, then calculate the current local time with Python `zoneinfo.ZoneInfo("Africa/Cairo")`. Run only when the local hour is 13 or 19 and the minute is in the configured execution window. This avoids hard-coding Cairo's seasonal UTC offset.
- GitHub scheduled workflows can start late. The pipeline must choose the next available slot, not publish late or create duplicate uploads.
- GitHub-hosted runners are ephemeral; store queue state and idempotency records in the repository or another durable store.
- Add concurrency protection so only one daily batch runs at a time.
- Add retry/backoff for provider rate limits, but cap retries and send a failure notification.

## Rollout gate
Phase A: generate and upload privately; owner reviews the first complete pair.
Phase B: after the owner explicitly enables unattended public scheduling, schedule the two daily videos automatically.
Until Phase B is explicitly enabled, no public video is scheduled or published.


## Newly added implementation (2026-12-16)
- `scripts/generate_storyboard_images.py` reads only an explicitly approved `storyboard.json`, creates one image per scene, and blocks people/hands/worn jewellery when the storyboard exclusions specify them.
- `.github/workflows/generate-storyboard-images.yml` starts only after an approved storyboard changes or a manual dispatch.
- `scripts/quality_gate.py` enforces technical output checks before an MP4 artifact is marked quality-passed.
- `.github/workflows/render-and-quality-check.yml` renders an existing prepared Short and only uploads the MP4 artifact after the gate succeeds.
- `scripts/upload_youtube_private.py` and `.github/workflows/upload-private.yml` provide a manual, private-only YouTube upload path from a quality-passed artifact. These workflows require the owner to configure OAuth secrets in GitHub Actions.
- Still missing: free/reliable image sourcing for daily topics, automated topic research and script creation, semantic visual QA/automatic repair loop, durable queue and idempotency, notifications, OAuth secret setup, scheduled daily runner, and public `publishAt` scheduling.
- Do not enable unattended scheduling while any of those critical stages are missing.
