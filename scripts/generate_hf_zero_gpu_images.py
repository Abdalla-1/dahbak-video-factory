#!/usr/bin/env python3
"""Generate a Short's image prompts through a protected Hugging Face ZeroGPU Space."""
import json, os, pathlib, shutil, time
from gradio_client import Client
ROOT=pathlib.Path(__file__).resolve().parents[1]
short_id=os.environ.get("SHORT_ID","").strip()
space_id=os.environ.get("HF_SPACE_ID","").strip()
token=os.environ.get("HF_TOKEN","").strip() or None
api_key=os.environ.get("DAHBAK_IMAGE_API_KEY","")
if not short_id or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_" for c in short_id):
    raise SystemExit("SHORT_ID must be a safe folder name.")
if "/" not in space_id or not api_key:
    raise SystemExit("Set HF_SPACE_ID as owner/space-name and DAHBAK_IMAGE_API_KEY as a GitHub secret.")
folder=ROOT/"content"/"shorts"/short_id/"comfyui"
pack=json.loads((folder/"prompt-pack.json").read_text(encoding="utf-8"))
out=folder/"generated"; out.mkdir(parents=True,exist_ok=True)
client=Client(space_id,token=token,verbose=False)
manifest=[]
for item in pack.get("images",[]):
    scene=int(item["scene"])
    print(f"Generating scene {scene} through {space_id}...")
    result=client.predict(
        api_key=api_key,
        prompt=item["prompt"],
        negative_prompt=item["negative_prompt"],
        width=768,
        height=1344,
        steps=15,
        seed=41000+scene,
        api_name="/generate",
    )
    candidate=result
    if isinstance(result,dict):
        candidate=result.get("path") or result.get("name") or result.get("url")
    if isinstance(result,(list,tuple)) and result:
        candidate=result[0]
    if not candidate:
        raise RuntimeError(f"No image returned for scene {scene}: {result!r}")
    source=pathlib.Path(str(candidate))
    if not source.is_file():
        raise RuntimeError(f"Gradio returned a non-local image path for scene {scene}: {candidate!r}")
    target=out/f"scene_{scene:02}.png"
    shutil.copy2(source,target)
    if target.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
        raise RuntimeError(f"Scene {scene} output is not PNG.")
    manifest.append({"scene":scene,"beat":item.get("beat"),"prompt":item["prompt"],"file":str(target.relative_to(ROOT)),"bytes":target.stat().st_size})
    print(f"Saved {target.name}: {target.stat().st_size} bytes")
data={"provider":"Hugging Face ZeroGPU via Gradio","model":"segmind/SSD-1B","short_id":short_id,"status":"generated_pending_visual_review","human_visual_approval_required":True,"images":manifest}
(out/"generation-manifest.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(f"Generated {len(manifest)} image candidates. None are approved.")
