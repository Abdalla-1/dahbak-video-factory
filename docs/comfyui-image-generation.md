# ComfyUI image-generation stage

## Position in the factory

Storyboard approval → **ComfyUI prompt-pack preparation** → (GPU endpoint + ComfyUI API workflow configuration) → image generation → visual review → scene asset approval → render → technical quality gate.

This stage is deliberately separate from Wikimedia Commons sourcing. Commons remains the real-photo fallback; generated images are not silently substituted into a final video.

## What is committed

- `scripts/build_comfyui_prompt_pack.py` converts an approved storyboard into one prompt per scene.
- `content/shorts/<short_id>/comfyui/prompt-pack.json` stores prompts, negative prompts, portrait dimensions and review flags.
- `.github/workflows/prepare-comfyui-prompts.yml` runs this stage manually from Actions.

The prompt pack excludes people, hands, body parts, worn jewelry, baked-in text, logos, watermarks, fake CGI textures and camera shake. Arabic titles and numerical facts must be overlaid in the editor, not generated into the image.

## Generation is not yet connected

ComfyUI is a workflow engine, not a hosted GPU service. A GitHub Actions runner cannot assume that a ComfyUI server exists. Before enabling actual generation, configure:

1. A reachable ComfyUI server with GPU capacity (hosted endpoint or secured self-hosted runner).
2. A tested ComfyUI API workflow exported in API format, using a selected image model/checkpoint.
3. GitHub Actions secrets/variables for the endpoint and authentication, if required.
4. A storage handoff for generated PNGs and a test proving the six outputs are valid, distinct and correctly named.

Do not put API keys in the repository or prompt-pack file. Do not expose an unauthenticated ComfyUI server to the public internet.

## Approval rules

Generated images are candidates only. Review all six for subject accuracy, realism, scene-to-script relevance, artifacts and safe composition. Only manually approved images may be copied into the renderer's required scene-image paths. Never use generated images as evidence for real gold purity, hallmarks, prices, certificates or market facts.
