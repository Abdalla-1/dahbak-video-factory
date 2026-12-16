# Activate free image generation with Hugging Face ZeroGPU

This is the optional free GPU path for the Dahbak reusable image library. It uses the Gradio-only ZeroGPU hosting model rather than a persistent ComfyUI server.

## Why this option

- Hugging Face currently documents 5 minutes of daily GPU quota for a Free account, with a 2-minute unauthenticated shared allowance. This is limited capacity, not unlimited generation.
- Free personal accounts in good standing can host up to two ZeroGPU Spaces.
- ZeroGPU Spaces currently require the Gradio SDK.
- The selected `segmind/SSD-1B` model is 1.3B parameters, supports 768×1344 portrait output, and its model card lists Apache 2.0. The model card describes it as a distilled, faster SDXL variant.

Sources: [ZeroGPU quota and hosting rules](https://huggingface.co/docs/hub/spaces-zerogpu), [Spaces API](https://huggingface.co/docs/hub/spaces-api-endpoints), [SSD-1B model card](https://huggingface.co/segmind/SSD-1B).

## One-time deployment

1. Sign in to Hugging Face and create a new **Gradio Space** named `dahbak-gold-image-generator`.
2. Select **ZeroGPU** hardware for the Space. If ZeroGPU is not offered, the account may not be eligible or the service may have changed.
3. Upload the contents of `hf-zero-gpu-imagegen/` to the Space repository (the folder contents, not the parent folder).
4. In the Space Settings → Variables and secrets, add secret `DAHBAK_API_KEY` with a long random value. Do not publish this value.
5. In the Dahbak GitHub repository Settings → Secrets and variables → Actions, add:
   - Variable `HF_SPACE_ID`: your exact Space ID, in `username/space-name` format.
   - Secret `HF_TOKEN`: a Hugging Face token with permission to call your Space. A read token is sufficient for a private Space; a public Space can still use the token for account-linked quota.
   - Secret `DAHBAK_IMAGE_API_KEY`: the exact same value as the Space's `DAHBAK_API_KEY`.
6. Run GitHub Actions → **Generate Dahbak images with Hugging Face ZeroGPU**, supplying the approved Short ID, for example `mosnaeia-hidden-cost`.

The app checks the API key before generation. The Space source code may be public on the free tier, so never put secrets in its source files. Keep the API key only in Space/GitHub secret settings.

## What happens after generation

- The workflow prepares prompts from the approved storyboard.
- It asks the Space to generate one image per scene.
- Images and a generation manifest are saved under the Short folder.
- The images are copied into `assets/image-library/candidates/<short_id>/` and indexed.
- The workflow commits candidate files to GitHub and uploads a review artifact.
- Candidates are excluded from ordinary agent search until a person changes their status to `approved`.

## Limits and safeguards

- Free quota is small; six images may not fit into one day's quota. Generate fewer scenes per run if the Space returns a quota or timeout error.
- The first Space startup downloads the model and can take time.
- SSD-1B is Apache-2.0 according to its model card, but generated output still needs human review for realism, prompt accuracy, and brand suitability.
- Do not use generated assets as documentary evidence or as real photographs of specific events, prices, shops, or products.
- Never auto-publish or auto-approve generated images.
