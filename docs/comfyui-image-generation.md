# ComfyUI image-generation stage

## Factory position

Storyboard approval → prompt-pack preparation → **ComfyUI endpoint health check** → API workflow/model configuration → generation → visual review → scene asset approval → render → technical quality gate.

The prompt pack is built by `scripts/build_comfyui_prompt_pack.py` and stored under `content/shorts/<short_id>/comfyui/prompt-pack.json`. It contains one portrait prompt per scene and hard negative prompts for people, hands, body parts, baked-in text, logos, watermarks and unwanted CGI appearance.

## Endpoint check added

The manual GitHub Actions workflow **Check ComfyUI GPU endpoint** calls only the read-only `/system_stats` and `/models` endpoints. It does not submit a generation job.

Configure these repository settings:
- Actions variable `COMFYUI_BASE_URL`: HTTPS base URL of a reachable ComfyUI instance, with no trailing route, query string or fragment.
- Actions secret `COMFYUI_API_TOKEN`: optional bearer token if the endpoint's reverse proxy requires it. Do not place credentials in code, workflow files, prompts or logs.

The ComfyUI server must be reachable from GitHub-hosted runners. A local address on the user's laptop will not work from GitHub-hosted Actions. Use a secured GPU host/reverse proxy; never expose an unauthenticated ComfyUI instance publicly.

## API workflow needed for actual generation

ComfyUI's native API accepts an API-format workflow at `POST /prompt`, returns a prompt ID, and exposes completion/output information through `/ws`, `/history/{prompt_id}` and `/view`. See the [official API route documentation](https://github.com/Comfy-Org/docs/blob/main/development/comfyui-server/comms_routes.mdx) and [official WebSocket example](https://github.com/Comfy-Org/ComfyUI/blob/master/script_examples/websockets_api_example.py).

Before enabling actual generation, export an API-format workflow from the chosen ComfyUI setup and identify the exact node IDs for positive prompt, negative prompt, width, height, seed and SaveImage. Node IDs differ by workflow/model; do not guess them. Then test one image, then six images. Confirm outputs are distinct PNGs at the requested portrait dimensions and map them to scene IDs.

## Safety and approval

Generated images remain candidates only. Review all images for realism, scene relevance, unwanted artifacts and safe composition. Generated images must not be presented as proof of gold purity, hallmarks, prices, certificates or market facts. Arabic titles and numerical facts are added in the video editor, never baked into the generated image.

The existing Wikimedia Commons candidate workflow remains a separate licensed-photo fallback.
