# OpenAI open-source resources — Dahbak adoption plan

Research checked: 2026-12-14
Target repository: `Abdalla-1/dahbak-video-factory`
Working branch: `feature/ai-studio-team`

## Executive decision

Use the repositories as reference implementations and engineering standards, not as a reason to add paid API dependencies or claim autonomous agents are running. The existing Dahbak workflow remains the source of truth. Preserve the approved 24K-vs-21K narration, WAV, production MP4, and all human approval boundaries.

The user has no desktop computer available for local CLI setup and has explicitly ruled out paid subscriptions. Therefore the near-term path is repository-based documentation, static checks, GitHub Actions already available to this repository, and ChatGPT/GitHub connected actions. Do not introduce an OpenAI API key requirement or any metered generation.

## Verified repository map

| Resource | Official repository | Dahbak relevance | Decision |
|---|---|---|---|
| Skills | https://github.com/openai/skills | Agent instruction patterns | **Do not treat as current canonical catalog.** Its README says the repository is deprecated and points to Plugins. |
| Plugins | https://github.com/openai/plugins | Current Codex plugin examples containing skills, agents, commands, MCP manifests, hooks and app surfaces | **Study selectively** for future reusable workflow packaging. |
| Cookbook | https://github.com/openai/openai-cookbook | API examples and implementation patterns | Reference only. Examples require an OpenAI account/API key; API use may incur costs. |
| Codex | https://github.com/openai/codex | Open-source coding agent for terminal, IDE and app workflows | Useful reference, but local CLI needs a computer. README says ChatGPT sign-in is supported, including Free, subject to plan usage limits; API-key use is a separate route. |
| Agents SDK Python | https://github.com/openai/openai-agents-python | Agent loops, tools, handoffs, guardrails, sessions and tracing | Strong future orchestration option; requires a runnable Python environment and model/provider access. |
| Agents SDK JS | https://github.com/openai/openai-agents-js | Same agent patterns in TypeScript/JavaScript, including realtime | Best language fit for the existing Motion Canvas/Node ecosystem; do not add a live API-backed runtime until a no-cost provider/runtime is verified. |
| Realtime Agents demo | https://github.com/openai/openai-realtime-agents | Voice agent architecture and supervisor/handoff patterns | Not needed for the current video pipeline; demo requires API credentials and realtime services. |
| Symphony | https://github.com/openai/symphony | Isolated autonomous implementation runs coordinated from project work | **Defer.** OpenAI describes it as a low-key engineering preview for trusted environments and says it works best after harness engineering. It is not a free hosted agent service. |
| Codex plugin for Claude Code | https://github.com/openai/codex-plugin-cc | Delegated code reviews/rescue from Claude Code | Not relevant to current mobile-only workflow; depends on Claude Code and Codex setup. |
| Codex Security | https://github.com/openai/codex-security | Security scans, finding validation, patches, CI and reports | Potential future security review. CLI needs Node 22.13+ or 24/26 and Python 3.10+; authenticated usage and cloud features may have separate access/costs. Do not run cloud scans or change security posture without approval. |
| Evals | https://github.com/openai/evals | Repeatable tests for scripts, captions, timing and content quality | **High-value concept.** The legacy framework's README requires an API key to run model evals; implement local deterministic checks first, with no API. |
| MCP Extensions | https://github.com/openai/mcp-extensions | ChatGPT-native plugin surfaces, entrypoints, file handlers and forms | Relevant only if Dahbak later becomes a ChatGPT plugin/app; not a video-production dependency. |

## Best practical adoption for Dahbak

### 1. Adopt the plugin/skill packaging patterns, not another runtime
Keep the existing seven role prompts and Gemini Frontend Design skill. Compare their metadata and boundaries against `openai/plugins`; only adopt a manifest or folder convention if it improves discoverability and validation. Do not duplicate the same instructions in multiple competing places.

### 2. Build a deterministic evaluation gate before adding model agents
Add checks that can run without an API key:
- Approved narration text hash remains unchanged.
- Production audio and video checksums remain unchanged unless explicitly approved.
- Scene duration, frame rate, dimensions, audio stream, and export format match the brief.
- Arabic text is present and has no replacement-glyph markers in extracted frames where measurable.
- Scene-to-narration mapping includes a reviewed timestamp range for each scene.
- Visual preview artifact exists before a human review is requested.
- Any changed source or generated media is recorded with commit, run ID, artifact ID, and SHA-256.
- Publishing, scheduling, branch merge, and external-account changes remain blocked pending explicit user approval.

### 3. Use Agents SDK only after the runtime and cost are real
The seven existing roles are currently role prompts, not seven independently executing agents. An Agents SDK can later turn them into orchestrated agents with tools, handoffs, guardrails, sessions and traces. That requires a real runtime and model access; installing an open-source SDK alone does not provide free inference or cloud execution.

### 4. Keep Symphony as a later-stage option
First establish reliable jobs, artifacts, deterministic tests, rollback, human approval, and clear ownership. Only then evaluate Symphony in a trusted environment. Do not claim Symphony or autonomous multi-agent execution is active today.

## Non-negotiable operating constraints

- Work only on `feature/ai-studio-team`.
- Never merge to `main` without explicit approval.
- Do not publish, schedule, or modify the YouTube channel without explicit approval.
- Do not edit the approved narration, WAV, or production MP4 without explicit approval.
- No paid subscriptions, paid API calls, or quota-consuming generation without explicit permission.
- Do not use Creative Claw for this project.
- Do not store API keys or other secrets in the repository.
- Do not describe role prompts as running agents; report actual execution only when logs and artifacts prove it.

## Source notes

- OpenAI Skills repository deprecation notice: https://github.com/openai/skills
- Current Codex plugin examples: https://github.com/openai/plugins
- Agents SDK capabilities and human-in-the-loop patterns: https://github.com/openai/openai-agents-python
- Symphony experimental status: https://github.com/openai/symphony
- Codex Security setup and scan capabilities: https://github.com/openai/codex-security
- Evals API-key/cost note: https://github.com/openai/evals
- Cookbook API-key requirement: https://github.com/openai/openai-cookbook
