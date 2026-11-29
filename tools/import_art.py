"""Convert reviewed square ImageGen source artwork to a single pack texture."""

from __future__ import annotations

import argparse
import math
from pathlib import Path

from PIL import Image, ImageOps

from packlib import image_from


def stitch_edges(image, axes, band=6):
    pixels = image.load()
    edge = image.width
    for axis in axes:
        for offset in range(band):
            blend = 0.43 * (1 + math.cos(math.pi * offset / band)) / 2
            for across in range(edge):
                first = (offset, across) if axis == "x" else (across, offset)
                last = (edge - 1 - offset, across) if axis == "x" else (across, edge - 1 - offset)
                left, right = pixels[first], pixels[last]
                pixels[first] = tuple(round(a + blend * (b - a)) for a, b in zip(left, right))
                pixels[last] = tuple(round(b + blend * (a - b)) for a, b in zip(left, right))
    return image


def convert(source, kind, axes=""):
    image = image_from(source.read_bytes())
    if image.width != image.height:
        raise ValueError(f"{source} must be cropped to a square before importing")
    rgba = image.convert("RGBA")
    alpha = rgba.getchannel("A")
    if kind in ("sprite", "plant"):
        threshold = 96 if kind == "plant" else 64
        box = alpha.point(lambda value: 255 if value >= threshold else 0).getbbox()
        if box is None or alpha.getextrema()[0] == 255:
            raise ValueError(f"{source} needs a visible subject and real transparency")
        bounded = rgba.crop(box)
        if kind == "plant":
            bounded.putalpha(bounded.getchannel("A").point(lambda value: value if value >= 40 else 0))
            bounded.thumbnail((56, 60), Image.Resampling.LANCZOS)
        else:
            bounded.thumbnail((54, 54), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", (64, 64))
        top = 64 - bounded.height if kind == "plant" else (64 - bounded.height) // 2
        canvas.paste(bounded, ((64 - bounded.width) // 2, top))
        return canvas
    if kind == "cutout":
        if alpha.getextrema() != (0, 255):
            raise ValueError(f"{source} requires opaque material and real transparent holes")
        resized = rgba.resize((64, 64), Image.Resampling.LANCZOS)
        mask = resized.getchannel("A").point(lambda value: 255 if value >= 128 else 0)
        result = ImageOps.grayscale(resized).convert("RGBA")
        result.putalpha(mask)
        return result
    if alpha.getextrema() != (255, 255):
        raise ValueError(f"{source} requires a fully opaque tile")
    size = 128 if kind == "icon" else 64
    return stitch_edges(rgba.convert("RGB").resize((size, size), Image.Resampling.LANCZOS), axes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--kind", choices=("tile", "sprite", "plant", "cutout", "icon"), default="tile")
    parser.add_argument("--stitch", choices=("", "x", "y", "xy"), default="")
    args = parser.parse_args()
    if args.destination.exists():
        parser.error(f"{args.destination} already exists")
    if args.stitch and args.kind != "tile":
        parser.error("edge stitching is intended for opaque tiles")
    image = convert(args.source, args.kind, args.stitch)
    args.destination.parent.mkdir(parents=True, exist_ok=True)
    image.save(args.destination, optimize=True)


if __name__ == "__main__":
    main()
