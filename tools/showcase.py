"""Build a 1.21.1 datapack to place the current Everforged review room."""

from __future__ import annotations

import argparse
from pathlib import Path

from packlib import write_json


# Keep pairs and material families adjacent so hue, shading and texture
# transitions are easy to compare while standing in the room.
GROUPS = (
    ("stone", "cobblestone", "andesite", "granite", "diorite", "chiseled_stone_bricks"),
    ("deepslate", "dirt", "sand", "gravel", "oak_log", "oak_planks"),
    ("grass_block", "netherrack", "basalt", "obsidian", "end_stone", "magma_block"),
)
ORES = ("coal", "iron", "copper", "gold", "redstone", "lapis", "diamond", "emerald")


def wall_panel(block, x, first_y, z):
    return f"fill {x} {first_y} {z} {x + 1} {first_y + 1} {z} minecraft:{block}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("datapack", type=Path, help="folder to create inside this QA world's datapacks")
    args = parser.parse_args()
    output = args.datapack
    write_json(output / "pack.mcmeta", {"pack": {"pack_format": 48, "description": "Everforged QA showcase"}})
    function = output / "data" / "everforged" / "function" / "showcase.mcfunction"
    function.parent.mkdir(parents=True, exist_ok=True)
    commands = [
        "gamemode creative @s",
        "gamerule doDaylightCycle false",
        "gamerule doWeatherCycle false",
        "time set noon",
        "weather clear",
        "fill -15 202 -12 15 210 6 minecraft:air",
        "fill -15 201 -12 15 201 6 minecraft:smooth_stone",
        "fill -8 202 -7 8 209 -7 minecraft:polished_blackstone",
        "fill -2 204 -6 2 204 -6 minecraft:barrier",
    ]
    for row, group in enumerate(GROUPS):
        for column, block in enumerate(group):
            commands.append(wall_panel(block, -8 + column * 3, 208 - row * 3, -6))
    for index, ore in enumerate(ORES):
        z = -4 + index
        commands.append(f"setblock -11 203 {z} minecraft:{ore}_ore")
        commands.append(f"setblock -11 204 {z} minecraft:deepslate_{ore}_ore")
    commands.extend([
        "fill -12 202 -4 -12 205 4 minecraft:stone",
        "fill 12 202 -4 12 205 4 minecraft:magma_block",
        "setblock -5 202 -2 minecraft:chiseled_stone_bricks",
        "setblock -5 203 -2 minecraft:chiseled_stone_bricks",
        "setblock -4 202 -2 minecraft:chiseled_stone_bricks",
        "setblock 5 202 -2 minecraft:oak_log[axis=x]",
        "setblock 6 202 -2 minecraft:oak_log[axis=y]",
        "setblock 7 202 -2 minecraft:oak_log[axis=z]",
        "give @s minecraft:coal",
        "give @s minecraft:diamond",
        "give @s minecraft:iron_ingot",
        "give @s minecraft:gold_ingot",
        "give @s minecraft:chiseled_stone_bricks",
        "tp @s 0.5 204 4.7 facing 0.5 205.5 -6",
    ])
    function.write_text("\n".join(commands) + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
