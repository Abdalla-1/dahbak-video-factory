#!/usr/bin/env python3
"""Prepare a separate visual-repair candidate without modifying approved inputs."""
from __future__ import annotations
import hashlib
import json
import shutil
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen
from PIL import Image, ImageEnhance, ImageOps, ImageStat

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "content/shorts/karat-24-vs-21"
TARGET = ROOT / "content/shorts/karat-24-vs-21-repair-v1"
W, H = 1080, 1920

# Free Pexels still-life images; each URL maps to a photo page and creator.
ASSETS = [
    (5, "scene_05-jewelry-tray.jpg", "https://images.pexels.com/photos/29522525/pexels-photo-29522525.jpeg", "https://www.pexels.com/photo/elegant-jewelry-collection-with-gold-and-pearls-29522525/", "Lala Jafarova"),
    (6, "scene_06-jewelry-closeup.jpg", "https://images.pexels.com/photos/12753202/pexels-photo-12753202.jpeg", "https://www.pexels.com/photo/close-up-shot-of-jewelries-12753202/", "Harper Sunday"),
    (10, "scene_10-jewelry-display.jpg", "https://images.pexels.com/photos/8706554/pexels-photo-8706554.jpeg", "https://www.pexels.com/photo/close-up-of-a-variety-of-jewelry-8706554/", "Ron Lach"),
    (11, "scene_11-jewelry-set.jpg", "https://images.pexels.com/photos/29502924/pexels-photo-29502924.jpeg", "https://www.pexels.com/photo/elegant-gold-jewelry-set-with-necklace-and-earrings-29502924/", "Yusuf Çelik"),
    (12, "scene_12-gold-bangles.jpg", "https://images.pexels.com/photos/37485314/pexels-photo-37485314.jpeg", "https://www.pexels.com/photo/elegant-gold-bangles-and-jewelry-on-display-37485314/", "Kunal Lakhotia"),
]

def get_image(url: str) -> Image.Image:
    req = Request(url + "?auto=compress&cs=tinysrgb&w=2600", headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(req, timeout=60) as response:
        raw = response.read()
    im = Image.open(BytesIO(raw))
    im.load()
    im = ImageOps.exif_transpose(im).convert("RGB")
    if im.width < 900 or im.height < 900:
        raise RuntimeError(f"Image too small: {im.size} from {url}")
    return im

def crop(im: Image.Image) -> Image.Image:
    im = ImageOps.fit(im, (W, H), method=Image.Resampling.LANCZOS, centering=(0.5, 0.48))
    mean = ImageStat.Stat(im.convert("L")).mean[0]
    if mean < 78:
        im = ImageEnhance.Brightness(im).enhance(1.16)
    im = ImageEnhance.Contrast(im).enhance(1.07)
    im = ImageEnhance.Color(im).enhance(1.06)
    return im

def main():
    if TARGET.exists():
        shutil.rmtree(TARGET)
    (TARGET / "images").mkdir(parents=True)
    # Seed the candidate with all twelve original scene photos first; only the
    # five selected jewelry scenes below are then replaced with repair stills.
    for source_image in sorted((SOURCE / "images").glob("scene_*.png")):
        shutil.copy2(source_image, TARGET / "images" / source_image.name)
    if len(list((TARGET / "images").glob("scene_*.png"))) != 12:
        raise RuntimeError("Expected all twelve original scene images in the repair candidate.")
    # Copy, never edit, the approved WAV and JSON into a separate candidate folder.
    shutil.copy2(SOURCE / "voice.wav", TARGET / "voice.wav")
    config = json.loads((SOURCE / "script.json").read_text(encoding="utf-8"))
    original = json.dumps(config, ensure_ascii=False, sort_keys=True)
    credits = ["# Visual repair candidate — photo credits", "", "All candidate stills are from Pexels pages marked Free at source-review time. Verify each downloaded image and license page before release.", ""]
    seen = set()
    for scene_number, filename, url, page, creator in ASSETS:
        im = crop(get_image(url))
        digest = hashlib.sha256(im.tobytes()).hexdigest()
        if digest in seen:
            raise RuntimeError(f"Duplicate crop detected: {filename}")
        seen.add(digest)
        im.save(TARGET / "images" / filename, quality=94, optimize=True)
        scene = config["scenes"][scene_number - 1]
        scene["image"] = f"images/{filename}"
        credits.append(f"- Scene {scene_number}: {creator}; [Pexels photo page]({page})")
        print(f"Prepared {filename}: {im.size}")
    (TARGET / "script.json").write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (TARGET / "IMAGE_CREDITS.md").write_text("\n".join(credits) + "\n", encoding="utf-8")
    # Guard: only the copied config's image paths may differ.
    changed = []
    for before, after in zip(json.loads(original)["scenes"], config["scenes"]):
        keys = set(before) | set(after)
        diff = [k for k in keys if before.get(k) != after.get(k)]
        if diff and diff != ["image"]:
            raise RuntimeError(f"Unexpected non-image scene edit: {diff}")
        if diff:
            changed.append(before["image"])
    if len(changed) != len(ASSETS):
        raise RuntimeError("Expected exactly five image-only scene substitutions.")
    if (SOURCE / "voice.wav").read_bytes() != (TARGET / "voice.wav").read_bytes():
        raise RuntimeError("Approved narration copy is not byte-identical.")
    print("PASS: separate repair folder prepared; original WAV byte-identical; only five copied scene image paths changed.")

if __name__ == "__main__":
    main()
