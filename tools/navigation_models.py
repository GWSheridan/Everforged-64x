"""Bake a shared closed case for each family of Everforged item variants."""

import argparse
from hashlib import file_digest
import json
from pathlib import Path
from zipfile import ZipFile

from PIL import Image

from packlib import target_config, write_json
from ranged_models import ASSETS, VERSION, model_elements, write_model

FAMILIES = ("compass", "recovery_compass", "clock", "light")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", type=Path, help="the pinned Mojang 1.21.1 client JAR")
    args = parser.parse_args()
    with args.client.open("rb") as handle:
        if file_digest(handle, "sha1").hexdigest() != target_config(VERSION)["client_sha1"]:
            raise ValueError("The client JAR does not match the pinned Minecraft 1.21.1 SHA-1")
    output = ASSETS / "models"
    with ZipFile(args.client) as client:
        def read_model(name):
            return json.loads(client.read(f"assets/minecraft/models/{name}.json"))

        defaults = read_model("item/generated")
        for family in FAMILIES:
            root = f"item/{family}"
            original = read_model(root)
            states = {root: original}
            for state in original["overrides"]:
                model = state["model"].removeprefix("minecraft:")
                if model not in states:
                    states[model] = read_model(model)
            layer = original["textures"]["layer0"]
            shell = f"item/everforged_{family}_case"
            with Image.open(ASSETS / "textures" / f"{layer.removeprefix('minecraft:')}.png") as frame:
                mask = frame.getchannel("A").tobytes()
                elements = list(model_elements(frame))
            for model, state in states.items():
                sprite = state["textures"]["layer0"].removeprefix("minecraft:")
                with Image.open(ASSETS / "textures" / f"{sprite}.png") as frame:
                    if frame.getchannel("A").tobytes() != mask:
                        raise ValueError(f"Frame changes the sealed case outline: {model}")
            write_model(output / f"{shell}.json", {
                "gui_light": defaults["gui_light"],
                "display": defaults["display"],
                "textures": {"layer0": layer, "particle": "#layer0"},
            }, elements)
            for model, state in states.items():
                state["parent"] = f"minecraft:{shell}"
                write_json(output / f"{model}.json", state)
            print(f"{family}: {len(states)} native selectors share {len(elements)} closed surface elements")


if __name__ == "__main__":
    main()
