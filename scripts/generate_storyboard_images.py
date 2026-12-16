#!/usr/bin/env python3
"""Generate one distinct 9:16 photographic image per approved storyboard scene."""
import base64
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
SHORT_ID = os.environ.get("SHORT_ID", "").strip()
API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
MODEL = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image")

if not SHORT_ID or not SHORT_ID.replace("-", "").replace("_", "").isalnum():
    raise SystemExit("SHORT_ID must contain only letters, digits, hyphens or underscores.")
if not API_KEY:
    raise SystemExit("GEMINI_API_KEY is missing.")

FOLDER = ROOT / "content" / "shorts" / SHORT_ID
STORYBOARD = FOLDER / "storyboard.json"
OUT = FOLDER / "images"
if not STORYBOARD.is_file():
    raise SystemExit(f"Missing storyboard: {STORYBOARD}")

data = json.loads(STORYBOARD.read_text(encoding="utf-8"))
scenes = data.get("scenes")
if not isinstance(scenes, list) or not scenes:
    raise SystemExit("Storyboard must contain a non-empty scenes array.")

style = str(data.get("visual_style", "premium realistic gold product photography"))
exclusions = data.get("global_exclusions", [])
if not isinstance(exclusions, list):
    exclusions = []
OUT.mkdir(parents=True, exist_ok=True)

def generate(prompt, target):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["TEXT", "IMAGE"],
            "imageConfig": {"aspectRatio": "9:16"}
        }
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": API_KEY},
        method="POST"
    )
    last_error = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=180) as response:
                result = json.loads(response.read().decode("utf-8"))
            parts = result.get("candidates", [{}])[0].get("content", {}).get("parts", [])
            for part in parts:
                inline = part.get("inlineData") or part.get("inline_data")
                if inline and inline.get("data"):
                    raw = base64.b64decode(inline["data"], validate=True)
                    if len(raw) < 10000:
                        raise RuntimeError("Generated image is unexpectedly small.")
                    target.write_bytes(raw)
                    print(f"Saved {target.name}: {len(raw)} bytes")
                    return
            raise RuntimeError("Gemini response contained no image data.")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")[:600]
            last_error = RuntimeError(f"Gemini HTTP {exc.code}: {detail}")
            if exc.code not in (429, 500, 502, 503, 504):
                raise last_error
        except Exception as exc:
            last_error = exc
        if attempt < 2:
            time.sleep(8 * (attempt + 1))
    raise last_error

manifest = []
for index, scene in enumerate(scenes, start=1):
    visual = str(scene.get("visual", "")).strip()
    if not visual:
        raise SystemExit(f"Scene {index} has no visual prompt.")
    filename = f"scene_{index:02d}.png"
    target = OUT / filename
    if target.exists() and target.stat().st_size > 10000:
        print(f"Keeping existing scene image: {filename}")
    else:
        prompt = (
            f"Create a single photorealistic commercial editorial photograph, vertical 9:16. "
            f"Scene-specific visual: {visual}. "
            f"Overall visual direction: {style}. "
            f"Strict exclusions: {', '.join(map(str, exclusions))}. "
            "No captions, no text, no watermark, no logos, no collage, no illustration, "
            "no fake CGI appearance. Realistic gold material, natural controlled reflections, "
            "professional product photography. One distinct composition for this scene."
        )
        generate(prompt, target)
    manifest.append({"scene": index, "file": filename, "beat": scene.get("beat", "")})

manifest_data = {
    "short_id": SHORT_ID,
    "model": MODEL,
    "aspect_ratio": "9:16",
    "images": manifest
}
(OUT / "manifest.json").write_text(
    json.dumps(manifest_data, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(f"PASS: {len(manifest)} storyboard images are ready in {OUT}.")
