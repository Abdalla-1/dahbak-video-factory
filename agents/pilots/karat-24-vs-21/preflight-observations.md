# Human preflight observations — 24K vs 21K Short

## Scope and evidence

The approved master asset is registered in [approved-video-manifest.md](./approved-video-manifest.md). The project manifest distinguishes the GitHub artifact archive digest from the SHA-256 of the extracted MP4.
This is a preliminary inspection by the ChatGPT assistant, **not an agent execution and not a final QA verdict**.

- Exact GitHub Actions artifact downloaded: artifact `16799025648`, run `49368418763`.
- Artifact SHA-256 reported by GitHub: `6ef7e224088a8986bbdfe96dc81b9e8f5ab18640517ae6dcb91b9bed31ec6e02`.
- Extracted MP4 metadata: H.264, 1080×1920, 30 fps; AAC mono, 48 kHz; 43.000 seconds.
- Visual sampling: frames at 1, 5, 9, 13, 17, 21, 25, 29, 32, 35, 38, and 41 seconds, plus a closer sample from 11–15 and 33–42 seconds.

## Items for independent QA to verify

1. **Possible narration/graphic timing mismatch around 12–15 seconds.** In sampled frames, the lower spoken-word caption appears to have advanced into the 21K / Egyptian jewellery statement while the upper title still reads the 24K bullion/savings message and the background remains a bullion close-up. Compare against the actual WAV waveform/transcript and exact frame timestamps before calling this a defect.
2. **Visual repetition around 35–39 seconds.** The same warm orange close-up of coins/jewellery appears to persist across multiple adjacent beats while the message changes from comparing gram price/workmanship to the resale question. Consider whether the repetition weakens the visual progression.
3. **End-card duration and readability.** The Dahbak subscribe card begins around 40 seconds in a 43-second video. Check whether the CTA text and button remain readable long enough on a phone screen.
4. **Contrast/readability.** The 35–39 second orange background is visually bright and soft-focused; verify that the small supporting labels and motion graphics remain legible on a real mobile display.

## Do not change
These observations are only review leads. Do not alter the approved script, WAV, images, or MP4 during this pilot. Any correction proposal must include timestamps, evidence, and a separate human approval request.
