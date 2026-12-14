# Motion Canvas design review — Gemini Frontend Design

Status: source-level review complete; rendered visual QA remains blocked until a real preview/MP4 is captured.

## Scope
- Reviewed `src/scenes/comparison.tsx`, `index.html`, `package.json`, and the existing prototype workflow.
- This is an isolated 6–8 second experiment. It is not the production renderer and does not modify the approved 24K-vs-21K Short.
- Applied the project copy of `.agents/skills/gemini-frontend-design/SKILL.md` as the design rubric.

## Current direction worth preserving
- Ink-dark background with restrained gold and silver accents fits a premium, trustworthy gold-education identity.
- The comparison has a clear single learning outcome: 99.9% vs 87.5% purity.
- Two large stacked cards suit a 9:16 phone-first composition better than a generic desktop dashboard layout.
- The title and footer copy are concise and in Arabic.
- The animation uses short reveals and fill bars rather than constant camera shake.

## Source-level issues and risks
1. **Arabic font availability is unproven.** The scene requests `Noto Sans Arabic`, but the build workflow does not install or bundle that font. A successful Vite build cannot prove Arabic glyph shaping, connected letters, or fallback behavior.
2. **Vertical safe-area check is missing.** The scene places the headline at y=-760 and footer at y=760. These positions need an actual 1080×1920 render check for clipping and phone UI safe areas.
3. **Purity labels need careful wording.** 99.9% and 87.5% should be framed as purity/fineness, not as a claim that every 24K product is exactly 99.9%; product specifications and hallmark standards can vary.
4. **Motion pacing has not been viewed.** The simultaneous reveal of both cards may be less clear than a staggered reveal. Do not change timing until a preview is inspected.
5. **Contrast and legibility are not measured.** Gold text on dark surfaces looks appropriate in source tokens, but actual rendered contrast, small supporting copy, and percentage labels need phone-size review.

## Design acceptance checklist
- [ ] Render a real 1080×1920, 30 fps preview.
- [ ] Inspect Arabic shaping, ligatures, RTL direction, Arabic numerals, punctuation, and font fallback.
- [ ] Verify title, card edges, bars, percentages, and footer remain inside safe areas.
- [ ] Inspect the first frame, mid-animation, and final hold; no clipped text or sudden jumps.
- [ ] Confirm the 99.9% and 87.5% labels communicate purity and are not presented as a universal product guarantee.
- [ ] Check readability at a 390×844 phone viewport or equivalent downscaled preview.
- [ ] Respect reduced-motion expectations if the scene is later embedded in an interactive web UI.
- [ ] Keep the experiment isolated until all checks pass.

## Next implementation step
Add a reproducible browser/render preview job that captures the scene at target dimensions and exposes frames for visual inspection. The current workflow only installs dependencies and runs `vite build`; it does not render frames or certify visual quality.

## Explicitly not done
- No source scene, approved script, narration WAV, or production MP4 was changed.
- No video render or visual screenshot was generated in this review.
- No agent runtime was launched.
- No merge to `main`, publishing, paid generation, or external account action occurred.
