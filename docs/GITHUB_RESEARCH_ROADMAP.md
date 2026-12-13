# Dahbak channel development research roadmap

Updated: 2026-12-13

This document records external GitHub projects and data sources worth evaluating for the existing Dahbak Video Factory. It is a research/adaptation plan, not a claim that these projects have been installed or copied. All adoption must preserve the current approved-WAV workflow, Arabic quality gates, image rights, and manual publishing approval.

## Current baseline verified
- GitHub Actions render run 49151354443 completed successfully.
- Output: 39.8s, 1080x1920, 30fps, H.264 + AAC 48kHz.
- Faster-Whisper transcript agreement with approved narration: 98.7%.
- 82 recognized words across 28 caption groups.
- Visual review still found repeated/reused compositions; emoji treatment is not reliably visible; the final brand/subscribe end card needs a dedicated designed treatment. Do not publish this render as final.

## GitHub projects reviewed

### 1. sachu0dev/shorts-studio
https://github.com/sachu0dev/shorts-studio
Relevant ideas: staged content pipeline, trend/content research, structured clip plans, instrumentation, job states, and analytics-oriented production stages.
Adoption: borrow the stage/job contract and per-stage metrics concepts only. Its source-video clipping and GPU assumptions are not a fit for Dahbak's original gold explainer workflow.

### 2. aminedrif/ai-shorts-generator
https://github.com/aminedrif/ai-shorts-generator
Relevant ideas: timestamped transcription, AI scoring, retention-informed selection, FFmpeg rendering and animated captions.
Adoption: evaluate a script-scoring stage and subtitle QA ideas. Do not import face tracking or arbitrary third-party video downloading; Dahbak uses product/market imagery and voice-led scripts.

### 3. Ibrahim-Ahidar/Clip-Cuter
https://github.com/Ibrahim-Ahidar/Clip-Cuter
Relevant ideas: local-first pipeline, Ollama scoring, explicit pipeline states, social metadata generation.
Adoption: consider local model scoring for low-cost draft ranking, but never let a local model invent gold prices or financial claims.

### 4. m1guelpf/yt-whisper
https://github.com/m1guelpf/yt-whisper
Relevant ideas: Whisper-based subtitle generation.
Adoption: no wholesale dependency needed; the current Faster-Whisper word-timing path already covers the core use case. Use as a reference for subtitle formats and QA only.

### 5. datasets/gold-prices
https://github.com/datasets/gold-prices
Relevant ideas: historical monthly USD gold data sourced from World Bank commodity data.
Adoption: use for long-run historical context and charts, not for intraday Egyptian retail prices.

## Gold data sources to evaluate
- World Gold Council data: https://www.gold.org/goldhub/data
  Use for global reference prices, demand/supply, ETF flows, volatility and longer-term market context. Cite data date and methodology in scripts.
- Qintar developer data: https://qintar.app/en/ai/
  Advertises Egypt-specific 24K/21K/18K buy/sell prices and update timestamps. Treat as a candidate feed only; validate timestamps, methodology, stability, terms and compare against at least one independent local source before publishing.
- Daleelak API: https://getdaleelak.com/en/api
  Advertises Egypt licensed bank/dealer prices and world-price context. Treat as a secondary cross-check, not as the sole authority; verify current endpoint, provenance, terms and uptime before use.
- Gold price GitHub dataset: https://github.com/datasets/gold-prices
  Use for historical global data only; its monthly frequency is not suitable for live Egyptian quote claims.

## Priority implementation backlog

### P0 — fix current video quality before more automation
1. Make the end card a dedicated 1.0-second branded visual layer: Dahbak wordmark, subscribe prompt and bell icon drawn with vector/text assets, not emoji glyphs. Keep it separate from captions and prevent overlap.
2. Remove emoji characters from ASS captions. Replace with rendered SVG/PNG stickers or vector overlays with explicit fonts and a safe fallback.
3. Add visual duplicate checks using perceptual hashes after crop/resize, not only before crop. Also check pairwise scene composition and detect reused image paths.
4. Add a scene-to-script relevance checklist. Each shot must illustrate the spoken point; avoid repeating nearly identical bullion-bar closeups.
5. Add a render QA report with sampled frames at scene boundaries and end card; validate video/audio duration, resolution, captions not clipped, and no missing glyphs.

### P1 — source and script quality
1. Add a topic research record with source URLs, publication dates, facts, confidence and expiry time.
2. Separate verified facts from commentary and forecast. Any price/market statement must include source and timestamp.
3. Create content pillars: Egypt gold prices, buying/selling costs, karat education, bullion/coin comparisons, consumer mistakes, global drivers, myth checks and practical explainers.
4. Score topic candidates by audience relevance, timeliness, search interest, freshness, evidence quality, production feasibility and repetition risk.
5. Generate three hook variants and choose one that accurately matches the evidence; avoid sensational or guaranteed-profit claims.

### P2 — audience learning loop
Track per video: viewed-vs-swiped, average view duration, average percentage viewed, retention curve/drop-offs, replays, likes, comments, shares, subscribers gained and traffic source.
After enough data, compare by topic pillar, hook type, duration, opening visual and CTA. Do not optimize only for views.

### P3 — automation
Use a workflow orchestrator only after the stages and quality gates are stable. A future n8n integration may orchestrate research -> draft -> approval -> voice -> images -> render -> QA -> publish package. It must not bypass human approval for financial claims, final video or YouTube publishing.

## Editorial and compliance rules
- Egyptian colloquial Arabic, clear and natural narration.
- The approved WAV remains the source of truth; captions are derived from the audio.
- No people or women's bodies; focus on real gold bars, coins, scales, shop details and clean data graphics.
- No generated Arabic text embedded in photos. Add Arabic typography in the renderer using verified fonts.
- Do not reuse a photo within a video. Prefer distinct, licensed, high-resolution imagery; record attribution and license per image.
- Do not publish live prices without timestamp, source and clear distinction between indicative and shop-specific prices.
- No guarantee of profit or certainty in market forecasts.
- Publishing remains manual until a verified YouTube publishing integration is explicitly configured.

## Research references
- YouTube recommendation performance: https://support.google.com/youtube/answer/16559650
- YouTube Shorts discovery: https://support.google.com/youtube/answer/11914225
- Audience retention report: https://support.google.com/youtube/answer/9314415
