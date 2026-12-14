# Motion Canvas design review — Gemini Frontend Design

Status: experimental MP4 rendered and inspected; title/subtitle collision corrected; Arabic font bundled; a visible fineness/hallmark qualifier added. Physical-device QA remains pending.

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
The CI browser was configured to 1080×1920 at 30 fps, the timeline was moved to its final frame, and the scene canvas was captured. The inspected preview showed:
1. **Title/subtitle collision:** the first preview exposed overlapping title and subtitle. Corrected by increasing their vertical separation (title final y=-720; subtitle y=-600). The updated preview shows them clearly separated.
2. **Complete final composition:** both cards, both fill bars, both purity labels, and the footer are visible in the final-frame capture.
3. **Arabic rendering:** connected Arabic glyphs and readable labels were visible in Chromium. The project now bundles Noto Sans Arabic weights 400 and 800 and the preview script checks that both font faces load. The package is distributed under SIL Open Font License 1.1.
4. **Composition:** the preview test sets the editor's resolution to 1080×1920 and render frame rate to 30 fps. A clean Motion Canvas editor session defaults to landscape 1920×1080, so every future review/render must explicitly set vertical dimensions.
5. **Editor metadata warning:** one run emitted a non-fatal timeout while updating project metadata; the scene still rendered in the browser. The preview script records this specific warning separately and fails on other browser/page errors.

## Remaining acceptance checklist
- [x] Inspect a browser final-frame screenshot after the title spacing fix.
- [x] Confirm both cards, both bars, both percentages, and footer are visible at the end of the animation.
- [x] Bundle Arabic font weights and verify they load in Chromium.
- [x] Render a real 1080×1920, 30 fps MP4; inspected opening, comparison, and final frames from CI artifact (7.07 seconds, H.264).
- [ ] Check title/card/footer/qualifier safe areas and readability on a real 390×844 phone.
- [x] Add a visible contextual qualifier that the shown percentages are common representations and may vary by hallmark/product.
- [x] Keep this prototype isolated; it is not approved for production or publishing.

## What the CI proves
- Dependencies install and the Vite production build succeeds.
- Chromium opens the Motion Canvas editor.
- The preview test sets 1080×1920 at 30 fps, verifies the bundled Arabic font weights, moves to the final timeline frame, and stores screenshots plus a JSON diagnostic report as a GitHub Actions artifact.

The workflow now exports a real MP4 using the Video (FFmpeg) exporter and uploads it with a render report. The inspected artifact is 1080×1920, 30 fps, H.264, 6.03 seconds. This does **not** prove cross-device font consistency, physical-phone safe areas, factual suitability for every gold product, or publication readiness.

## Explicitly not done
- No approved script, narration WAV, or production MP4 was changed.
- No YouTube upload, scheduling, publishing, or main-branch merge occurred.
- No paid generation or Creative Claw use occurred.
- No independent agent runtime was launched; this work was performed through the existing repository workflow and browser automation.
