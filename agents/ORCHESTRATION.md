# Cloud orchestration runbook

## Current state
The role prompts are stored in the repository. They are not running agents. Execution requires a compatible cloud runner with authenticated repository access and explicit tool permissions.

## Safe pilot sequence
1. Producer reads the current brief, repository instructions, and issue #5; outputs a scoped task plan.
2. Gold Research Analyst receives only the factual claims from the approved Short and returns a claim ledger.
3. Visual Director receives the scene list and current approved assets; returns a scene-by-scene relevance review. No asset replacement.
4. Independent QA Reviewer receives the actual MP4, claim ledger, and visual review; performs an independent pass/fail review.
5. Producer consolidates findings into a review report. User decides whether any locked asset changes.

## Runner requirements
- Cloud execution only; no local computer required from the user.
- Separate role contexts and deliverable files.
- Read-only repository access by default; write access limited to a dedicated feature branch when required.
- No access to YouTube, payment methods, secrets, or unrelated user data.
- Paid generation, external account actions, merge to main, and publishing disabled.
- Logs must identify the model/runner, run ID, inputs, output paths, and completion status.

## Fail-closed behavior
If no runner is configured, return blocked: no cloud agent runtime configured. Do not simulate agent output or claim a specialist ran. GitHub Issues and these prompt files are coordination artifacts, not an agent runtime.
