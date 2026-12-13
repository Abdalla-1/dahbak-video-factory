#!/usr/bin/env python3
"""Prepare six vertical, product-only photographs of gold bullion and coins for Dahbak."""
from pathlib import Path
from io import BytesIO
from urllib.request import Request, urlopen
from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "content/shorts/karat-24-vs-21/images"
W, H = 1080, 1920

# Every source is explicitly a photograph of bullion bars or gold coins.
# No jewelry, watches, people, hands, faces, bodies, or worn products.
SOURCES = [
    ("photo-1633484188069-3289e175e52e", "Scottsdale Mint", "https://unsplash.com/photos/a-bunch-of-gold-bars-sitting-on-top-of-a-table-snIOqeWlQGU", "https://images.unsplash.com/photo-1633484188069-3289e175e52e?auto=format&fit=crop&fm=jpg&q=90&w=2400"),
    ("photo-1610375461246-83df859d849d", "Jingming Pan", "https://unsplash.com/photos/stacked-gold-bullion-bars-iYsrkq5qq0Q", "https://images.unsplash.com/photo-1610375461246-83df859d849d?auto=format&fit=crop&fm=jpg&q=90&w=2400"),
    ("photo-1644826643550-13900a3c1c2d", "Traxer", "https://unsplash.com/photos/a-close-up-of-a-pile-of-gold-coins-DTscjFobC1w", "https://images.unsplash.com/photo-1644826643550-13900a3c1c2d?auto=format&fit=crop&fm=jpg&q=90&w=2400"),
    ("photo-1624365168898-1f7189831f41", "Zlaťáky.cz", "https://unsplash.com/photos/gold-and-silver-round-coins-S6cWf7TIk9U", "https://images.unsplash.com/photo-1624365168898-1f7189831f41?auto=format&fit=crop&fm=jpg&q=90&w=2400"),
]
# Six scenes, alternating bullion and coin photography with varied crops.
SCENE_SOURCES = [0, 2, 1, 3, 0, 2]
CROP_CENTERS = [0.50, 0.42, 0.60, 0.50, 0.38, 0.56]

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
        center = int(im.width * CROP_CENTERS[scene_index])
        left = max(0, min(im.width - new_w, center - new_w // 2))
        im = im.crop((left, 0, left + new_w, im.height))
    else:
        new_h = int(im.width / target)
        top = max(0, (im.height - new_h) // 2)
        im = im.crop((0, top, im.width, top + new_h))
    im = im.resize((W, H), Image.Resampling.LANCZOS)
    im = ImageEnhance.Color(im).enhance(1.05)
    im = ImageEnhance.Contrast(im).enhance(1.05)
    # Subtle lower gradient for readable captions; photograph remains the background.
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = overlay.load()
    for y in range(int(H * 0.60), H):
        alpha = int(135 * ((y - H * 0.60) / (H * 0.40)) ** 1.5)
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
        print(f"Prepared scene_{i+1:02}.png from {SOURCES[source_index][0]} ({SOURCES[source_index][1]})")
    lines = [
        "# Photo sources and licenses", "",
        "All six scenes use photographs of gold bullion bars or gold coins only. No people, hands, faces, bodies, jewelry, watches, or worn products are used. Photos are from Unsplash and are used under the Unsplash License. The coin photo by Zlaťáky.cz requests credit to zlataky.cz when possible.", ""
    ]
    for i, source_index in enumerate(SCENE_SOURCES, 1):
        photo_id, photographer, page, _ = SOURCES[source_index]
        lines.append(f"- scene_{i:02}.png — {photographer}; [{page}]({page}); source asset {photo_id}.")
    (OUT / "SOURCES.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Prepared six bullion-and-coin-only photographic scenes.")

if __name__ == "__main__":
    main()
