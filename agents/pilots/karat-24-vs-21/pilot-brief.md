# Pilot brief — 24K vs 21K Short

## Status
Prepared for a real cloud-agent run. **Not executed**: a compatible cloud agent runner is not yet connected.

## Objective
Run a bounded, read-only studio review of the approved Short "عيار ٢٤ مش دايمًا أحسن اختيار". Produce evidence-backed research, scene relevance findings, independent video QA, and one consolidated producer report.

## Frozen inputs
- Repository: `Abdalla-1/dahbak-video-factory`
- Working branch: `feature/ai-studio-team`
- Input commit: `e7ce6d59d8eda4a2836fbbc915bb8e5844ebc0b7`
- Approved content: `content/shorts/karat-24-vs-21/script.json`
- Approved narration: `content/shorts/karat-24-vs-21/voice.wav`
- Scene assets: `content/shorts/karat-24-vs-21/images/scene_01.png` through `scene_12.png`
- Rendered MP4: GitHub Actions run `49368418763`, artifact `16799025648`, name `dahbak-short-karat-24-vs-21`
- Artifact digest: `sha256:6ef7e224088a8986bbdfe96dc81b9e8f5ab18640517ae6dcb91b9bed31ec6e02`
- Artifact retention expiry: 2026-12-21T19:11:42Z

The render artifact is a real MP4 produced by the main-branch render workflow. Retrieve that exact artifact for QA; do not substitute a preview or source-only review.

## Work packages

### 1. Studio Producer
- Read Issue #5, this brief, the role contracts, and the frozen inputs.
- Produce a bounded task plan and acceptance matrix.
- Assign research, visual review, and independent QA as separate work packages.
- Consolidate their findings without changing the approved inputs.

### 2. Gold Research Analyst
Create a claim ledger for every factual statement in the approved narration and its on-screen labels. At minimum assess:
- Relative purity of 24K and 21K, including exact fineness/percentage conventions and jurisdictional caveats.
- Why 21K is comparatively harder and commonly used for jewellery.
- Whether 21K is the predominant/common jewellery karat in Egypt; distinguish supported market facts from general assumptions.
- Suitability language around bullion/savings versus jewellery; avoid presenting it as universal financial advice.
For every claim record: exact wording, verdict (supported / needs qualification / unsupported), source URL, publisher, publication date, access date, relevant geography, evidence excerpt/paraphrase, and confidence. Prefer official standards, reputable assay/hallmarking bodies, and credible Egyptian sources. Do not invent current prices.

### 3. Visual Director
Review all 12 actual scene images against the exact narration/caption beat they accompany. Record scene number, time range, spoken idea, visual match, repetition risk, realism, exposure/contrast, prohibited imagery check, and a concrete recommendation. Inspect the actual MP4 as well as the source stills where possible. Do not generate or replace assets.

### 4. Independent QA Reviewer
Inspect the exact rendered MP4 artifact, not only source files. Check:
- Arabic glyph integrity, clipping, alignment, legibility, and hierarchy.
- Caption-to-speech synchronization and scene transitions.
- Actual runtime, opening hook, pacing, audio continuity, and ending/subscribe card.
- Scene relevance, visual repetition, exposure, and prohibited imagery.
- WAV/script immutability by comparing hashes against the frozen source commit.
Report timestamped defects and classify severity (critical / major / minor). Do not edit or re-render.

### 5. Producer consolidation
Produce one report with: pass/fail/blocked decision, claim ledger summary, scene-by-scene findings, timestamped QA defects, unresolved risks, and recommended next actions. Human approval remains pending.

## Hard boundaries
- Read-only access to repository and artifact; no commits or file changes.
- Never alter `script.json` or `voice.wav`.
- No Creative Claw.
- No paid generation, no secrets, no external account actions.
- No YouTube upload, scheduling, publishing, or channel edits.
- No merge to `main`.
- Do not claim any role ran without a runner execution ID, logs, and its actual deliverable.
- If the MP4 artifact is unavailable or expired, mark video QA blocked; do not substitute another file.

## Required deliverables
Save reports only under `agents/pilots/karat-24-vs-21/reports/` on the feature branch, after the user authorizes a real runner and its repository write scope. Until then, outputs may be staged outside the repository or returned read-only.
