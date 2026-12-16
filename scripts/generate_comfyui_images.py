#!/usr/bin/env python3
"""Generate approved Dahbak storyboard images through a configured ComfyUI API workflow."""
import copy,json,os,pathlib,re,time,urllib.error,urllib.parse,urllib.request,uuid
ROOT=pathlib.Path(__file__).resolve().parents[1]
short_id=os.environ.get("SHORT_ID","").strip()
if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}",short_id): raise SystemExit("SHORT_ID must be a safe folder name.")
base=os.environ.get("COMFYUI_BASE_URL","").strip().rstrip("/")
token=os.environ.get("COMFYUI_API_TOKEN","").strip()
if not base: raise SystemExit("Missing COMFYUI_BASE_URL Actions variable.")
u=urllib.parse.urlsplit(base)
if u.scheme!="https" or not u.netloc or u.query or u.fragment: raise SystemExit("COMFYUI_BASE_URL must be a clean HTTPS URL.")
folder=ROOT/"content"/"shorts"/short_id/"comfyui"
pack_path,workflow_path,mapping_path=(folder/x for x in ("prompt-pack.json","workflow_api.json","node-map.json"))
for p in (pack_path,workflow_path,mapping_path):
    if not p.is_file(): raise SystemExit(f"Missing required ComfyUI config: {p}")
pack=json.loads(pack_path.read_text(encoding="utf-8")); template=json.loads(workflow_path.read_text(encoding="utf-8")); mapping=json.loads(mapping_path.read_text(encoding="utf-8"))
required=("positive_prompt","negative_prompt","width","height","seed","save_image_nodes")
if any(k not in mapping for k in required): raise SystemExit("node-map.json is incomplete.")
if not pack.get("images"): raise SystemExit("Prompt pack contains no images.")
headers={"Accept":"application/json","User-Agent":"DahbakFactory-ComfyUI/1.0"}
if token: headers["Authorization"]="Bearer "+token
def request(path,method="GET",payload=None,timeout=90):
    data=None if payload is None else json.dumps(payload).encode()
    h=dict(headers)
    if data is not None: h["Content-Type"]="application/json"
    req=urllib.request.Request(base+path,data=data,headers=h,method=method)
    try:
        with urllib.request.urlopen(req,timeout=timeout) as r: return r.read()
    except urllib.error.HTTPError as e: raise RuntimeError(f"ComfyUI HTTP {e.code} at {path}: {e.read(1000).decode('utf-8','replace')}") from e
def put(graph,spec,default_input,value):
    node=str(spec["node_id"])
    if node not in graph: raise SystemExit(f"Node {node} missing from API workflow.")
    inputs=graph[node].get("inputs",{}); key=spec.get("input",default_input)
    if key not in inputs: raise SystemExit(f"Input {key!r} missing on node {node}. Check node-map.json.")
    inputs[key]=value
def wait_for(pid,timeout=900):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        data=json.loads(request("/history/"+urllib.parse.quote(pid,safe="")))
        entry=data.get(pid)
        if entry:
            status=entry.get("status",{})
            if status.get("status_str")=="error": raise RuntimeError(f"ComfyUI failed prompt {pid}: {status}")
            found=[]
            for nid in mapping["save_image_nodes"]: found+=entry.get("outputs",{}).get(str(nid),{}).get("images",[])
            if found: return found
        time.sleep(3)
    raise TimeoutError(f"Timed out waiting for prompt {pid}")
out=folder/"generated"; out.mkdir(parents=True,exist_ok=True); client_id=str(uuid.uuid4()); manifest=[]
for item in pack["images"]:
    graph=copy.deepcopy(template)
    put(graph,mapping["positive_prompt"],"text",item["prompt"]); put(graph,mapping["negative_prompt"],"text",item["negative_prompt"])
    put(graph,mapping["width"],"width",int(item.get("width",1024))); put(graph,mapping["height"],"height",int(item.get("height",1792)))
    put(graph,mapping["seed"],"seed",int(mapping.get("seed_value",41000))+int(item["scene"]))
    submitted=json.loads(request("/prompt","POST",{"prompt":graph,"client_id":client_id}).decode())
    if submitted.get("node_errors"): raise RuntimeError(f"Workflow rejected scene {item['scene']}: {submitted['node_errors']}")
    pid=submitted.get("prompt_id")
    if not pid: raise RuntimeError(f"No prompt_id returned: {submitted}")
    outputs=wait_for(pid); chosen=outputs[0]
    query=urllib.parse.urlencode({"filename":chosen["filename"],"subfolder":chosen.get("subfolder",""),"type":chosen.get("type","output")})
    raw=request("/view?"+query,timeout=120)
    if not raw.startswith(b"\x89PNG\r\n\x1a\n"): raise RuntimeError(f"Scene {item['scene']} output is not a PNG.")
    target=out/f"scene_{int(item['scene']):02}.png"; target.write_bytes(raw)
    manifest.append({"scene":item["scene"],"beat":item.get("beat"),"prompt_id":pid,"file":str(target.relative_to(ROOT)),"bytes":len(raw)})
    print(f"Generated {target.name}: {len(raw)} bytes")
result={"provider":"ComfyUI","short_id":short_id,"status":"generated_pending_visual_review","human_visual_approval_required":True,"images":manifest}
(out/"generation-manifest.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(f"Generated {len(manifest)} image candidates. Visual approval is still required.")
