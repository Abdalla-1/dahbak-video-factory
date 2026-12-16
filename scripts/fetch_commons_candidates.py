#!/usr/bin/env python3
"""Fetch openly licensed, distinct real-gold photo candidates from Wikimedia Commons."""
import hashlib
import json
import os
import pathlib
import re
import urllib.parse
import urllib.request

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
production_scenes = production.get("scenes", [])
if len(scenes) < 6 or len(production_scenes) < 6:
    raise SystemExit("At least six storyboard and production scenes are required.")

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
BLOCK = re.compile(r"\\b(person|people|woman|women|man|men|portrait|hand|hands|face|selfie|model)\\b", re.I)
ALLOWED = {
    "CC0", "CC BY 4.0", "CC BY-SA 4.0", "CC BY 3.0", "CC BY-SA 3.0",
    "Public domain", "Public domain mark", "PDM",
}
OUT = folder / "image_candidates"
OUT.mkdir(parents=True, exist_ok=True)


def api(params):
    query = urllib.parse.urlencode({"format": "json", "formatversion": 2, **params})
    request = urllib.request.Request(API + "?" + query, headers={"User-Agent": UA})
    with urllib.request.urlopen(request, timeout=45) as response:
        return json.loads(response.read().decode("utf-8"))


def clean(value):
    return re.sub(r"<[^>]+>", " ", str(value or "")).strip()


used = set()
manifest = []
for index, scene in enumerate(scenes, 1):
    beat = str(scene.get("beat", ""))
    query_options = QUERIES.get(beat, ["gold bullion", "gold bar", "gold coins"])
    selected = None
    query_used = None

    for search_term in query_options:
        data = api({
            "action": "query",
            "generator": "search",
            "gsrsearch": search_term,
            "gsrnamespace": 6,
            "gsrlimit": 50,
            "prop": "imageinfo",
            "iiprop": "url|size|extmetadata",
            "iiurlwidth": 1800,
        })
        for page in data.get("query", {}).get("pages", []):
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
            query_used = search_term
            break
        if selected:
            break

    if not selected:
        raise SystemExit(f"No suitable distinct openly licensed Commons photo found for scene {index} ({beat}).")

    page, info, meta, source_url, title_digest = selected
    request = urllib.request.Request(source_url, headers={"User-Agent": UA})
    with urllib.request.urlopen(request, timeout=90) as response:
        raw = response.read()
    if len(raw) < 20000:
        raise SystemExit(f"Commons image for scene {index} is unexpectedly small.")

    image_digest = hashlib.sha256(raw).hexdigest()
    if image_digest in used:
        raise SystemExit(f"Duplicate image bytes detected for scene {index}.")
    used.add(title_digest)
    used.add(image_digest)

    suffix = pathlib.Path(urllib.parse.urlparse(source_url).path).suffix.lower()
    if suffix not in {".jpg", ".jpeg", ".png", ".webp"}:
        suffix = ".jpg"
    filename = f"scene_{index:02}{suffix}"
    (OUT / filename).write_bytes(raw)

    artist = clean(meta.get("Artist", {}).get("value", "Unknown"))
    credit = clean(meta.get("Credit", {}).get("value", ""))
    license_url = clean(meta.get("LicenseUrl", {}).get("value", ""))
    description_url = "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(
        page.get("title", "").replace(" ", "_")
    )
    manifest.append({
        "scene": index,
        "beat": beat,
        "query": query_used,
        "file": filename,
        "title": page.get("title"),
        "description_page": description_url,
        "source_file_url": info.get("descriptionurl"),
        "license": clean(meta.get("LicenseShortName", {}).get("value", "")),
        "license_url": license_url,
        "artist": artist,
        "credit": credit,
        "sha256": image_digest,
        "bytes": len(raw),
    })
    print(f"Candidate {index}: {page.get('title')} [{manifest[-1]['license']}]")

(OUT / "manifest.json").write_text(json.dumps({
    "provider": "Wikimedia Commons",
    "short_id": SHORT_ID,
    "notice": "Candidate photographs only. Human visual review is required before final use.",
    "images": manifest,
}, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Downloaded {len(manifest)} distinct Commons photo candidates. NOT auto-approved.")
