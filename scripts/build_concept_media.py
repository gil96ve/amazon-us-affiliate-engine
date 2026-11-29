#!/usr/bin/env python3
"""Render local concept-draft PNG/MP4 creatives for every mapped batch item.

No product photo, no invented product appearance, no price, no external call.
Text stays inside a safe margin. Final ads still require operator-supplied pixels.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / "data" / "batch_map.json"
PRODUCTS = ROOT / "data" / "products.json"
ASSETS = ROOT / "data" / "content_assets.json"
MEDIA = ROOT / "docs" / "media"
CTA = "Check Latest Price on Amazon"
DISCLOSURE = "As an Amazon Associate I earn from qualifying purchases."
W, H = 1280, 720
MARGIN = 64
FONT_REG = Path(r"C:\Windows\Fonts\segoeui.ttf")
FONT_BOLD = Path(r"C:\Windows\Fonts\segoeuib.ttf")


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_BOLD if bold else FONT_REG
    if path.exists():
        return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def wrap(text: str, fnt, draw: ImageDraw.ImageDraw, max_width: int, max_lines: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
            if len(lines) == max_lines:
                break
    if current and len(lines) < max_lines:
        lines.append(current)
    if len(lines) == max_lines and len(" ".join(lines)) < len(text):
        last = lines[-1]
        while last and draw.textlength(last + "...", font=fnt) > max_width:
            last = last[:-1]
        lines[-1] = last.rstrip() + "..."
    return lines


def gradient(seed: int, variant: int) -> Image.Image:
    img = Image.new("RGB", (W, H))
    px = img.load()
    base = (12 + (seed % 8), 18 + (seed % 10), 27 + (seed % 14))
    shift = 18 + variant * 7
    for y in range(H):
        t = y / H
        for x in range(W):
            u = x / W
            glow = shift * math.exp(-((u - 0.78) ** 2 + (t - 0.32) ** 2) * 5.0)
            px[x, y] = (
                min(255, int(base[0] + t * 8 + glow * 0.25)),
                min(255, int(base[1] + t * 10 + glow * 0.45)),
                min(255, int(base[2] + t * 14 + glow * 0.75)),
            )
    return img


def render_image(slug: str, headline: str, hook: str, batch: int, variant: int, out: Path) -> None:
    seed = sum(ord(c) for c in slug)
    img = gradient(seed, variant)
    d = ImageDraw.Draw(img, "RGBA")

    # Reserved product area: an outlined placeholder, never a fabricated product.
    d.rounded_rectangle((804, 108, 1204, 492), radius=28,
                        outline=(150, 180, 220, 70), width=3)
    d.line((856, 444, 1152, 444), fill=(150, 180, 220, 45), width=2)

    top = font(19, True)
    d.text((MARGIN, 52), f"BATCH {batch}  /  CONCEPT DRAFT", font=top,
           fill=(168, 198, 232, 255))

    hfont = font(50, True)
    hlines = wrap(headline, hfont, d, 690, 3)
    y = 116
    for line in hlines:
        d.text((MARGIN, y), line, font=hfont, fill=(242, 247, 252, 255))
        y += 60

    ifont = font(28)
    ilines = wrap(hook, ifont, d, 690, 2)
    y += 22
    for line in ilines:
        d.text((MARGIN, y), line, font=ifont, fill=(190, 208, 228, 255))
        y += 38

    d.rounded_rectangle((MARGIN, 506, 1220, 574), radius=14,
                        fill=(36, 68, 104, 235))
    cfont = font(30, True)
    cw = d.textlength(CTA, font=cfont)
    d.text(((W - cw) / 2, 521), CTA, font=cfont, fill=(245, 250, 255, 255))

    dfont = font(17)
    dw = d.textlength(DISCLOSURE, font=dfont)
    d.text(((W - dw) / 2, 592), DISCLOSURE, font=dfont, fill=(173, 190, 210, 255))

    nfont = font(16)
    note = "Operator product photo required before final ad."
    nw = d.textlength(note, font=nfont)
    d.text(((W - nw) / 2, 628), note, font=nfont, fill=(130, 150, 174, 255))

    img.save(out, format="PNG", optimize=True)
    with Image.open(out) as check:
        if check.info:
            raise SystemExit(f"METADATA_NOT_EMPTY {out}")


def render_clip(image: Path, clip: Path, direction: int) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("ERROR: ffmpeg no disponible en PATH")
    z = (f"min(zoom+0.0007,1.06)" if direction > 0 else "max(zoom-0.0007,1.0)")
    cmd = [
        ffmpeg, "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30",
        "-i", str(image),
        "-vf", f"scale=1280:720,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=150:s=1280x720:fps=30",
        "-frames:v", "150", "-c:v", "libx264", "-preset", "veryfast",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", str(clip),
    ]
    subprocess.run(cmd, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only-batch", type=int, help="Render only one batch")
    args = parser.parse_args()
    mapping = json.loads(MAP.read_text(encoding="utf-8"))
    products = json.loads(PRODUCTS.read_text(encoding="utf-8"))["records"]
    assets = json.loads(ASSETS.read_text(encoding="utf-8"))["records"]
    asset_by_run = {a["run_id"]: a for a in assets}

    manifest = {"schema_version": "1.0", "renderer": "concept-draft-v2", "items": []}
    for asin, info in mapping["items"].items():
        batch = int(info["batch"])
        if args.only_batch and batch != args.only_batch:
            continue
        slug = info["slug"]
        product = next((p for p in products if p.get("product", {}).get("asin") == asin), None)
        if product is None:
            continue
        asset = asset_by_run.get(product["run_id"])
        if asset is None:
            continue
        headline = info["headline"]
        hook = asset["hooks"][0]
        folder = MEDIA / slug
        folder.mkdir(parents=True, exist_ok=True)
        image1, image2 = folder / "image-1.png", folder / "image-2.png"
        clip1, clip2 = folder / "clip-1.mp4", folder / "clip-2.mp4"
        render_image(slug, headline, hook, batch, 0, image1)
        render_image(slug, headline, asset["hooks"][1], batch, 1, image2)
        render_clip(image1, clip1, 1)
        render_clip(image2, clip2, -1)
        asset["generated_media"] = {
            "type": "local_concept_draft_v2",
            "images": [f"media/{slug}/image-1.png", f"media/{slug}/image-2.png"],
            "video_clips": [f"media/{slug}/clip-1.mp4", f"media/{slug}/clip-2.mp4"],
            "status": "DRAFT",
            "note": "Operator product photo with declared rights required for final ad.",
        }
        manifest["items"].append({
            "asin": asin, "slug": slug, "batch": batch,
            "image_sha256": [sha(image1), sha(image2)],
            "metadata_clean": True,
        })
        print(f"[{batch}] {slug} OK")

    ASSETS.write_text(json.dumps({"schema_version": "1.0", "records": assets}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "data" / "concept_media_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "rendered": len(manifest["items"])}, indent=2))


if __name__ == "__main__":
    main()
