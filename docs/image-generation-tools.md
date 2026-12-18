# Image-generation tools catalog for Dahbak

This is a curated tool register, not a list of software installed on the GitHub runner. The factory uses a remote GPU/API or hosted Space; it must not try to run large diffusion models on the owner's HP ProBook (12 GB RAM, older CPU).

## Connected paths already present in this repository

| Path | Current state | Best use |
|---|---|---|
| [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | Integrated through `generate-comfyui-images.yml` and `scripts/generate_comfyui_images.py`; needs a secured GPU endpoint, API-format workflow and node map | Primary flexible image pipeline; prompt/negative prompt control and repeatable scene generation |
| [Hugging Face ZeroGPU](https://huggingface.co/docs/hub/spaces-zerogpu) | Experimental alternative through `generate-hf-zero-gpu-images.yml` and the `hf-zero-gpu-imagegen/` Space template | Hosted GPU experiments; availability, queue limits, Space configuration and credentials can change |
| [Segmind SSD-1B](https://huggingface.co/segmind/SSD-1B) | Model used by the current ZeroGPU Space template; Apache-2.0 model license | Lightweight starting point for testing; assess actual gold realism before approval |

## Additional GitHub tools reviewed

| Tool | Repository | Role | Dahbak decision |
|---|---|---|---|
| InvokeAI | [invoke-ai/InvokeAI](https://github.com/invoke-ai/InvokeAI) | Image generation, inpainting, outpainting and a layered canvas/workflow UI | Keep as an optional alternative for manual image repair; do not install beside ComfyUI in the automated pipeline yet |
| Stable Diffusion WebUI Forge | [lllyasviel/stable-diffusion-webui-forge](https://github.com/lllyasviel/stable-diffusion-webui-forge) | Stable Diffusion web UI with performance-focused generation workflows | Optional alternative UI; no separate factory adapter added |
| SwarmUI | [mcmonkeyprojects/SwarmUI](https://github.com/mcmonkeyprojects/SwarmUI) | Multi-backend UI that can use ComfyUI and other backends | Do not add as another backend now: it overlaps the existing ComfyUI path |

## Production rules

1. Keep ComfyUI as the single primary integration to avoid maintaining multiple competing workflows.
2. Do not run diffusion generation on the local ProBook. Run it on a remote GPU host or an available hosted GPU service.
3. A GitHub repository or workflow file alone does not provide GPU time. Hosted GPU services may impose queues, quotas, credits or paid limits; never promise unlimited free generation.
4. Store credentials only in GitHub Actions Secrets/Variables. Never commit API keys, tokens, public unauthenticated GPU endpoints, or private server URLs.
5. Generated files enter the shared image library as `candidate`, never `approved`. A human visual check must confirm photographic realism, gold material accuracy, scene relevance, portrait composition, and absence of text/logos/watermarks before rendering.
6. Respect each code repository's license and each model's separate license/usage restrictions. A permissive code license does not automatically grant commercial rights to every model or generated asset.

## Official references

- [ComfyUI workflow API format](https://github.com/Comfy-Org/docs/blob/main/development/api-development/workflow-api-format.mdx)
- [ComfyUI TypeScript SDK](https://github.com/Comfy-Org/comfy-typescript-sdk)
- [InvokeAI repository and license](https://github.com/invoke-ai/InvokeAI)
- [InvokeAI hardware requirements](https://github.com/invoke-ai/InvokeAI/blob/main/docs/src/content/docs/start-here/system-requirements.mdx)
- [Forge repository](https://github.com/lllyasviel/stable-diffusion-webui-forge)
- [SwarmUI repository and license notes](https://github.com/mcmonkeyprojects/SwarmUI)

**Current status:** ComfyUI and the ZeroGPU experiment are represented in the factory. InvokeAI, Forge and SwarmUI are catalogued for evaluation only; they are not installed, configured, or called by the automated pipeline.
