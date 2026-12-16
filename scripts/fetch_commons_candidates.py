#!/usr/bin/env python3
"""Fetch openly licensed, real gold-related photo candidates from Wikimedia Commons."""
import hashlib, json, os, pathlib, re, time, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
SHORT_ID = os.environ.get("SHORT_ID", "").strip()
if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", SHORT_ID):
    raise SystemExit("SHORT_ID must be a safe folder name.")
folder = ROOT / "content" / "shorts" / SHORT_ID
storyboard_path = folder / "storyboard.json"
script_path = folder / "script.json"
if not storyboard_path.is_file() or not script_path.is_file():
    raise SystemExit("Both storyboard.json and script.json are required.")
storyboard = json.loads(storyboard_path.read_text(encoding="utf-8"))
production = json.loads(script_path.read_text(encoding="utf-8"))
if storyboard.get("approved_for_image_generation") is not True:
    raise SystemExit("Storyboard approval is required.")
scenes = storyboard.get("scenes", [])
if len(scenes) < 6 or len(production.get("scenes", [])) < 6:
    raise SystemExit("At least six storyboard and production scenes are required.")

# Search concepts stay focused on physical gold objects and workshop still-life photos.
QUERIES = {
    "hook": ["gold bar", "gold bullion", "gold ingot"],
    "definition": ["goldsmith tools", "jewellery making tools", "goldsmith workshop tools"],
    "variation": ["gold coins", "gold bullion bars", "gold jewellery"],
    "total_cost": ["gold weighing scale", "jewellery scale", "gold bullion scale"],
    "resale": ["gold weighing scale", "gold bullion", "gold coins"],
    "close": ["gold bar", "gold coins", "gold jewellery box"],
}
API = "https://commons.wikimedia.org/w/api.php"
UA = "DahbakVideoFactory/1.0 (open-license image sourcing; contact via GitHub repository)"
BLOCK = re.compile(r"\b(person|people|woman|women|man|men|portrait|hand|hands|face|selfie|model)\b", re.I)
ALLOWED = {"CC0", "CC BY 4.0", "CC BY-SA 4.0", "CC BY 3.0", "CC BY-SA 3.0",
           "Public domain", "Public domain mark", "PDM"}
OUT = folder / "image_candidates"
OUT.mkdir(parents=True, exist_ok=True)

def api(params):
    url = API + "?" + urllib.parse.urlencode({"format":"json", "formatversion":2, **params})
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=45) as res:
        return json.loads(res.read().decode("utf-8"))

def clean(value):
    return re.sub(r"<[^>]+>", " ", str(value or "")).strip()

use    query_options = QUERIES.get(beat, ["gold bullion", "gold bar", "gold coins"])
    selected = None
    query_used = None
    # Try short, broad search terms independently; combined terms can be too restrictive.
    for query in query_options:
        data = api({
            "action":"query", "generator":"search", "gsrsearch":query,
            "gsrnamespace":6, "gsrlimit":50,
            "prop":"imageinfo", "iiprop":"url|size|extmetadata",
            "iiurlwidth":1800
        })
        pages = data.get("query", {}).get("pages", [])
        for page in pages:
            title = page.get("title", "")
            if BLOCK.search(title):
                continue
            info = (page.get("imageinfo") or [{}])[0]
            meta = info.get("extmetadata", {})
            license_name = clean(meta.get("LicenseShortName", {}).get("value", ""))
            if license_name not in ALLOWED:
                continue
            source_url = info.get("thumburl") or info.get("url")
            if not source_url or not source_url.startswith("https://"):
                continue
            if int(info.get("width", 0)) < 720 or int(info.get("height", 0)) < 500:
                continue
            digest = hashlib.sha256(title.encode("utf-8")).hexdigest()
            if digest in used:
                continue
            selected = (page, info, meta, source_url, digest)
            query_used = query
            break
        if selected:
            break
if digest in used:
            continue
        selected = (page, info, meta, source_url, digest)
        break
    if not selected:
        raise SystemExit(f"No suitable openly licensed Commons photo found for scene {index} ({query}).")
    page, info, meta, url, digest = selected
    query = query_used
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as res:
        raw = res.read()
    if len(raw) < 20000:
        raise SystemExit(f"Commons image for scene {index} is unexpectedly small.")
    used.add(digest)
    suffix = pathlib.Path(urllib.parse.urlparse(url).path).suffix.lower()
    if suffix not in {".jpg", ".jpeg", ".png", ".webp"}:
        suffix = ".jpg"
    filename = f"scene_{index:02}{suffix}"
    (OUT / filename).write_bytes(raw)
    artist = clean(meta.get("Artist", {}).get("value", "Unknown"))
    credit = clean(meta.get("Credit", {}).get("value", ""))
    license_url = clean(meta.get("LicenseUrl", {}).get("value", ""))
    description_url = "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(page.get("title","").replace(" ","_"))
    manifest.append({
        "scene": index, "beat": beat, "query": query, "file": filename,
        "title": page.get("title"), "description_page": description_url,
        "source_file_url": info.get("descriptionurl"), "license": license_name,
        "license_url": license_url, "artist": artist, "credit": credit,
        "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)
    })
    print(f"Candidate {index}: {page.get('title')} [{license_name}]")

(OUT / "manifest.json").write_text(json.dumps({
    "provider":"Wikimedia Commons", "short_id":SHORT_ID,
    "notice":"These are candidate photographs. Human visual review is required before assigning them to the final render.",
    "images":manifest
}, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Downloaded {len(manifest)} distinct Commons photo candidates. They are NOT auto-approved for publishing.")
