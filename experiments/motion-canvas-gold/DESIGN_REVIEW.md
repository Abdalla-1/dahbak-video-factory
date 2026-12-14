# Motion Canvas design review — Gemini Frontend Design

Status: browser preview executed; one visible typography defect was corrected. Final MP4/render QA remains pending.

## Scope
- Reviewed `src/scenes/comparison.tsx`, `index.html`, `package.json`, and the browser-preview workflow.
- This is an isolated experiment. It does not alter the FFmpeg production renderer or the approved 24K-vs-21K Short.
- Applied `.agents/skills/gemini-frontend-design/SKILL.md` as the design rubric.

## Direction worth preserving
- Ink-dark background with restrained gold and silver accents.
- Single learning outcome: compare the purity figures shown for 24K and 21K.
- Two large stacked cards suited to a 9:16 phone-first composition.
- Arabic copy and short reveal/fill animations; no camera shake.

## Browser preview findings
The CI browser was configured to 1080×1920 at 30 fps, playback was started, and the scene canvas was captured. The preview showed:
1. **Title/subtitle collision:** the title and subtitle overlapped visibly. Corrected in the scene source by increasing their vertical separation (title final y=-720; subtitle y=-600).
2. **Arabic rendering:** the captured Chromium preview showed connected Arabic glyphs and readable labels at the captured scale. This is a preliminary browser observation, not a guarantee across devices or final video encoders.
3. **Composition:** the vertical canvas measured 1080×1920 after the test set the editor's Video Settings. The default editor configuration was landscape 1920×1080, so every future review/render must explicitly set vertical dimensions.
4. **Motion:** the first capture was taken mid-animation and showed the second card before its bar and percentage had completed. The capture script now waits through the full sequence before taking the review frame.
5. **Font packaging:** `Noto Sans Arabic` is requested in source but not bundled in the repository. Browser fallback remains a portability risk.

## Remaining acceptance checklist
- [ ] Inspect the updated final-hold screenshot after the title spacing fix.
- [ ] Confirm both cards, both bars, both percentages, and footer are visible at the end of the animation.
- [ ] Bundle or explicitly provision a licensed Arabic font for deterministic rendering.
- [ ] Render a real 1080×1920, 30 fps MP4 and inspect first, middle, and final frames.
- [ ] Check title/card/footer safe areas and readability on a real 390×844 phone.
- [ ] Confirm the 99.9% and 87.5% labels communicate fineness/purity and are not presented as a universal guarantee for every product.
- [ ] Keep this prototype isolated until all checks pass.

## What the CI proves
- Dependencies install.
- Vite production build succeeds.
- Chromium opens the Motion Canvas editor without browser console/page errors.
- The preview test sets the editor resolution to 1080×1920 and frame rate to 30 fps, starts playback, and stores screenshots plus a JSON diagnostic report as a GitHub Actions artifact.

It does **not** prove a rendered MP4, cross-device font consistency, or publication readiness.

## Explicitly not done
- No approved script, narration WAV, or production MP4 was changed.
- No YouTube upload, scheduling, publishing, or main-branch merge occurred.
- No paid generation or Creative Claw use occurred.
- No independent agent runtime was launched; this work was performed through the existing repository workflow and browser automation.
