# Dahbak AI Studio Team

Status: design and governance baseline; no autonomous production actions enabled yet.

## Objective

Use a small, specialized AI team to improve research, scripting, art direction, motion graphics, rendering reliability, and audience learning for the Dahbak Arabic gold-education channel. The team is an operating model, not a claim that seven independent agents are already running.

## Team roster

| Role | Agency Agents reference | Responsibility | Required output |
|---|---|---|---|
| Studio Producer / Product Manager | `product/product-manager.md` | Owns brief, scope, dependencies, schedule, acceptance criteria; resolves conflicts | One-page production brief and stage status |
| Gold Research Analyst | Adapted from Research / Finance specialists | Verify Egypt-specific gold facts, prices, fees, spreads, and dates from primary sources | Claim ledger with source URL, timestamp, unit, confidence, and caveats |
| Arabic Script Editor | Adapted from Marketing / Content Strategist | Write a strong Egyptian-Arabic hook and spoken script without unsupported claims | Versioned script proposal; approved narration remains immutable |
| Visual Director | `design/design-visual-storyteller.md` | Storyboard each spoken beat; define realistic imagery, framing, color, transitions, typography | Scene-by-scene visual brief and asset acceptance notes |
| Motion Graphics Engineer | Adapted from Engineering / Frontend and rapid-prototyper roles | Build readable kinetic typography, charts, labels, transitions, and end card | Isolated, reproducible motion prototype |
| Pipeline / DevOps Engineer | `engineering/engineering-devops-automator.md` | Maintain GitHub Actions, deterministic builds, artifact provenance, rollback | CI run evidence and artifact manifest |
| Independent QA Reviewer | `engineering/engineering-code-reviewer.md` | Review facts, image relevance, Arabic shaping, safe areas, audio/caption sync, render integrity | Pass/fail checklist with blocking findings |

The Technical Writer reference (`engineering/engineering-technical-writer.md`) is a shared support role for documentation, not a permanent eighth production agent.

## Workflow

1. **Brief** — Producer defines the audience, one learning outcome, target duration, and constraints.
2. **Research** — Researcher records claims and sources. No unsourced current price or investment claim enters the script.
3. **Script** — Editor drafts; researcher verifies every factual claim; producer freezes the approved script.
4. **Storyboard** — Visual Director maps every spoken beat to a distinct, relevant visual. Avoid generic repeated bullion close-ups.
5. **Build** — Motion Engineer implements in an isolated branch or prototype. Existing FFmpeg renderer remains the production backbone until a measured replacement wins.
6. **Render** — Pipeline engineer runs tests and produces an artifact. No automatic publish or schedule action.
7. **Independent review** — QA checks the actual MP4 from start to finish, not just successful workflow status.
8. **Release gate** — Human approval is required before any external publication.

## Non-negotiable project constraints

- Do not use Creative Claw for this project.
- Do not replace, regenerate, trim, or otherwise alter the currently approved narration WAV without explicit user approval.
- Do not silently rewrite the currently approved script. Proposals are drafts until approved.
- Do not publish, schedule, upload, or edit a live YouTube channel. GitHub artifacts are review outputs only.
- Do not expose or copy secrets into prompts, logs, repository files, agent memory, or telemetry.
- Do not let agents merge changes to `main`, modify production workflows, or trigger quota-consuming generation without an explicit task-level authorization.
- Do not run multiple expensive generation jobs for the same commit. Prefer one canonical run and cancel/avoid redundant runs.
- Keep user-facing claims honest: a passing render is a technical pass, not publication approval.

## Decision rights and handoffs

- Producer may assign work and reject incomplete deliverables, but cannot waive research, QA, or human approval gates.
- Researcher owns evidence quality; script editor cannot overrule a missing source.
- Visual Director owns visual relevance; Motion Engineer owns implementation fidelity.
- QA Reviewer is independent from the builder and can block delivery.
- Only the user can approve changes to locked narration, publication, or external account actions.

## Initial pilot: current Short

Pilot target: `karat-24-vs-21`.

Pilot scope is review-only: evaluate the current 24k-vs-21k Short against the roster above, produce a factual/visual/technical review, and recommend changes. Preserve the approved script and WAV. Do not create another narration or publish.

### Pilot acceptance checklist

- [ ] Every factual statement has a traceable source or is clearly framed as general information.
- [ ] Every scene illustrates the exact spoken point and is visually distinct from adjacent scenes.
- [ ] Gold highlights retain texture; shadows retain useful detail; no clipped or near-black hero imagery.
- [ ] Arabic glyphs are connected and readable on a phone; no replacement boxes or clipped titles.
- [ ] Captions, voice, and scene changes agree in meaning and timing.
- [ ] Motion adds clarity without shaking imagery or distracting from the message.
- [ ] End card and subscription prompt are legible and appear long enough to read.
- [ ] MP4 streams, dimensions, frame rate, duration, and audio/video sync pass technical checks.
- [ ] Independent reviewer records findings; human approval remains pending until reviewed.

## Tooling adoption gates

### Agency Agents

Use the MIT-licensed repository as a source of role definitions and workflow patterns. Select only the relevant role files; do not install all 230+ personas. The upstream files are prompts/personas, not a complete autonomous company runtime.

Upstream: https://github.com/msitarzewski/agency-agents

### Orca

Evaluate Orca as a possible local/remote multi-agent workspace. Do not assume it is installed or connected. Before adoption, verify the current release, supported agent CLIs, account/subscription requirements, workspace isolation, permissions, telemetry, and secret handling. The user's current laptop is not the target for parallel local model inference; use cloud/remote execution only if separately approved and secured.

Upstream: https://github.com/stablyai/orca

### Hindsight and Infisical

Defer both. First prove that a shared agent workflow is useful. If persistent memory is later needed, store only non-sensitive project decisions and evidence references. If secrets management becomes necessary, evaluate Infisical separately; never place credentials in agent prompts.

## Success measures

Measure against the current single-agent workflow:
- Fewer factual/visual defects found after rendering.
- Less rework between storyboard and final cut.
- No regressions in Arabic typography, approved audio, or render reliability.
- One canonical production artifact per approved revision.
- Clear traceability from each claim and scene to its evidence/asset.
- No unapproved external actions.

Do not count agent count, prompt length, or parallel sessions as success.
