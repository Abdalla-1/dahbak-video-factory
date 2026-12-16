#!/usr/bin/env python3
"""Build a reviewable ComfyUI prompt pack from an approved Dahbak storyboard.

This stage prepares generation inputs only. It never downloads or approves images.
"""
import json, os, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
short_id = os.environ.get("SHORT_ID", "").strip()
if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", short_id):
    raise SystemExit("SHORT_ID must be a safe folder name.")

folder = ROOT / "content" / "shorts" / short_id
storyboard_path = folder / "storyboard.json"
if not storyboard_path.is_file():
    raise SystemExit(f"Missing storyboard: {storyboard_path}")
storyboard = json.loads(storyboard_path.read_text(encoding="utf-8"))
if storyboard.get("approved_for_image_generation") is not True:
    raise SystemExit("Storyboard must set approved_for_image_generation=true.")

scenes = storyboard.get("scenes", [])
if len(scenes) < 6:
    raise SystemExit("At least six scenes are required.")

style = storyboard.get("visual_style", "photorealistic editorial product photography")
exclusions = storyboard.get("global_exclusions", [])
hard_exclusions = [
    "people", "person", "hands", "hand", "body parts", "faces", "worn jewelry",
    "text", "letters", "numbers", "logos", "watermarks", "serial numbers",
    "cartoon", "illustration", "plastic CGI", "fake metallic texture", "blur",
    "low resolution", "camera shake"
]
negative = ", ".join(dict.fromkeys(exclusions + hard_exclusions))
items = []
for index, scene in enumerate(scenes, 1):
    visual = str(scene.get("visual", "")).strip()
    beat = str(scene.get("beat", f"scene_{index:02}")).strip()
    if not visual:
        raise SystemExit(f"Scene {index} has no visual description.")
    prompt = (
        f"{style}. {visual}. Vertical 9:16 composition, premium realistic "
        "commercial still-life photography, physically plausible gold material, "
        "natural reflections, controlled cinematic lighting, crisp fine detail. "
        "No text inside the image; leave clean negative space for Arabic titles "
        "to be added later in the video editor."
    )
    items.append({
        "scene": index,
        "scene_id": scene.get("id", index),
        "beat": beat,
        "prompt": prompt,
        "negative_prompt": negative,
        "width": 1024,
        "height": 1792,
        "review_required": True,
        "output_file": f"scene_{index:02}.png"
    })

out = folder / "comfyui"
out.mkdir(parents=True, exist_ok=True)
payload = {
    "provider": "ComfyUI",
    "status": "prompt_pack_ready_generation_not_run",
    "short_id": short_id,
    "model": "not_selected",
    "workflow_api_json": "not_configured",
    "image_count": len(items),
    "global_note": "Prompts only. Connect an approved ComfyUI GPU endpoint and API workflow before image generation. Generated images require human visual approval.",
    "images": items
}
target = out / "prompt-pack.json"
target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Prepared {len(items)} ComfyUI prompts: {target}")
print("Generation was NOT run; no API endpoint or workflow was assumed.")
