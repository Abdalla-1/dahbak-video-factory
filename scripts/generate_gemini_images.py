#!/usr/bin/env python3
import base64, json, os, pathlib, sys, time, urllib.error, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
SHORT_ID = "karat-24-vs-21"
OUT = ROOT / "content" / "shorts" / SHORT_ID / "images"
API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image")

if not API_KEY:
    raise SystemExit("GEMINI_API_KEY is missing")

scenes = [
    ("scene-01-hook.png", "Photorealistic premium macro product photograph, one authentic 24-karat gold bullion bar resting diagonally on a deep matte charcoal-black stone surface, dramatic controlled studio spotlight, rich realistic gold reflections, crisp engraved generic purity marks with no readable brand or text, luxurious Egyptian gold-market editorial style, vertical 9:16 composition, no people, no watermark, no captions, no typography."),
    ("scene-02-purity.png", "Photorealistic close-up of a genuine small 24-karat gold bullion bar placed on a precise jeweller's digital weighing scale, dark professional gold-shop workbench, realistic brushed metal details, shallow depth of field, warm cinematic lighting, vertical 9:16 composition, no readable digits or text, no watermark, no captions."),
    ("scene-03-jewellery.png", "Photorealistic editorial still life of traditional Egyptian 21-karat gold jewellery: elegant chain, ring and bracelet arranged neatly on a dark velvet jeweller display, warm gold highlights, refined realistic craftsmanship, tasteful upscale Egyptian jewellery shop atmosphere, vertical 9:16 composition, no people, no labels, no text, no watermark."),
    ("scene-04-costs.png", "Photorealistic close-up of a jeweller's hands checking a gold item beside a small weighing scale and a plain paper invoice with all writing blurred and unreadable, authentic Egyptian gold shop workbench, natural warm light, documentary commercial photography, vertical 9:16 composition, no visible faces, no legible text, no watermark."),
    ("scene-05-comparison.png", "Photorealistic side-by-side comparison on a jeweller's dark counter: a simple gold bullion bar on one side and elegant gold jewellery pieces on the other, both in sharp focus, balanced composition suggesting different buying goals rather than a winner, warm premium studio lighting, vertical 9:16, no labels, no typography, no watermark."),
    ("scene-06-outro.png", "Photorealistic premium closing still life with a 24-karat gold bullion bar and tasteful Egyptian gold jewellery arranged together on a dark elegant surface, warm soft spotlight and subtle reflections, clean negative space in upper third for later video title overlay, vertical 9:16 composition, no text, no logos, no watermark.")
]

def generate(prompt, path):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["TEXT", "IMAGE"],
            "imageConfig": {"aspectRatio": "9:16"}
        }
    }
    req = urllib.request.Request(
        url, data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": API_KEY},
        method="POST"
    )
    last_error = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=180) as response:
                payload = json.loads(response.read().decode("utf-8"))
            parts = payload.get("candidates", [{}])[0].get("content", {}).get("parts", [])
            for part in parts:
                inline = part.get("inlineData") or part.get("inline_data")
                if inline and inline.get("data"):
                    data = base64.b64decode(inline["data"])
                    if len(data) < 10000:
                        raise RuntimeError("Generated image unexpectedly small")
                    path.write_bytes(data)
                    print(f"Saved {path.name}: {len(data)} bytes")
                    return
            raise RuntimeError("Gemini response contained no image data")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")[:1200]
            last_error = RuntimeError(f"Gemini HTTP {exc.code}: {detail}")
            if exc.code not in (429, 500, 502, 503, 504):
                raise last_error
        except Exception as exc:
            last_error = exc
        if attempt < 2:
            time.sleep(8 * (attempt + 1))
    raise last_error

OUT.mkdir(parents=True, exist_ok=True)
for filename, prompt in scenes:
    target = OUT / filename
    if target.exists() and target.stat().st_size > 10000:
        print(f"Already exists, skipping {filename}")
        continue
    generate(prompt, target)

manifest = {
    "short_id": SHORT_ID,
    "model": MODEL,
    "aspect_ratio": "9:16",
    "images": [name for name, _ in scenes]
}
(OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
print("All six scene images generated.")
