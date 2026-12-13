#!/usr/bin/env python3
"""Prepare real gold-product photographs for Dahbak. No people or body-worn jewelry."""
from pathlib import Path
from io import BytesIO
from urllib.request import Request, urlopen
from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "content/shorts/karat-24-vs-21/images"
W, H = 1080, 1920

# Product-only still-life photographs: bullion and jewelry laid out as products.
# No models, faces, women, bodies, hands, or worn jewelry are used.
SOURCES = [
    ("photo-1633484188069-3289e175e52e", "Scottsdale Mint", "https://unsplash.com/photos/a-bunch-of-gold-bars-sitting-on-top-of-a-table-snIOqeWlQGU", "https://images.unsplash.com/photo-1633484188069-3289e175e52e?auto=format&fit=crop&fm=jpg&q=88&w=2400"),
    ("photo-1610375461246-83df859d849d", "Jingming Pan", "https://unsplash.com/photos/stacked-gold-bullion-bars-iYsrkq5qq0Q", "https://images.unsplash.com/photo-1610375461246-83df859d849d?auto=format&fit=crop&fm=jpg&q=88&w=2400"),
    ("photo-1677104463813-39232df3e298", "Focal Insight Photography", "https://unsplash.com/photos/a-close-up-of-a-gold-chain-with-rings-on-it-_7CfuX0S92o", "https://images.unsplash.com/photo-1677104463813-39232df3e298?auto=format&fit=crop&fm=jpg&q=88&w=2400"),
    ("photo-1727404602610-a62b430e285c", "Manish Thatte", "https://unsplash.com/photos/a-collection-of-jewelry-including-bracelets-and-rings-eW4f9QBxT8k", "https://images.unsplash.com/photo-1727404602610-a62b430e285c?auto=format&fit=crop&fm=jpg&q=88&w=2400"),
]
SCENE_SOURCES = [0, 1, 0, 2, 3, 1]

def download(url):
    req = Request(url, headers={"User-Agent": "DahbakVideoFactory/1.0"})
    with urlopen(req, timeout=45) as response:
        im = Image.open(BytesIO(response.read())).convert("RGB")
    if im.width < 900 or im.height < 900:
        raise RuntimeError(f"Source image unexpectedly small: {im.size}")
    return im

def crop_vertical(im, scene_index):
    target = W / H
    if im.width / im.height > target:
        new_w = int(im.height * target)
        fractions = [0.50, 0.42, 0.62, 0.50, 0.48, 0.55]
        center = int(im.width * fractions[scene_index])
        left = max(0, min(im.width - new_w, center - new_w // 2))
        im = im.crop((left, 0, left + new_w, im.height))
    else:
        new_h = int(im.width / target)
        top = max(0, (im.height - new_h) // 2)
        im = im.crop((0, top, im.width, top + new_h))
    im = im.resize((W, H), Image.Resampling.LANCZOS)
    im = ImageEnhance.Color(im).enhance(1.06)
    im = ImageEnhance.Contrast(im).enhance(1.04)
    # Caption legibility gradient only; the photograph remains the scene background.
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = overlay.load()
    for y in range(int(H * 0.60), H):
        alpha = int(145 * ((y - H * 0.60) / (H * 0.40)) ** 1.5)
        for x in range(W):
            px[x, y] = (5, 8, 14, alpha)
    return Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB")

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cache = {}
    for i, source_index in enumerate(SCENE_SOURCES):
        if source_index not in cache:
            cache[source_index] = download(SOURCES[source_index][3])
        crop_vertical(cache[source_index].copy(), i).save(OUT / f"scene_{i+1:02}.png", optimize=True)
        print(f"Prepared product-only gold photo scene_{i+1:02}.png from {SOURCES[source_index][0]}")
    lines = [
        "# Photo sources and licenses", "",
        "Product-only still-life photos of gold bullion and jewelry laid out as products. No people, models, faces, bodies, hands, or body-worn jewelry are included. Sources are Unsplash photos used under the Unsplash License.", ""
    ]
    for i, source_index in enumerate(SCENE_SOURCES, 1):
        photo_id, photographer, page, _ = SOURCES[source_index]
        lines.append(f"- scene_{i:02}.png — {photographer}; [{page}]({page}); source asset {photo_id}.")
    (OUT / "SOURCES.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Downloaded six product-only gold photo scenes.")

if __name__ == "__main__":
    main()
