"""Check which packaged textures cover solid faces of Minecraft 1.21.1 blocks."""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from packlib import image_from, parse_json, resource_name
from validate import FACE_NAMES, validate_animation


def state_choices(state):
    variants = list(state.get("variants", {}).values())
    variants.extend(part["apply"] for part in state.get("multipart", []))
    return [
        choice
        for variant in variants
        for choice in (variant if isinstance(variant, list) else [variant])
    ]


def rotate_face(direction, choice):
    """Apply the blockstate's X turn before its Y turn."""
    for axis, cycle in (("x", ("north", "down", "south", "up")),
                        ("y", ("north", "east", "south", "west"))):
        if direction in cycle:
            quarter_turns = choice.get(axis, 0) // 90
            direction = cycle[(cycle.index(direction) + quarter_turns) % 4]
    return direction


def face_textures(read_asset, model_id):
    elements = None
    texture_keys = {}
    visited = set()
    while model_id is not None:
        path = resource_name(model_id, "models", ".json")
        if path in visited:
            raise ValueError(f"cyclic model inheritance at {model_id}")
        visited.add(path)
        model = parse_json(read_asset(path))
        if elements is None:
            elements = model.get("elements")
        texture_keys = model.get("textures", {}) | texture_keys
        model_id = model.get("parent")
    if not elements:
        raise ValueError("solid model has no declared geometry")

    faces = []
    for element in elements:
        for direction, face in element["faces"].items():
            value = face["texture"]
            aliases = set()
            while value.startswith("#"):
                alias = value[1:]
                if alias in aliases or alias not in texture_keys:
                    raise ValueError(f"unresolved model texture {value}")
                aliases.add(alias)
                value = texture_keys[alias]
            faces.append((direction, resource_name(value, "textures", ".png")))
    directions = {direction for direction, _ in faces}
    if not directions or directions - FACE_NAMES:
        raise ValueError("solid model has missing or invalid face definitions")
    return faces


def audit(client, archive, blocks):
    textures = defaultdict(set)
    models = {}
    variant_count = 0
    packaged = set(archive.namelist())

    def read_asset(path):
        return archive.read(path) if path in packaged else client.read(path)

    for block in blocks:
        state = parse_json(read_asset(resource_name(block, "blockstates", ".json")))
        choices = state_choices(state)
        if not choices:
            raise ValueError(f"{block}: no blockstate model choices")
        variant_count += len(choices)
        multipart = "multipart" in state
        all_directions = set()
        for choice in choices:
            model = choice["model"]
            if model not in models:
                try:
                    models[model] = face_textures(read_asset, model)
                except (KeyError, ValueError) as error:
                    raise ValueError(f"{block}, {model}: {error}") from error
            faces = [(rotate_face(direction, choice), texture) for direction, texture in models[model]]
            directions = {direction for direction, _ in faces}
            if not multipart and directions != FACE_NAMES:
                raise ValueError(f"{block}, {model}: missing an exposed face direction")
            all_directions.update(directions)
            for direction, texture in faces:
                textures[texture].add(f"{block} {direction}")
        if multipart and all_directions != FACE_NAMES:
            raise ValueError(f"{block}: multipart model set is missing an exposed face direction")

    problems = []
    for texture, uses in sorted(textures.items()):
        if texture not in packaged:
            problems.append(f"{texture} falls back to vanilla ({', '.join(sorted(uses))})")
            continue
        image = image_from(archive.read(texture)).convert("RGBA")
        metadata_path = texture + ".mcmeta"
        frame_size = image.size
        if metadata_path in packaged:
            try:
                metadata = parse_json(archive.read(metadata_path))
                if not isinstance(metadata, dict):
                    raise ValueError("texture metadata must be an object")
                frame_size = validate_animation(image.size, metadata)
            except (KeyError, ValueError) as error:
                problems.append(f"{metadata_path}: {error}")
                continue
        if frame_size != (64, 64) or image.getchannel("A").getextrema() != (255, 255):
            problems.append(f"{texture} must cover every 64×64 frame with opaque pixels")
    if problems:
        raise ValueError("\n".join(problems))
    return variant_count, len(models), len(textures)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", type=Path, help="Minecraft 1.21.1 client JAR")
    parser.add_argument("archive", type=Path, help="Everforged ZIP under test")
    parser.add_argument("blocks", nargs="+", help="Vanilla solid block IDs to inspect")
    args = parser.parse_args()
    try:
        with ZipFile(args.client) as client, ZipFile(args.archive) as archive:
            if parse_json(client.read("version.json"))["id"] != "1.21.1":
                raise ValueError("face audit requires the Minecraft 1.21.1 client")
            variants, models, textures = audit(client, archive, args.blocks)
    except (BadZipFile, KeyError, OSError, ValueError) as error:
        parser.exit(1, f"{args.archive.name}: {error}\n")
    print(
        f"{args.archive.name}: {len(args.blocks)} blocks, {variants} blockstate model choices, "
        f"{models} model definitions, and {textures} fully opaque packaged face textures"
    )


if __name__ == "__main__":
    main()
