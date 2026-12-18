# Dahbak Video Factory

A manually triggered production pipeline for Arabic YouTube Shorts.

## Production contract

- The renderer does not generate speech and does not publish or schedule videos on YouTube.
- Each approved Short needs `content/shorts/<short_id>/script.json`, an approved `voice.wav`, and one distinct JPG, PNG or WEBP image per scene.
- The approved WAV is used unchanged. When `transcribe_audio=true`, Arabic word timings are derived from that WAV and checked against the approved narration before captions are rendered.
- Scene photos are kept locked off. Motion should come from purposeful scene transitions and designed motion graphics, not camera zooms that can make the frame shake.
- The renderer rejects missing images, repeated image bytes, invalid/ discontinuous scene timing, and inaccurate ASR captions.

## Visual approval before publishing

A successful render is a technical result, not a publishing approval. Review the actual MP4 from beginning to end, including:
- Every scene image matches the exact spoken point and looks photographic/editorial rather than like a generic AI illustration or museum display.
- No unrelated certificates, foreign paperwork, baked-in captions, watermarks, logos, people or unwanted body shots.
- Arabic text is connected, right-to-left, readable and free of replacement-glyph boxes.
- The spoken audio, visible captions and scene changes agree in meaning and timing.
- The title, gold accent and end-card subscription prompt are aligned and legible.

Do not publish a render until both visual and audio checks pass.

## Image rights and credits

Use source images only when the file page confirms a license that permits the intended use. Record the original file page, creator, license, and any required attribution in the Short's source notes and video description. Do not treat search-result thumbnails as proof of licensing. Prefer CC0/public-domain assets or comply with the exact attribution and ShareAlike terms of CC BY-SA assets.

## Tests and workflows

- `scripts/test_renderer.py` and **Test Dahbak renderer (offline)** are smoke tests using synthetic test media; they do not use Gemini quota.
- **Generate approved Gemini Charon voice** runs only when explicitly requested and uses Gemini TTS quota.
- **Render approved YouTube Short** is manually triggered from GitHub Actions and produces an MP4 artifact.
- No workflow publishes or schedules content on YouTube.

See [content/shorts/README.md](content/shorts/README.md) for the asset handoff format.

## AI image generation stage (ComfyUI)

- **Prepare ComfyUI image prompts** is manually triggered from GitHub Actions for an approved storyboard.
- It creates one portrait prompt and negative prompt per scene, then uploads a reviewable prompt-pack artifact.
- This prepares the factory handoff but does **not** call a hosted image model yet. Actual generation requires a reachable GPU-backed ComfyUI endpoint and a tested ComfyUI API workflow; see [docs/comfyui-image-generation.md](docs/comfyui-image-generation.md).
- Generated images remain candidates until visually reviewed. The existing licensed-photo workflow remains available as a fallback.

## Shared reusable image library

- Search approved assets in Arabic or English with `python scripts/search_image_library.py "سبيكة ذهب"`.
- Use `--include-candidates` only for review; unapproved assets are hidden from normal search.
- Every newly generated ComfyUI image is copied into `assets/image-library/candidates/<short_id>/` and indexed as a candidate. It is not auto-approved.
- Library lifecycle and attribution rules: [docs/image-library.md](docs/image-library.md).

## Optional free GPU image generation (Hugging Face ZeroGPU)

A Gradio Space template is in [hf-zero-gpu-imagegen](hf-zero-gpu-imagegen/). It uses Segmind SSD-1B (Apache-2.0) and is called by **Generate Dahbak images with Hugging Face ZeroGPU**. It is an alternative to ComfyUI, not an active endpoint until the Space and secrets are configured. See [docs/zero-gpu-setup.md](docs/zero-gpu-setup.md).

## Image-generation tools catalog

See [docs/image-generation-tools.md](docs/image-generation-tools.md) for the reviewed GitHub image tools, current integration status, license notes, and why ComfyUI remains the primary pipeline.

## Faceless YouTube studio tooling review

See [docs/faceless-studio-tooling-review.md](docs/faceless-studio-tooling-review.md) for the evaluation of 11 open-source projects, recommended integration phases, licensing/cost cautions, and Dahbak-specific acceptance checks. The current Python/FFmpeg renderer and human review gate remain authoritative while candidates are tested.
