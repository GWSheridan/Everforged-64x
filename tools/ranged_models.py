"""Bake closed side faces for Everforged held items from their sprites."""

import argparse
from hashlib import file_digest
from itertools import groupby
import json
from pathlib import Path
from zipfile import ZipFile

from PIL import Image

from packlib import CANDLE_ITEMS, ROOT, target_config

VERSION = "1.21.1"
ASSETS = ROOT / "source" / VERSION / "shared" / "assets" / "minecraft"
DEPTH = (7.5, 8.5)
ROOT_MODELS = (
    "bow", "crossbow", "fishing_rod", "carrot_on_a_stick", "warped_fungus_on_a_stick", "brush",
    "trial_key", "ominous_trial_key", "breeze_rod", "wind_charge", "mace", "end_crystal",
    "minecart", "chest_minecart", "hopper_minecart", "furnace_minecart", "tnt_minecart",
    "command_block_minecart", "structure_void", "barrier", "lever", "bell", "flower_pot", "kelp", "dried_kelp", "seagrass", "sea_pickle",
    "bolt_armor_trim_smithing_template", "flow_armor_trim_smithing_template", "ominous_bottle",
    "lantern", "torch", "chain", "soul_lantern", "soul_torch", "campfire", "soul_campfire",
    "cake", *CANDLE_ITEMS,
)


def runs(indices):
    for _, group in groupby(enumerate(indices), key=lambda pair: pair[1] - pair[0]):
        run = [index for _, index in group]
        yield run[0], run[-1] + 1


def texture_bounds(first, last, scale):
    # Inset every strip to keep atlas rounding inside the intended texels.
    margin = scale / 16
    return first * scale + margin, last * scale - margin


def prism(x0, y0, x1, y1, scale, **faces):
    return {
        "from": [x0 * scale, 16 - y1 * scale, DEPTH[0]],
        "to": [x1 * scale, 16 - y0 * scale, DEPTH[1]],
        "faces": {direction: {"texture": "#layer0", "uv": uv} for direction, uv in faces.items()},
    }


def model_elements(image):
    width, height = image.size
    if width != height:
        raise ValueError("Expected a square held item sprite")
    alpha = image.getchannel("A")
    scale = 16 / width
    opaque = {(x, y) for y in range(height) for x in range(width) if alpha.getpixel((x, y)) >= 128}
    # A surrounded single texel is a pinhole in the material. Sample the texel
    # beside it for a solid face while leaving larger openings in the sprite.
    patches = {(x, y) for x in range(1, width - 1) for y in range(1, height - 1)
               if (x, y) not in opaque and {(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)} <= opaque}
    filled = opaque | patches

    # Front and back are rectangles entirely contained inside the silhouette.
    for y in range(height):
        for x0, x1 in runs(x for x in range(width) if (x, y) in opaque):
            u0, u1 = texture_bounds(x0, x1, scale)
            v0, v1 = texture_bounds(y, y + 1, scale)
            yield prism(x0, y, x1, y + 1, scale, south=[u0, v0, u1, v1], north=[u1, v0, u0, v1])
    for x, y in sorted(patches):
        u0, u1 = texture_bounds(x - 1, x, scale)
        v0, v1 = texture_bounds(y, y + 1, scale)
        yield prism(x, y, x + 1, y + 1, scale, south=[u0, v0, u1, v1], north=[u1, v0, u0, v1])

    # Side strips lie on exposed edges and sample the centres of opaque texels.
    for y in range(height):
        for direction, dy in (("up", -1), ("down", 1)):
            exposed = (x for x in range(width) if (x, y) in filled and (x, y + dy) not in filled)
            for x0, x1 in runs(exposed):
                u0, u1 = texture_bounds(x0, x1, scale)
                v = (y + 0.5) * scale
                yield prism(x0, y, x1, y + 1, scale, **{direction: [u0, v, u1, v]})
    for x in range(width):
        for direction, dx in (("west", -1), ("east", 1)):
            exposed = (y for y in range(height) if (x, y) in filled and (x + dx, y) not in filled)
            for y0, y1 in runs(exposed):
                u = (x + 0.5) * scale
                v0, v1 = texture_bounds(y0, y1, scale)
                yield prism(x, y0, x + 1, y1, scale, **{direction: [u, v0, u, v1]})


def write_model(path, data, elements):
    header = json.dumps(data, indent=2).removesuffix("\n}")
    geometry = ",\n".join("    " + json.dumps(element, separators=(",", ":")) for element in elements)
    path.write_text(header + ',\n  "elements": [\n' + geometry + "\n  ]\n}\n", encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", type=Path, help="the pinned Mojang 1.21.1 client JAR")
    args = parser.parse_args()
    with args.client.open("rb") as handle:
        if file_digest(handle, "sha1").hexdigest() != target_config(VERSION)["client_sha1"]:
            raise ValueError("The client JAR does not match the pinned Minecraft 1.21.1 SHA-1")
    output = ASSETS / "models" / "item"
    output.mkdir(parents=True, exist_ok=True)
    with ZipFile(args.client) as client:
        def read_model(name):
            return json.loads(client.read(f"assets/minecraft/models/item/{name}.json"))

        default = read_model("generated")
        def display_transforms(model):
            parent = model.get("parent", "").removeprefix("minecraft:")
            if not parent.startswith("item/"):
                return model.get("display", {})
            return display_transforms(read_model(parent.removeprefix("item/"))) | model.get("display", {})

        for name in ROOT_MODELS:
            root = read_model(name)
            # Preserve the native display transforms and all item-state predicates.
            display = display_transforms(root)
            root.pop("parent")
            root["gui_light"] = default["gui_light"]
            root["display"] = display
            if name == "fishing_rod":
                # Align the narrow eyelet with the native first-person line origin.
                for hand in ("firstperson_righthand", "firstperson_lefthand"):
                    display[hand]["translation"][0] -= 0.18
            states = {name: root}
            for override in root.get("overrides", []):
                state = override["model"].removeprefix("item/")
                states[state] = read_model(state)
            for state, model in states.items():
                if model.get("parent") == "item/generated":
                    # Brush poses define their own transforms on a generated parent.
                    model["display"] = display_transforms(model)
                    model.pop("parent")
                    model["gui_light"] = default["gui_light"]
                layer = model["textures"]["layer0"].removeprefix("minecraft:")
                model["textures"]["particle"] = "#layer0"
                with Image.open(ASSETS / "textures" / f"{layer}.png") as image:
                    elements = list(model_elements(image))
                write_model(output / f"{state}.json", model, elements)
                print(f"{state}: {len(elements)} enclosed surface elements")


if __name__ == "__main__":
    main()
