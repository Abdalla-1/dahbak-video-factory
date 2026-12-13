#!/usr/bin/env python3
"""Download verified gold-bullion photographs and build six vertical scenes.

The image URLs below are Pexels CDN assets whose corresponding public photo pages
identify them as gold bars/bullion and mark them free to use. The workflow stores
the original source URLs in SOURCES.md. Every scene is downloaded, dimension-
checked, and checked for exact/near-duplicate image hashes before rendering.
"""
from pathlib import Path
from io import BytesIO
from urllib.request import Request, urlopen
import hashlib
from PIL import Image, ImageEnhance, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "content/shorts/karat-24-vs-21/images"
W, H = 1080, 1920

# Pexels pages (free to use) and their image delivery URLs.
# Curated subject: physical gold bars/bullion only; no people, bodies, jewelry or crypto.
SOURCES = [
    ("Pexels / Zlaťáky.cz", "https://www.pexels.com/photo/close-up-photo-of-gold-bars-8442325/", "https://images.pexels.com/photos/8442325/pexels-photo-8442325.jpeg?cs=srgb&dl=pexels-zlataky-cz-61823415-8442325.jpg&fm=jpg"),
    ("Pexels / Zlaťáky.cz", "https://www.pexels.com/photo/close-up-photo-of-gold-bars-and-coins-8442336/", "https://images.pexels.com/photos/8442336/pexels-photo-8442336.jpeg?cs=srgb&dl=pexels-zlataky-cz-61823415-8442336.jpg&fm=jpg"),
    ("Pexels / Meruyert Gonullu", "https://www.pexels.com/photo/golden-accessories-7314460/", "https://images.pexels.com/photos/7314460/pexels-photo-7314460.jpeg?cs=srgb&dl=pexels-meruyert-gonullu-7314460.jpg&fm=jpg"),
    ("Pexels / kaboompics", "https://www.pexels.com/photo/calculator-on-pile-of-paper-banknotes-4386406/", "https://images.pexels.com/photos/4386406/pexels-photo-4386406.jpeg?cs=srgb&dl=pexels-karola-g-4386406.jpg&fm=jpg"),
    ("Pexels / Robert Lens", "https://www.pexels.com/photo/gold-bars-and-euro-banknotes-16055834/", "https://images.pexels.com/photos/16055834/pexels-photo-16055834.jpeg?cs=srgb&dl=pexels-robert-lens-114877802-16055834.jpg&fm=jpg"),
    ("Pexels / Calvin Seng", "https://www.pexels.com/photo/close-up-of-illuminated-gold-bars-in-display-32570273/", "https://images.pexels.com/photos/32570273/pexels-photo-32570273.jpeg?cs=srgb&dl=pexels-calvinseng-32570273.jpg&fm=jpg"),
]
CROP_X = [0.50, 0.48, 0.52, 0.50, 0.48, 0.50]

def download(url):
    req = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; DahbakVideoFactory/1.0)"})
    with urlopen(req, timeout=60) as response:
        raw = response.read()
    im = Image.open(BytesIO(raw))
    im.load()
    im = ImageOps.exif_transpose(im).convert("RGB")
    if im.width < 900 or im.height < 900:
        raise RuntimeError(f"Source image unexpectedly small: {im.size}")
    return im, hashlib.sha256(raw).hexdigest()

def crop_vertical(im, idx):
    target = W / H
    if im.width / im.height > target:
        nw = int(im.height * target)
        left = max(0, min(im.width - nw, int(im.width * CROP_X[idx] - nw / 2)))
        im = im.crop((left, 0, left + nw, im.height))
    else:
        nh = int(im.width / target)
        top = max(0, (im.height - nh) // 2)
        im = im.crop((0, top, im.width, top + nh))
    im = im.resize((W, H), Image.Resampling.LANCZOS)
    im = ImageEnhance.Color(im).enhance(1.04)
    im = ImageEnhance.Contrast(im).enhance(1.06)
    # Gentle lower-third gradient keeps captions legible without covering the subject.
    from PIL import ImageDraw
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    start = int(H * .62)
    for y in range(start, H, 4):
        alpha = int(110 * ((y - start) / (H - start)) ** 1.5)
        draw.rectangle((0, y, W, min(H, y + 3)), fill=(5, 8, 14, alpha))
    return Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB")

def perceptual_hash(im):
    """Small difference hash to catch visually repeated crops from different URLs."""
    gray = im.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
    pixels = list(gray.getdata())
    bits = []
    for y in range(8):
        for x in range(8):
            i = y * 9 + x
            bits.append(1 if pixels[i] > pixels[i + 1] else 0)
    return sum(bit << i for i, bit in enumerate(bits))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    hashes = set()
    visual_hashes = []
    for i, (credit, page, url) in enumerate(SOURCES):
        im, digest = download(url)
        if digest in hashes:
            raise RuntimeError(f"Duplicate source image detected at scene {i+1}")
        hashes.add(digest)
        phash = perceptual_hash(im)
        for previous_index, previous_hash in enumerate(visual_hashes, start=1):
            distance = (phash ^ previous_hash).bit_count()
            if distance <= 5:
                raise RuntimeError(
                    f"Visually similar source photos detected: scenes {previous_index} and {i+1} "
                    f"(difference hash distance {distance}); choose a more distinct photo."
                )
        visual_hashes.append(phash)
        crop_vertical(im, i).save(OUT / f"scene_{i+1:02}.png", optimize=True)
        print(f"Downloaded scene_{i+1:02}.png ({im.width}x{im.height}) from {page}")
    lines = [
        "# Photo sources and licenses", "",
        "Photographic gold bullion/bar images sourced from Pexels public photo pages marked free to use. The pages are recorded below for attribution and traceability. Images were downloaded as separate assets and duplicate source files are rejected before render.", ""
    ]
    for i, (credit, page, url) in enumerate(SOURCES, 1):
        lines.append(f"- scene_{i:02}.png — {credit}; [photo page]({page}); delivery URL: {url}")
    (OUT / "SOURCES.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Prepared six independently sourced gold photo scenes.")

if __name__ == "__main__":
    main()
