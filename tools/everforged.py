"""Inspect the official client, build editions and report coverage."""

from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
import tempfile
import urllib.request
from collections import Counter
from pathlib import Path
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile, ZipInfo

from PIL import Image, ImageDraw

from packlib import (
    EDITIONS, ROOT, TEXTURES, client_inventory, collect_pack, image_from,
    read_json, target_config, write_json,
)
from validate import map_base, validate_pack


def load_inventory(args, config):
    path = args.inventory
    if args.client is not None:
        inventory = client_inventory(args.client, config)
        if args.command == "inventory":
            write_json(path, inventory)
        return inventory
    if args.command == "inventory":
        raise ValueError("inventory requires --client pointing to Mojang's client JAR")
    result = read_json(path)
    if (result["minecraft_version"], result["pack_format"], result["client_sha1"]) != (
        config["minecraft_version"], config["pack_format"], config["client_sha1"]
    ):
        raise ValueError(f"{path} describes a different Minecraft target")
    return result


def fetch_client(path, config):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as staging:
        download = Path(staging) / "client.jar"
        with urllib.request.urlopen(config["client_url"], timeout=60) as response:
            with download.open("wb") as file:
                shutil.copyfileobj(response, file)
        client_inventory(download, config)
        publish_output(download, path)
    print(f"Verified Mojang client: {path}")


def verify_archive(path, expected):
    with ZipFile(path) as archive:
        names = archive.namelist()
        if len(set(names)) != len(names) or set(names) != expected.keys():
            raise ValueError(f"{path}: archive entries differ from the validated source")
        if damaged := archive.testzip():
            raise ValueError(f"{path}: corrupt ZIP entry {damaged}")
        for name, data in expected.items():
            if archive.read(name) != data:
                raise ValueError(f"{path}: ZIP payload differs for {name}")


def publish_output(source, destination):
    # Moving directly from TemporaryDirectory can retain directory-specific
    # ACLs on Windows. A sibling file inherits the destination permissions.
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=destination.parent, suffix=".part", delete=False) as handle:
            temporary = Path(handle.name)
            with source.open("rb") as contents:
                shutil.copyfileobj(contents, handle)
        return temporary.replace(destination)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def build_archives(output, packs, config, release):
    output.mkdir(parents=True, exist_ok=True)
    checksums = []
    with tempfile.TemporaryDirectory(dir=output) as staging:
        for edition, pack in packs.items():
            label = edition.upper() if edition == "pbr" else edition.title()
            suffix = "" if release else "-preview"
            path = Path(staging) / (
                f"Everforged-64x-{label}-{config['minecraft_version']}-{config['project_version']}{suffix}.zip"
            )
            with ZipFile(path, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
                for name, data in sorted(pack.items()):
                    info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
                    info.create_system = 3
                    info.external_attr = 0o100644 << 16
                    archive.writestr(info, data, ZIP_DEFLATED, compresslevel=9)
            verify_archive(path, pack)
            with path.open("rb") as handle:
                checksum = hashlib.file_digest(handle, "sha256").hexdigest()
            checksums.append(f"{checksum}  {path.name}")
        for path in sorted(Path(staging).glob("*.zip")):
            destination = publish_output(path, output / path.name)
            print(destination)
        checksum_path = Path(staging) / "SHA256SUMS.txt"
        checksum_path.write_bytes(("\n".join(sorted(checksums)) + "\n").encode("utf-8"))
        publish_output(checksum_path, output / checksum_path.name)


def pack_status(edition, files, inventory, records, validation_passed):
    categories = {}
    for category, required in inventory["categories"].items():
        covered = sum(
            path in files and info["category"] == category for path, info in inventory["textures"].items()
        )
        categories[category] = {"included": covered, "required": required}
    included = sum(data["included"] for data in categories.values())
    required = len(inventory["textures"])
    imported_assets = {
        path: records.get(path, {"stage": "unrecorded"}) for path in sorted(files)
        if path.startswith("assets/")
    }
    in_game = sum(
        path in files and records.get(path, {}).get("stage") in ("in_game_tested", "approved_for_release")
        and edition in records[path].get("in_game_verified_editions", [])
        and records[path].get("sha256") == hashlib.sha256(files[path]).hexdigest()
        for path in inventory["textures"]
    )
    return {
        "edition": edition,
        "validation_passed": validation_passed,
        "vanilla_replacements": included,
        "required_textures": required,
        "coverage_percent": round(100 * included / required, 3),
        "in_game_reviewed_replacements": in_game,
        "labpbr_maps": sum(map_base(path, inventory["textures"]) is not None for path in files),
        "models": sum(path.endswith(".json") and "/models/" in path for path in files),
        "animated_replacements": sum(
            path + ".mcmeta" in files
            and b'"animation"' in files[path + ".mcmeta"] for path in files if path in inventory["textures"]
        ),
        "categories": categories,
        "recorded_stages": dict(Counter(info["stage"] for info in imported_assets.values())),
        "assets": imported_assets,
        "texture_inventory": {
            path: {
                **info,
                "asset": records.get(path, {"stage": "unrecorded" if path in files else "not_started"}),
                "included": path in files,
            }
            for path, info in inventory["textures"].items()
        },
    }


def contact_sheet(files, output, inventory, records):
    cells = []
    for path, data in sorted(files.items()):
        if not path.endswith(".png"):
            continue
        image = image_from(data).convert("RGBA")
        layout = inventory["textures"].get(map_base(path, inventory["textures"]) or path, {}).get("target_layout")
        if layout:
            image = image.crop((0, 0, *layout))
        if records.get(path, {}).get("seamless"):
            tile = image.resize((32, 32), Image.Resampling.NEAREST)
            image = Image.new("RGBA", (96, 96))
            for y in range(0, 96, 32):
                for x in range(0, 96, 32):
                    image.paste(tile, (x, y))
        elif path.endswith(("_n.png", "_s.png")):
            image = image.convert("RGB").convert("RGBA")
        if image.size == (64, 64):
            image = image.resize((96, 96), Image.Resampling.NEAREST)
        image.thumbnail((104, 104), Image.Resampling.NEAREST)
        cells.append((path.removeprefix(TEXTURES), image))
    columns, cell_width, cell_height = 5, 196, 138
    output.parent.mkdir(parents=True, exist_ok=True)
    for start in range(0, len(cells), 75):
        page = cells[start:start + 75]
        rows = (len(page) + columns - 1) // columns
        sheet = Image.new("RGB", (columns * cell_width, rows * cell_height), "#161b21")
        draw = ImageDraw.Draw(sheet)
        for index, (label, image) in enumerate(page):
            x, y = index % columns * cell_width, index // columns * cell_height
            draw.rectangle((x + 4, y + 4, x + cell_width - 4, y + cell_height - 4), fill="#252c34")
            sheet.paste(image, (x + (cell_width - image.width) // 2, y + 9 + (104 - image.height) // 2), image)
            suffix = label.rsplit("/", 1)[-1].removesuffix(".png")
            draw.text((x + 9, y + 118), suffix if len(suffix) < 32 else suffix[:29] + "...", fill="#edf2f6")
        name = output if start == 0 else output.with_name(f"{output.stem}-{start // 75 + 1}{output.suffix}")
        sheet.save(name, optimize=True)
        print(name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("fetch-client", "inventory", "validate", "build", "status", "contact"))
    parser.add_argument("--target", default="1.21.1")
    parser.add_argument("--client", type=Path)
    parser.add_argument("--inventory", type=Path)
    parser.add_argument("--edition", choices=(*EDITIONS, "all"), default="all")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--release", action="store_true", help="require complete, digest-approved release content")
    args = parser.parse_args()
    args.inventory = args.inventory or ROOT / "build" / "inventory" / f"{args.target}.json"
    config = target_config(args.target)
    if args.command == "fetch-client":
        fetch_client(args.output or ROOT / "build" / "client" / f"{args.target}.jar", config)
        return 0
    inventory = load_inventory(args, config)
    if args.command == "inventory":
        print(f"{len(inventory['textures'])} textures across {len(inventory['categories'])} categories: {args.inventory}")
        return 0
    source = ROOT / "source" / args.target / "asset-records.json"
    records = read_json(source) if source.is_file() else {}
    editions = EDITIONS if args.edition == "all" else (args.edition,)
    packs = {}
    results = []
    for edition in editions:
        files = collect_pack(config, edition, args.release)
        errors, warnings = validate_pack(files, config, edition, inventory, records, args.release)
        result = pack_status(edition, files, inventory, records, not errors)
        result.update(errors=errors, warnings=warnings)
        results.append(result)
        packs[edition] = files
        print(f"{edition}: {result['vanilla_replacements']}/{result['required_textures']} "
              f"texture replacements ({result['coverage_percent']:.3f}%), "
              f"{len(errors)} errors, {len(warnings)} warnings")
        for issue in errors + [f"review: {warning}" for warning in warnings if warning not in errors]:
            print(f"  {issue}")
    if args.command == "status":
        path = args.output or ROOT / "build" / "status" / f"{args.target}.json"
        write_json(path, {"minecraft_version": args.target, "editions": results})
        print(path)
    if any(result["errors"] for result in results):
        return 1
    if args.command == "build":
        mode = "release" if args.release else "preview"
        destination = ROOT / "build" / mode / args.target / config["project_version"]
        build_archives(args.output or destination, packs, config, args.release)
    if args.command == "contact":
        for edition in editions:
            output = args.output or ROOT / "build" / "review"
            contact_sheet(packs[edition], output / f"{args.target}-{edition}.png", inventory, records)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (BadZipFile, KeyError, OSError, ValueError) as error:
        print(error, file=sys.stderr)
        raise SystemExit(1) from error
