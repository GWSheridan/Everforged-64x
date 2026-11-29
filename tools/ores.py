"""Fit independently generated mineral overlays to the two host-rock families."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter

from packlib import ROOT, TEXTURES, digest, image_from, read_json, write_json


MINERALS = ("coal", "iron", "copper", "gold", "redstone", "lapis", "diamond", "emerald")


def overlay_on_host(ore, host, deep):
    base = host.convert("RGBA")
    mask = ore.getchannel("A")
    blur = mask.filter(ImageFilter.GaussianBlur(0.75)).point(lambda value: round(value * 0.22))
    shade = Image.new("RGBA", host.size, (16, 15, 19))
    shade.putalpha(blur)
    base = Image.alpha_composite(base, shade)
    adjusted = ImageEnhance.Brightness(ore).enhance(0.85 if deep else 0.96)
    adjusted.putalpha(mask)
    return Image.alpha_composite(base, adjusted).convert("RGB")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("overlays", type=Path)
    args = parser.parse_args()
    target = ROOT / "source" / "1.21.1"
    directory = target / "shared" / TEXTURES / "block"
    index_path = target / "asset-records.json"
    records = read_json(index_path)
    hosts = {
        "": image_from((directory / "stone.png").read_bytes()),
        "deepslate_": image_from((directory / "deepslate.png").read_bytes()),
    }
    rejected = []
    for mineral in MINERALS:
        art = args.overlays / f"{mineral}_ore.png"
        generated = image_from(art.read_bytes()).convert("RGBA")
        if generated.width != generated.height:
            rejected.append(f"{mineral}: source canvas is not square")
            continue
        ore = generated.resize((64, 64), Image.Resampling.LANCZOS)
        alpha = ore.getchannel("A")
        visible = alpha.point(lambda value: 255 if value >= 96 else 0)
        coverage = visible.histogram()[-1] / 4096
        box = visible.getbbox()
        if not 0.025 <= coverage <= 0.28 or box is None or min(box[0], box[1], 64 - box[2], 64 - box[3]) < 1:
            rejected.append(f"{mineral}: vein coverage or edge clearance needs refinement ({coverage:.1%} filled)")
            continue
        ore.putalpha(alpha.point(lambda value: value if value >= 12 else 0))
        for prefix, host in hosts.items():
            name = f"{prefix}{mineral}_ore.png"
            output = directory / name
            overlay_on_host(ore, host, deep=bool(prefix)).save(output, optimize=True)
            records[f"{TEXTURES}block/{name}"] = {
                "stage": "under_refinement",
                "source": f"OpenAI ImageGen original {mineral} inclusions on Everforged "
                          f"{'deepslate' if prefix else 'stone'} artwork",
                "sha256": digest(output.read_bytes()),
                "seamless": True,
            }
    write_json(index_path, records)
    for issue in rejected:
        print(issue)


if __name__ == "__main__":
    main()
