#!/usr/bin/env python3
"""Build centered hero, accessory and 3D-style runway creatives from one real photo.

Local only. No upload. No invented product. All source pixels come from the
operator-supplied photo declared in data/media_briefs.json.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CTA = "Check Latest Price on Amazon"
DISCLOSURE = "As an Amazon Associate I earn from qualifying purchases."
W, H, FPS, DURATION = 1280, 720, 30, 6
STUDIO_LIGHT = False
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def font(size: int, bold: bool = False):
    try:
        return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)
    except OSError:
        return ImageFont.load_default()


def load_clean(path: Path) -> Image.Image:
    if not path.exists():
        raise FileNotFoundError(f"BLOCKED: MISSING_PHOTO_ASSET {path}")
    image = Image.open(path).convert("RGB")
    return image.copy()


def parse_bbox(text: str) -> tuple[int, int, int, int]:
    vals = tuple(int(v) for v in text.split(","))
    if len(vals) != 4 or not (0 <= vals[0] < vals[2] <= 1000 and 0 <= vals[1] < vals[3] <= 1000):
        raise ValueError("Invalid normalized bbox")
    return vals


def pixel_bbox(image: Image.Image, bbox: tuple[int, int, int, int], pad: float = 0.08) -> tuple[int, int, int, int]:
    x1, y1, x2, y2 = bbox
    px1, py1 = x1 * image.width / 1000, y1 * image.height / 1000
    px2, py2 = x2 * image.width / 1000, y2 * image.height / 1000
    dx, dy = (px2 - px1) * pad, (py2 - py1) * pad
    return (
        max(0, int(px1 - dx)), max(0, int(py1 - dy)),
        min(image.width, int(px2 + dx)), min(image.height, int(py2 + dy)),
    )


def crop_pad(image: Image.Image, bbox: tuple[int, int, int, int], pad: float = 0.08) -> Image.Image:
    return image.crop(pixel_bbox(image, bbox, pad=pad))


def gradient(top=None, bottom=None) -> Image.Image:
    if top is None:
        top = (216, 221, 228) if STUDIO_LIGHT else (62, 68, 76)
    if bottom is None:
        bottom = (168, 175, 184) if STUDIO_LIGHT else (26, 29, 34)
    arr = np.zeros((H, W, 3), dtype=np.uint8)
    for y in range(H):
        t = y / (H - 1)
        arr[y, :, :] = [int(top[c] * (1 - t) + bottom[c] * t) for c in range(3)]
    return Image.fromarray(arr, "RGB")


def scrim(image: Image.Image) -> Image.Image:
    if STUDIO_LIGHT:
        return image
    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    y0 = int(H * 0.78)
    for i in range(H - y0):
        alpha = int(140 * i / max(1, H - y0 - 1))
        d.line([(0, y0 + i), (W, y0 + i)], fill=(0, 0, 0, alpha))
    return Image.alpha_composite(image.convert("RGBA"), overlay).convert("RGB")


def fit_cover(image: Image.Image, size=(W, H)) -> Image.Image:
    iw, ih = image.size
    sw, sh = size
    scale = max(sw / iw, sh / ih)
    resized = image.resize((int(iw * scale) + 1, int(ih * scale) + 1), Image.Resampling.LANCZOS)
    left = (resized.width - sw) // 2
    top = (resized.height - sh) // 2
    return resized.crop((left, top, left + sw, top + sh))


def fit_width(image: Image.Image, target_w: int) -> Image.Image:
    scale = target_w / image.width
    return image.resize((target_w, max(1, int(image.height * scale))), Image.Resampling.LANCZOS)


def fit_contain(image: Image.Image, size=(W, H)) -> Image.Image:
    """Fit the entire source crop inside the frame without cutting any edge."""
    sw, sh = size
    scale = min(sw / image.width, sh / image.height)
    resized = image.resize(
        (max(1, int(image.width * scale)), max(1, int(image.height * scale))),
        Image.Resampling.LANCZOS,
    )
    canvas = gradient()
    canvas.paste(resized, ((sw - resized.width) // 2, (sh - resized.height) // 2))
    return canvas


def add_text(image: Image.Image, caption: str) -> Image.Image:
    image = scrim(image)
    d = ImageDraw.Draw(image)
    if STUDIO_LIGHT:
        d.text((56, 44), caption, font=font(46, True), fill=(24, 27, 32))
        d.text((56, H - 92), CTA, font=font(34, True), fill=(18, 22, 28))
        d.text((56, H - 44), DISCLOSURE, font=font(20), fill=(64, 70, 78))
    else:
        d.text((56, 44), caption, font=font(46, True), fill=(250, 250, 250))
        d.text((56, H - 92), CTA, font=font(34, True), fill=(255, 255, 255))
        d.text((56, H - 44), DISCLOSURE, font=font(20), fill=(215, 218, 222))
    return image


def compose_hero(source: Image.Image, bbox: tuple[int, int, int, int], caption: str) -> Image.Image:
    bg = gradient()
    product = fit_width(crop_pad(source, bbox), int(W * 0.74))
    x = (W - product.width) // 2
    y = int(H * 0.42) - product.height // 2
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse((x + 40, y + product.height - 10, x + product.width - 40, y + product.height + 42), fill=(0, 0, 0, 130))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    bg = Image.alpha_composite(bg.convert("RGBA"), shadow).convert("RGB")
    bg.paste(product, (x, max(10, y)))
    return add_text(bg, caption)


def compose_accessories(source: Image.Image, bbox: tuple[int, int, int, int], caption: str) -> Image.Image:
    # The operator rejected the previous cover crop because accessories were cut.
    # Contain guarantees every edge of the union crop stays inside the frame.
    return add_text(fit_contain(crop_pad(source, bbox, pad=0.03)), caption)


def soft_cutout(image: Image.Image) -> Image.Image:
    arr = np.asarray(image.convert("RGBA")).copy()
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    dist = np.sqrt(((xx - (w - 1) / 2) / (w / 2)) ** 2 + ((yy - (h - 1) / 2) / (h / 2)) ** 2)
    alpha = np.clip((1.08 - dist) * 3.2, 0, 1) * 255
    arr[:, :, 3] = alpha.astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def runway_video(source: Image.Image, bbox: tuple[int, int, int, int], caption: str, out: Path, tmp: Path) -> None:
    cut = soft_cutout(crop_pad(source, bbox))
    for idx in range(FPS * DURATION):
        t = idx / (FPS * DURATION - 1)
        if STUDIO_LIGHT:
            frame = gradient((214 + int(12 * t), 220, 228), (168, 175, 184)).convert("RGBA")
        else:
            frame = gradient((72 + int(18 * t), 78, 86), (30, 34, 40)).convert("RGBA")
        cx = int(W * (-0.10 + 0.60 * (1 - (1 - t) ** 3)))
        cy = int(H * 0.44 + int(8 * math.sin(t * math.pi * 2)))
        spot = Image.new("RGBA", frame.size, (0, 0, 0, 0))
        sd0 = ImageDraw.Draw(spot)
        sd0.ellipse((cx - 250, cy - 210, cx + 250, cy + 210), fill=(255, 248, 232, 52))
        frame = Image.alpha_composite(frame, spot.filter(ImageFilter.GaussianBlur(76)))
        scale = 0.72 + 0.30 * t
        eased = math.sin(t * math.pi) * 3.5
        layer = cut.resize((int(cut.width * scale), int(cut.height * scale)), Image.Resampling.LANCZOS)
        layer = layer.rotate(eased, expand=True, resample=Image.Resampling.BICUBIC)
        px = cx - layer.width // 2
        py = cy - layer.height // 2
        shadow = Image.new("RGBA", frame.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow)
        sd.ellipse((px + 30, py + layer.height - 12, px + layer.width - 30, py + layer.height + 34), fill=(0, 0, 0, 140))
        frame = Image.alpha_composite(frame, shadow.filter(ImageFilter.GaussianBlur(16)))
        frame.alpha_composite(layer, (px, py))
        add_text(frame.convert("RGB"), caption).save(tmp / f"frame_{idx:04d}.png")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
        "-i", str(tmp / "frame_%04d.png"), "-c:v", "libx264", "-crf", "23",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out),
    ], check=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--asin", required=True)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--source", default="assets/products/B015TKUPIC.jpg")
    ap.add_argument("--out-dir", default="docs/media/noco-boost-gb40")
    ap.add_argument("--product-bbox", default="53,189,442,350")
    ap.add_argument("--combo-bbox", default="53,189,957,945", help="Union crop: product plus all accessories, normalized 0-1000")
    ap.add_argument("--hero-caption", default="One box for two failures")
    ap.add_argument("--accessory-caption", default="Unit, clamps, cable and pouch")
    ap.add_argument("--runway-caption", default="Ready when the battery is not")
    ap.add_argument("--brief-out", default="data/runway_media_briefs.json")
    ap.add_argument("--light", action="store_true", help="Use a bright studio background with dark text")
    args = ap.parse_args()

    global STUDIO_LIGHT
    STUDIO_LIGHT = args.light

    source = Path(args.source)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    briefs_path = Path("data/media_briefs.json")
    brief_doc = json.loads(briefs_path.read_text(encoding="utf-8"))
    record = next((r for r in brief_doc.get("records", []) if r.get("asin") == args.asin), None)
    if not record or record.get("source_rights") not in ("operator_owned", "licensed", "creators_api", "pa_api"):
        print(json.dumps({"status": "BLOCKED", "warnings": ["BLOCKED: MISSING_RIGHTS_DECLARATION"]}))
        return 2

    source_img = load_clean(source)
    product_bbox = parse_bbox(args.product_bbox)
    combo_bbox = parse_bbox(args.combo_bbox)

    hero = compose_hero(source_img, product_bbox, args.hero_caption)
    acc = compose_accessories(source_img, combo_bbox, args.accessory_caption)
    hero_path = out_dir / "image-1.png"
    acc_path = out_dir / "image-2.png"
    hero.save(hero_path, format="PNG", pnginfo=None)
    acc.save(acc_path, format="PNG", pnginfo=None)

    clip_path = out_dir / "clip-3.mp4"
    with tempfile.TemporaryDirectory(prefix="runway-") as td:
        runway_video(source_img, product_bbox, args.runway_caption, clip_path, Path(td))

    brief = {
        "schema_version": "1.0",
        "created_at": now(),
        "producer": "05_SKILL_RUNWAY_PRODUCT_DIRECTOR",
        "asin": args.asin,
        "slug": args.slug,
        "source_rights": record["source_rights"],
        "source_photo": str(source),
        "source_sha256": sha(source),
        "method": "operator photo only; vision-derived bbox; 2.5D runway from real pixels",
        "light_mode": "bright_studio" if STUDIO_LIGHT else "dark_studio",
        "bbox_norm": {"product": list(product_bbox), "product_and_accessories": list(combo_bbox)},
        "outputs": [
            {"id": "image-1", "type": "hero_centered", "path": str(hero_path), "sha256": sha(hero_path)},
            {"id": "image-2", "type": "product_with_accessories", "path": str(acc_path), "sha256": sha(acc_path)},
            {"id": "clip-3", "type": "runway_25d", "path": str(clip_path), "sha256": sha(clip_path)},
        ],
        "compliance": {"cta": CTA, "disclosure": DISCLOSURE, "no_static_price": True},
        "metadata_policy": {"strip_exif": True, "strip_xmp": True, "strip_icc": True},
        "warnings": [],
    }
    out = Path(args.brief_out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(brief, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "OK", "outputs": [o["path"] for o in brief["outputs"]], "brief": str(out)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
