#!/usr/bin/env python3
"""Generate per-scene vertical images from an approved Short storyboard."""
import base64
import json
import os
import pathlib
import re
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
MODEL = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image")
SHORT_ID = os.environ.get("SHORT_ID", "").strip()

if not API_KEY:
    raise SystemExit("GEMINI_API_KEY is missing.")
if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", SHORT_ID):
    raise SystemExit("SHORT_ID must be a safe folder name.")

FOLDER = ROOT / "content" / "shorts" / SHORT_ID
STORYBOARD = FOLDER / "storyboard.json"
OUT = FOLDER / "images"
if not STORYBOARD.is_file():
    raise SystemExit(f"Missing storyboard: {STORYBOARD.relative_to(ROOT)}")

data = json.loads(STORYBOARD.read_text(encoding="utf-8"))
if data.get("approved_for_image_generation") is not True:
    raise SystemExit("Storyboard is not explicitly approved for image generation.")
scenes = data.get("scenes")
if not isinstance(scenes, list) or len(scenes) < 6:
    raise SystemExit("Approved storyboard must contain at least six scenes.")

style = str(data.get("visual_style", "premium realistic editorial product photography"))
exclusions = data.get("global_exclusions", [])
if not isinstance(exclusions, list):
    raise SystemExit("global_exclusions must be a list.")
OUT.mkdir(parents=True, exist_ok=True)


def generate(prompt, target):
    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["TEXT", "IMAGE"],
            "imageConfig": {"aspectRatio": data.get("format", "9:16")}
        }
    }
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    last_error = None
    for attempt in range(3):
        req = urllib.request.Request(
            endpoint, data=body,
            headers={"Content-Type": "application/json", "x-goog-api-key": API_KEY},
            method="POST"
        )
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
                    print(f"Generated {target.name}: {len(raw)} bytes")
                    return
            raise RuntimeError("Image provider returned no image data.")
        except urllib.error.HTTPError as exc:
            try:
                detail = json.loads(exc.read().decode("utf-8")).get("error", {}).get("message", "")
            except Exception:
                detail = ""
            last_error = RuntimeError(f"Gemini HTTP {exc.code}: {detail or 'No safe error detail.'}")
            if exc.code not in (429, 500, 502, 503, 504):
                raise last_error
        except Exception as exc:
            last_error = exc
        if attempt < 2:
            time.sleep(10 * (attempt + 1))
    raise last_error


manifest = []
for index, scene in enumerate(scenes, 1):
    visual = str(scene.get("visual", "")).strip()
    if len(visual) < 20:
        raise SystemExit(f"Scene {index} has no useful visual description.")
    filename = f"scene_{index:02}.png"
    target = OUT / filename
    if target.exists() and target.stat().st_size > 10000:
        print(f"Keeping existing approved image: {filename}")
    else:
        prompt = (
            f"Create one premium, highly photorealistic editorial product photograph for a vertical 9:16 video. "
            f"Visual style: {style}. Scene description: {visual}. "
            "Use realistic physical materials, natural product proportions, clean composition, and controlled warm gold lighting. "
            "This is a still photograph, not an illustration, not CGI, not a collage. "
            "Leave safe negative space for separately added Arabic typography. Do not include any text, labels, watermark, logo, or numbers. "
            "Strict exclusions: " + "; ".join(str(x) for x in exclusions) + "."
        )
        generate(prompt, target)
    manifest.append({"scene": index, "file": filename, "beat": scene.get("beat", "")})

(OUT / "manifest.json").write_text(json.dumps({
    "short_id": SHORT_ID,
    "model": MODEL,
    "aspect_ratio": data.get("format", "9:16"),
    "images": manifest
}, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Prepared {len(manifest)} scene images for {SHORT_ID}.")
