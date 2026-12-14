#!/usr/bin/env python3
"""Download verified gold-bullion photographs and build twelve vertical scenes.

The image URLs below are Pexels CDN assets whose corresponding public photo pages
identify them as gold bars/bullion and mark them free to use. The workflow stores
the original source URLs in SOURCES.md. Every scene is downloaded, dimension-
checked, and checked for exact/near-duplicate image hashes before rendering.
"""
from pathlib import Path
from io import BytesIO
from urllib.request import Request, urlopen
import hashlib
from PIL import Image, ImageEnhance, ImageOps, ImageStat

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "content/shorts/karat-24-vs-21/images"
W, H = 1080, 1920

# Pexels pages (free to use) and their image delivery URLs.
# Curated subjects: bullion bars and gold coins; no people, bodies or crypto.
SOURCES = [
    ("BullionVault (CC BY 4.0)", "https://www.bullionvault.com/gold-guide/gold-bar-images", "https://www.bullionvault.com/gold-guide/sites/media-cms-en/files/gold-wholesale-bars-pallet-3890x2350.jpg"),
    ("BullionVault (CC BY 4.0)", "https://www.bullionvault.com/gold-guide/gold-bar-images", "https://www.bullionvault.com/gold-guide/sites/media-cms-en/files/1-gold-bar-2014-9999-4924x2452.jpg"),
    ("BullionVault (CC BY 4.0)", "https://www.bullionvault.com/gold-guide/gold-bar-images", "https://www.bullionvault.com/gold-guide/sites/media-cms-en/files/10-gold-1kg-bars-johnson-matthey-2400x1534.jpg"),
    ("BullionVault (CC BY 4.0)", "https://www.bullionvault.com/gold-guide/gold-bar-images", "https://www.bullionvault.com/gold-guide/sites/media-cms-en/files/gold-bar-coins-2697x2013.jpg"),
    ("BullionVault (CC BY 4.0)", "https://www.bullionvault.com/gold-guide/gold-bar-images", "https://www.bullionvault.com/gold-guide/sites/media-cms-en/files/4-metalor-gold-bars-2000x1500.jpg"),
    ("BullionVault (CC BY 4.0)", "https://www.bullionvault.com/gold-guide/gold-bar-images", "https://www.bullionvault.com/gold-guide/sites/media-cms-en/files/4-gold-assorted-bars-2000x1500.jpg"),
    ("Pexels / Zlaťáky.cz (Pexels License)", "https://www.pexels.com/photo/close-up-photo-of-gold-bars-and-coins-8442336/", "https://images.pexels.com/photos/8442336/pexels-photo-8442336.jpeg"),
    ("Pexels / Zlaťáky.cz (Pexels License)", "https://www.pexels.com/photo/close-up-photo-of-gold-bars-8442325/", "https://images.pexels.com/photos/8442325/pexels-photo-8442325.jpeg"),
    ("Pexels / Zlaťáky.cz (Pexels License)", "https://www.pexels.com/photo/close-up-shot-of-gold-bars-and-coins-8442334/", "https://images.pexels.com/photos/8442334/pexels-photo-8442334.jpeg"),
    ("Pexels / Zlaťáky.cz (Pexels License)", "https://www.pexels.com/photo/gold-coins-and-bars-on-black-background-8442322/", "https://images.pexels.com/photos/8442322/pexels-photo-8442322.jpeg"),
    ("Pexels / Zlaťáky.cz (Pexels License)", "https://www.pexels.com/photo/close-up-photo-of-gold-coins-8442425/", "https://images.pexels.com/photos/8442425/pexels-photo-8442425.jpeg"),
    ("Pexels / Rūdolfs Klintsons (Pexels License)", "https://www.pexels.com/photo/close-up-shot-of-gold-coins-7114267/", "https://images.pexels.com/photos/7114267/pexels-photo-7114267.jpeg"),
]
CROP_X = [0.50, 0.48, 0.52, 0.50, 0.48, 0.50, 0.44, 0.56, 0.38, 0.62, 0.48, 0.54]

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
    # Lift underexposed crops gently; retain highlights and avoid crushing gold detail.
    mean_luma = ImageStat.Stat(im.convert("L")).mean[0]
    # Keep bullion detail visible on dark source photographs after vertical cropping.
    if mean_luma < 65:
        im = ImageEnhance.Brightness(im).enhance(1.58)
    elif mean_luma < 82:
        im = ImageEnhance.Brightness(im).enhance(1.42)
    elif mean_luma < 100:
        im = ImageEnhance.Brightness(im).enhance(1.28)
    elif mean_luma < 122:
        im = ImageEnhance.Brightness(im).enhance(1.16)
    elif mean_luma > 178:
        # Protect engraved bullion detail in over-bright close-ups.
        im = ImageEnhance.Brightness(im).enhance(0.88)
    elif mean_luma > 158:
        im = ImageEnhance.Brightness(im).enhance(0.94)
    im = ImageEnhance.Contrast(im).enhance(1.10)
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
        # Compare the final vertical crops, not only the original landscape
        # photos: two different originals can become near-identical after cropping.
        scene_image = crop_vertical(im, i)
        phash = perceptual_hash(scene_image)
        for previous_index, previous_hash in enumerate(visual_hashes, start=1):
            distance = (phash ^ previous_hash).bit_count()
            if distance <= 8:
                raise RuntimeError(
                    f"Visually similar final crops detected: scenes {previous_index} and {i+1} "
                    f"(difference hash distance {distance}; threshold is 8); choose a more distinct photo/crop."
                )
        visual_hashes.append(phash)
        scene_image.save(OUT / f"scene_{i+1:02}.png", optimize=True)
        print(f"Downloaded scene_{i+1:02}.png ({im.width}x{im.height}) from {page}")
    lines = [
        "# Photo sources and licenses", "",
        "Real gold bullion photographs sourced from BullionVault. BullionVault photos are reused under CC BY 4.0 with attribution; Pexels photos are marked free to use under the Pexels License. Each scene is a distinct photograph; duplicate source files and visually similar crops are rejected before render.", "",
        "Credits and source photo pages are listed per image below.",
        "BullionVault license: https://creativecommons.org/licenses/by/4.0/ ; Pexels license: https://www.pexels.com/license/", ""
    ]
    for i, (credit, page, url) in enumerate(SOURCES, 1):
        lines.append(f"- scene_{i:02}.png — {credit}; [photo page]({page}); delivery URL: {url}")
    (OUT / "SOURCES.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Prepared twelve independently sourced gold photo scenes.")

if __name__ == "__main__":
    main()
