#!/usr/bin/env python3
"""Elimina EXIF/XMP/ICC y miniaturas embebidas de una imagen.

Uso:
    python scripts/strip_metadata.py <entrada> [salida]

Si no se indica salida, se crea `<nombre>-clean.<ext>` junto a la entrada.
La imagen se reconstruye píxel a píxel en un objeto nuevo, de modo que no
se propagan campos de metadata del archivo original.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image


def load_clean(path: Path) -> Image.Image:
    """Devuelve una imagen nueva sin info/EXIF/ICC/XMP heredados."""
    with Image.open(path) as source:
        pixels = source.convert("RGB")
    clean = Image.new("RGB", pixels.size)
    clean.paste(pixels)
    return clean


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print("Uso: python scripts/strip_metadata.py <entrada> [salida]", file=sys.stderr)
        return 2

    source_path = Path(sys.argv[1]).resolve()
    if not source_path.is_file():
        print(f"ERROR: archivo no encontrado: {source_path}", file=sys.stderr)
        return 2

    if len(sys.argv) == 3:
        output_path = Path(sys.argv[2]).resolve()
    else:
        output_path = source_path.with_name(
            f"{source_path.stem}-clean{source_path.suffix.lower()}"
        )

    with Image.open(source_path) as original:
        before = sorted(original.info.keys())
        size = original.size
        original_format = original.format

    clean = load_clean(source_path)
    save_kwargs = {"optimize": True}
    if output_path.suffix.lower() in (".jpg", ".jpeg"):
        save_kwargs["quality"] = 92
        save_kwargs["exif"] = b""
    clean.save(output_path, **save_kwargs)

    with Image.open(output_path) as result:
        after = sorted(result.info.keys())

    print(json.dumps({
        "input": str(source_path),
        "output": str(output_path),
        "source_format": original_format,
        "size": list(size),
        "metadata_before": before,
        "metadata_after": after,
        "bytes": output_path.stat().st_size,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
