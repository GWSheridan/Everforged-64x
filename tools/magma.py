"""Author the magma animation and LabPBR channels from the approved albedo."""

from __future__ import annotations

import argparse
import math
from pathlib import Path

from PIL import Image, ImageFilter

from import_art import convert
from packlib import ROOT, TEXTURES, digest, json_bytes, read_json, write_json


SIZE = 64
FRAMES = 24
TICKS_PER_FRAME = 2


def mask_level(rgb):
    red, green, blue = rgb
    # Select the lava pigment, including its dim red outer rim. Bright gray
    # facets on the basalt stay rock regardless of their value.
    return min(1, max(0, (red - max(green, blue) - 9) / 78))


def make_sheets(source):
    albedo = convert(source, "tile", "xy")
    mask = Image.new("L", albedo.size)
    pigment = albedo.get_flattened_data()
    mask.putdata([round(255 * mask_level(rgb)) for rgb in pigment])
    # A periodic extension lets the normal and AO calculations cross each
    # sheet's tile boundary without introducing a sharp derivative at the edge.
    wrap = Image.new("L", (SIZE * 3, SIZE * 3))
    for y in range(0, SIZE * 3, SIZE):
        for x in range(0, SIZE * 3, SIZE):
            wrap.paste(mask, (x, y))
    relief = wrap.filter(ImageFilter.GaussianBlur(0.85))
    nearby = wrap.filter(ImageFilter.GaussianBlur(2.2))
    images = {
        "": Image.new("RGB", (SIZE, SIZE * FRAMES)),
        "_n": Image.new("RGBA", (SIZE, SIZE * FRAMES)),
        "_s": Image.new("RGBA", (SIZE, SIZE * FRAMES)),
    }
    normal = Image.new("RGBA", albedo.size)
    normal_values = []
    for y in range(SIZE):
        for x in range(SIZE):
            u, v = x + SIZE, y + SIZE
            height = 240 - 0.18 * relief.getpixel((u, v))
            nx = 0.0030 * (relief.getpixel((u + 1, v)) - relief.getpixel((u - 1, v)))
            ny = 0.0030 * (relief.getpixel((u, v + 1)) - relief.getpixel((u, v - 1)))
            length = math.sqrt(nx * nx + ny * ny + 1)
            ao = 255 - min(35, 0.19 * nearby.getpixel((u, v)))
            normal_values.append((round(127.5 * (1 + nx / length)), round(127.5 * (1 + ny / length)),
                                  round(ao), round(height)))
    normal.putdata(normal_values)
    diffuse = Image.new("RGB", albedo.size)
    specular = Image.new("RGBA", albedo.size)
    for frame in range(FRAMES):
        time = math.tau * frame / FRAMES
        base_values, spec_values = [], []
        for index, (red, green, blue) in enumerate(pigment):
            x, y = index % SIZE, index // SIZE
            lava = mask.getpixel((x, y)) / 255
            # Two low-amplitude periodic waves travel through the fixed lava
            # channel artwork. The crust silhouette and the relief stay fixed.
            phase = math.tau * (x + y) / SIZE
            pulse = 0.55 * math.sin(time - phase) + 0.45 * math.cos(time + phase * 2)
            base_values.append((min(255, max(0, round(red + lava * (8 + 12 * pulse)))),
                                min(255, max(0, round(green + lava * (4 + 13 * pulse)))),
                                max(0, round(blue + lava * 2 * pulse))))
            # Basalt is a rough, weakly reflective porous dielectric.
            # The lava has a smoother surface and essentially no porosity.
            spec_values.append((round(54 + 67 * lava), round(10 + 3 * lava),
                                round(35 * (1 - lava)), round(lava * (176 + 24 * pulse))))
        diffuse.putdata(base_values)
        specular.putdata(spec_values)
        for suffix, sheet in (("", diffuse), ("_n", normal), ("_s", specular)):
            images[suffix].paste(sheet, (0, frame * SIZE))
    return images


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    target = ROOT / "source" / "1.21.1"
    records_path = target / "asset-records.json"
    records = read_json(records_path)
    metadata = json_bytes({"animation": {
        "width": SIZE, "height": SIZE, "frametime": TICKS_PER_FRAME, "interpolate": True,
    }})
    for suffix, sheet in make_sheets(args.source).items():
        relative = TEXTURES + f"block/magma{suffix}.png"
        layer = "pbr" if suffix else "shared"
        output = target / layer / relative
        output.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(output, optimize=True)
        output.with_suffix(".png.mcmeta").write_bytes(metadata)
        records[relative] = {
            "stage": "material_maps_complete" if suffix else "animation_complete",
            "source": "OpenAI ImageGen magma albedo with authored lava mask and periodic pulse",
            "seamless": not suffix,
            "sha256": digest(output.read_bytes()),
        }
        records[relative + ".mcmeta"] = {
            "stage": "animation_complete",
            "source": "Everforged magma animation",
            "sha256": digest(metadata),
        }
    write_json(records_path, records)


if __name__ == "__main__":
    main()
