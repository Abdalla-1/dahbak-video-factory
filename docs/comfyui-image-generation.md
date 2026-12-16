# ComfyUI image-generation stage

## Current integration

The repository now includes a ComfyUI generation client at `scripts/generate_comfyui_images.py` and a manual GitHub Actions workflow named **Generate Dahbak scene images with ComfyUI**.

The workflow:
1. Builds portrait prompts from the approved storyboard.
2. Submits one API-format workflow per scene to ComfyUI's `POST /prompt`.
3. Polls `/history/{prompt_id}` until image outputs exist.
4. Downloads PNGs from `/view`.
5. Uploads the scene images and generation manifest as a review artifact.

## Required one-time setup

Actual image generation is not active until a reachable GPU-backed ComfyUI server, an installed image model, and its API workflow are configured.

1. Run ComfyUI on a GPU host reachable from GitHub-hosted runners. A laptop's `localhost` or private LAN address cannot be reached by GitHub Actions.
2. Put it behind HTTPS and authentication. Never expose an unauthenticated ComfyUI server to the public internet.
3. In repository Settings → Secrets and variables → Actions, add:
   - Variable `COMFYUI_BASE_URL`: HTTPS base URL only, without trailing route, query or fragment.
   - Secret `COMFYUI_API_TOKEN`: optional bearer token if the secured proxy requires it.
4. In ComfyUI, install/select a compatible image model and build a workflow that outputs PNG images.
5. Export that workflow in **API format** and save it as `content/shorts/<short_id>/comfyui/workflow_api.json`.
6. Copy `node-map.example.json` to `node-map.json`. Replace every placeholder with the exact node IDs and input names in the exported workflow. The SaveImage node IDs must match nodes whose output contains images.
7. Run Actions → **Generate Dahbak scene images with ComfyUI**, supplying `mosnaeia-hidden-cost` as the short ID.

Node IDs and inputs differ by model/workflow, so the repository deliberately does not invent a supposedly working model graph. The example JSON is a template only and must not be used for generation.

## Output and quality gate

PNG candidates are written under `content/shorts/<short_id>/comfyui/generated/` and uploaded as a 14-day Actions artifact. The manifest marks them `generated_pending_visual_review`. They are not approved for the video until checked for realism, scene relevance, artifacts and composition.

The prompt pack uses portrait dimensions 1024×1792 and excludes people, hands, body parts, worn jewelry, baked-in text, logos and watermarks. Arabic captions are added later by the video renderer, not generated inside images.

## API references

The integration uses ComfyUI's documented `POST /prompt`, `/history/{prompt_id}` and `/view` routes. See the [official API route documentation](https://github.com/Comfy-Org/docs/blob/main/development/comfyui-server/comms_routes.mdx) and [official WebSocket example](https://github.com/Comfy-Org/ComfyUI/blob/master/script_examples/websockets_api_example.py).

The read-only endpoint check remains separate. Wikimedia Commons licensed photographs remain a separate fallback, not AI-generated images.

## Shared library handoff

After generation, the workflow registers every output in the shared library under `assets/image-library/candidates/<short_id>/`, updates `assets/image-library/index.json`, and commits those candidate files. The agent can search approved assets by Arabic or English keywords using `scripts/search_image_library.py`. Generated images remain excluded from normal search until a human approves them and changes their status to `approved`. The workflow needs repository `contents: write` permission to persist candidate files.
