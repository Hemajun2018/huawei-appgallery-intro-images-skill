#!/usr/bin/env python3
"""Normalize images for Huawei AppGallery vertical screenshots."""

from __future__ import annotations

import argparse
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


TARGET_WIDTH = 1080
TARGET_HEIGHT = 1920
MAX_BYTES = 5 * 1024 * 1024

try:
    from PIL import Image, ImageColor, ImageOps
except ImportError:  # pragma: no cover - exercised only when Pillow is absent.
    Image = None
    ImageColor = None
    ImageOps = None

RESAMPLE_LANCZOS = getattr(getattr(Image, "Resampling", Image), "LANCZOS", None)


def run_sips(args: list[str]) -> str:
    if shutil.which("sips") is None:
        raise RuntimeError("macOS 'sips' command is required but was not found.")
    proc = subprocess.run(
        ["sips", *args],
        check=True,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    return proc.stdout


def dimensions(path: Path) -> tuple[int, int]:
    if Image is not None:
        with Image.open(path) as image:
            return image.size

    out = run_sips(["-g", "pixelWidth", "-g", "pixelHeight", str(path)])
    width_match = re.search(r"pixelWidth:\s*(\d+)", out)
    height_match = re.search(r"pixelHeight:\s*(\d+)", out)
    if not width_match or not height_match:
        raise RuntimeError(f"Could not read image dimensions for {path}")
    return int(width_match.group(1)), int(height_match.group(1))


def safe_stem(path: Path) -> str:
    stem = re.sub(r"[^A-Za-z0-9]+", "-", path.stem).strip("-").lower()
    return stem[:32] or "image"


def parse_background(value: str) -> tuple[int, int, int]:
    if ImageColor is None:
        raise RuntimeError("Pillow is required to parse background colors.")
    try:
        red, green, blue = ImageColor.getrgb(value)[:3]
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"Invalid color: {value}") from exc
    return int(red), int(green), int(blue)


def normalize_with_pillow(
    src: Path,
    dst: Path,
    width: int,
    height: int,
    fit: str,
    background: str,
) -> None:
    if Image is None or ImageOps is None:
        raise RuntimeError("Pillow is required for cross-platform image normalization.")

    with Image.open(src) as opened:
        image = ImageOps.exif_transpose(opened)
        image.load()

    if fit == "cover":
        output = ImageOps.fit(
            image.convert("RGBA"),
            (width, height),
            method=RESAMPLE_LANCZOS,
            centering=(0.5, 0.5),
        )
        if output.mode == "RGBA":
            canvas = Image.new("RGB", output.size, parse_background(background))
            canvas.paste(output, mask=output.getchannel("A"))
            output = canvas
    else:
        output = Image.new("RGB", (width, height), parse_background(background))
        contained = image.convert("RGBA")
        contained.thumbnail((width, height), RESAMPLE_LANCZOS)
        left = (width - contained.width) // 2
        top = (height - contained.height) // 2
        output.paste(contained, (left, top), contained)

    dst.parent.mkdir(parents=True, exist_ok=True)
    output.save(dst, format="PNG", optimize=True, compress_level=9)


def normalize_with_sips(src: Path, dst: Path, width: int, height: int, fit: str) -> None:
    if fit != "cover":
        raise RuntimeError("The macOS sips fallback only supports --fit cover.")

    if not src.exists():
        raise FileNotFoundError(src)

    target_aspect = width / height
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        png = tmp / "source.png"
        resized = tmp / "resized.png"

        run_sips(["-s", "format", "png", str(src), "--out", str(png)])
        src_w, src_h = dimensions(png)
        source_aspect = src_w / src_h

        if abs(source_aspect - target_aspect) < 0.002:
            new_w = width
            new_h = height
        elif source_aspect > target_aspect:
            new_h = height
            new_w = int(math.ceil(height * source_aspect))
        else:
            new_w = width
            new_h = int(math.ceil(width / source_aspect))

        run_sips(["-z", str(new_h), str(new_w), str(png), "--out", str(resized)])
        dst.parent.mkdir(parents=True, exist_ok=True)
        if new_w == width and new_h == height:
            shutil.copyfile(resized, dst)
        else:
            run_sips(["-c", str(height), str(width), str(resized), "--out", str(dst)])


def normalize(src: Path, dst: Path, width: int, height: int, fit: str, background: str) -> None:
    if not src.exists():
        raise FileNotFoundError(src)

    if Image is not None:
        normalize_with_pillow(src, dst, width, height, fit, background)
    else:
        normalize_with_sips(src, dst, width, height, fit)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("images", nargs="+", type=Path, help="Generated image files to normalize.")
    parser.add_argument("--output-dir", type=Path, default=Path.cwd(), help="Directory for output PNGs.")
    parser.add_argument("--prefix", default="appgallery_intro", help="Output filename prefix.")
    parser.add_argument("--width", type=int, default=TARGET_WIDTH, help="Target width. Default: 1080.")
    parser.add_argument("--height", type=int, default=TARGET_HEIGHT, help="Target height. Default: 1920.")
    parser.add_argument(
        "--fit",
        choices=("cover", "contain"),
        default="cover",
        help="cover fills the frame by center-cropping; contain preserves the whole image with padding.",
    )
    parser.add_argument(
        "--background",
        default="#FFFFFF",
        help="Background color for transparent images or --fit contain. Default: #FFFFFF.",
    )
    parser.add_argument(
        "--max-mb",
        type=float,
        default=MAX_BYTES / 1024 / 1024,
        help="Warning threshold in megabytes. Default: 5.",
    )
    args = parser.parse_args()

    if args.width <= 0 or args.height <= 0:
        parser.error("--width and --height must be positive integers.")
    if args.max_mb <= 0:
        parser.error("--max-mb must be positive.")
    if Image is not None:
        parse_background(args.background)

    max_bytes = int(args.max_mb * 1024 * 1024)
    for index, src in enumerate(args.images, start=1):
        dst = args.output_dir / f"{args.prefix}_{index:02d}_{safe_stem(src)}.png"
        normalize(src, dst, args.width, args.height, args.fit, args.background)
        out_w, out_h = dimensions(dst)
        size = dst.stat().st_size
        status = "OK" if out_w == args.width and out_h == args.height and size <= max_bytes else "CHECK"
        print(f"{status} {dst} {out_w}x{out_h} {size / 1024 / 1024:.2f}MB")

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
