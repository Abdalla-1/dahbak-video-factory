#!/usr/bin/env python3
"""Prepare six distinct, photo-based gold bullion scenes for Dahbak."""
from pathlib import Path
from io import BytesIO
from urllib.request import Request, urlopen
from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "content/shorts/karat-24-vs-21/images"
W, H = 1080, 1920

# Distinct Unsplash photographs of physical gold bullion.
# No crypto tokens, jewelry, watches, people, hands, faces, or bodies.
# All listed pages identify the images as free under the Unsplash License.
SOURCES = [
    ("photo-1718752773283-de1f92513671", "Scottsdale Mint", "https://unsplash.com/photos/a-pile-of-gold-bars-sitting-on-top-of-a-table--6BtUqTvWiE", "https://images.unsplash.com/photo-1718752773283-de1f92513671?auto=format&fit=crop&fm=jpg&q=90&w=3000"),
    ("photo-1643656351789-c47833ecf0cc", "Scottsdale Mint", "https://unsplash.com/photos/a-gold-bar-sitting-on-top-of-a-piece-of-paper-LyaBFrZod7A", "https://images.unsplash.com/photo-1643656351789-c47833ecf0cc?auto=format&fit=crop&fm=jpg&q=90&w=3000"),
    ("photo-1718752773216-8c6731ea35ac", "Scottsdale Mint", "https://unsplash.com/photos/a-close-up-of-some-gold-bars-on-a-table-QxHfNyWy1Xo", "https://images.unsplash.com/photo-1718752773216-8c6731ea35ac?auto=format&fit=crop&fm=jpg&q=90&w=3000"),
    ("photo-1643656350783-e8e90d1e529e", "Scottsdale Mint", "https://unsplash.com/photos/a-stack-of-gold-bars-sitting-on-top-of-each-other-dvdAdJxxvv0", "https://images.unsplash.com/photo-1643656350783-e8e90d1e529e?auto=format&fit=crop&fm=jpg&q=90&w=3000"),
    ("photo-1718752773168-a44aa1601ddd", "Scottsdale Mint", "https://unsplash.com/photos/three-gold-bars-stacked-on-top-of-each-other-ktXmcyqYx54", "https://images.unsplash.com/photo-1718752773168-a44aa1601ddd?auto=format&fit=crop&fm=jpg&q=90&w=3000"),
    ("photo-1643656350988-a39ad266a178", "Scottsdale Mint", "https://unsplash.com/photos/a-stack-of-gold-bars-sitting-on-top-of-a-wooden-table-2jjc94apOCY", "https://images.unsplash.com/photo-1643656350988-a39ad266a178?auto=format&fit=crop&fm=jpg&q=90&w=3000"),
]
SCENE_SOURCES = [0, 1, 2, 3, 4, 5]
CROP_CENTERS = [0.50, 0.42, 0.58, 0.50, 0.38, 0.62]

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
    im = ImageEnhance.Color(im).enhance(1.04)
    im = ImageEnhance.Contrast(im).enhance(1.06)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = overlay.load()
    for y in range(int(H * 0.60), H):
        alpha = int(135 * ((y - H * 0.60) / (H * 0.40)) ** 1.5)
        for x in range(W):
            px[x, y] = (5, 8, 14, alpha)
    return Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB")

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for i, source_index in enumerate(SCENE_SOURCES):
        source = SOURCES[source_index]
        im = download(source[3])
        crop_vertical(im, i).save(OUT / f"scene_{i+1:02}.png", optimize=True)
        print(f"Prepared scene_{i+1:02}.png from {source[0]} ({source[1]})")
    lines = [
        "# Photo sources and licenses", "",
        "Six distinct photographs of physical gold bullion bars, sourced from Unsplash and identified on their pages as free under the Unsplash License. No cryptocurrency imagery, jewelry, watches, people, hands, faces, or bodies are used.", ""
    ]
    for i, source_index in enumerate(SCENE_SOURCES, 1):
        photo_id, photographer, page, _ = SOURCES[source_index]
        lines.append(f"- scene_{i:02}.png — {photographer}; [{page}]({page}); source asset {photo_id}.")
    (OUT / "SOURCES.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Prepared six distinct gold-bullion photographic scenes.")

if __name__ == "__main__":
    main()
