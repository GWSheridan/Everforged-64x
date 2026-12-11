"""Validate Everforged's Minecraft 1.21.1 resource pack sources and archives."""

from __future__ import annotations

import re
from collections import defaultdict

from PIL import Image

from packlib import (
    LABPBR, MC, TEXTURES, animation_frame_size, digest, image_from, parse_json,
    pixel_hash, resource_name,
)


RESOURCE_PATH = re.compile(r"assets/[a-z0-9_.-]+/[a-z0-9_./-]+\.(png(?:\.mcmeta)?|json|properties)")
RESOURCE_ID = re.compile(r"(?:[a-z0-9_.-]+:)?[a-z0-9_./-]+")
FACE_NAMES = {"up", "down", "north", "south", "east", "west"}
MODEL_BUILTINS = {"minecraft:builtin/generated", "minecraft:builtin/entity", "minecraft:builtin/missing"}


def positive_int(value):
    return type(value) is int and value > 0


def validate_animation(size, metadata):
    animation = metadata.get("animation")
    if "animation" not in metadata:
        return size
    if not isinstance(animation, dict):
        raise ValueError("animation must be an object")
    for key in ("width", "height", "frametime"):
        if key in animation and not positive_int(animation[key]):
            raise ValueError(f"animation {key} must be a positive integer")
    if "interpolate" in animation and type(animation["interpolate"]) is not bool:
        raise ValueError("animation interpolate must be a boolean")
    width, height = animation_frame_size(size, animation)
    if size[0] % width or size[1] % height:
        raise ValueError("animation frames do not divide the sprite sheet")
    slots = size[0] // width * (size[1] // height)
    if "frames" in animation:
        frames = animation["frames"]
        if not isinstance(frames, list) or not frames:
            raise ValueError("animation frames must be a nonempty array")
        for frame in frames:
            index = frame["index"] if isinstance(frame, dict) else frame
            if type(index) is not int or not 0 <= index < slots:
                raise ValueError(f"animation frame {index!r} is out of range")
            if isinstance(frame, dict) and "time" in frame and not positive_int(frame["time"]):
                raise ValueError(f"animation frame {index} has an invalid time")
    return width, height


def map_base(path, inventory):
    if path in inventory or not path.startswith(TEXTURES) or path[-6:] not in ("_n.png", "_s.png"):
        return None
    return path[:-6] + ".png"


def seam_scores(image):
    """Measure the edge step relative to adjacent interior pixels on each axis."""
    values = image.convert("RGB")
    width, height = values.size
    px = values.load()

    def difference(first, second):
        return sum(abs(a - b) for a, b in zip(first, second)) / 3

    x_border = sum(difference(px[0, y], px[width - 1, y]) for y in range(height)) / height
    y_border = sum(difference(px[x, 0], px[x, height - 1]) for x in range(width)) / width
    x_inside = sum(
        difference(px[x, y], px[x + 1, y]) for x in range(width - 1) for y in range(height)
    ) / ((width - 1) * height)
    y_inside = sum(
        difference(px[x, y], px[x, y + 1]) for x in range(width) for y in range(height - 1)
    ) / (width * (height - 1))
    return (x_border, x_inside), (y_border, y_inside)


def validate_geometry(model):
    for element in model.get("elements", []):
        start, end = element["from"], element["to"]
        if not all(isinstance(point, list) and len(point) == 3 for point in (start, end)):
            raise ValueError("element from/to require three coordinates")
        if not all(-16 <= a <= b <= 32 for a, b in zip(start, end)):
            raise ValueError("invalid or inverted element coordinates")
        if "rotation" in element:
            rotation = element["rotation"]
            if rotation["axis"] not in "xyz" or len(rotation["axis"]) != 1:
                raise ValueError("invalid element rotation axis")
            if rotation["angle"] not in (-45, -22.5, 0, 22.5, 45):
                raise ValueError("invalid element rotation angle")
        for direction, face in element["faces"].items():
            if direction not in FACE_NAMES or face.get("cullface", direction) not in FACE_NAMES:
                raise ValueError("invalid face direction")
            if face.get("rotation", 0) not in (0, 90, 180, 270):
                raise ValueError("invalid face UV rotation")
            if "uv" in face and (len(face["uv"]) != 4 or not all(0 <= n <= 16 for n in face["uv"])):
                raise ValueError("face UV coordinates fall outside the 0–16 tile space")


def validate_references(path, metadata, resources, parsed):
    def require(value, folder, extension):
        if not isinstance(value, str) or not RESOURCE_ID.fullmatch(value):
            raise ValueError(f"invalid {folder} resource ID {value!r}")
        resolved = resource_name(value, folder, extension)
        if resolved not in resources:
            raise ValueError(f"missing {folder} reference {value}")
        return resolved

    if "/models/" in path:
        validate_geometry(metadata)
        current = metadata
        visited = {path}
        textures = dict(metadata.get("textures", {}))
        external_parent = False
        while (parent := current.get("parent")) is not None:
            if (parent if ":" in parent else f"minecraft:{parent}") in MODEL_BUILTINS:
                break
            resolved = require(parent, "models", ".json")
            if resolved in visited:
                raise ValueError("model parent chain forms a cycle")
            visited.add(resolved)
            if resolved not in parsed:
                external_parent = True
                break
            current = parsed[resolved]
            textures = current.get("textures", {}) | textures

        def resolve_texture(value):
            seen = set()
            while value.startswith("#"):
                key = value[1:]
                if key in seen:
                    raise ValueError(f"cyclic texture reference {value}")
                seen.add(key)
                if key not in textures:
                    if external_parent:
                        return
                    raise ValueError(f"unbound texture reference {value}")
                value = textures[key]
            require(value, "textures", ".png")

        # Abstract parent models often alias slots supplied by a child, so
        # check direct declarations here and resolve aliases on actual faces.
        for value in textures.values():
            if not value.startswith("#"):
                resolve_texture(value)
        for element in metadata.get("elements", []):
            for face in element["faces"].values():
                resolve_texture(face["texture"])
        for override in metadata.get("overrides", []):
            require(override["model"], "models", ".json")
    if "/blockstates/" in path:
        modes = {"variants", "multipart"} & metadata.keys()
        if len(modes) != 1:
            raise ValueError("blockstate must declare variants or multipart")
        models = list(metadata["variants"].values()) if "variants" in modes else [
            entry["apply"] for entry in metadata["multipart"]
        ]
        if not models:
            raise ValueError("empty blockstate definition")
        for variants in models:
            options = variants if isinstance(variants, list) else [variants]
            if not options:
                raise ValueError("empty model options in blockstate")
            for option in options:
                require(option["model"], "models", ".json")
                for axis in ("x", "y"):
                    if option.get(axis, 0) not in (0, 90, 180, 270):
                        raise ValueError("invalid blockstate rotation")
                if "weight" in option and not positive_int(option["weight"]):
                    raise ValueError("blockstate weight must be positive")


def validate_pack(files, config, edition, inventory, records, release=False):
    errors, warnings = [], []
    parsed, images = {}, {}
    vanilla_textures = inventory["textures"]
    resources = set(inventory["resources"]) | files.keys()
    texture_hashes = defaultdict(list)
    replacement_paths = set(vanilla_textures) & files.keys()
    if not replacement_paths:
        errors.append("no original replacement textures were included")
    if "pack.png" not in files:
        errors.append("missing edition icon at pack.png")
    if "pack.mcmeta" not in files:
        errors.append("missing pack.mcmeta")
    for path, data in sorted(files.items()):
        try:
            if path not in ("pack.mcmeta", "pack.png") and (
                not RESOURCE_PATH.fullmatch(path) or any(part in (".", "..", "") for part in path.split("/"))
            ):
                raise ValueError("unexpected pack path")
            if path.endswith((".json", ".mcmeta")):
                parsed[path] = parse_json(data)
                if not isinstance(parsed[path], dict):
                    raise ValueError("expected a JSON object")
            if path.endswith(".png"):
                images[path] = image_from(data)
            if path.endswith(".png.mcmeta") and path[:-7] not in files:
                raise ValueError("PNG metadata has no packaged PNG")
        except (KeyError, ValueError, TypeError, OSError, SyntaxError) as error:
            errors.append(f"{path}: {error}")

    pack = parsed.get("pack.mcmeta", {}).get("pack")
    if not isinstance(pack, dict) or (
        type(pack.get("pack_format")) is not int or pack["pack_format"] != config["pack_format"]
    ):
        errors.append("pack.mcmeta: wrong resource pack format")
    if "pack.png" in images and images["pack.png"].size != (128, 128):
        errors.append("pack.png: edition icons must be 128 × 128")

    maps_by_base = defaultdict(set)
    for path, image in images.items():
        try:
            rgba = image.convert("RGBA")
            meta = parsed.get(path + ".mcmeta", {})
            frame_size = validate_animation(image.size, meta)
            base = map_base(path, vanilla_textures)
            if base is not None:
                maps_by_base[base].add(path[-6:-4])
                if edition == "standard":
                    raise ValueError("the Standard edition cannot contain PBR maps")
                if base not in images or image.size != images[base].size:
                    raise ValueError("map is missing its matching diffuse sheet or has different dimensions")
                if frame_size != validate_animation(images[base].size, parsed.get(base + ".mcmeta", {})):
                    raise ValueError("map's frame layout differs from the diffuse sheet")
                if meta.get("animation") != parsed.get(base + ".mcmeta", {}).get("animation"):
                    raise ValueError("map's animation metadata differs from the diffuse sheet")
                if image.mode != "RGBA":
                    raise ValueError("LabPBR maps require four explicit channels")
                if path.endswith("_n.png") and any(
                    (2 * r / 255 - 1) ** 2 + (2 * g / 255 - 1) ** 2 > 1.015
                    for r, g, _, _ in rgba.get_flattened_data()
                ):
                    raise ValueError("LabPBR normal XY cannot reconstruct a real Z component")
                if path.endswith("_s.png") and any(238 <= g <= 254 for _, g, _, _ in rgba.get_flattened_data()):
                    raise ValueError("reserved LabPBR metal code in specular green")
                continue
            alpha_min, alpha_max = rgba.getchannel("A").getextrema()
            native = vanilla_textures.get(path)
            record = records.get(path, {})
            if native is None and path != "pack.png" and not record:
                raise ValueError("custom texture has no asset record")
            if native is None and path != "pack.png":
                custom_size = record.get("frame_size")
                if custom_size is None and ("/textures/block/" in path or "/textures/item/" in path):
                    custom_size = [64, 64]
                if list(frame_size) != custom_size:
                    raise ValueError(f"custom texture layout {frame_size} does not match {custom_size}")
            if native is not None:
                if list(frame_size) != native["target_layout"]:
                    raise ValueError(f"layout {frame_size} does not match expected {tuple(native['target_layout'])}")
                if native["animation"] is not None and "animation" not in meta:
                    raise ValueError("animated vanilla texture requires animation metadata")
                if set(native["metadata_sections"]) - meta.keys():
                    raise ValueError("required vanilla metadata section is missing")
                alpha = native["alpha"]
                # In 1.21.1 the anchor uses the solid render layer, including its animated cap.
                if path == TEXTURES + "block/respawn_anchor_top.png" and config.get("minecraft_version") == "1.21.1":
                    alpha = "opaque"
                if alpha == "opaque" and alpha_min != 255:
                    raise ValueError("opaque vanilla asset has translucent replacement pixels")
                if alpha == "transparency" and alpha_min == 255:
                    raise ValueError("vanilla alpha layout has been lost")
                downscale = rgba.resize(tuple(native["vanilla_size"]), resample=Image.Resampling.NEAREST)
                if pixel_hash(rgba) == native["pixel_sha256"] or pixel_hash(downscale) == native["pixel_sha256"]:
                    raise ValueError("replacement reproduces the vanilla pixels")
            if alpha_max == 0 and not (native and native["alpha"] == "invisible" and record.get("exception")):
                raise ValueError("image is entirely transparent")
            if alpha_max > 0 and all(low == high for low, high in rgba.getextrema()):
                raise ValueError("image is blank or a flat placeholder colour")
            texture_hashes[pixel_hash(rgba)].append(path)
            if record.get("seamless"):
                axes = record.get("seam_axes", "xy")
                if axes not in {"x", "y", "xy"}:
                    raise ValueError("seam_axes must be x, y, or xy")
                for axis, (edge, inside) in zip(("X", "Y"), seam_scores(rgba.crop((0, 0, *frame_size)))):
                    if axis.lower() in axes and edge > max(7, 2.25 * inside):
                        warnings.append(f"{path}: possible {axis} seam ({edge:.1f} edge vs {inside:.1f} interior)")
        except (KeyError, ValueError, TypeError, OSError) as error:
            errors.append(f"{path}: {error}")

    for paths in texture_hashes.values():
        if len(paths) > 1 and not all(records.get(path, {}).get("shared_pixels") for path in paths):
            errors.append("identical textures assigned to different IDs: " + ", ".join(paths))
    if maps_by_base and files.get(LABPBR, b"").strip() != b"format=lab-pbr/1.3":
        errors.append(f"{LABPBR}: missing or incorrect LabPBR 1.3 declaration")
    if edition == "standard" and LABPBR in files:
        errors.append("the Standard edition cannot declare LabPBR")
    for base, maps in maps_by_base.items():
        if maps != {"_n", "_s"}:
            errors.append(f"{base}: both LabPBR maps are required for a material")
    for path, obj in parsed.items():
        try:
            validate_references(path, obj, resources, parsed)
        except (AttributeError, KeyError, ValueError, TypeError) as error:
            errors.append(f"{path}: {error}")
    if release:
        if not config["release_ready"][edition] or "-dev" in config["project_version"]:
            errors.append(f"{edition}: target is still in development")
        missing = vanilla_textures.keys() - replacement_paths
        missing = {path for path in missing if not records.get(path, {}).get("release_exception")}
        if missing:
            errors.append(f"{len(missing)} inventoried vanilla texture replacements are missing")
        unapproved = [
            path for path, data in files.items() if path.startswith("assets/")
            and (records.get(path, {}).get("stage") != "approved_for_release"
                 or records.get(path, {}).get("sha256") != digest(data))
        ]
        if unapproved:
            errors.append(f"{len(unapproved)} assets lack current digest-bound release approval")
        icon = records.get(f"icons/{edition}.png", {})
        if icon.get("stage") != "approved_for_release" or icon.get("sha256") != digest(files.get("pack.png", b"")):
            errors.append(f"{edition}: pack icon lacks current digest-bound release approval")
        if edition != "standard" and not maps_by_base:
            errors.append(f"{edition}: release requires LabPBR maps")
        errors.extend(warnings)
    return errors, warnings
