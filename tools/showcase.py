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
PHASE_TWO = (
    ("tuff", "polished_tuff", "tuff_bricks", "calcite", "clay", "snow_block"),
    ("stone_bricks", "mossy_stone_bricks", "bricks", "spruce_planks", "spruce_log", "stripped_spruce_log"),
    ("coarse_dirt", "red_sand", "spruce_log[axis=z]", "stripped_spruce_log[axis=z]",
     "spruce_leaves[persistent=true]", "spruce_planks"),
)
BIRCH_GALLERY = (
    ("sandstone", "smooth_sandstone", "cut_sandstone", "polished_andesite", "polished_diorite", "polished_granite"),
    ("birch_log", "birch_log[axis=z]", "birch_planks", "stripped_birch_log", "stripped_birch_log[axis=z]",
     "smooth_stone"),
    ("birch_leaves[persistent=true]", "sandstone_stairs[facing=north]", "cut_sandstone_slab[type=top]",
     "smooth_stone_slab[type=bottom]", "quartz_block", "smooth_quartz"),
)


def wall_panel(block, x, first_y, z):
    return f"fill {x} {first_y} {z} {x + 1} {first_y + 1} {z} minecraft:{block}"


def phase_two_gallery():
    commands = [
        "gamemode creative @s",
        "gamerule doDaylightCycle false",
        "gamerule doWeatherCycle false",
        "gamerule randomTickSpeed 0",
        "time set noon",
        "weather clear",
        "fill -12 202 8 12 210 37 minecraft:air",
        "fill -12 201 8 12 201 28 minecraft:smooth_stone",
        "fill -10 202 25 10 209 25 minecraft:polished_blackstone",
        "fill -8 201 29 8 201 37 minecraft:grass_block",
    ]
    for row, group in enumerate(PHASE_TWO):
        for column, block in enumerate(group):
            commands.append(wall_panel(block, -8 + column * 3, 208 - row * 3, 24))
    commands.extend([
        "fill -6 202 35 -6 204 35 minecraft:spruce_log",
        "fill -7 205 34 -5 205 36 minecraft:spruce_leaves[persistent=true]",
        "fill 5 202 35 7 202 35 minecraft:stripped_spruce_log[axis=z]",
        "setblock -3 202 34 minecraft:spruce_sapling",
        "setblock 0 202 34 minecraft:fern",
        "setblock 3 202 34 minecraft:poppy",
        "tp @s 0.5 204 12 facing 0.5 205.5 24",
    ])
    return commands


def birch_gallery():
    commands = [
        "gamemode creative @s",
        "gamerule doDaylightCycle false",
        "gamerule doWeatherCycle false",
        "gamerule randomTickSpeed 0",
        "time set noon",
        "weather clear",
        "fill -12 202 43 12 210 80 minecraft:air",
        "fill -12 201 43 12 201 62 minecraft:smooth_stone",
        "fill -10 202 59 10 209 59 minecraft:polished_blackstone",
        "fill -9 201 63 9 201 80 minecraft:grass_block",
    ]
    for row, group in enumerate(BIRCH_GALLERY):
        for column, block in enumerate(group):
            commands.append(wall_panel(block, -8 + 3 * column, 208 - row * 3, 58))
    commands.extend([
        "fill -6 202 69 -6 204 69 minecraft:birch_log",
        "fill -7 205 68 -5 205 70 minecraft:birch_leaves[persistent=true]",
        "fill 5 202 68 7 202 68 minecraft:stripped_birch_log[axis=z]",
        "setblock -3 202 67 minecraft:birch_sapling",
        "setblock 0 202 67 minecraft:lily_of_the_valley",
        "setblock 3 202 67 minecraft:oxeye_daisy",
        "setblock -5 206 79 minecraft:sandstone",
        "setblock -2 206 79 minecraft:quartz_block",
        "setblock 1 206 79 minecraft:birch_log[axis=x]",
        "setblock 4 206 79 minecraft:stripped_birch_log[axis=z]",
        "tp @s 0.5 202 46 facing 0.5 205.5 58",
    ])
    return commands


def canopy_comparison():
    commands = [
        "fill -12 201 81 12 201 106 minecraft:smooth_stone",
    ]
    for x, family in ((-10, "oak"), (-2, "spruce"), (6, "birch")):
        commands.extend([
            f"fill {x} 202 95 {x + 4} 204 96 minecraft:{family}_leaves[persistent=true]",
            f"fill {x + 1} 205 95 {x + 3} 205 96 minecraft:{family}_leaves[persistent=true]",
            f"fill {x + 2} 203 97 {x + 4} 204 98 minecraft:{family}_leaves[persistent=true]",
        ])
    for x, family in ((-3, "oak"), (0, "spruce"), (3, "birch")):
        commands.append(f"setblock {x} 203 104 minecraft:{family}_leaves[persistent=true]")
    commands.append("tp @s 0.5 202 82 facing 0.5 204 95")
    return commands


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
    function.with_name("phase_2.mcfunction").write_text(
        "\n".join(phase_two_gallery()) + "\n", encoding="utf-8"
    )
    function.with_name("phase_2_grove.mcfunction").write_text(
        "tp @s 0.5 202.2 29 facing 0.5 202.8 35\n", encoding="utf-8"
    )
    function.with_name("phase_2_birch.mcfunction").write_text(
        "\n".join(birch_gallery()) + "\n", encoding="utf-8"
    )
    function.with_name("phase_2_birch_grove.mcfunction").write_text(
        "tp @s 0.5 202 62.5 facing 0.5 202.8 68\n", encoding="utf-8"
    )
    function.with_name("phase_2_birch_faces.mcfunction").write_text(
        "tp @s 0.5 202 73 facing 0.5 206.5 79\n", encoding="utf-8"
    )
    function.with_name("phase_2_canopies.mcfunction").write_text(
        "\n".join(canopy_comparison()) + "\n", encoding="utf-8"
    )
    function.with_name("phase_2_canopy_detail.mcfunction").write_text(
        "tp @s 0.5 202 99.4 facing 0.5 202 104\n", encoding="utf-8"
    )
    print(output)


if __name__ == "__main__":
    main()
