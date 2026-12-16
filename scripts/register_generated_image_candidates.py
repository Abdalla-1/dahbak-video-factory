#!/usr/bin/env python3
"""Persist newly generated images as searchable, unapproved library candidates."""
import hashlib, json, os, pathlib, shutil
ROOT=pathlib.Path(__file__).resolve().parents[1]
short_id=os.environ.get("SHORT_ID","").strip()
if not short_id or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_" for c in short_id):
    raise SystemExit("SHORT_ID must be a safe folder name.")
short=ROOT/"content"/"shorts"/short_id/"comfyui"/"generated"
manifest_path=short/"generation-manifest.json"
index_path=ROOT/"assets"/"image-library"/"index.json"
if not manifest_path.is_file() or not index_path.is_file():
    raise SystemExit("Generated manifest or shared image library index is missing.")
manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
index=json.loads(index_path.read_text(encoding="utf-8"))
index.setdefault("assets",[])
existing={x.get("id") for x in index["assets"]}
target_dir=ROOT/"assets"/"image-library"/"candidates"/short_id
target_dir.mkdir(parents=True,exist_ok=True)
added=0
for item in manifest.get("images",[]):
    src=ROOT/item["file"]
    if not src.is_file(): raise SystemExit(f"Missing generated image: {src}")
    scene=int(item["scene"]); asset_id=f"ai-{short_id}-scene-{scene:02}"
    target=target_dir/f"scene_{scene:02}.png"
    shutil.copy2(src,target)
    digest=hashlib.sha256(target.read_bytes()).hexdigest()
    if asset_id in existing:
        index["assets"]=[x for x in index["assets"] if x.get("id")!=asset_id]
    beat=str(item.get("beat") or "gold scene")
    index["assets"].append({
      "id":asset_id,"status":"candidate","category":"gold_general",
      "tags":["ذهب","gold","gold photography",beat],
      "description":f"AI-generated candidate for {short_id}, scene {scene}: {beat}. Prompt: {item.get('prompt','')}",
      "path":str(target.relative_to(ROOT)),"source":f"AI-generated via {manifest.get('provider', 'image generator')}",
      "model":manifest.get("model","not_recorded"),
      "workflow":f"See content/shorts/{short_id}/comfyui/generation-manifest.json",
      "license":"Check the selected model/checkpoint license before publication",
      "sha256":digest,"review_required":True
    })
    added+=1
index["assets"].sort(key=lambda x:x.get("id",""))
index_path.write_text(json.dumps(index,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(f"Persisted {added} generated images as candidates. None were approved.")
