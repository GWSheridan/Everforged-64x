"""Shared pack layout, client inventory and image helpers."""

from __future__ import annotations

import hashlib
import io
import json
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

from PIL import Image


ROOT = Path(__file__).resolve().parent.parent
EDITIONS = ("standard", "pbr", "ultimate")
LAYERS = {
    "standard": ("shared", "standard"),
    "pbr": ("shared", "pbr"),
    "ultimate": ("shared", "pbr", "ultimate"),
}
MC = "assets/minecraft/"
TEXTURES = MC + "textures/"
LABPBR = MC + "optifine/texture.properties"
CANDLE_COLORS = (
    "white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray",
    "light_gray", "cyan", "purple", "blue", "brown", "green", "red", "black",
)
CANDLE_ITEMS = ("candle", *(f"{color}_candle" for color in CANDLE_COLORS))


def parse_json(data):
    def unique_keys(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError(f"duplicate JSON key {key!r}")
            obj[key] = value
        return obj

    def invalid_constant(value):
        raise ValueError(f"invalid JSON number {value}")

    return json.loads(data, object_pairs_hook=unique_keys, parse_constant=invalid_constant)


def json_bytes(obj):
    return (json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")


def read_json(path):
    return parse_json(path.read_bytes())


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(json_bytes(obj))


def image_from(data):
    with Image.open(io.BytesIO(data)) as image:
        if image.format != "PNG" or getattr(image, "is_animated", False):
            raise ValueError("expected a static PNG file")
        image.verify()
    with Image.open(io.BytesIO(data)) as image:
        image.load()
        return image.copy()


def pixel_hash(image):
    rgba = image.convert("RGBA")
    # Transparent pixels need no hidden RGB data for a visual comparison.
    clean = Image.new("RGBA", rgba.size)
    clean.paste(rgba, mask=rgba.getchannel("A").point(lambda pixel: 255 if pixel else 0))
    return hashlib.sha256(str(rgba.size).encode() + clean.tobytes()).hexdigest()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def target_config(version):
    if version != "1.21.1":
        raise ValueError(f"unsupported target {version!r}")
    return read_json(ROOT / "targets" / f"{version}.json")


def animation_frame_size(size, animation):
    """1.21.1 AnimationMetadataSection frame layout."""
    width, height = size
    if "width" in animation and "height" not in animation:
        return animation["width"], height
    if "height" in animation and "width" not in animation:
        return width, animation["height"]
    return animation.get("width", min(size)), animation.get("height", min(size))


def client_inventory(client_path, config):
    with client_path.open("rb") as handle:
        sha1 = hashlib.file_digest(handle, "sha1").hexdigest()
    if sha1 != config["client_sha1"]:
        raise ValueError(f"{client_path} does not match Mojang's {config['minecraft_version']} client SHA-1")
    textures = {}
    counts = Counter()
    with ZipFile(client_path) as client:
        version = parse_json(client.read("version.json"))
        if (version["id"], version["pack_version"]["resource"]) != (
            config["minecraft_version"], config["pack_format"]
        ):
            raise ValueError("client version.json disagrees with the target")
        resources = {name for name in client.namelist() if name.startswith(MC) and not name.endswith("/")}
        for path in sorted(resources):
            if not (path.startswith(TEXTURES) and path.endswith(".png")):
                continue
            image = image_from(client.read(path))
            category = path.removeprefix(TEXTURES).split("/")[0]
            metadata = parse_json(client.read(path + ".mcmeta")) if path + ".mcmeta" in resources else {}
            is_animated = "animation" in metadata
            layout = animation_frame_size(image.size, metadata["animation"]) if is_animated else image.size
            scale = config["scale"]
            alpha_low, alpha_high = image.convert("RGBA").getchannel("A").getextrema()
            textures[path] = {
                "category": category,
                "vanilla_size": list(image.size),
                "target_layout": [length * scale for length in layout],
                "alpha": "opaque" if alpha_low == 255 else "invisible" if alpha_high == 0 else "transparency",
                "pixel_sha256": pixel_hash(image),
                "animation": metadata.get("animation"),
                "metadata_sections": sorted(key for key in metadata if key != "animation"),
            }
            counts[category] += 1
    return {
        "minecraft_version": version["id"],
        "pack_format": version["pack_version"]["resource"],
        "client_sha1": sha1,
        "categories": dict(counts),
        "textures": textures,
        "resources": sorted(resources),
    }


def collect_pack(config, edition, release=False):
    target = ROOT / "source" / config["minecraft_version"]
    paths = {}
    for layer in LAYERS[edition]:
        directory = target / layer
        if not directory.is_dir():
            continue
        for path in sorted(directory.rglob("*")):
            if path.is_symlink():
                raise ValueError(f"symlink in asset layer: {path}")
            if path.is_file():
                relative = path.relative_to(directory).as_posix()
                if relative in paths:
                    raise ValueError(f"duplicate asset in edition layers: {relative}")
                paths[relative] = path.read_bytes()
    icon = target / "icons" / f"{edition}.png"
    if icon.is_file():
        paths["pack.png"] = icon.read_bytes()
    description = f"Everforged 64x — {edition.upper() if edition == 'pbr' else edition.title()}"
    if not release:
        description += " (development preview)"
    paths["pack.mcmeta"] = json_bytes({
        "pack": {"pack_format": config["pack_format"], "description": description}
    })
    return paths


def resource_name(value, folder, extension):
    namespace, location = value.split(":", 1) if ":" in value else ("minecraft", value)
    return f"assets/{namespace}/{folder}/{location}{extension}"
