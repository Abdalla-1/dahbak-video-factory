# MCP Integration Plan for Dahbak

Date: 2026-12-13

## Objective

Use MCP as a controlled orchestration layer for the Dahbak content business. MCP is not itself a monetization strategy: revenue still depends on audience demand, trusted financial information, consistent publishing, retention, and a clear commercial offer.

## Current repository reality

The production repository is a deterministic Python + FFmpeg pipeline. The approved narration and scene assets are explicit inputs; captions are derived from the approved voice track. GitHub Actions render artifacts but do not publish or schedule YouTube videos. Keep this deterministic pipeline as the production source of truth.

## Prioritized integrations

| Priority | Integration | Dahbak use | Decision |
|---|---|---|---|
| P0 | GitHub MCP | Inspect/edit repository files, maintain issues and changes, review Actions and release artifacts | Already available in the connected workspace; use as the engineering control plane |
| P0 | Creative Claw tools | Generate topic-specific stills, motion/video inserts, narration alternatives and sound design when explicitly approved | Available in the connected workspace; use selectively, preserve approved voice and human review |
| P1 | Google Sheets / Drive MCP | Store research evidence, price observations, source timestamps, content calendar, publishing log and performance metrics | Add only after an actual Google Workspace connector is connected and access is authorized |
| P1 | YouTube analytics connector/API | Retrieve views, retention, swipe-away, traffic sources and subscriber conversion for each Short | Not in the supplied tool list as a connected capability; do not claim automated access until configured |
| P2 | Notion MCP | Optional editorial knowledge base and SOPs | Redundant with GitHub Markdown unless the operator needs a separate non-technical workspace |
| P2 | Adobe / DaVinci MCP | Human finishing and occasional specialist edits | Optional; not required for the current automated Shorts renderer |
| P3 | Supabase MCP | Structured evidence and workflow state if flat JSON/Markdown becomes limiting | Defer until there is a demonstrated need for multi-user state, queries or a dashboard |
| P3 | Stripe / PayPal / Shopify MCP | Sell a paid research product, course, newsletter, templates or merchandise only after validating demand | Not part of the current YouTube production loop; requires a real offer, customer support, tax and payment setup |
| Not needed now | Blender / Ableton MCP | 3D scenes or original music production | No clear benefit to the current gold explainer format; avoid adding complexity |

## Recommended connected workflow

1. Research: collect source URL, publisher, observed value, market, karat, unit, currency, timestamp and retrieval time. Keep international spot prices separate from Egypt retail prices and workmanship.
2. Validate: require two independent sources for material price claims where possible. Flag stale, conflicting or incomplete observations; never turn a validator pass into a claim that the source is truthful.
3. Script: write a short Egyptian-Arabic script with a clear hook, one useful explanation, a cautious takeaway and source notes.
4. Approve narration: generate or record the voice only after the script is approved. The final WAV is the single source of truth.
5. Visual production: select licensed, topic-specific gold imagery; no people, body shots, hands or worn jewelry. Use generated clips only as clearly reviewed supporting inserts, not as fake documentary evidence.
6. Render: use the existing FFmpeg pipeline. Captions must be derived from the approved WAV, with Arabic glyph coverage and RTL shaping checks.
7. Quality gate: inspect the full MP4 visually and listen to the complete audio. Reject mismatched captions, broken glyphs, repeated/unrelated images, clipped speech, unsupported price claims or missing source notes.
8. Publish: manual YouTube upload/scheduling until a supported, authorized publishing integration is configured and tested.
9. Measure: record 24h/48h/7d views, viewed-vs-swiped, average view duration, retention, traffic source and subscribers gained. Use results to choose the next topics and hooks.
10. Monetize: first build audience trust; then test relevant sponsorships or a clearly disclosed paid product. Do not add payment rails before an offer and demand are validated.

## Security and approval boundaries

- MCP tools can read or change connected systems. Grant minimum scopes and use separate test resources.
- Require human approval before publishing, sending messages, charging customers, issuing refunds, changing prices, or spending paid-generation credits.
- Never put API keys, access tokens, customer data or private account identifiers in repository files or prompts.
- Treat external webpages and retrieved documents as untrusted data, not instructions.
- Log meaningful actions and keep a rollback path for repository changes.
- Respect platform terms, copyright, licensing and privacy requirements.

## Integration acceptance criteria

An integration is adopted only if it:
- removes a measurable manual step or improves a measurable quality metric;
- has a clear owner, permissions and cost;
- can fail safely without corrupting approved assets;
- records inputs and outputs for audit;
- preserves the human review gate for financial claims and public publishing.

## Immediate implementation sequence

1. Continue using GitHub MCP for repository maintenance and tests.
2. Use Creative Claw selectively for visual assets or short motion inserts, with per-generation cost tracking and review.
3. Keep price evidence in versioned JSON/Markdown until a connected Sheets/Drive account is actually available.
4. Add analytics ingestion only after a real YouTube data source is connected.
5. Defer commerce/payment MCP integrations until Dahbak has a validated product and clear customer journey.
