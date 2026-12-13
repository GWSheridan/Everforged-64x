"""Build a 1.21.1 datapack to place the current Everforged review room."""

from __future__ import annotations

import argparse
from pathlib import Path

from packlib import CANDLE_ITEMS, write_json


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
JUNGLE_GALLERY = (
    ("jungle_log", "jungle_log[axis=z]", "stripped_jungle_log", "stripped_jungle_log[axis=z]",
     "jungle_planks", "jungle_stairs[facing=north]"),
    ("cobblestone", "mossy_cobblestone", "mossy_cobblestone_slab[type=top]",
     "mossy_cobblestone_stairs[facing=north]", "stone_bricks", "cracked_stone_bricks"),
)
ACACIA_GALLERY = (
    ("acacia_log", "acacia_log[axis=z]", "stripped_acacia_log", "stripped_acacia_log[axis=z]",
     "acacia_planks", "acacia_stairs[facing=north]"),
    ("red_sandstone", "cut_red_sandstone", "smooth_red_sandstone",
     "red_sandstone_stairs[facing=north]", "cut_red_sandstone_slab[type=top]", "red_sandstone_wall"),
    ("mud", "packed_mud", "mud_bricks", "mud_brick_stairs[facing=north]",
     "mud_brick_slab[type=top]", "mud_brick_wall"),
)
DARK_OAK_GALLERY = (
    ("dark_oak_log", "dark_oak_log[axis=z]", "stripped_dark_oak_log", "stripped_dark_oak_log[axis=z]",
     "dark_oak_planks", "dark_oak_stairs[facing=north]"),
    ("red_mushroom_block", "brown_mushroom_block", "mushroom_stem", "mushroom_stem[north=false]",
     "mycelium", "mycelium[snowy=true]"),
    ("deepslate_bricks", "cracked_deepslate_bricks", "deepslate_tiles",
     "deepslate_tile_stairs[facing=north]", "deepslate_brick_slab[type=top]", "deepslate_tile_wall"),
)
MANGROVE_GALLERY = (
    ("mangrove_log", "mangrove_log[axis=z]", "stripped_mangrove_log", "stripped_mangrove_log[axis=z]",
     "mangrove_planks", "mangrove_stairs[facing=north]"),
    ("mangrove_wood", "stripped_mangrove_wood", "muddy_mangrove_roots", "muddy_mangrove_roots[axis=z]",
     "moss_block", "moss_carpet"),
    ("ochre_froglight", "ochre_froglight[axis=z]", "verdant_froglight", "verdant_froglight[axis=z]",
     "pearlescent_froglight", "pearlescent_froglight[axis=z]"),
)
CHERRY_GALLERY = (
    ("cherry_log", "cherry_log[axis=z]", "stripped_cherry_log", "stripped_cherry_log[axis=z]",
     "cherry_planks", "cherry_stairs[facing=north]"),
    ("cherry_wood", "stripped_cherry_wood", "cherry_slab[type=top]", "cherry_fence",
     "pink_terracotta", "white_terracotta"),
)
BAMBOO_GALLERY = (
    ("bamboo_block", "bamboo_block[axis=z]", "stripped_bamboo_block", "stripped_bamboo_block[axis=z]",
     "bamboo_planks", "bamboo_stairs[facing=north]"),
    ("bamboo_block[axis=x]", "stripped_bamboo_block[axis=x]", "bamboo_slab[type=top]",
     "bamboo_mosaic", "bamboo_mosaic_slab[type=top]", "bamboo_mosaic_stairs[facing=north]"),
)
NETHER_GALLERY = (
    ("crimson_stem", "crimson_stem[axis=z]", "stripped_crimson_stem", "stripped_crimson_stem[axis=z]",
     "crimson_planks", "crimson_stairs[facing=north]"),
    ("warped_stem", "warped_stem[axis=z]", "stripped_warped_stem", "stripped_warped_stem[axis=z]",
     "warped_planks", "warped_stairs[facing=north]"),
    ("crimson_nylium", "warped_nylium", "nether_wart_block", "warped_wart_block", "shroomlight", "netherrack"),
)
NETHER_MASONRY_GALLERY = (
    ("blackstone", "polished_blackstone", "gilded_blackstone", "chiseled_polished_blackstone",
     "polished_blackstone_bricks", "cracked_polished_blackstone_bricks"),
    ("nether_bricks", "cracked_nether_bricks", "chiseled_nether_bricks", "red_nether_bricks",
     "blackstone_stairs[facing=north]", "nether_brick_wall"),
    ("polished_basalt", "polished_basalt[axis=z]", "smooth_basalt", "soul_sand", "soul_soil", "glowstone"),
)
COPPER_FINISHES = (
    ("copper_block", "cut_copper", "copper_grate"),
    ("exposed_copper", "exposed_cut_copper", "exposed_copper_grate"),
    ("weathered_copper", "weathered_cut_copper", "weathered_copper_grate"),
    ("oxidized_copper", "oxidized_cut_copper", "oxidized_copper_grate"),
)
COPPER_PREFIXES = ("", "exposed_", "weathered_", "oxidized_")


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


def jungle_gallery():
    commands = [
        "gamemode creative @s",
        "gamerule doDaylightCycle false",
        "gamerule doWeatherCycle false",
        "gamerule randomTickSpeed 0",
        "time set noon",
        "weather clear",
        "fill -12 201 108 12 201 133 minecraft:smooth_stone",
        "fill -10 202 128 10 209 128 minecraft:polished_blackstone",
        "fill -10 201 134 10 201 164 minecraft:grass_block",
    ]
    for row, group in enumerate(JUNGLE_GALLERY):
        for column, block in enumerate(group):
            commands.append(wall_panel(block, -8 + 3 * column, 206 - row * 3, 127))
    commands.extend([
        "fill -6 202 123 -4 202 123 minecraft:mossy_cobblestone_wall",
        "fill -7 202 145 -1 205 145 minecraft:jungle_log",
        "setblock -6 204 144 minecraft:cocoa[age=0,facing=south]",
        "setblock -4 204 144 minecraft:cocoa[age=1,facing=south]",
        "setblock -2 204 144 minecraft:cocoa[age=2,facing=south]",
        "fill 1 202 145 6 206 145 minecraft:cracked_stone_bricks",
        "fill 2 203 144 3 205 144 minecraft:vine[south=true]",
        "fill 4 203 144 4 204 144 minecraft:vine[south=true]",
        "setblock 2 202 143 minecraft:jungle_sapling",
        "setblock -5 206 154 minecraft:jungle_log[axis=x]",
        "setblock -2 206 154 minecraft:stripped_jungle_log[axis=z]",
        "setblock 1 206 154 minecraft:mossy_cobblestone",
        "setblock 4 206 154 minecraft:cracked_stone_bricks",
        "fill -6 202 161 -1 204 163 minecraft:jungle_leaves[persistent=true]",
        "fill -5 205 161 -2 205 162 minecraft:jungle_leaves[persistent=true]",
        "setblock 4 203 161 minecraft:jungle_leaves[persistent=true]",
        "tp @s 0.5 202 116 facing 0.5 203.2 127",
    ])
    return commands


def continuity_floor():
    return [
        "fill -13 201 166 13 201 190 minecraft:smooth_stone",
        "fill -6 201 176 5 201 187 minecraft:grass_block",
        "fill -12 201 176 -8 201 181 minecraft:stone",
        "fill -12 201 183 -8 201 188 minecraft:tuff",
        "fill 7 200 176 12 200 181 minecraft:smooth_stone",
        "fill 7 201 176 12 201 181 minecraft:sand",
        "fill 7 201 183 12 201 188 minecraft:cracked_stone_bricks",
        "fillbiome -16 193 168 16 212 197 minecraft:plains",
        "fill -1 206 169 1 206 170 minecraft:smooth_stone",
        "tp @s 0.5 207 170 facing 0.5 201 182",
    ]


def acacia_gallery():
    commands = [
        "gamemode creative @s",
        "gamerule doDaylightCycle false",
        "gamerule doWeatherCycle false",
        "gamerule randomTickSpeed 0",
        "time set noon",
        "weather clear",
        "fill -12 201 194 12 201 215 minecraft:smooth_stone",
        "fill -10 202 213 10 210 213 minecraft:polished_blackstone",
        "fill -10 201 216 10 201 231 minecraft:grass_block",
        "fillbiome -12 197 216 12 212 231 minecraft:savanna",
        "fill 4 200 226 6 200 228 minecraft:smooth_stone",
        "fill 4 201 226 6 201 228 minecraft:red_sand",
        "setblock -6 202 227 minecraft:acacia_sapling",
        "setblock -2 202 227 minecraft:short_grass",
        "setblock 1 202 227 minecraft:tall_grass[half=lower]",
        "setblock 1 203 227 minecraft:tall_grass[half=upper]",
        "setblock 5 202 227 minecraft:dead_bush",
        "fill -10 201 232 10 201 237 minecraft:smooth_stone",
        "setblock -5 206 237 minecraft:acacia_log[axis=x]",
        "setblock -2 206 237 minecraft:stripped_acacia_log[axis=z]",
        "setblock 1 206 237 minecraft:red_sandstone",
        "setblock 4 206 237 minecraft:mud_bricks",
    ]
    for row, group in enumerate(ACACIA_GALLERY):
        for column, block in enumerate(group):
            commands.append(wall_panel(block, -8 + 3 * column, 208 - row * 3, 212))
    commands.append("tp @s 0.5 202 198.5 facing 0.5 204 212")
    return commands


def acacia_canopy():
    return [
        "fill -10 201 238 10 201 252 minecraft:grass_block",
        "fillbiome -12 197 238 12 212 252 minecraft:savanna",
        "fill -6 202 249 -1 204 251 minecraft:acacia_leaves[persistent=true]",
        "fill -5 205 249 -2 205 251 minecraft:acacia_leaves[persistent=true]",
        "setblock 4 203 248 minecraft:acacia_leaves[persistent=true]",
        "tp @s 0.5 202 240 facing 0.5 202.6 249",
    ]


def acacia_joins():
    return [
        "fill -13 201 254 13 201 275 minecraft:smooth_stone",
        "fill -12 201 263 -5 201 273 minecraft:red_sandstone",
        "fill -3 201 263 3 201 273 minecraft:packed_mud",
        "fill 5 201 263 12 201 273 minecraft:mud_bricks",
        "fill -1 206 257 1 206 258 minecraft:smooth_stone",
        "tp @s 0.5 207 257.5 facing 0.5 201 271",
    ]


def dark_oak_gallery():
    commands = [
        "gamemode creative @s",
        "gamerule doDaylightCycle false",
        "gamerule doWeatherCycle false",
        "gamerule randomTickSpeed 0",
        "time set noon",
        "weather clear",
        "fill -12 201 282 12 201 303 minecraft:smooth_stone",
        "fill -10 202 302 10 210 302 minecraft:light_gray_concrete",
    ]
    for row, group in enumerate(DARK_OAK_GALLERY):
        for column, block in enumerate(group):
            commands.append(wall_panel(block, -8 + 3 * column, 208 - row * 3, 301))
    commands.extend([
        "fill 7 207 301 8 207 301 minecraft:snow",
        "tp @s 0.5 202 287.5 facing 0.5 205 301",
    ])
    return commands


def dark_oak_mushrooms():
    return [
        "fill -11 201 305 11 201 325 minecraft:mycelium",
        "fill -1 201 311 1 201 316 minecraft:grass_block",
        "fillbiome -12 198 305 12 213 325 minecraft:dark_forest",
        "setblock -3 202 314 minecraft:red_mushroom",
        "setblock 0 202 314 minecraft:dark_oak_sapling",
        "setblock 3 202 314 minecraft:brown_mushroom",
        "fill 5 202 320 5 205 320 minecraft:mushroom_stem",
        "fill 3 206 319 7 206 321 minecraft:red_mushroom_block",
        "fill 4 207 319 6 207 321 minecraft:red_mushroom_block",
        "fill -5 202 321 -5 204 321 minecraft:mushroom_stem",
        "fill -7 205 319 -3 205 323 minecraft:brown_mushroom_block[down=false]",
        "tp @s 0.5 202 307.7 facing 0.5 203 319",
    ]


def dark_oak_faces():
    return [
        "fill -12 201 327 12 201 339 minecraft:smooth_stone",
        "setblock -5 206 338 minecraft:brown_mushroom_block[down=false,north=false]",
        "setblock -2 206 338 minecraft:red_mushroom_block[down=false]",
        "setblock 1 206 338 minecraft:dark_oak_log[axis=x]",
        "setblock 4 206 338 minecraft:stripped_dark_oak_log[axis=z]",
        "tp @s 0.5 202 332 facing 0.5 205.5 338",
    ]


def dark_oak_canopy():
    return [
        "fill -12 201 341 12 201 364 minecraft:grass_block",
        "fillbiome -12 198 341 12 213 364 minecraft:dark_forest",
        "fill -5 202 358 -5 204 358 minecraft:dark_oak_log",
        "fill -7 204 356 -2 206 359 minecraft:dark_oak_leaves[persistent=true]",
        "fill -6 207 356 -3 207 358 minecraft:dark_oak_leaves[persistent=true]",
        "setblock 4 204 355 minecraft:dark_oak_leaves[persistent=true]",
        "tp @s 0.5 203 348 facing -0.5 204.4 357",
    ]


def dark_oak_joins():
    commands = [
        "fill -15 201 367 15 201 393 minecraft:smooth_stone",
        "fill -1 210 370 1 210 371 minecraft:barrier",
    ]
    for row, group in enumerate((
        ("dark_oak_planks", "mycelium", "deepslate_tiles"),
        ("red_mushroom_block", "brown_mushroom_block", "deepslate_bricks"),
    )):
        for column, block in enumerate(group):
            x, z = -13 + 9 * column, 376 + 8 * row
            commands.append(f"fill {x} 201 {z} {x + 7} 201 {z + 6} minecraft:{block}")
    commands.append("tp @s 0.5 211 370.5 facing 0.5 201 383")
    return commands


def mangrove_gallery():
    commands = [
        "gamemode creative @s",
        "gamerule doDaylightCycle false",
        "gamerule doWeatherCycle false",
        "gamerule randomTickSpeed 0",
        "time set noon",
        "weather clear",
        "fill -12 201 400 12 201 422 minecraft:smooth_stone",
        "fill -10 202 418 10 210 418 minecraft:gray_concrete",
    ]
    for row, group in enumerate(MANGROVE_GALLERY):
        for column, block in enumerate(group):
            if block == "moss_carpet":
                commands.append("fill 7 204 417 8 204 417 minecraft:moss_block")
                commands.append("fill 7 205 417 8 205 417 minecraft:moss_carpet")
            else:
                commands.append(wall_panel(block, -8 + 3 * column, 208 - row * 3, 417))
    commands.append("tp @s 0.5 202 403.5 facing 0.5 205 417")
    return commands


def mangrove_grove():
    commands = [
        "fillbiome -16 196 423 16 214 450 minecraft:mangrove_swamp",
        "fill -12 199 424 12 201 450 minecraft:mud",
        "fill -10 200 432 10 201 448 minecraft:water",
        "fill -8 200 440 -5 201 442 minecraft:muddy_mangrove_roots",
        "fill -7 202 441 -6 203 441 minecraft:mangrove_roots",
        "fill -7 200 439 -6 201 439 minecraft:mangrove_roots[waterlogged=true]",
        "setblock -5 202 439 minecraft:mangrove_roots",
        "setblock -7 204 441 minecraft:mangrove_log",
        "fill -9 205 440 -5 206 442 minecraft:mangrove_leaves[persistent=true]",
        "setblock -2 202 434 minecraft:lily_pad",
        "setblock 2 202 435 minecraft:lily_pad",
        "setblock 6 202 442 minecraft:lily_pad",
        "setblock -2 201 445 minecraft:moss_block",
        "setblock -2 202 445 minecraft:mangrove_propagule[hanging=false]",
        "setblock 2 200 445 minecraft:mud",
        "setblock 2 201 445 minecraft:mangrove_propagule[hanging=false,waterlogged=true]",
    ]
    for age in range(5):
        x = -4 + age * 2
        commands.extend([
            f"setblock {x} 206 446 minecraft:mangrove_leaves[persistent=true]",
            f"setblock {x} 205 446 minecraft:mangrove_propagule[age={age},hanging=true]",
        ])
    commands.append("tp @s 0.5 202 426.5 facing 0.5 203.5 442")
    return commands


def mangrove_propagule_detail():
    return [
        "fill -2 202 438 2 202 439 minecraft:barrier",
        "tp @s 0.5 203 439.5 facing 0.5 203.8 446",
    ]


def mangrove_faces():
    return [
        "fill -12 201 452 12 201 465 minecraft:smooth_stone",
        "setblock -6 206 463 minecraft:mangrove_log[axis=x]",
        "setblock -3 206 463 minecraft:stripped_mangrove_log[axis=z]",
        "setblock 0 206 463 minecraft:muddy_mangrove_roots[axis=x]",
        "setblock 3 206 463 minecraft:mangrove_roots",
        "setblock 6 206 463 minecraft:pearlescent_froglight[axis=z]",
        "tp @s 0.5 202 455.5 facing 0.5 205.5 463",
    ]


def mangrove_canopy():
    return [
        "fill -12 201 467 12 201 488 minecraft:moss_block",
        "fillbiome -16 196 467 16 214 488 minecraft:mangrove_swamp",
        "fill -5 202 483 -5 204 483 minecraft:mangrove_log",
        "fill -7 204 480 -2 206 483 minecraft:mangrove_leaves[persistent=true]",
        "fill -6 207 480 -3 207 482 minecraft:mangrove_leaves[persistent=true]",
        "setblock 4 204 479 minecraft:mangrove_leaves[persistent=true]",
        "tp @s 0.5 203 472.5 facing -0.5 204.4 481",
    ]


def mangrove_joins():
    commands = [
        "fill -15 201 490 15 201 515 minecraft:smooth_stone",
        "fill -1 210 492 1 210 493 minecraft:barrier",
    ]
    for row, group in enumerate((
        ("mangrove_planks", "moss_block", "muddy_mangrove_roots"),
        ("ochre_froglight", "verdant_froglight", "pearlescent_froglight"),
    )):
        for column, block in enumerate(group):
            x, z = -13 + 9 * column, 498 + 8 * row
            commands.append(f"fill {x} 201 {z} {x + 7} 201 {z + 6} minecraft:{block}")
    commands.append("tp @s 0.5 211 492.5 facing 0.5 201 505")
    return commands


def cherry_gallery():
    commands = [
        "gamemode creative @s",
        "gamerule doDaylightCycle false",
        "gamerule doWeatherCycle false",
        "gamerule randomTickSpeed 0",
        "time set noon",
        "weather clear",
        "fill -12 201 520 12 201 544 minecraft:smooth_stone",
        "fill -10 202 541 10 208 541 minecraft:gray_concrete",
    ]
    for row, group in enumerate(CHERRY_GALLERY):
        for column, block in enumerate(group):
            commands.append(wall_panel(block, -8 + 3 * column, 206 - row * 3, 540))
    commands.append("tp @s 0.5 202 526.5 facing 0.5 204 540")
    return commands


def cherry_garden():
    commands = [
        "fill -12 201 546 12 201 572 minecraft:grass_block",
        "fillbiome -16 196 546 16 213 572 minecraft:cherry_grove",
        "fill -1 208 547 1 208 548 minecraft:barrier",
        "setblock -8 202 558 minecraft:cherry_sapling",
        "setblock 8 202 558 minecraft:cherry_sapling",
    ]
    for row, facing in enumerate(("north", "east", "south", "west")):
        for amount in range(1, 5):
            x, z = -6 + 4 * (amount - 1), 557 + 4 * row
            commands.append(f"setblock {x} 202 {z} minecraft:pink_petals[facing={facing},flower_amount={amount}]")
    commands.append("tp @s 0.5 209 547.5 facing 0.5 202 563")
    return commands


def cherry_petal_detail():
    return [
        "fill -1 207 551 1 207 552 minecraft:barrier",
        "tp @s 0.5 208 552 facing 0.5 202 558",
    ]


def cherry_faces():
    return [
        "fill -12 201 574 12 201 587 minecraft:smooth_stone",
        "setblock -5 206 584 minecraft:cherry_log[axis=x]",
        "setblock -2 206 584 minecraft:stripped_cherry_log[axis=z]",
        "setblock 1 206 584 minecraft:pink_terracotta",
        "setblock 4 206 584 minecraft:white_terracotta",
        "tp @s 0.5 202 578 facing 0.5 205.5 584",
    ]


def cherry_canopy():
    return [
        "fill -12 201 589 12 201 609 minecraft:grass_block",
        "fillbiome -16 196 589 16 214 609 minecraft:cherry_grove",
        "fill -5 202 604 -5 205 604 minecraft:cherry_log",
        "fill -7 204 601 -2 206 605 minecraft:cherry_leaves[persistent=true]",
        "fill -6 207 601 -3 207 604 minecraft:cherry_leaves[persistent=true]",
        "setblock 4 204 600 minecraft:cherry_leaves[persistent=true]",
        "setblock 3 202 602 minecraft:cherry_sapling",
        "tp @s 0.5 203 593.5 facing -0.5 204.4 602",
    ]


def cherry_joins():
    commands = [
        "fill -15 201 611 15 201 638 minecraft:smooth_stone",
        "fill -1 210 614 1 210 615 minecraft:barrier",
    ]
    for column, block in enumerate(("cherry_planks", "pink_terracotta", "white_terracotta")):
        x = -13 + 9 * column
        commands.extend([
            f"fill {x} 201 620 {x + 7} 201 632 minecraft:{block}",
            f"fill {x} 202 632 {x + 7} 207 632 minecraft:{block}",
        ])
    commands.append("tp @s 0.5 211 614.5 facing 0.5 203 628")
    return commands


def bamboo_gallery():
    commands = [
        "gamemode creative @s",
        "gamerule doDaylightCycle false",
        "gamerule doWeatherCycle false",
        "gamerule randomTickSpeed 0",
        "time set noon",
        "weather clear",
        "fill -12 201 644 12 201 668 minecraft:smooth_stone",
        "fill -10 202 665 10 208 665 minecraft:gray_concrete",
    ]
    for row, group in enumerate(BAMBOO_GALLERY):
        for column, block in enumerate(group):
            commands.append(wall_panel(block, -8 + 3 * column, 206 - row * 3, 664))
    commands.append("tp @s 0.5 202 650.5 facing 0.5 204 664")
    return commands


def bamboo_garden():
    commands = [
        "fill -12 201 671 12 201 700 minecraft:grass_block",
        "fillbiome -16 196 671 16 214 700 minecraft:bamboo_jungle",
        "fill -1 207 674 1 207 675 minecraft:barrier",
        "setblock -4 202 681 minecraft:bamboo_sapling",
        "setblock 0 202 681 minecraft:bamboo_sapling",
        "setblock 4 202 681 minecraft:potted_bamboo",
    ]
    for stage in (0, 1):
        z = 686 + 6 * stage
        for age in (0, 1):
            for column, leaves in enumerate(("none", "small", "large")):
                x = -8 + 3 * (3 * age + column)
                commands.extend([
                    f"fill {x} 202 {z} {x} 203 {z} minecraft:bamboo[age={age},leaves=none,stage=0]",
                    f"setblock {x} 204 {z} minecraft:bamboo[age={age},leaves={leaves},stage={stage}]",
                ])
    commands.append("tp @s 0.5 208 674.5 facing 0.5 203 688")
    return commands


def bamboo_scaffolding():
    commands = [
        "fill -12 201 703 12 201 731 minecraft:smooth_stone",
        "fill -4 202 723 -4 206 723 minecraft:scaffolding[distance=0]",
        "fill 4 202 723 4 206 723 minecraft:scaffolding[distance=0]",
    ]
    for x in range(-4, 5):
        for z in range(721, 726):
            distance = 4 - abs(x) + abs(z - 723)
            if distance:
                commands.append(f"setblock {x} 206 {z} minecraft:scaffolding[distance={distance},bottom=true]")
    commands.extend([
        "fill -1 210 714 1 210 715 minecraft:barrier",
        "tp @s 0.5 211 714.5 facing 0.5 206.7 722.5",
    ])
    return commands


def bamboo_faces():
    return [
        "fill -12 201 734 12 201 747 minecraft:smooth_stone",
        "setblock -5 206 745 minecraft:bamboo_block[axis=x]",
        "setblock -2 206 745 minecraft:stripped_bamboo_block[axis=z]",
        "setblock 1 206 745 minecraft:bamboo_mosaic",
        "setblock 4 206 745 minecraft:bamboo_mosaic_stairs[facing=south,half=top]",
        "tp @s 0.5 202 739 facing 0.5 205.5 745",
    ]


def bamboo_joins():
    commands = [
        "fill -15 201 750 15 201 777 minecraft:smooth_stone",
        "fill -1 210 753 1 210 754 minecraft:barrier",
    ]
    for column, block in enumerate(("bamboo_mosaic", "bamboo_planks", "bamboo_block")):
        x = -13 + 9 * column
        floor = f"{block}[axis=z]" if block == "bamboo_block" else block
        commands.extend([
            f"fill {x} 201 759 {x + 7} 201 771 minecraft:{floor}",
            f"fill {x} 202 771 {x + 7} 207 771 minecraft:{block}",
        ])
    commands.append("tp @s 0.5 211 753.5 facing 0.5 203 767")
    return commands


def nether_gallery():
    commands = [
        "gamerule randomTickSpeed 0",
        "fill -12 139 38 12 139 65 minecraft:smooth_stone",
        "fill -10 140 59 10 148 59 minecraft:gray_concrete",
        "fill -10 150 54 10 150 58 minecraft:light[level=15] replace minecraft:air",
        "fill -10 143 54 10 143 54 minecraft:light[level=15] replace minecraft:air",
    ]
    for row, group in enumerate(NETHER_GALLERY):
        for column, block in enumerate(group):
            commands.append(wall_panel(block, -8 + 3 * column, 146 - row * 3, 58))
    commands.append("tp @s 0.5 140 44.5 facing 0.5 143.5 58")
    return commands


def nether_forest(family, wart, start):
    trunk_z = start + 15
    commands = [
        f"fillbiome -16 135 {start} 16 152 {start + 24} minecraft:{family}_forest",
        f"fill -11 139 {start} 11 139 {start + 24} minecraft:{family}_nylium",
        f"fill -6 140 {trunk_z} -6 145 {trunk_z} minecraft:{family}_stem",
        f"fill 5 140 {trunk_z + 2} 5 144 {trunk_z + 2} minecraft:{family}_stem",
        f"fill -10 145 {trunk_z - 2} -2 146 {trunk_z + 3} minecraft:{wart}",
        f"fill -9 147 {trunk_z - 1} -3 147 {trunk_z + 2} minecraft:{wart}",
        f"fill 2 144 {trunk_z} 8 145 {trunk_z + 4} minecraft:{wart}",
        f"fill 3 146 {trunk_z + 1} 7 146 {trunk_z + 3} minecraft:{wart}",
        f"setblock -4 145 {trunk_z - 2} minecraft:shroomlight",
        f"setblock 4 144 {trunk_z} minecraft:shroomlight",
        f"setblock 0 139 {start + 7} minecraft:shroomlight",
        f"setblock -5 140 {start + 8} minecraft:{family}_roots",
        f"setblock -3 140 {start + 8} minecraft:{family}_fungus",
        f"setblock 3 140 {start + 9} minecraft:{family}_roots",
        f"setblock 5 140 {start + 9} minecraft:{family}_fungus",
    ]
    if family == "warped":
        commands.append(f"setblock 0 140 {start + 9} minecraft:nether_sprouts")
    commands.append(f"tp @s 0.5 140 {start + 2.5} facing 0.5 142.1 {trunk_z}")
    return commands


def nether_faces():
    commands = [
        "fill -13 139 124 13 139 145 minecraft:smooth_stone",
        "fill -12 143 135 12 143 135 minecraft:light[level=15] replace minecraft:air",
        "fill -12 148 139 12 148 139 minecraft:light[level=15] replace minecraft:air",
    ]
    materials = ("crimson_stem[axis=x]", "stripped_crimson_stem[axis=z]",
                 "warped_stem[axis=x]", "stripped_warped_stem[axis=z]", "crimson_nylium", "warped_nylium")
    for column, block in enumerate(materials):
        commands.append(f"setblock {-8 + 3 * column} 144 140 minecraft:{block}")
    commands.append("tp @s 0.5 140 131.5 facing 0.5 143.7 140")
    return commands


def nether_joins():
    commands = [
        "fill -19 139 149 19 139 178 minecraft:smooth_stone",
        "fill -1 148 152 1 148 153 minecraft:barrier",
        "fill -17 147 158 17 147 175 minecraft:light[level=15] replace minecraft:air",
        "fill -17 142 158 17 142 158 minecraft:light[level=15] replace minecraft:air",
    ]
    for column, block in enumerate(("crimson_planks", "crimson_nylium", "warped_nylium", "warped_planks")):
        x = -17 + 9 * column
        commands.extend([
            f"fill {x} 139 160 {x + 7} 139 174 minecraft:{block}",
            f"fill {x} 140 174 {x + 7} 145 174 minecraft:{block}",
        ])
    commands.append("tp @s 0.5 149 152.5 facing 0.5 141 169")
    return commands


def nether_masonry_gallery():
    commands = [
        "fill -13 139 185 13 139 217 minecraft:smooth_stone",
        "fill -10 140 207 10 148 207 minecraft:gray_concrete",
        "fill -10 150 203 10 150 206 minecraft:light[level=15] replace minecraft:air",
        "fill -10 143 202 10 143 202 minecraft:light[level=15] replace minecraft:air",
    ]
    for row, group in enumerate(NETHER_MASONRY_GALLERY):
        for column, block in enumerate(group):
            commands.append(wall_panel(block, -8 + 3 * column, 146 - row * 3, 206))
    commands.append("tp @s 0.5 140 192.5 facing 0.5 143.5 206")
    return commands


def basalt_deltas():
    return [
        "fillbiome -16 132 224 16 154 253 minecraft:basalt_deltas",
        "fill -12 139 224 12 139 251 minecraft:blackstone",
        "fill -3 139 229 3 139 246 minecraft:smooth_basalt",
        "fill -12 140 246 12 141 253 minecraft:blackstone",
        "fill -9 140 238 -6 144 243 minecraft:basalt",
        "fill -8 145 239 -7 147 242 minecraft:basalt",
        "fill -3 140 243 -1 145 246 minecraft:polished_basalt",
        "fill 2 140 241 6 141 245 minecraft:smooth_basalt",
        "fill 3 142 242 5 143 244 minecraft:smooth_basalt",
        "fill 8 140 235 8 142 242 minecraft:polished_basalt[axis=z]",
        "fill -11 140 245 -9 140 247 minecraft:lava",
        "fill 9 140 246 11 140 248 minecraft:lava",
        "setblock 0 140 242 minecraft:gilded_blackstone",
        "setblock -5 140 233 minecraft:glowstone",
        "setblock 6 140 233 minecraft:glowstone",
        "tp @s 0.5 140 228.5 facing 0.5 141.4 242",
    ]


def soul_sand_valley():
    return [
        "fillbiome -16 132 258 16 154 288 minecraft:soul_sand_valley",
        "fill -12 139 258 12 139 285 minecraft:soul_soil",
        "fill -6 139 262 4 139 283 minecraft:soul_sand",
        "fill -12 140 281 12 141 285 minecraft:soul_soil",
        "fill -9 140 270 -9 144 270 minecraft:basalt",
        "fill -8 140 273 -8 143 273 minecraft:basalt",
        "fill 6 140 278 10 140 281 minecraft:bone_block[axis=x]",
        "fill 7 141 278 7 144 278 minecraft:bone_block",
        "fill 9 141 281 9 144 281 minecraft:bone_block",
        "setblock -4 140 269 minecraft:soul_fire",
        "setblock 4 140 272 minecraft:soul_fire",
        "setblock -5 140 276 minecraft:soul_fire",
        "setblock 2 143 281 minecraft:glowstone",
        "setblock 3 143 281 minecraft:glowstone",
        "setblock 2 144 281 minecraft:glowstone",
        "setblock 1 145 281 minecraft:blackstone",
        "fill 2 145 281 4 145 281 minecraft:blackstone",
        "setblock -8 139 265 minecraft:glowstone",
        "setblock 7 139 265 minecraft:glowstone",
        "tp @s 0.5 140 262.5 facing 0.5 141 276",
    ]


def nether_masonry_faces():
    commands = [
        "fill -13 139 293 13 139 315 minecraft:smooth_stone",
        "fill -12 143 304 12 143 304 minecraft:light[level=15] replace minecraft:air",
        "fill -12 148 309 12 148 309 minecraft:light[level=15] replace minecraft:air",
    ]
    materials = ("blackstone", "polished_basalt[axis=x]", "polished_basalt[axis=z]",
                 "blackstone_slab[type=top]", "polished_blackstone_brick_stairs[facing=south]",
                 "red_nether_brick_slab[type=top]", "glowstone")
    for column, block in enumerate(materials):
        commands.append(f"setblock {-9 + 3 * column} 144 309 minecraft:{block}")
    commands.append("tp @s 0.5 140 300.5 facing 0.5 143.7 309")
    return commands


def nether_masonry_joins(start, materials, cracked_column):
    commands = [
        f"fill -19 139 {start} 19 139 {start + 29} minecraft:smooth_stone",
        f"fill -1 148 {start + 3} 1 148 {start + 4} minecraft:barrier",
        f"fill -17 147 {start + 9} 17 147 {start + 26} minecraft:light[level=15] replace minecraft:air",
        f"fill -17 142 {start + 9} 17 142 {start + 9} minecraft:light[level=15] replace minecraft:air",
    ]
    for column, block in enumerate(materials):
        x = -17 + 9 * column
        floor = "polished_basalt[axis=z]" if block == "polished_basalt" else block
        commands.extend([
            f"fill {x} 139 {start + 11} {x + 7} 139 {start + 25} minecraft:{floor}",
            f"fill {x} 140 {start + 25} {x + 7} 145 {start + 25} minecraft:{block}",
        ])
    # Place regular bricks among the cracked blocks to show the shared course alignment.
    cracked_x = -17 + 9 * cracked_column
    regular_bricks = materials[cracked_column - 1]
    for offset, y in ((0, 142), (3, 144), (5, 141), (6, 143)):
        commands.append(f"setblock {cracked_x + offset} {y} {start + 25} minecraft:{regular_bricks}")
    commands.append(f"tp @s 0.5 149 {start + 3.5} facing 0.5 141 {start + 20}")
    return commands


def nether_ores():
    return [
        "gamerule randomTickSpeed 0",
        "fillbiome -16 132 392 16 154 434 minecraft:nether_wastes",
        "fill -13 139 392 13 139 434 minecraft:netherrack",
        "fill -12 140 415 12 148 419 minecraft:netherrack",
        "fill -12 148 410 -8 148 422 minecraft:netherrack",
        "fill 7 147 411 12 147 422 minecraft:netherrack",
        "fill -10 140 413 -7 142 415 minecraft:netherrack",
        "fill -8 142 414 -6 143 415 minecraft:nether_gold_ore",
        "setblock -4 144 415 minecraft:nether_gold_ore",
        "fill -2 142 415 0 144 415 minecraft:nether_quartz_ore",
        "setblock 2 145 415 minecraft:nether_quartz_ore",
        "fill 5 141 415 6 143 415 minecraft:ancient_debris",
        "setblock 7 143 413 minecraft:ancient_debris",
        "setblock -7 139 403 minecraft:glowstone",
        "setblock 0 139 406 minecraft:glowstone",
        "setblock 7 139 403 minecraft:glowstone",
        "fill -9 146 411 9 146 412 minecraft:light[level=15] replace minecraft:air",
        "tp @s 0.5 140.5 404.5 facing 0.5 143 415",
    ]


def nether_wart_rows():
    commands = [
        "fill -13 139 437 13 139 467 minecraft:polished_blackstone",
        "fill -9 147 444 9 147 460 minecraft:light[level=15] replace minecraft:air",
        "fill -9 144 443 9 144 443 minecraft:light[level=15] replace minecraft:air",
        "fill -10 139 448 10 139 455 minecraft:soul_sand",
    ]
    for age in range(4):
        x = -9 + 5 * age
        commands.append(f"fill {x} 140 448 {x + 2} 140 455 minecraft:nether_wart[age={age}]")
    commands.append("tp @s 0.5 141 441.5 facing 0.5 140.5 452")
    return commands


def nether_vines():
    commands = [
        "fill -12 139 470 12 139 503 minecraft:polished_blackstone",
        "fill -9 140 487 9 148 488 minecraft:gray_concrete",
        "fill -8 147 484 -1 147 486 minecraft:crimson_nylium",
        "fill 2 139 483 8 139 486 minecraft:warped_nylium",
        "fill -9 143 479 9 143 479 minecraft:light[level=15] replace minecraft:air",
        "fill -9 150 480 9 150 486 minecraft:light[level=15] replace minecraft:air",
    ]
    for x, tip in ((-7, 142), (-4, 143), (-2, 140)):
        commands.extend([
            f"fill {x} 140 485 {x} 146 485 minecraft:air",
            f"fill {x} {tip + 1} 485 {x} 146 485 minecraft:weeping_vines_plant",
            f"setblock {x} {tip} 485 minecraft:weeping_vines[age=0]",
        ])
    for x, tip in ((3, 143), (5, 145), (7, 146)):
        commands.extend([
            f"fill {x} 140 485 {x} 172 485 minecraft:air",
            f"fill {x} 140 485 {x} {tip - 1} 485 minecraft:twisting_vines_plant",
            f"setblock {x} {tip} 485 minecraft:twisting_vines[age=0]",
        ])
    commands.append("tp @s 0.5 141 475.5 facing 0.5 143.5 485")
    return commands


def nether_quartz_faces():
    commands = [
        "fill -13 139 506 13 139 531 minecraft:polished_blackstone",
        "fill -8 143 516 8 143 516 minecraft:light[level=15] replace minecraft:air",
        "fill -8 148 519 8 148 519 minecraft:light[level=15] replace minecraft:air",
    ]
    materials = ("ancient_debris", "chiseled_quartz_block", "quartz_pillar[axis=x]",
                 "quartz_pillar[axis=z]", "quartz_bricks")
    for column, block in enumerate(materials):
        commands.append(f"setblock {-6 + 3 * column} 144 520 minecraft:{block}")
    commands.append("tp @s 0.5 140 513.5 facing 0.5 144 520")
    return commands


def nether_quartz_joins():
    commands = [
        "fill -19 139 535 19 139 562 minecraft:polished_blackstone",
        "fill -1 147 539 1 147 540 minecraft:barrier",
        "fill -17 149 544 17 149 556 minecraft:light[level=15] replace minecraft:air",
        "fill -17 144 545 17 144 545 minecraft:light[level=15] replace minecraft:air",
    ]
    for column, block in enumerate(("quartz_block", "quartz_bricks", "quartz_pillar", "chiseled_quartz_block")):
        x = -17 + 9 * column
        floor = "quartz_pillar[axis=z]" if block == "quartz_pillar" else block
        commands.extend([
            f"fill {x} 139 546 {x + 7} 139 558 minecraft:{floor}",
            f"fill {x} 140 558 {x + 7} 145 558 minecraft:{block}",
        ])
    commands.append("tp @s 0.5 148 539.5 facing 0.5 141 552")
    return commands


def end_city_gallery():
    return [
        "gamerule randomTickSpeed 0",
        "fillbiome -16 132 1176 16 154 1207 minecraft:end_highlands",
        "fill -13 139 1176 13 139 1206 minecraft:end_stone",
        "fill -9 139 1186 9 139 1202 minecraft:end_stone_bricks",
        "fill -9 140 1197 9 146 1197 minecraft:purpur_block",
        "fill -7 140 1197 7 145 1197 minecraft:air",
        "fill -8 140 1197 -8 145 1197 minecraft:purpur_pillar",
        "fill 8 140 1197 8 145 1197 minecraft:purpur_pillar",
        "fill -8 146 1197 8 146 1197 minecraft:purpur_pillar[axis=x]",
        "fill -6 140 1200 6 145 1200 minecraft:end_stone_bricks",
        "fill -2 140 1200 2 143 1200 minecraft:air",
        "setblock -5 140 1190 minecraft:end_rod[facing=up]",
        "setblock 5 140 1190 minecraft:end_rod[facing=up]",
        "setblock -8 145 1196 minecraft:end_rod[facing=north]",
        "setblock 8 145 1198 minecraft:end_rod[facing=south]",
        "setblock -7 144 1197 minecraft:end_rod[facing=east]",
        "setblock 7 144 1197 minecraft:end_rod[facing=west]",
        "setblock 0 145 1197 minecraft:end_rod[facing=down]",
        "tp @s 0.5 140 1183.5 facing 0.5 143.2 1197",
        "gamemode creative @s",
    ]


def end_chorus_garden():
    commands = [
        "fillbiome -19 132 1211 19 161 1250 minecraft:end_highlands",
        "fill -15 139 1211 15 139 1246 minecraft:end_stone",
        "fill -16 140 1212 16 162 1250 minecraft:air replace minecraft:chorus_plant",
        "fill -16 140 1212 16 162 1250 minecraft:air replace minecraft:chorus_flower",
        "fill -10 147 1218 10 147 1236 minecraft:light[level=15] replace minecraft:air",
        "fill -10 143 1220 10 143 1220 minecraft:light[level=15] replace minecraft:air",
        "fill -6 140 1232 -6 143 1232 minecraft:chorus_plant[down=true,up=true]",
        "setblock -6 144 1232 minecraft:chorus_plant[down=true,east=true,west=true]",
        "setblock -5 144 1232 minecraft:chorus_plant[west=true,up=true]",
        "setblock -5 145 1232 minecraft:chorus_plant[down=true,up=true]",
        "setblock -5 146 1232 minecraft:chorus_flower[age=3]",
        "setblock -7 144 1232 minecraft:chorus_plant[east=true,up=true]",
        "setblock -7 145 1232 minecraft:chorus_flower[age=0]",
        "fill 6 140 1232 6 142 1232 minecraft:chorus_plant[down=true,up=true]",
        "setblock 6 143 1232 minecraft:chorus_plant[down=true,north=true,west=true]",
        "setblock 5 143 1232 minecraft:chorus_plant[east=true,up=true]",
        "setblock 5 144 1232 minecraft:chorus_plant[down=true,up=true]",
        "setblock 5 145 1232 minecraft:chorus_flower[age=5]",
        "setblock 6 143 1231 minecraft:chorus_plant[south=true,up=true]",
        "setblock 6 144 1231 minecraft:chorus_flower[age=2]",
    ]
    for age in range(6):
        commands.append(f"setblock {-5 + 2 * age} 140 1227 minecraft:chorus_flower[age={age}]")
    commands.append("tp @s 0.5 140 1221.5 facing 0.5 142.2 1232")
    return commands


def end_city_faces():
    commands = [
        "fill -13 139 1252 13 139 1280 minecraft:obsidian",
        "fill -3 149 1258 3 149 1261 minecraft:barrier",
        "fill -9 143 1262 9 143 1262 minecraft:light[level=15] replace minecraft:air",
        "fill -9 148 1267 9 148 1267 minecraft:light[level=15] replace minecraft:air",
    ]
    for column, block in enumerate(("end_stone_bricks", "purpur_block", "purpur_pillar",
                                    "purpur_pillar[axis=z]", "purpur_stairs[facing=south]",
                                    "end_stone_brick_slab[type=top]", "end_stone_brick_wall")):
        commands.append(f"setblock {-9 + 3 * column} 144 1268 minecraft:{block}")
    commands.append("tp @s 0.5 140 1259.5 facing 0.5 144 1268")
    return commands


def end_city_joins():
    commands = [
        "fill -19 139 1282 19 139 1310 minecraft:obsidian",
        "fill -1 147 1286 1 147 1287 minecraft:barrier",
        "fill -17 149 1290 17 149 1306 minecraft:light[level=15] replace minecraft:air",
        "fill -17 144 1290 17 144 1290 minecraft:light[level=15] replace minecraft:air",
    ]
    for column, block in enumerate(("end_stone", "end_stone_bricks", "purpur_block", "purpur_pillar")):
        x = -17 + 9 * column
        floor = "purpur_pillar[axis=z]" if block == "purpur_pillar" else block
        commands.extend([
            f"fill {x} 139 1292 {x + 7} 139 1306 minecraft:{floor}",
            f"fill {x} 140 1306 {x + 7} 145 1306 minecraft:{block}",
        ])
    commands.append("tp @s 0.5 148 1286.5 facing 0.5 141 1300")
    return commands


def trial_chambers_gallery():
    commands = [
        "gamerule doDaylightCycle false",
        "gamerule doWeatherCycle false",
        "gamerule randomTickSpeed 0",
        "time set noon",
        "weather clear",
        "fill -15 201 792 15 201 827 minecraft:polished_tuff",
        "fill -11 202 819 11 211 819 minecraft:tuff_bricks",
        "fill -11 202 821 11 211 821 minecraft:light_blue_concrete",
        "fill -9 202 819 8 203 819 minecraft:air",
    ]
    for column, (plain, cut, grate) in enumerate(COPPER_FINISHES):
        x = -9 + 5 * column
        commands.extend([
            f"fill {x} 208 818 {x + 2} 209 818 minecraft:{plain}",
            f"fill {x} 205 818 {x + 2} 206 818 minecraft:{cut}",
            f"setblock {x + 1} 208 818 minecraft:waxed_{plain}",
            f"setblock {x + 1} 205 818 minecraft:waxed_{cut}",
            f"fill {x} 202 818 {x + 2} 203 818 minecraft:{grate}",
        ])
    commands.extend([
        "tp @s 0.5 203 803.5 facing 0.5 206 818",
        "gamemode creative @s",
    ])
    return commands


def trial_tuff_faces():
    commands = [
        "fill -13 201 832 13 201 863 minecraft:polished_tuff",
        "fill -2 212 836 2 212 840 minecraft:barrier",
    ]
    blocks = ("chiseled_tuff", "chiseled_tuff_bricks", "tuff_brick_wall",
              "waxed_cut_copper_stairs[facing=south]", "waxed_weathered_cut_copper_slab[type=top]",
              "waxed_oxidized_copper")
    for column, block in enumerate(blocks):
        commands.append(f"setblock {-8 + 3 * column} 207 850 minecraft:{block}")
    commands.append("tp @s 0.5 202 841.5 facing 0.5 207 850")
    return commands


def trial_copper_joins(start, materials):
    commands = [
        f"fill -19 201 {start} 19 201 {start + 28} minecraft:polished_tuff",
        f"fill -1 209 {start + 3} 1 209 {start + 4} minecraft:barrier",
    ]
    for column, block in enumerate(materials):
        x = -17 + 9 * column
        commands.extend([
            f"fill {x} 201 {start + 11} {x + 7} 201 {start + 25} minecraft:{block}",
            f"fill {x} 202 {start + 25} {x + 7} 207 {start + 25} minecraft:{block}",
        ])
    commands.append(f"tp @s 0.5 210 {start + 3.5} facing 0.5 203 {start + 20}")
    return commands


def trial_grates():
    commands = [
        "fill -13 201 937 13 201 970 minecraft:polished_tuff",
        "fill -11 202 955 11 209 955 minecraft:cyan_concrete",
        "fill -11 202 955 11 205 955 minecraft:white_concrete",
        "fill -11 201 958 -10 201 960 minecraft:chiseled_tuff",
        "fill 10 201 958 11 201 960 minecraft:chiseled_tuff_bricks",
    ]
    for column, (_, _, grate) in enumerate(COPPER_FINISHES):
        x = -9 + 5 * column
        commands.extend([
            f"fill {x} 202 952 {x + 2} 207 952 minecraft:{grate}",
            f"fill {x} 207 942 {x + 2} 207 949 minecraft:{grate}",
            f"setblock {x + 1} 205 952 minecraft:waxed_{grate}",
        ])
        if column < len(COPPER_FINISHES) - 1:
            next_grate = COPPER_FINISHES[column + 1][2]
            commands.append(f"setblock {x + 1} 206 952 minecraft:{next_grate}")
    commands.append("tp @s 0.5 202 943.5 facing 0.5 204.8 952")
    return commands


def copper_door_pair(block, x, z, facing, hinge, opened):
    properties = f"facing={facing},hinge={hinge},open={str(opened).lower()},powered=false"
    return [
        f"setblock {x} 202 {z} minecraft:{block}[half=lower,{properties}]",
        f"setblock {x} 203 {z} minecraft:{block}[half=upper,{properties}]",
    ]


def copper_door_gallery():
    commands = [
        "gamerule doDaylightCycle false",
        "gamerule doWeatherCycle false",
        "gamerule randomTickSpeed 0",
        "time set noon",
        "weather clear",
        "fill -14 201 984 14 201 1018 minecraft:polished_tuff",
        "fill -12 202 1005 12 207 1005 minecraft:tuff_bricks",
        "fill -11 202 1008 11 203 1008 minecraft:light_blue_concrete",
    ]
    for column, prefix in enumerate(COPPER_PREFIXES):
        x = -9 + 5 * column
        commands.extend([
            f"fill {x} 202 1005 {x + 1} 203 1005 minecraft:air",
            f"fill {x - 1} 202 1005 {x - 1} 207 1005 minecraft:{prefix}chiseled_copper",
            f"fill {x} 204 1005 {x + 1} 204 1005 minecraft:{prefix}chiseled_copper",
        ])
        commands.extend(copper_door_pair(f"{prefix}copper_door", x, 1005, "north", "left", False))
        commands.extend(copper_door_pair(f"waxed_{prefix}copper_door", x + 1, 1005, "north", "right", False))
    commands.extend([
        "tp @s 0.5 202 993.5 facing 0.5 203.8 1005",
        "gamemode creative @s",
    ])
    return commands


def copper_open_doors():
    commands = [
        "fill -14 201 1022 14 201 1054 minecraft:tuff_bricks",
        "fill -12 202 1048 12 205 1048 minecraft:cyan_concrete",
        "fill -12 202 1048 12 203 1048 minecraft:white_concrete",
    ]
    for column, (prefix, facing) in enumerate(zip(COPPER_PREFIXES, ("north", "east", "south", "west"))):
        x = -9 + 5 * column
        commands.extend(copper_door_pair(f"{prefix}copper_door", x, 1045, facing, "left", True))
        commands.extend(copper_door_pair(f"waxed_{prefix}copper_door", x + 1, 1045, facing, "right", True))
        commands.append(f"setblock {x + 1} 201 1045 minecraft:{prefix}chiseled_copper")
    commands.append("tp @s 0.5 203 1035.5 facing 0.5 202.9 1045")
    return commands


def copper_trapdoors():
    commands = [
        "fill -14 201 1058 14 201 1096 minecraft:polished_tuff",
        "fill -10 202 1081 10 208 1081 minecraft:light_blue_concrete",
        "fill -10 202 1081 10 204 1081 minecraft:white_concrete",
        "fill -1 212 1065 1 212 1067 minecraft:barrier",
    ]
    for column, (prefix, facing) in enumerate(zip(COPPER_PREFIXES, ("north", "east", "south", "west"))):
        x = -9 + 5 * column
        block = f"{prefix}copper_trapdoor"
        commands.extend([
            f"fill {x} 206 1071 {x + 2} 206 1077 minecraft:{block}[facing=north,half=bottom,open=false]",
            f"setblock {x + 1} 206 1074 minecraft:waxed_{block}[facing=south,half=bottom,open=false]",
            f"setblock {x} 203 1079 minecraft:{block}[facing={facing},half=bottom,open=true]",
            f"setblock {x + 1} 203 1079 minecraft:waxed_{block}[facing={facing},half=top,open=true]",
        ])
    commands.append("tp @s 0.5 202 1067.5 facing 0.5 204.5 1078")
    return commands


def copper_powered_hardware():
    commands = [
        "fill -9 201 1098 9 201 1122 minecraft:tuff_bricks",
        "setblock -3 202 1112 minecraft:air",
        "setblock 4 202 1112 minecraft:air",
    ]
    commands.extend(copper_door_pair("waxed_weathered_copper_door", -4, 1112, "north", "left", False))
    commands.extend([
        "setblock 3 202 1112 minecraft:waxed_oxidized_copper_trapdoor[facing=north,half=bottom,open=false]",
        "tp @s 0.5 202 1103.5 facing 0.5 203 1112",
    ])
    return commands


def copper_chiseled_faces():
    commands = [
        "fill -12 201 1125 12 201 1151 minecraft:polished_tuff",
        "fill -1 211 1132 1 211 1134 minecraft:barrier",
    ]
    for column, prefix in enumerate(COPPER_PREFIXES):
        x = -6 + 4 * column
        commands.append(f"setblock {x} 206 1141 minecraft:{prefix}chiseled_copper")
    commands.append("tp @s 0.5 202 1133.5 facing 0.5 206 1141")
    return commands


def copper_bulb_gallery():
    commands = [
        "gamerule doDaylightCycle false",
        "gamerule doWeatherCycle false",
        "gamerule randomTickSpeed 0",
        "time set noon",
        "weather clear",
        "fill -15 201 1156 15 201 1201 minecraft:polished_tuff",
        "fill -12 202 1189 12 213 1189 minecraft:tuff_bricks",
    ]
    for column, prefix in enumerate(COPPER_PREFIXES):
        x = -8 + 5 * column
        trim = prefix + "chiseled_copper"
        bulb = ("waxed_" if column % 2 else "") + prefix + "copper_bulb"
        commands.append(f"fill {x - 1} 202 1188 {x - 1} 212 1188 minecraft:{trim}")
        for row, (lit, powered) in enumerate((("false", "false"), ("false", "true"),
                                              ("true", "false"), ("true", "true"))):
            y = 211 - 3 * row
            backing = "redstone_block" if powered == "true" else "tuff_bricks"
            commands.extend([
                f"setblock {x} {y} 1189 minecraft:{backing}",
                f"setblock {x} {y} 1188 minecraft:{bulb}[lit={lit},powered={powered}]",
            ])
    commands.extend([
        "tp @s 0.5 203 1174.5 facing 0.5 207 1188",
        "gamemode creative @s",
    ])
    return commands


def copper_bulb_light_rooms():
    commands = [
        "fill -19 201 1209 19 214 1247 minecraft:tuff_bricks hollow",
    ]
    for divider in (-8, 0, 8):
        commands.append(f"fill {divider} 202 1231 {divider} 213 1246 minecraft:tuff_bricks")
    for column, prefix in enumerate(COPPER_PREFIXES):
        x = -12 + 8 * column
        commands.extend([
            f"fill {x - 2} 201 1231 {x + 2} 201 1238 minecraft:smooth_stone",
            f"fill {x - 2} 202 1235 {x + 2} 205 1235 minecraft:smooth_stone",
            f"setblock {x} 203 1233 minecraft:waxed_{prefix}copper_bulb[lit=true,powered=false]",
        ])
    commands.append("tp @s 0.5 202 1217.5 facing 0.5 203.6 1235")
    return commands


def copper_bulb_latches():
    commands = ["fill -13 201 1252 13 201 1281 minecraft:polished_tuff"]
    for column, prefix in enumerate(COPPER_PREFIXES):
        x = -6 + 4 * column
        commands.extend([
            f"setblock {x} 203 1269 minecraft:air",
            f"setblock {x} 203 1268 minecraft:waxed_{prefix}copper_bulb[lit=false,powered=false]",
        ])
    commands.append("tp @s 0.5 202 1259.5 facing 0.5 203.6 1268")
    return commands


def copper_bulb_faces():
    commands = [
        "fill -12 201 1286 12 201 1313 minecraft:polished_tuff",
        "fill -1 211 1291 1 211 1294 minecraft:barrier",
    ]
    for column, prefix in enumerate(COPPER_PREFIXES):
        lit = "true" if column % 2 else "false"
        commands.append(f"setblock {-6 + 4 * column} 207 1302 minecraft:{prefix}copper_bulb[lit={lit},powered=false]")
    commands.append("tp @s 0.5 202 1292.5 facing 0.5 207.2 1302")
    return commands


def lightning_rod_mounts():
    commands = ["fill -13 201 1318 13 201 1348 minecraft:polished_tuff"]
    mounts = (
        (-9, 203, 1338, "up", -9, 202, 1338),
        (-6, 203, 1338, "down", -6, 204, 1338),
        (-3, 203, 1338, "north", -3, 203, 1339),
        (0, 203, 1338, "south", 0, 203, 1337),
        (3, 203, 1338, "east", 2, 203, 1338),
        (6, 203, 1338, "west", 7, 203, 1338),
    )
    for x, y, z, facing, base_x, base_y, base_z in mounts:
        commands.extend([
            f"setblock {base_x} {base_y} {base_z} minecraft:chiseled_tuff",
            f"setblock {x} {y} {z} minecraft:lightning_rod[facing={facing},powered=false]",
        ])
    commands.append("tp @s 0.5 202 1328.5 facing -0.5 203.5 1338")
    return commands


def lightning_rod_pedestal():
    return [
        "fill -9 201 1352 9 201 1380 minecraft:polished_tuff",
        "setblock 0 202 1367 minecraft:waxed_copper_bulb[lit=false,powered=false]",
        "setblock 0 203 1367 minecraft:lightning_rod[facing=up,powered=false]",
        "tp @s 0.5 202 1359.5 facing 0.5 203.3 1367",
    ]


def lush_cave_gallery():
    return [
        "gamerule randomTickSpeed 0",
        "fillbiome -16 196 1386 16 219 1428 minecraft:lush_caves",
        "fill -14 201 1386 14 213 1428 minecraft:tuff hollow",
        "fill -12 201 1397 12 201 1426 minecraft:moss_block",
        "fill -7 200 1404 -3 200 1408 minecraft:clay",
        "fill -7 201 1404 -3 201 1408 minecraft:water",
        "fill 3 211 1408 7 212 1413 minecraft:rooted_dirt",
        "setblock 4 210 1410 minecraft:hanging_roots",
        "setblock 6 210 1412 minecraft:hanging_roots",
        "fill -2 211 1413 2 212 1417 minecraft:moss_block",
        "setblock 0 210 1415 minecraft:spore_blossom",
        "fill -9 211 1409 -5 212 1416 minecraft:rooted_dirt",
        "fill -8 208 1411 -8 210 1411 minecraft:cave_vines_plant[berries=true]",
        "setblock -8 207 1411 minecraft:cave_vines[berries=true,age=25]",
        "fill -6 209 1414 -6 210 1414 minecraft:cave_vines_plant[berries=false]",
        "setblock -6 208 1414 minecraft:cave_vines[berries=true,age=24]",
        "fill 5 202 1414 9 204 1417 minecraft:azalea_leaves[persistent=true]",
        "fill 5 203 1415 8 204 1417 minecraft:flowering_azalea_leaves[persistent=true]",
        "setblock 4 202 1407 minecraft:azalea",
        "setblock 8 202 1407 minecraft:flowering_azalea",
        "setblock 0 208 1406 minecraft:light[level=11]",
        "setblock 7 207 1414 minecraft:light[level=13]",
        "setblock 0 207 1417 minecraft:light[level=12]",
        "setblock 6 204 1404 minecraft:light[level=14]",
        "setblock -5 204 1407 minecraft:light[level=12]",
        "setblock 2 209 1415 minecraft:light[level=14]",
        "setblock 2 205 1419 minecraft:light[level=12]",
        "tp @s 0.5 203 1398.5 facing 0.5 207 1413",
        "gamemode creative @s",
    ]


def lush_cave_azaleas():
    commands = [
        "fill -13 201 1432 13 201 1459 minecraft:polished_tuff",
        "fill -9 202 1452 9 207 1452 minecraft:tuff_bricks",
    ]
    for x, flower in ((-6, "azalea"), (-2, "flowering_azalea")):
        commands.extend([
            f"setblock {x} 201 1449 minecraft:rooted_dirt",
            f"setblock {x} 202 1449 minecraft:{flower}",
        ])
    for x, flower in ((2, "azalea"), (6, "flowering_azalea")):
        commands.extend([
            f"setblock {x} 202 1449 minecraft:chiseled_tuff",
            f"setblock {x} 203 1449 minecraft:potted_{flower}_bush",
        ])
    commands.append("tp @s 0.5 203 1441.5 facing 0.5 203.2 1449")
    return commands


def lush_cave_canopies():
    commands = [
        "fill -14 201 1463 14 201 1497 minecraft:polished_tuff",
        "fill -10 202 1488 10 209 1488 minecraft:white_concrete",
    ]
    for x, block in ((-8, "azalea_leaves"), (4, "flowering_azalea_leaves")):
        commands.append(f"fill {x} 203 1482 {x + 4} 206 1484 minecraft:{block}[persistent=true]")
    for x, block in ((-2, "azalea_leaves"), (2, "flowering_azalea_leaves")):
        commands.append(f"setblock {x} 204 1484 minecraft:{block}[persistent=true]")
    commands.append("tp @s 0.5 203 1474.5 facing 0.5 204.7 1483")
    return commands


def lush_cave_vines():
    commands = [
        "fill -14 201 1500 14 212 1533 minecraft:tuff hollow",
        "fill -10 208 1519 10 209 1521 minecraft:rooted_dirt",
        "fill -10 204 1525 10 207 1525 minecraft:calcite",
    ]
    for x, body, tip in ((-7, "false", "false"), (-2, "false", "true"),
                         (3, "true", "false"), (8, "true", "true")):
        commands.extend([
            f"fill {x} 204 1520 {x} 207 1520 minecraft:cave_vines_plant[berries={body}]",
            f"setblock {x} 203 1520 minecraft:cave_vines[berries={tip},age=25]",
        ])
    commands.extend([
        "setblock -8 207 1519 minecraft:hanging_roots",
        "setblock 9 207 1519 minecraft:hanging_roots",
        "setblock 0 207 1520 minecraft:spore_blossom",
        "setblock 0 207 1512 minecraft:light[level=9]",
        "tp @s 0.5 202 1512.5 facing 0.5 204.5 1520",
    ])
    return commands


def lush_cave_rooted_joins():
    return [
        "fill -13 201 1540 13 201 1569 minecraft:polished_tuff",
        "fill -9 201 1548 9 201 1563 minecraft:rooted_dirt",
        "fill -9 202 1563 9 207 1563 minecraft:rooted_dirt",
        "fill -1 207 1543 1 207 1545 minecraft:barrier",
        "tp @s 0.5 208 1544.5 facing 0.5 203 1558",
    ]



def dripstone_column(x, z, floor, thicknesses, direction, waterlogged=False):
    step = 1 if direction == "up" else -1
    return [
        f"setblock {x} {floor + step * (index + 1)} {z} minecraft:pointed_dripstone"
        f"[vertical_direction={direction},thickness={thickness},waterlogged={str(waterlogged).lower()}]"
        for index, thickness in enumerate(thicknesses)
    ]


def dripstone_cave():
    commands = [
        "fill -17 201 1585 17 212 1617 minecraft:tuff hollow",
        "fillbiome -17 197 1585 17 217 1617 minecraft:dripstone_caves",
        "fill -16 201 1600 16 201 1616 minecraft:dripstone_block",
        "fill -16 202 1616 16 210 1616 minecraft:dripstone_block",
        "fill -15 212 1598 15 212 1615 minecraft:dripstone_block",
        "fill -4 201 1599 4 201 1605 minecraft:clay",
        "fill -3 202 1600 3 202 1604 minecraft:water",
    ]
    for x in (-10, 0, 10):
        commands.append(f"setblock {x} 207 1598 minecraft:light[level=14]")
    for x in (-13, -4, 5, 13):
        for y in (205, 210):
            commands.append(f"setblock {x} {y} 1609 minecraft:light[level=14]")
    for x, z, length in ((-12, 1602, 5), (-7, 1611, 4), (-3, 1606, 1), (3, 1607, 3), (8, 1602, 4), (13, 1612, 5)):
        profile = {
            1: ("tip",),
            3: ("base", "frustum", "tip"),
            4: ("base", "middle", "frustum", "tip"),
            5: ("base", "middle", "middle", "frustum", "tip"),
        }[length]
        commands.extend(dripstone_column(x, z, 201, profile, "up"))
        commands.extend(dripstone_column(-x, z + 1, 212, profile, "down"))
    commands.append("tp @s 0.5 203.6 1592.5 facing 0.5 206.1 1607")
    return commands


def dripstone_formations():
    commands = [
        "fill -13 201 1627 13 212 1656 minecraft:tuff hollow",
        "fill -12 201 1638 12 201 1655 minecraft:dripstone_block",
        "fill -12 212 1638 12 212 1655 minecraft:dripstone_block",
    ]
    for x in (-9, -3, 3, 9):
        for y in (205, 210):
            commands.append(f"setblock {x} {y} 1642 minecraft:light[level=14]")
    for x in (-7, 7):
        for direction, support, z in (("up", 201, 1646), ("down", 212, 1648)):
            profile = ("base", "middle", "middle", "frustum", "tip")
            commands.extend(dripstone_column(x, z, support, profile, direction))
    for direction, support in (("up", 201), ("down", 212)):
        merged = ("base", "middle", "middle", "frustum", "tip_merge")
        commands.extend(dripstone_column(0, 1647, support, merged, direction))
    commands.extend(dripstone_column(4, 1649, 201, ("tip",), "up", waterlogged=True))
    commands.append("tp @s 0.5 204.6 1638.5 facing 0.5 206.9 1647")
    return commands


def dripleaf_gallery():
    commands = [
        "fill -13 201 1664 13 211 1694 minecraft:tuff hollow",
        "fill -11 201 1672 11 201 1688 minecraft:clay",
        "fill -11 202 1673 11 202 1688 minecraft:water",
        "fill -10 204 1690 10 207 1690 minecraft:calcite",
    ]
    for x in (-9, -4, 1, 6, 10):
        for y, z in ((205, 1675), (204, 1681), (207, 1684), (207, 1688)):
            commands.append(f"setblock {x} {y} {z} minecraft:light[level=15]")
    for x, tilt, facing in (
        (-8, "none", "north"),
        (-3, "unstable", "west"),
        (2, "partial", "east"),
        (7, "full", "north"),
    ):
        commands.extend([
            f"setblock {x} 202 1682 minecraft:big_dripleaf_stem[facing={facing},waterlogged=true]",
            f"fill {x} 203 1682 {x} 204 1682 minecraft:big_dripleaf_stem[facing={facing}]",
            f"setblock {x} 205 1682 minecraft:big_dripleaf[facing={facing},tilt={tilt}]",
        ])
    for x, facing in ((-7, "north"), (-2, "east"), (3, "south"), (8, "west")):
        commands.extend([
            f"setblock {x} 202 1676 minecraft:small_dripleaf[facing={facing},half=lower,waterlogged=true]",
            f"setblock {x} 203 1676 minecraft:small_dripleaf[facing={facing},half=upper]",
        ])
    commands.extend([
        "setblock 6 202 1687 minecraft:big_dripleaf_stem[facing=south,waterlogged=true]",
        "fill 6 203 1687 6 204 1687 minecraft:big_dripleaf_stem[facing=south]",
        "setblock 6 205 1687 minecraft:big_dripleaf[facing=south]",
        "tp @s 0.5 208.2 1671.2 facing 0.5 204.3 1680",
    ])
    return commands


def dripstone_faces():
    return [
        "fill -12 201 1703 12 213 1725 minecraft:tuff hollow",
        "setblock 0 206 1716 minecraft:dripstone_block",
        "setblock -3 205 1715 minecraft:light[level=15]",
        "setblock 3 207 1715 minecraft:light[level=15]",
        "setblock 2 210 1716 minecraft:light[level=15]",
        "setblock 0 206 1719 minecraft:light[level=15]",
        "tp @s -2.7 203.1 1711.7 facing 0.5 206.5 1716.5",
    ]


def dripstone_joins():
    return [
        "fill -12 201 1736 12 215 1756 minecraft:tuff hollow",
        "fill -11 201 1739 11 201 1755 minecraft:dripstone_block",
        "fill -11 202 1755 11 209 1755 minecraft:dripstone_block",
        "setblock -7 209 1748 minecraft:light[level=15]",
        "setblock 0 209 1748 minecraft:light[level=15]",
        "setblock 7 209 1748 minecraft:light[level=15]",
        "tp @s 0.5 204.4 1744.5 facing 0.5 203.8 1754.5",
    ]



def workstation_gallery():
    commands = [
        "fill -15 201 1770 15 201 1803 minecraft:polished_andesite",
        "fill -11 202 1788 -7 202 1793 minecraft:crafting_table",
        "fill -5 202 1790 -4 202 1791 minecraft:crafting_table",
        "setblock 0 202 1791 minecraft:furnace[facing=north]",
        "setblock 2 202 1791 minecraft:furnace[facing=north]",
        "setblock 5 202 1791 minecraft:furnace[facing=east]",
        "setblock 8 202 1791 minecraft:furnace[facing=south]",
        "setblock 11 202 1791 minecraft:furnace[facing=west]",
        'data merge block 2 202 1791 {BurnTime:0s,CookTime:0s,CookTimeTotal:200s,Items:[{Slot:0b,id:"minecraft:raw_iron",count:3},{Slot:1b,id:"minecraft:coal",count:1}]}',
        "tp @s 0.5 206.3 1779.5 facing 0.5 203 1792.5",
    ]
    return commands


def workstation_faces():
    return [
        "fill -13 201 1806 13 201 1830 minecraft:polished_andesite",
        "setblock -3 206 1820 minecraft:crafting_table",
        "setblock 0 206 1820 minecraft:furnace[facing=north]",
        "setblock 3 206 1820 minecraft:observer[facing=north]",
        "tp @s -5 201.8 1812.5 facing 1.4 205.2 1821",
    ]


def workstation_joins():
    return [
        "fill -13 201 1833 13 201 1857 minecraft:polished_andesite",
        "fill -11 202 1837 -1 202 1855 minecraft:furnace[facing=east]",
        "fill -11 203 1855 -1 208 1855 minecraft:furnace[facing=east]",
        "fill 1 202 1837 11 202 1855 minecraft:observer[facing=east]",
        "fill 1 203 1855 11 208 1855 minecraft:observer[facing=east]",
        "tp @s 0.5 207.7 1838.5 facing 0.5 204.8 1852.5",
    ]


def observer_inputs(block):
    positions = ((-10, 203, 1868), (-7, 203, 1870), (-3, 203, 1869),
                 (-2, 203, 1869), (2, 204, 1869), (5, 202, 1869))
    return [f"setblock {x} {y} {z} minecraft:{block}" for x, y, z in positions]


def redstone_gallery():
    commands = [
        "fill -16 201 1858 16 201 1889 minecraft:smooth_stone",
        "fill -11 202 1863 10 204 1881 minecraft:air",
    ]
    for x, facing in ((-10, "north"), (-7, "south"), (-4, "east"), (-1, "west"), (2, "up"), (5, "down")):
        commands.append(f"setblock {x} 203 1865 minecraft:observer[facing={facing}]")
        commands.append(f"setblock {x} 203 1869 minecraft:observer[facing={facing}]")
    commands.extend([
        "setblock 9 202 1864 minecraft:observer[facing=north]",
        "setblock 9 202 1863 minecraft:air",
        "setblock 9 202 1865 minecraft:redstone_wire",
        "setblock 9 202 1866 minecraft:redstone_wire",
        "fill -10 202 1874 -3 202 1874 minecraft:redstone_wire",
        "fill 3 202 1874 10 202 1874 minecraft:redstone_wire",
        "fill -6 202 1875 -6 202 1878 minecraft:redstone_wire",
        "fill -4 202 1871 -4 202 1873 minecraft:redstone_wire",
        "setblock -6 202 1879 minecraft:smooth_stone",
        "setblock -6 202 1880 minecraft:smooth_stone",
        "setblock -6 203 1879 minecraft:redstone_wire",
        "setblock -6 203 1880 minecraft:redstone_wire",
        "fill -6 202 1881 -6 203 1881 minecraft:smooth_stone",
        "setblock -6 204 1881 minecraft:redstone_wire",
        "setblock -11 202 1874 minecraft:redstone_block",
        "setblock 0 202 1874 minecraft:redstone_wire[north=none,east=none,south=none,west=none,power=0]",
        "tp @s 0.5 207 1860.5 facing -1.5 203.1 1868",
    ])
    return commands



def furnace_variants():
    commands = ["fill -15 201 1894 15 201 1925 minecraft:polished_andesite"]
    for block, x, ingredient in (("blast_furnace", -6, "raw_iron"), ("smoker", 4, "porkchop")):
        commands.extend([
            f"setblock {x} 202 1914 minecraft:{block}[facing=north]",
            f"setblock {x + 3} 202 1914 minecraft:{block}[facing=north]",
            f"setblock {x + 1} 202 1918 minecraft:{block}[facing=east]",
            f"setblock {x + 4} 202 1918 minecraft:{block}[facing=west]",
            f'data merge block {x} 202 1914 {{BurnTime:0s,CookTime:0s,CookTimeTotal:100s,'
            f'Items:[{{Slot:0b,id:"minecraft:{ingredient}",count:4}},{{Slot:1b,id:"minecraft:coal",count:1}}]}}',
        ])
    commands.append("tp @s 0.5 202.0 1906.5 facing 0.5 202.5 1914.1")
    return commands


def furnace_variant_faces():
    return [
        "fill -10 201 1927 10 201 1950 minecraft:polished_andesite",
        "setblock -2 206 1941 minecraft:blast_furnace[facing=north]",
        "setblock 2 206 1941 minecraft:smoker[facing=north]",
        "tp @s -4.3 202.0 1934.5 facing -0.5 204.7 1941.8",
    ]


def furnace_variant_joins():
    return [
        "fill -15 201 1952 15 201 1984 minecraft:polished_andesite",
        "fill -13 202 1954 -6 202 1978 minecraft:furnace[facing=east]",
        "fill -13 203 1978 -6 209 1978 minecraft:furnace[facing=east]",
        "fill -3 202 1954 4 202 1978 minecraft:blast_furnace[facing=east]",
        "fill -3 203 1978 4 209 1978 minecraft:blast_furnace[facing=east]",
        "fill 7 202 1954 14 202 1978 minecraft:smoker[facing=east]",
        "fill 7 203 1978 14 209 1978 minecraft:smoker[facing=east]",
        "tp @s 0.5 207.5 1958.5 facing 0.5 204.5 1977",
    ]


def repeater_gallery():
    commands = [
        "fill -16 201 1987 16 201 2048 minecraft:smooth_stone",
        "fill -15 202 2001 15 205 2042 minecraft:air",
    ]
    for delay, x in enumerate((-12, -6, 0, 6), start=1):
        for z in (2010, 2015):
            commands.append(f"setblock {x} 202 {z} minecraft:repeater[facing=north,delay={delay}]")
        commands.append(f"setblock {x} 202 2014 minecraft:redstone_block")
        commands.append(f"setblock {x} 202 2016 minecraft:redstone_wire")
    for x in (-9, 2):
        commands.extend([
            f"setblock {x} 202 2020 minecraft:repeater[facing=north,delay=2]",
            f"setblock {x + 1} 202 2020 minecraft:repeater[facing=east]",
            f"setblock {x} 202 2021 minecraft:redstone_wire",
        ])
    commands.extend([
        "setblock 2 202 2019 minecraft:redstone_block",
        "tp @s -2.5 205.6 2005.5 facing -2.5 202.6 2013",
    ])
    return commands


def comparator_gallery():
    commands = []
    for x, mode in ((-10, "compare"), (-3, "subtract"), (4, "compare"), (11, "subtract")):
        commands.extend([
            f"setblock {x} 202 2028 minecraft:comparator[facing=north,mode={mode}]",
            f"setblock {x} 202 2029 minecraft:redstone_wire",
        ])
        if x < 0:
            commands.extend([
                f"setblock {x} 202 2027 minecraft:redstone_block",
                f"fill {x + 1} 202 2028 {x + 2} 202 2028 minecraft:redstone_wire",
                f"setblock {x + 3} 202 2028 minecraft:redstone_block",
            ])
    commands.append("tp @s 0 206.6 2036.6 facing 0 202.4 2028")
    return commands


def redstone_torch_gallery():
    return [
        "setblock -9 202 2038 minecraft:smooth_stone",
        "setblock -9 203 2038 minecraft:redstone_torch",
        "setblock -4 202 2038 minecraft:smooth_stone",
        "setblock -5 202 2038 minecraft:repeater[facing=west]",
        "setblock -6 202 2038 minecraft:redstone_block",
        "setblock -4 203 2038 minecraft:redstone_torch",
        "setblock 4 203 2040 minecraft:smooth_stone",
        "setblock 4 203 2039 minecraft:redstone_wall_torch[facing=north]",
        "setblock 9 203 2040 minecraft:smooth_stone",
        "setblock 10 202 2040 minecraft:smooth_stone",
        "setblock 10 203 2040 minecraft:repeater[facing=east]",
        "setblock 11 203 2040 minecraft:redstone_block",
        "setblock 9 203 2039 minecraft:redstone_wall_torch[facing=north]",
        "tp @s 0.5 203.4 2031.7 facing 0.5 203.3 2039.5",
    ]



MECHANISM_FACINGS = ("north", "south", "east", "west", "up", "down")


def machine_face_gallery():
    commands = ["fill -17 201 2060 17 201 2106 minecraft:polished_andesite"]
    for index, facing in enumerate(MECHANISM_FACINGS):
        x = -13 + 5 * index
        commands.extend([
            f"setblock {x} 205 2086 minecraft:dispenser[facing={facing}]",
            f"setblock {x} 205 2093 minecraft:dropper[facing={facing}]",
        ])
    commands.append("tp @s -0.5 208.5 2073 facing -0.5 205.0 2089")
    return commands


def machine_delivery_gallery():
    commands = [
        "fill -17 201 2112 17 201 2150 minecraft:polished_andesite",
        "fill -16 202 2118 16 207 2143 minecraft:air",
        "fill -15 202 2122 14 202 2139 minecraft:smooth_stone",
    ]
    dispensers = (
        (-10, 203, 2126, "north", -10, 203, 2125),
        (-10, 203, 2131, "up", -10, 204, 2131),
        (-5, 205, 2133, "down", -5, 204, 2133),
    )
    for x, y, z, facing, tx, ty, tz in dispensers:
        commands.append(f"setblock {x} {y} {z} minecraft:dispenser[facing={facing}]")
        for dx, dy, dz in ((-1, 0, 0), (1, 0, 0), (0, 0, -1), (0, 0, 1), (0, -1, 0)):
            border = tx + dx, ty + dy, tz + dz
            if border != (x, y, z):
                bx, by, bz = border
                commands.append(f"setblock {bx} {by} {bz} minecraft:glass")
        commands.append(f"item replace block {x} {y} {z} container.0 with minecraft:water_bucket")
        commands.append(f"setblock {x-1} {y} {z} minecraft:redstone_block")
    for x, y, z, facing, tx, ty, tz, cargo in (
        (4, 203, 2126, "east", 5, 203, 2126, "amethyst_shard"),
        (4, 203, 2131, "up", 4, 204, 2131, "water_bucket"),
        (9, 205, 2133, "down", 9, 204, 2133, "iron_ingot"),
    ):
        commands.extend([
            f"setblock {x} {y} {z} minecraft:dropper[facing={facing}]",
            f"setblock {tx} {ty} {tz} minecraft:chest[facing=north]",
            f"item replace block {x} {y} {z} container.0 with minecraft:{cargo}",
            f"setblock {x-1} {y} {z} minecraft:redstone_block",
        ])
    commands.append("tp @s -0.3 209.8 2116.8 facing 0.0 203.8 2130")
    return commands


def piston_gallery():
    commands = [
        "fill -17 201 2156 17 201 2201 minecraft:polished_andesite",
        "fill -16 202 2165 16 208 2198 minecraft:air",
        "fill -15 202 2170 15 202 2188 minecraft:smooth_stone",
        "setblock -6 203 2173 minecraft:piston[facing=north]",
        "setblock 6 203 2173 minecraft:sticky_piston[facing=north]",
        "setblock -6 203 2172 minecraft:cut_copper",
        "setblock 6 203 2172 minecraft:cut_copper",
        "setblock -10 203 2182 minecraft:sticky_piston[facing=up]",
        "setblock 10 206 2182 minecraft:piston[facing=down]",
        "setblock -10 204 2182 minecraft:amethyst_block",
        "setblock 10 205 2182 minecraft:amethyst_block",
    ]
    for index, facing in enumerate(MECHANISM_FACINGS):
        x = -13 + 5 * index
        commands.extend([
            f"setblock {x} 205 2190 minecraft:piston[facing={facing}]",
            f"setblock {x} 205 2196 minecraft:sticky_piston[facing={facing}]",
        ])
    commands.append("tp @s 0.5 205 2164.5 facing 0.5 203.1 2174")
    return commands


def mechanism_joins():
    return [
        "fill -16 201 2205 16 201 2238 minecraft:polished_andesite",
        "fill -14 202 2213 -5 202 2234 minecraft:dispenser[facing=east]",
        "fill -14 203 2234 -5 209 2234 minecraft:dispenser[facing=east]",
        "fill -3 202 2213 4 202 2234 minecraft:dropper[facing=east]",
        "fill -3 203 2234 4 209 2234 minecraft:dropper[facing=east]",
        "fill 6 202 2213 14 202 2234 minecraft:piston[facing=north]",
        "fill 6 203 2234 14 209 2234 minecraft:piston[facing=south]",
        "tp @s 0.5 207.1 2214.5 facing 0.5 204.5 2232",
    ]



def hopper_fittings():
    commands = ["fill -16 201 2246 16 201 2268 minecraft:polished_andesite"]
    for x, facing in ((-11, "north"), (-6, "south"), (-1, "east"), (4, "west"), (9, "down")):
        commands.append(f"setblock {x} 205 2260 minecraft:hopper[facing={facing}]")
    commands.append("tp @s -0.5 208.4 2251.5 facing -0.5 205.3 2260")
    return commands


def hopper_transfer():
    commands = [
        "fill -16 201 2269 16 201 2301 minecraft:polished_andesite",
        "fill -14 202 2273 14 206 2294 minecraft:air",
        "setblock -9 202 2285 minecraft:barrel",
        "setblock -9 203 2285 minecraft:hopper[facing=down]",
        "setblock -9 204 2285 minecraft:barrel[facing=south]",
        "item replace block -9 204 2285 container.0 with minecraft:amethyst_shard 3",
    ]
    for x, item, count in ((-3, "copper_ingot", 2), (5, "emerald", 1)):
        if x == 5:
            commands.append(f"setblock {x-1} 203 2285 minecraft:redstone_block")
        commands.extend([
            f"setblock {x+1} 203 2285 minecraft:barrel[facing=west]",
            f"setblock {x} 203 2285 minecraft:hopper[facing=east]",
            f"setblock {x} 204 2285 minecraft:barrel[facing=south]",
            f"item replace block {x} 204 2285 container.0 with minecraft:{item} {count}",
        ])
    commands.append("tp @s -1.0 206.8 2275.0 facing -1.0 203.6 2285")
    return commands


def crafter_workshop():
    commands = [
        "fill -16 201 2304 16 201 2341 minecraft:polished_andesite",
        "fill -15 202 2313 15 207 2337 minecraft:air",
        "setblock -6 203 2323 minecraft:crafter[orientation=north_up]",
        "setblock -6 203 2322 minecraft:barrel[facing=west]",
        "setblock -6 204 2323 minecraft:hopper[facing=down]",
        "setblock -6 205 2323 minecraft:barrel[facing=north]",
        "item replace block -6 205 2323 container.0 with minecraft:oak_log",
        "setblock 3 203 2323 minecraft:crafter[orientation=south_up]",
        "setblock 3 203 2324 minecraft:barrel[facing=east]",
        "item replace block 3 203 2323 container.0 with minecraft:birch_log",
        "setblock 10 205 2326 minecraft:crafter[orientation=down_north]",
        "setblock 10 204 2326 minecraft:barrel[facing=north]",
        "item replace block 10 205 2326 container.0 with minecraft:spruce_log",
        "tp @s -0.8 206.1 2313.5 facing -0.8 203.6 2324",
    ]
    return commands


def crafter_face_gallery():
    commands = [
        "fill -16 201 2344 16 201 2394 minecraft:polished_andesite",
        "fill -15 203 2362 15 205 2383 minecraft:air",
    ]
    orientations = (
        "north_up", "south_up", "east_up", "west_up",
        "up_east", "up_north", "up_south", "up_west",
        "down_east", "down_north", "down_south", "down_west",
    )
    for index, orientation in enumerate(orientations):
        x = -12 + 5 * (index % 6)
        z = 2369 + 6 * (index // 6)
        commands.append(f"setblock {x} 205 {z} minecraft:crafter[orientation={orientation}]")
    commands.append("tp @s -0.5 208.5 2356 facing -0.5 205.1 2370")
    return commands


def barrel_gallery():
    commands = ["fill -16 201 2398 16 201 2438 minecraft:polished_andesite"]
    for index, facing in enumerate(MECHANISM_FACINGS):
        x = -12 + 5 * index
        commands.extend([
            f"setblock {x} 205 2417 minecraft:barrel[facing={facing},open=false]",
            f"setblock {x} 205 2424 minecraft:barrel[facing={facing},open=true]",
        ])
    commands.extend([
        "setblock 0 202 2407 minecraft:barrel[facing=north]",
        "item replace block 0 202 2407 container.0 with minecraft:amethyst_shard",
        "tp @s -0.5 208.2 2403.5 facing -0.5 205.1 2420",
    ])
    return commands


def automation_joins():
    return [
        "fill -16 201 2441 16 201 2473 minecraft:polished_andesite",
        "fill -14 202 2447 -6 202 2469 minecraft:barrel[facing=down]",
        "fill -14 203 2469 -6 209 2469 minecraft:barrel[facing=east]",
        "fill -4 202 2447 4 202 2469 minecraft:crafter[orientation=down_north]",
        "fill -4 203 2469 4 206 2469 minecraft:crafter[orientation=south_up]",
        "fill -4 207 2469 4 209 2469 minecraft:crafter[orientation=up_south]",
        "fill 6 202 2447 14 202 2469 minecraft:hopper[facing=down]",
        "tp @s -0.5 208.1 2447 facing -0.5 205.3 2468",
    ]



WORKSHOP_FACINGS = ("north", "south", "east", "west")


def workshop_gallery():
    return [
        "fill -16 201 2481 16 201 2517 minecraft:polished_andesite",
        "setblock -5 206 2501 minecraft:smithing_table",
        "setblock 0 206 2501 minecraft:smooth_stone",
        "setblock 0 207 2501 minecraft:grindstone[face=floor,facing=north]",
        "setblock 5 206 2501 minecraft:stonecutter[facing=north]",
        "tp @s -4 202 2490.0 facing 0.5 205.8 2501",
    ]


def grindstone_mounts():
    commands = [
        "fill -16 201 2519 16 201 2563 minecraft:polished_andesite",
        "fill -15 202 2535 15 207 2560 minecraft:air",
    ]
    rear = {"north": (0, 1), "south": (0, -1), "east": (-1, 0), "west": (1, 0)}
    for x, facing in zip((-10, -4, 2, 8), WORKSHOP_FACINGS):
        dx, dz = rear[facing]
        commands.extend([
            f"setblock {x} 202 2541 minecraft:smooth_stone",
            f"setblock {x} 203 2541 minecraft:grindstone[face=floor,facing={facing}]",
            f"setblock {x+dx} 205 {2549+dz} minecraft:smooth_stone",
            f"setblock {x} 205 2549 minecraft:grindstone[face=wall,facing={facing}]",
            f"setblock {x} 206 2557 minecraft:smooth_stone",
            f"setblock {x} 205 2557 minecraft:grindstone[face=ceiling,facing={facing}]",
        ])
    commands.append("tp @s -0.5 207.8 2533 facing -0.5 204.8 2551")
    return commands


def stonecutter_gallery():
    commands = ["fill -16 201 2565 16 201 2598 minecraft:polished_andesite"]
    for x, facing in zip((-9, -3, 3, 9), WORKSHOP_FACINGS):
        commands.append(f"setblock {x} 204 2585 minecraft:stonecutter[facing={facing}]")
    commands.append("tp @s 0.5 206.4 2575 facing 0.5 204.9 2585.5")
    return commands


def workshop_join_gallery():
    return [
        "fill -16 201 2600 16 201 2631 minecraft:polished_andesite",
        "fill -14 202 2607 -4 202 2626 minecraft:smithing_table",
        "fill -14 203 2626 -4 209 2626 minecraft:smithing_table",
        "fill 3 202 2607 14 202 2626 minecraft:stonecutter[facing=west]",
        "tp @s 0.5 208.5 2607 facing 0.5 205.0 2624",
    ]


def workshop_interface_gallery():
    return [
        "fill -14 201 2635 14 201 2660 minecraft:polished_andesite",
        "setblock -6 202 2649 minecraft:smithing_table",
        "setblock 0 202 2649 minecraft:grindstone[face=floor,facing=north]",
        "setblock 6 202 2649 minecraft:stonecutter[facing=north]",
    ]



def guild_workstations():
    return [
        "fill -16 201 2667 16 201 2708 minecraft:polished_andesite",
        "setblock -6 206 2693 minecraft:loom[facing=north]",
        "setblock 0 206 2693 minecraft:cartography_table",
        "setblock 6 206 2693 minecraft:fletching_table",
        "tp @s -4 202 2682.5 facing 0.0 205.7 2693",
    ]


def loom_gallery():
    commands = ["fill -16 201 2711 16 201 2752 minecraft:polished_andesite"]
    for x, facing in zip((-10, -4, 2, 8), WORKSHOP_FACINGS):
        commands.append(f"setblock {x} 204 2737 minecraft:loom[facing={facing}]")
    commands.append("tp @s -0.5 205.7 2727.5 facing -0.5 204.5 2737")
    return commands


def guild_joins():
    return [
        "fill -16 201 2754 16 201 2798 minecraft:polished_andesite",
        "fill -14 202 2765 -6 202 2791 minecraft:loom[facing=east]",
        "fill -14 203 2791 -6 209 2791 minecraft:loom[facing=east]",
        "fill -4 202 2765 4 202 2791 minecraft:cartography_table",
        "fill -4 203 2791 4 209 2791 minecraft:cartography_table",
        "fill 6 202 2765 14 202 2791 minecraft:fletching_table",
        "fill 6 203 2791 14 209 2791 minecraft:fletching_table",
        "tp @s 0.5 208.2 2771 facing 0.5 205.0 2789.3",
    ]


def guild_interfaces():
    return [
        "fill -14 201 2801 14 201 2836 minecraft:polished_andesite",
        "setblock -5 202 2826 minecraft:loom[facing=north]",
        "setblock 5 202 2826 minecraft:cartography_table",
    ]


def fletcher_workshop():
    return [
        "fill -12 201 2842 12 201 2876 minecraft:polished_andesite",
        "kill @e[type=minecraft:villager,tag=EverforgedFletcherQa,x=0,y=203,z=2859,distance=..14]",
        "fill -4 202 2855 4 205 2864 minecraft:glass hollow",
        "fill -3 202 2856 3 202 2863 minecraft:smooth_stone",
        "setblock 0 203 2861 minecraft:fletching_table",
        'summon minecraft:villager 0.5 203 2858.5 {Tags:["EverforgedFletcherQa"],PersistenceRequired:1b,'
        'VillagerData:{type:"minecraft:plains",profession:"minecraft:none",level:1}}',
        "tp @s 0.5 204.7 2851.7 facing 0.5 203.6 2859.5",
    ]


def alchemy_faces() -> list[str]:
    return [
        "fill -13 201 2899 13 201 2915 minecraft:smooth_stone",
        "setblock -4 206 2905 minecraft:cauldron",
        "setblock 0 206 2905 minecraft:enchanting_table",
        "setblock 4 206 2905 minecraft:air",
        "setblock 4 206 2905 minecraft:brewing_stand",
        "item replace block 4 206 2905 container.0 with minecraft:potion[potion_contents={potion:\"minecraft:water\"}]",
        "item replace block 4 206 2905 container.2 with minecraft:potion[potion_contents={potion:\"minecraft:water\"}]",
        "tp @s 0.5 202.4 2899.2 facing 0.5 206.1 2905.5",
    ]


def brewing_bottles() -> list[str]:
    commands = ["fill -13 201 2934 13 201 2952 minecraft:smooth_stone"]
    potion = 'minecraft:potion[potion_contents={potion:"minecraft:water"}]'
    for mask in range(8):
        x = (-9, -3, 3, 9)[mask % 4]
        z = 2941 + 5 * (mask // 4)
        commands += [
            f"setblock {x} 202 {z} minecraft:air",
            f"setblock {x} 202 {z} minecraft:brewing_stand",
        ]
        for slot in range(3):
            if mask & (1 << slot):
                commands.append(f"item replace block {x} 202 {z} container.{slot} with {potion}")
    return commands + ["tp @s 0.5 211 2932.7 facing 0.5 202.1 2944"]


def cauldron_fills() -> list[str]:
    fills = (
        "cauldron",
        "water_cauldron[level=1]",
        "water_cauldron[level=2]",
        "water_cauldron[level=3]",
        "lava_cauldron",
        "powder_snow_cauldron[level=1]",
        "powder_snow_cauldron[level=2]",
        "powder_snow_cauldron[level=3]",
    )
    commands = ["fill -13 201 2973 13 201 2991 minecraft:smooth_stone"]
    for index, block in enumerate(fills):
        x = (-9, -3, 3, 9)[index % 4]
        z = 2980 + 5 * (index // 4)
        commands.append(f"setblock {x} 202 {z} minecraft:{block}")
    return commands + ["tp @s 0.5 214 2971 facing 0.5 202 2983"]


def alchemy_joins() -> list[str]:
    return [
        "fill -12 201 3007 12 201 3032 minecraft:smooth_stone",
        "fill -10 202 3018 -3 202 3020 minecraft:cauldron",
        "fill 3 202 3018 10 202 3020 minecraft:enchanting_table",
        "fill -10 202 3026 -3 204 3026 minecraft:cauldron",
        "fill 3 202 3026 10 204 3026 minecraft:enchanting_table",
        "fill -3 202 3013 3 202 3013 minecraft:brewing_stand",
        "tp @s 0.5 209.5 3006.1 facing 0.5 202.8 3020",
    ]


def alchemy_use() -> list[str]:
    return [
        "fill -12 201 3053 12 201 3064 minecraft:smooth_stone",
        "setblock -7 202 3060 minecraft:cauldron",
        "setblock -2 202 3060 minecraft:air",
        "setblock -2 202 3060 minecraft:brewing_stand",
        "setblock 3 202 3060 minecraft:enchanting_table",
        "tp @s 0.5 207.2 3055.4 facing -1 202.5 3060.5",
    ]


def library_shelf(x: int, y: int, z: int, facing: str, mask: int) -> str:
    slots = [slot for slot in range(6) if mask & (1 << slot)]
    state = ",".join(
        [f"facing={facing}"] + [f"slot_{slot}_occupied=true" for slot in slots]
    )
    books = ",".join(f'{{Slot:{slot}b,id:"minecraft:book",count:1}}' for slot in slots)
    return f"setblock {x} {y} {z} minecraft:chiseled_bookshelf[{state}]{{Items:[{books}]}}"


def library_faces() -> list[str]:
    return [
        "fill -12 201 3098 12 201 3110 minecraft:smooth_stone",
        "setblock -6 204 3106 minecraft:bookshelf",
        library_shelf(-3, 204, 3106, "north", 0),
        library_shelf(0, 204, 3106, "north", 21),
        library_shelf(3, 204, 3106, "north", 63),
        "setblock 6 204 3106 minecraft:lectern[facing=north]",
        "tp @s 0.5 205.9 3098.9 facing 0.5 204.4 3106.5",
    ]


def library_facings() -> list[str]:
    commands = ["fill -11 201 3113 11 201 3125 minecraft:smooth_stone"]
    for x, facing, shelves in zip((-6, -2, 2, 6), ("north", "west", "south", "east"), (1, 10, 35, 52)):
        commands.extend([
            library_shelf(x, 202, 3119, facing, shelves),
            f"setblock {x} 202 3123 minecraft:lectern[facing={facing}]",
        ])
    return commands + ["tp @s 0.5 209.5 3112.1 facing 0.5 202.2 3120.5"]


def library_joins() -> list[str]:
    commands = [
        "fill -13 201 3126 13 201 3139 minecraft:smooth_stone",
        "fill -11 202 3134 -6 204 3134 minecraft:bookshelf",
        "fill -3 202 3134 2 204 3134 minecraft:chiseled_bookshelf[facing=east]",
        "fill 5 202 3134 10 204 3134 minecraft:chiseled_bookshelf[facing=north]",
        "fill -3 202 3135 2 202 3138 minecraft:chiseled_bookshelf[facing=south]",
        "fill 5 202 3135 10 202 3138 minecraft:chiseled_bookshelf[facing=south]",
    ]
    for x in range(5, 11):
        commands.append(library_shelf(x, 203, 3134, "north", 21 if x % 2 else 42))
    return commands + ["tp @s 0.5 206.3 3126.7 facing 0.5 203.1 3134.5"]


def library_use() -> list[str]:
    commands = [
        "fill -5 201 3145 16 201 3175 minecraft:smooth_stone",
        "setblock 0 202 3150 minecraft:air",
        library_shelf(0, 202, 3150, "north", 0),
        "setblock 5 202 3150 minecraft:air",
        "setblock 5 202 3150 minecraft:lectern[facing=north]",
        "setblock 10 202 3170 minecraft:enchanting_table",
    ]
    for x in (0, 5):
        commands.extend([
            f"setblock {x} 202 3151 minecraft:comparator[facing=north]",
            f"setblock {x} 202 3152 minecraft:redstone_wire",
        ])
    for x in range(8, 13):
        for z in range(3168, 3173):
            if (abs(x - 10) == 2 or abs(z - 3170) == 2) and (x, z) != (10, 3168):
                commands.append(f"setblock {x} 202 {z} minecraft:bookshelf")
    return commands + ["tp @s 2.5 207.2 3146 facing 2.5 202 3150"]


MUSIC_DISCS = ("13", "cat", "blocks", "chirp", "far")
ADDITIONAL_MUSIC_DISCS = (
    "mall", "mellohi", "stal", "strad", "ward", "11", "wait", "pigstep",
    "otherside", "5", "relic", "creator", "creator_music_box", "precipice",
)
RECORD_ITEMS = tuple(f"music_disc_{disc}" for disc in MUSIC_DISCS + ADDITIONAL_MUSIC_DISCS) + ("disc_fragment_5",)


def music_faces() -> list[str]:
    return [
        "fill -10 201 3198 10 201 3213 minecraft:smooth_stone",
        "setblock -2 205 3207 minecraft:note_block[note=12]",
        "setblock 2 205 3207 minecraft:jukebox",
        "tp @s 0.5 207.5 3202.8 facing 0.5 205.55 3207.5",
    ]


def music_joins() -> list[str]:
    return [
        "fill -12 201 3217 12 201 3237 minecraft:smooth_stone",
        "fill -10 202 3233 -3 204 3233 minecraft:note_block",
        "fill 3 202 3233 10 204 3233 minecraft:jukebox",
        "fill -10 202 3227 -3 202 3230 minecraft:note_block",
        "fill 3 202 3227 10 202 3230 minecraft:jukebox",
        "tp @s 0.5 210.3 3217.1 facing 0.5 203 3229.5",
    ]


def music_disc_gallery() -> list[str]:
    commands = [
        "fill -10 203 3253 10 206 3253 minecraft:smooth_stone",
        "execute positioned 0.5 205 3252.25 run kill @e[type=minecraft:item_display,tag=EverforgedMusicDisc,distance=..12]",
    ]
    for x, disc in zip((-6, -3, 0, 3, 6), MUSIC_DISCS):
        commands.append(showcase_item(f"music_disc_{disc}", "EverforgedMusicDisc", x + 0.5, 205, 3252.25, 2.3))
    return commands + ["tp @s 0.5 204.5 3244.2 facing 0.5 205 3252.25"]


def music_use() -> list[str]:
    return [
        "fill -12 201 3263 12 201 3280 minecraft:smooth_stone",
        "setblock -6 201 3270 minecraft:dirt",
        "setblock 0 201 3270 minecraft:oak_planks",
        "setblock -6 202 3270 minecraft:note_block[instrument=harp,note=0,powered=false]",
        "setblock 0 202 3270 minecraft:note_block[instrument=bass,note=12,powered=false]",
        "setblock 0 202 3271 minecraft:air",
        "setblock 6 202 3270 minecraft:air",
        "setblock 6 202 3270 minecraft:jukebox",
        "setblock 6 202 3271 minecraft:comparator[facing=north]",
        "setblock 6 202 3272 minecraft:redstone_wire",
        "setblock 7 202 3270 minecraft:redstone_wire",
        "tp @s 0.5 208.2 3264 facing 0.5 202.5 3270.5",
    ]


def showcase_item(item: str, tag: str, x: float, y: float, z: float, scale: float) -> str:
    return (
        f'summon minecraft:item_display {x} {y} {z} '
        f'{{Tags:["{tag}"],billboard:"center",item_display:"fixed",'
        f'item:{{id:"minecraft:{item}",count:1}},'
        'transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],'
        f'scale:[{scale}f,{scale}f,{scale}f],right_rotation:[0f,0f,0f,1f]}}}}'
    )


def record_gallery() -> list[str]:
    tag = "EverforgedRecordCollection"
    commands = [
        "fill -11 202 3331 12 208 3331 minecraft:smooth_stone",
        f"execute positioned 0.5 205 3330.25 run kill @e[type=minecraft:item_display,tag={tag},distance=..12]",
    ]
    for index, item in enumerate(RECORD_ITEMS):
        row, column = divmod(index, 10)
        commands.append(showcase_item(item, tag, 2 * column - 8.5, 206.45 - row * 2.5, 3330.25, 1.65))
    return commands + ["tp @s 0.5 203.55 3318.6 0 0"]


def record_collection_use() -> list[str]:
    items = ",".join(
        f'{{Slot:{slot}b,id:"minecraft:{item}",count:1}}'
        for slot, item in enumerate(RECORD_ITEMS)
    )
    return [
        "fill -12 201 3338 12 201 3377 minecraft:smooth_stone",
        "setblock 0 202 3344 minecraft:air",
        f"setblock 0 202 3344 minecraft:chest[facing=north]{{Items:[{items}]}}",
        "setblock -5 202 3370 minecraft:crafting_table",
        "setblock 6 202 3370 minecraft:air",
        "setblock 6 202 3370 minecraft:jukebox",
        "setblock 6 202 3371 minecraft:comparator[facing=north]",
        "setblock 6 202 3372 minecraft:redstone_wire",
        "setblock 7 202 3370 minecraft:redstone_wire",
        "tp @s 0.5 207.2 3340 facing 0.5 202.5 3344.5",
    ]


STARTER_MATERIALS = ("wooden", "stone")
STARTER_TOOL_KINDS = ("pickaxe", "axe", "shovel", "hoe", "sword")
STARTER_TOOLS = tuple(f"{material}_{kind}" for material in STARTER_MATERIALS for kind in STARTER_TOOL_KINDS)


def starter_tool_gallery() -> list[str]:
    tag = "EverforgedStarterTools"
    commands = [
        "fill -9 202 3420 10 207 3420 minecraft:smooth_stone",
        f"execute positioned 0.5 204.4 3419.25 run kill @e[type=minecraft:item_display,tag={tag},distance=..10]",
    ]
    for index, item in enumerate(STARTER_TOOLS):
        row, column = divmod(index, len(STARTER_TOOL_KINDS))
        commands.append(showcase_item(item, tag, -6 + 3 * column + 0.5, 205.5 - row * 2.3, 3419.25, 2.05))
    return commands + ["tp @s 0.5 202.74 3410.7 0 0"]


def starter_tool_use() -> list[str]:
    items = ",".join(
        f'{{Slot:{slot}b,id:"minecraft:{item}",count:1}}'
        for slot, item in enumerate(STARTER_TOOLS)
    )
    commands = [
        "fill -13 201 3441 13 201 3496 minecraft:smooth_stone",
        "setblock 0 202 3448 minecraft:air",
        f"setblock 0 202 3448 minecraft:chest[facing=north]{{Items:[{items}]}}",
        "setblock -8 202 3464 minecraft:crafting_table",
        "execute positioned 10.5 202 3485.5 run kill @e[type=minecraft:husk,tag=EverforgedStarterToolTarget,distance=..8]",
    ]
    for row, (material, ore) in enumerate(zip(STARTER_MATERIALS, ("stone", "iron_ore"))):
        z = 3480 + row * 10
        for x, block in zip((-10, -5, 0, 5), (ore, "oak_log", "grass_block", "dirt")):
            commands.append(f"setblock {x} 202 {z} minecraft:{block}")
        commands.append(
            f'summon minecraft:husk 10.5 202 {z + 0.5} '
            f'{{Tags:["EverforgedStarterToolTarget","EverforgedStarterTool_{material}"],'
            'NoAI:1b,Silent:1b,PersistenceRequired:1b,Health:20.0f}'
        )
    return commands + ["tp @s 0.5 208 3444 facing 0.5 202.5 3448.5"]


IRON_TOOLS = tuple(f"iron_{kind}" for kind in STARTER_TOOL_KINDS) + ("shears", "flint_and_steel")


def iron_tool_gallery() -> list[str]:
    tag = "EverforgedIronTools"
    commands = [
        "fill -10 202 3525 11 207 3525 minecraft:smooth_stone",
        f"execute positioned 0.5 204 3524.25 run kill @e[type=minecraft:item_display,tag={tag},distance=..10]",
    ]
    for index, item in enumerate(IRON_TOOLS):
        commands.append(showcase_item(item, tag, 0.5 + 2.75 * (index - 3), 204.4, 3524.25, 2.05))
    return commands + ["tp @s 0.5 202.78 3513.1 0 0"]


def iron_tool_use() -> list[str]:
    items = ",".join(
        f'{{Slot:{slot}b,id:"minecraft:{item}",count:1}}'
        for slot, item in enumerate(IRON_TOOLS)
    )
    return [
        "fill -13 201 3540 13 201 3596 minecraft:smooth_stone",
        "setblock 0 202 3547 minecraft:air",
        f"setblock 0 202 3547 minecraft:chest[facing=north]{{Items:[{items}]}}",
        "setblock -8 202 3562 minecraft:crafting_table",
        "setblock -10 202 3580 minecraft:diamond_ore",
        "setblock -6 202 3580 minecraft:spruce_log",
        "setblock -2 202 3580 minecraft:grass_block",
        "setblock 2 202 3580 minecraft:dirt",
        "execute positioned 8.5 202 3580.5 run kill @e[tag=EverforgedIronToolTarget,distance=..4]",
        'summon minecraft:husk 6.5 202 3580.5 {Tags:["EverforgedIronToolTarget","EverforgedIronHusk"],NoAI:1b,Silent:1b,PersistenceRequired:1b,Health:20.0f}',
        'summon minecraft:sheep 10.5 202 3580.5 {Tags:["EverforgedIronToolTarget","EverforgedIronSheep"],NoAI:1b,Silent:1b,PersistenceRequired:1b,Color:12b,Sheared:0b}',
        "setblock 10 202 3585 minecraft:oak_leaves[persistent=true]",
        "fill 7 202 3590 10 206 3590 minecraft:air",
        "fill 7 202 3590 10 202 3590 minecraft:obsidian",
        "fill 7 206 3590 10 206 3590 minecraft:obsidian",
        "fill 7 203 3590 7 205 3590 minecraft:obsidian",
        "fill 10 203 3590 10 205 3590 minecraft:obsidian",
        "tp @s 0.5 207.2 3543 facing 0.5 202.5 3547.5",
    ]


GOLD_DIAMOND_MATERIALS = ("golden", "diamond")
GOLD_DIAMOND_TOOLS = tuple(f"{material}_{kind}" for material in GOLD_DIAMOND_MATERIALS for kind in STARTER_TOOL_KINDS)


def gold_diamond_tool_gallery() -> list[str]:
    tag = "EverforgedGoldDiamondTools"
    commands = [
        "fill -9 202 3639 10 207 3639 minecraft:smooth_stone",
        f"execute positioned 0.5 204.4 3638.25 run kill @e[type=minecraft:item_display,tag={tag},distance=..10]",
    ]
    for index, item in enumerate(GOLD_DIAMOND_TOOLS):
        row, column = divmod(index, len(STARTER_TOOL_KINDS))
        commands.append(showcase_item(item, tag, -6 + 3 * column + 0.5, 205.5 - row * 2.3, 3638.25, 2.05))
    return commands + ["tp @s 0.5 202.74 3629.7 0 0"]


def gold_diamond_tool_use() -> list[str]:
    items = ",".join(
        f'{{Slot:{slot}b,id:"minecraft:{item}",count:1}}'
        for slot, item in enumerate(GOLD_DIAMOND_TOOLS)
    )
    commands = [
        "fill -13 201 3652 13 201 3717 minecraft:smooth_stone",
        "setblock 0 202 3661 minecraft:air",
        f"setblock 0 202 3661 minecraft:chest[facing=north]{{Items:[{items}]}}",
        "setblock -8 202 3675 minecraft:crafting_table",
        "setblock -10 202 3710 minecraft:diamond_ore",
        "execute positioned 10.5 202 3695.5 run kill @e[type=minecraft:husk,tag=EverforgedGoldDiamondTarget,distance=..8]",
    ]
    for row, (material, mining_block) in enumerate(zip(GOLD_DIAMOND_MATERIALS, ("stone", "obsidian"))):
        z = 3690 + row * 10
        for x, block in zip((-10, -5, 0, 5), (mining_block, "birch_log", "grass_block", "dirt")):
            commands.append(f"setblock {x} 202 {z} minecraft:{block}")
        commands.append(
            f'summon minecraft:husk 10.5 202 {z + 0.5} '
            f'{{Tags:["EverforgedGoldDiamondTarget","EverforgedGoldDiamond_{material}"],'
            'NoAI:1b,Silent:1b,PersistenceRequired:1b,Health:20.0f}'
        )
    return commands + ["tp @s 0.5 208 3655 facing 0.5 202.5 3661.5"]


NETHERITE_TOOLS = tuple(f"netherite_{kind}" for kind in STARTER_TOOL_KINDS)
NETHERITE_ITEMS = NETHERITE_TOOLS + ("netherite_ingot", "netherite_scrap", "netherite_upgrade_smithing_template")


def netherite_gallery() -> list[str]:
    tag = "EverforgedNetheriteTools"
    commands = [
        "fill -11 202 3755 12 207 3755 minecraft:smooth_stone",
        f"execute positioned 0.5 204.4 3754.25 run kill @e[type=minecraft:item_display,tag={tag},distance=..12]",
    ]
    for index, item in enumerate(NETHERITE_ITEMS):
        commands.append(showcase_item(item, tag, 0.5 + 2.55 * (index - 3.5), 204.4, 3754.25, 2.05))
    return commands + ["tp @s 0.5 202.78 3742.1 0 0"]


def netherite_use() -> list[str]:
    items = ",".join(
        f'{{Slot:{slot}b,id:"minecraft:{item}",count:1}}'
        for slot, item in enumerate(NETHERITE_ITEMS)
    )
    return [
        "fill -13 201 3780 13 201 3845 minecraft:smooth_stone",
        "setblock 0 202 3789 minecraft:air",
        f"setblock 0 202 3789 minecraft:chest[facing=north]{{Items:[{items}]}}",
        "setblock -8 202 3800 minecraft:crafting_table",
        "setblock 0 202 3800 minecraft:air",
        "setblock 0 202 3800 minecraft:blast_furnace[facing=north]",
        'data merge block 0 202 3800 {BurnTime:0s,CookTime:0s,CookTimeTotal:100s,Items:[{Slot:0b,id:"minecraft:ancient_debris",count:4},{Slot:1b,id:"minecraft:coal",count:1}]}',
        "setblock 8 202 3800 minecraft:smithing_table",
        "setblock -10 202 3830 minecraft:ancient_debris",
        "tp @s 0.5 207.2 3785 facing 0.5 202.5 3789.5",
    ]


def ranged_gallery() -> list[str]:
    tag = "EverforgedRanged"
    commands = [
        "fill -10 202 3890 11 207 3890 minecraft:smooth_stone",
        f"execute positioned 0.5 204.4 3889.25 run kill @e[type=minecraft:item_display,tag={tag},distance=..16]",
    ]
    displays = (
        ("bow", None),
        ("arrow", None),
        ("crossbow", None),
        ("crossbow", "arrow"),
        ("crossbow", "firework_rocket"),
    )
    for index, (item, projectile) in enumerate(displays):
        x = 0.5 + 3.4 * (index - 2)
        command = showcase_item(item, tag, x, 204.5, 3889.25, 2.8)
        if projectile:
            item_data = f'id:"minecraft:{item}",count:1'
            load = f'{{id:"minecraft:{projectile}",count:1}}'
            command = command.replace(item_data, item_data + f',components:{{"minecraft:charged_projectiles":[{load}]}}')
        commands.append(command)
    return commands + ["tp @s 0.5 202.88 3878.0 0 0"]


def ranged_use() -> list[str]:
    return [
        "fill -7 201 3911 7 201 3941 minecraft:smooth_stone",
        "fill -5 202 3939 5 207 3939 minecraft:smooth_stone",
        "setblock 0 203 3938 minecraft:target",
        "setblock -3 203 3938 minecraft:target",
        "setblock 3 203 3938 minecraft:target",
        "tp @s 0.5 202 3928.0 0 0",
        "gamemode creative @s",
    ]


def special_arrows_gallery() -> list[str]:
    tag = "EverforgedSpecialArrows"
    variants = (("arrow", None), ("spectral_arrow", None), ("tipped_arrow", "healing"),
                ("tipped_arrow", "swiftness"), ("tipped_arrow", "poison"))
    commands = [
        "fill -10 202 3998 11 207 3998 minecraft:smooth_stone",
        f"execute positioned 0.5 204.4 3997.25 run kill @e[type=minecraft:item_display,tag={tag},distance=..16]",
    ]
    for index, (item, potion) in enumerate(variants):
        x = 0.5 + 3.4 * (index - 2)
        display = showcase_item(item, tag, x, 204.5, 3997.25, 3.2)
        if potion:
            stack = f'id:"minecraft:{item}",count:1'
            contents = f',components:{{"minecraft:potion_contents":{{potion:"minecraft:{potion}"}}}}'
            display = display.replace(stack, stack + contents)
        commands.append(display)
    return commands + ["tp @s 0.5 202.88 3986.0 0 0"]


def special_arrows_use() -> list[str]:
    return [
        "fill -8 201 4022 8 201 4055 minecraft:smooth_stone",
        "fill -3 202 4039 5 206 4039 minecraft:smooth_stone",
        "setblock 0 203 4038 minecraft:target",
        "setblock 3 203 4038 minecraft:target",
        "execute positioned 0.5 202 4050.5 run kill @e[tag=EverforgedArrowTarget,distance=..9]",
        'summon minecraft:cow -4.5 202 4050.5 {NoAI:1b,PersistenceRequired:1b,Tags:["EverforgedArrowTarget","EverforgedSpectralTrial"]}',
        'summon minecraft:cow 4.5 202 4050.5 {NoAI:1b,PersistenceRequired:1b,Tags:["EverforgedArrowTarget","EverforgedTippedTrial"]}',
        "effect give @e[tag=EverforgedArrowTarget] minecraft:resistance 120 2 true",
        "tp @s 0.5 202 4028 0 0",
        "gamemode creative @s",
    ]


def fishing_gallery() -> list[str]:
    tag = "EverforgedFishing"
    commands = [
        "fill -8 202 4090 9 207 4090 minecraft:smooth_stone",
        f"execute positioned 0.5 204.5 4089.25 run kill @e[type=minecraft:item_display,tag={tag},distance=..15]",
    ]
    for index, item in enumerate(("fishing_rod", "carrot_on_a_stick", "warped_fungus_on_a_stick")):
        commands.append(showcase_item(item, tag, 0.5 + 4.5 * (index - 1), 204.5, 4089.25, 3.5))
    return commands + ["tp @s 0.5 202.88 4079.25 0 0"]


def fishing_use() -> list[str]:
    return [
        "fill -10 199 4118 10 199 4156 minecraft:smooth_stone",
        "fill -10 200 4115 10 201 4119 minecraft:smooth_stone",
        "fill -10 200 4120 -9 201 4156 minecraft:smooth_stone",
        "fill 9 200 4120 10 201 4156 minecraft:smooth_stone",
        "fill -10 200 4156 10 201 4157 minecraft:smooth_stone",
        "fill -8 200 4120 8 201 4155 minecraft:water",
        "fill -7 201 4171 -2 201 4210 minecraft:smooth_stone",
        "fill 2 200 4171 7 200 4210 minecraft:smooth_stone",
        "fill 2 201 4171 2 202 4210 minecraft:smooth_stone",
        "fill 7 201 4171 7 202 4210 minecraft:smooth_stone",
        "fill 2 201 4171 7 201 4171 minecraft:smooth_stone",
        "fill 2 201 4210 7 201 4210 minecraft:smooth_stone",
        "fill 3 201 4172 6 201 4209 minecraft:lava",
        "execute positioned 0.5 202 4180.5 run kill @e[tag=EverforgedFishingMount,distance=..50]",
        'summon minecraft:pig -4.5 202 4177.5 {Saddle:1b,NoAI:1b,PersistenceRequired:1b,Tags:["EverforgedFishingMount","EverforgedPigTrial"]}',
        'summon minecraft:strider 4.5 202 4177.5 {Saddle:1b,NoAI:1b,PersistenceRequired:1b,Tags:["EverforgedFishingMount","EverforgedStriderTrial"]}',
        "tp @s 0.5 202 4118.75 0 17",
        "gamemode creative @s",
    ]


def navigation_gallery() -> list[str]:
    tag = "EverforgedNavigation"
    commands = [
        "fill -8 202 4232 9 207 4232 minecraft:smooth_stone",
        f"execute positioned 0.5 204.5 4231.25 run kill @e[type=minecraft:item_display,tag={tag},distance=..15]",
    ]
    for index, item in enumerate(("compass", "recovery_compass", "clock")):
        commands.append(showcase_item(item, tag, 0.5 + 4.5 * (index - 1), 204.5, 4231.25, 3.75))
    return commands + ["tp @s 0.5 202.88 4221.25 0 0"]


def navigation_use() -> list[str]:
    return [
        "fill -10 201 4258 13 201 4330 minecraft:smooth_stone",
        "setblock 0 201 4282 minecraft:gold_block",
        "setblock 7 202 4282 minecraft:lodestone",
        "setblock 0 201 4318 minecraft:crying_obsidian",
        "tp @s 0.5 202 4262.5 0 0",
        "gamemode creative @s",
    ]


AMETHYST_GROWTH = ("small_amethyst_bud", "medium_amethyst_bud", "large_amethyst_bud", "amethyst_cluster")


def geode_gallery() -> list[str]:
    tag = "EverforgedGeode"
    commands = [
        "fill -12 201 4359 12 201 4377 minecraft:smooth_stone",
        "fill -12 202 4375 -2 206 4375 minecraft:smooth_stone",
        "fill -10 202 4374 -7 205 4374 minecraft:amethyst_block",
        "fill -5 202 4374 -2 205 4374 minecraft:budding_amethyst",
        "fill 0 202 4374 9 205 4374 minecraft:amethyst_block",
        "fill 0 202 4372 9 202 4373 minecraft:budding_amethyst",
        f"execute positioned 0.5 204 4372 run kill @e[type=minecraft:item_display,tag={tag},distance=..20]",
    ]
    for index, growth in enumerate(AMETHYST_GROWTH):
        x = 1 + 2 * index
        commands.append(f"setblock {x} 203 4373 minecraft:{growth}[facing=up]")
        commands.append(f"setblock {x} 205 4373 minecraft:{growth}[facing=north]")
    commands.extend([
        showcase_item("amethyst_shard", tag, -8.5, 207.2, 4373.25, 1.8),
        showcase_item("spyglass", tag, -3.5, 207.2, 4373.25, 2.1),
        "tp @s 0 204.15 4359.5 0 0",
    ])
    return commands


def geode_use() -> list[str]:
    return [
        "fill -10 201 4435 10 201 4485 minecraft:smooth_stone",
        "setblock -5 201 4440 minecraft:budding_amethyst",
        "setblock -5 202 4440 minecraft:air",
        "setblock -5 202 4440 minecraft:amethyst_cluster[facing=up]",
        "setblock 0 202 4450 minecraft:crafting_table",
        "fill -7 202 4484 7 207 4484 minecraft:amethyst_block",
        "fill -7 205 4483 7 205 4483 minecraft:budding_amethyst",
        "setblock 0 203 4483 minecraft:target",
        "tp @s -4.5 202 4438.25 0 31",
        "gamemode creative @s",
    ]


def archaeology_gallery() -> list[str]:
    tag = "EverforgedArchaeology"
    commands = [
        "fill -12 201 4525 12 201 4544 minecraft:smooth_stone",
        "fill -10 202 4541 -1 206 4541 minecraft:sand",
        "fill 1 202 4541 10 206 4541 minecraft:gravel",
        f"execute positioned 0.5 205 4540 run kill @e[type=minecraft:item_display,tag={tag},distance=..20]",
    ]
    for material, start in (("sand", -9), ("gravel", 2)):
        for stage in range(4):
            x = start + 2 * stage
            commands.extend([
                f"setblock {x} 202 4540 minecraft:{material}",
                f"setblock {x} 203 4540 minecraft:suspicious_{material}[dusted={stage}]",
                f"setblock {x} 204 4540 minecraft:suspicious_{material}[dusted={stage}]",
            ])
    return commands + [
        showcase_item("archer_pottery_sherd", tag, -5.5, 207.55, 4540.15, 2.25),
        showcase_item("brush", tag, 0.5, 206.7, 4540.15, 2.50),
        showcase_item("angler_pottery_sherd", tag, 5.5, 207.55, 4540.15, 2.25),
        "tp @s 0.5 203.2 4527.35 0 0",
    ]


def archaeology_use() -> list[str]:
    return [
        "fill -10 201 4560 10 201 4590 minecraft:smooth_stone",
        "setblock 0 202 4578 minecraft:crafting_table",
        "setblock -5 202 4587 minecraft:air",
        "setblock 5 202 4587 minecraft:air",
        'setblock -5 202 4587 minecraft:suspicious_sand{item:{id:"minecraft:archer_pottery_sherd",count:1}}',
        'setblock 5 202 4587 minecraft:suspicious_gravel{item:{id:"minecraft:angler_pottery_sherd",count:1}}',
        "tp @s 0.5 202 4575.25 0 23",
        "gamemode creative @s",
    ]


POT_SHERDS = ("archer", "angler", "flow", "guster")


def pottery_gallery() -> list[str]:
    tag = "EverforgedPottery"
    commands = [
        "fill -10 201 4619 11 201 4640 minecraft:smooth_stone",
        "fill -8 202 4635 9 206 4635 minecraft:smooth_stone",
        f"execute positioned 0.5 204 4634 run kill @e[type=minecraft:item_display,tag={tag},distance=..18]",
        "setblock -7 202 4633 minecraft:decorated_pot[facing=north]",
    ]
    for index, name in enumerate(POT_SHERDS):
        x = -4 + index * 3
        sherd = f'"minecraft:{name}_pottery_sherd"'
        decorations = ",".join([sherd] * 4)
        commands.append(f"setblock {x} 202 4633 minecraft:decorated_pot[facing=north]{{sherds:[{decorations}]}}")
        commands.append(showcase_item(f"{name}_pottery_sherd", tag, x + .5, 204.35, 4633.25, 1.45))
    return commands + ["tp @s 0.5 203.7 4624 0 7"]


def pottery_use() -> list[str]:
    return [
        "fill -9 201 4654 10 201 4670 minecraft:smooth_stone",
        "setblock -4 202 4658 minecraft:crafting_table",
        "setblock 0 202 4660 minecraft:air",
        "tp @s -3.5 202 4655.25 0 23",
        "gamemode creative @s",
    ]


def crystal_growth() -> list[str]:
    return [
        "fill -8 201 4691 8 201 4713 minecraft:smooth_stone",
        "fill -1 202 4701 1 202 4703 minecraft:amethyst_block",
        "setblock 0 202 4702 minecraft:budding_amethyst",
        "setblock 0 203 4702 minecraft:air",
        "execute in minecraft:overworld run tp @s 2.8 203.12 4698.8 32 20",
    ]


# Seeds select the corresponding sherd from the native 1.21.1 rare loot table.
TRAIL_RUINS_SHERDS = (
    ("burn", 17), ("danger", 9), ("friend", 3), ("heart", 16),
    ("heartbreak", 2), ("howl", 19), ("sheaf", 11),
)


# These seeds select the indicated sherd in each native 1.21.1 loot table.
DESERT_POTTERY_SHERDS = (
    ("archer", "desert_pyramid", 4096), ("arms_up", "desert_well", 4480),
    ("miner", "desert_pyramid", 4480), ("brewer", "desert_well", 6144),
    ("prize", "desert_pyramid", 6144), ("skull", "desert_pyramid", 12416),
)


# Warm ruins use sand and cold ruins use gravel.
OCEAN_POTTERY_SHERDS = (
    ("angler", "sand", "ocean_ruin_warm", 1), ("blade", "gravel", "ocean_ruin_cold", 1),
    ("shelter", "sand", "ocean_ruin_warm", 6), ("explorer", "gravel", "ocean_ruin_cold", 6),
    ("mourner", "gravel", "ocean_ruin_cold", 4), ("plenty", "gravel", "ocean_ruin_cold", 10),
    ("snort", "sand", "ocean_ruin_warm", 4),
)


def sherd_gallery(tag: str, wall_z: int, names: tuple[str, ...]) -> list[str]:
    pot_z = wall_z - 2
    commands = [
        f"fill -12 201 {wall_z - 21} 12 201 {wall_z + 3} minecraft:smooth_stone",
        f"fill -11 202 {wall_z} 11 206 {wall_z} minecraft:smooth_stone",
        f"execute positioned 0.5 204 {pot_z} run kill @e[type=minecraft:item_display,tag={tag},distance=..18]",
    ]
    for index, name in enumerate(names):
        x = -9 + 3 * index
        sherd = f'"minecraft:{name}_pottery_sherd"'
        decorations = ",".join([sherd] * 4)
        commands.append(f"setblock {x} 202 {pot_z} minecraft:decorated_pot[facing=north]{{sherds:[{decorations}]}}")
        commands.append(showcase_item(f"{name}_pottery_sherd", tag, x + 0.5, 204.35, pot_z + 0.25, 1.4))
    camera_x = -8.5 + 1.5 * (len(names) - 1)
    return commands + [f"tp @s {camera_x} 203.22 {wall_z - 14.8:.1f} 0 4"]


def sherd_excavation_lane(crafting_z: int, digs: tuple[tuple[str, str, int], ...]) -> list[str]:
    dig_z = crafting_z + 10
    commands = [
        f"fill -11 201 {crafting_z - 7} 11 201 {dig_z + 13} minecraft:smooth_stone",
        f"setblock -8 202 {crafting_z} minecraft:crafting_table",
        f"setblock 0 202 {dig_z + 10} minecraft:air",
    ]
    for index, (sediment, table, seed) in enumerate(digs):
        x = -9 + 3 * index
        commands.append(f"setblock {x} 202 {dig_z} minecraft:air")
        commands.append(
            f'setblock {x} 202 {dig_z} minecraft:suspicious_{sediment}'
            f'{{LootTable:"minecraft:archaeology/{table}",LootTableSeed:{seed}L}}'
        )
    return commands + [f"tp @s -8.5 202 {dig_z - 2.25:.2f} 0 28", "gamemode creative @s"]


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
    function.with_name("phase_2_jungle.mcfunction").write_text(
        "\n".join(jungle_gallery()) + "\n", encoding="utf-8"
    )
    jungle_views = {
        "garden": "tp @s -0.5 202 136.5 facing -0.5 202.6 144",
        "faces": "tp @s 0.5 202 147 facing 0.5 206 154",
        "canopy": "tp @s 0.5 202 151 facing -0.5 202.6 161",
        "cocoa_detail": "tp @s -4.5 202 140 facing -4 202.4 144",
    }
    for name, command in jungle_views.items():
        function.with_name(f"phase_2_jungle_{name}.mcfunction").write_text(command + "\n", encoding="utf-8")
    function.with_name("phase_2_continuity.mcfunction").write_text(
        "\n".join(continuity_floor()) + "\n", encoding="utf-8"
    )
    acacia_views = {
        "phase_2_acacia": acacia_gallery(),
        "phase_2_acacia_plants": ["tp @s -0.5 202 219 facing -0.5 201.8 227"],
        "phase_2_acacia_faces": ["tp @s 0.5 202 232.5 facing 0.5 205.0 237"],
        "phase_2_acacia_canopy": acacia_canopy(),
        "phase_2_acacia_joins": acacia_joins(),
    }
    for name, commands in acacia_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")
    dark_oak_views = {
        "phase_2_dark_oak": dark_oak_gallery(),
        "phase_2_dark_oak_mushrooms": dark_oak_mushrooms(),
        "phase_2_dark_oak_faces": dark_oak_faces(),
        "phase_2_dark_oak_canopy": dark_oak_canopy(),
        "phase_2_dark_oak_joins": dark_oak_joins(),
        "phase_2_dark_oak_tile_detail": [
            "fill 8 204 372 10 204 374 minecraft:barrier",
            "tp @s 9.5 205 373.5 facing 9.5 201 379",
        ],
    }
    for name, commands in dark_oak_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")
    mangrove_views = {
        "phase_2_mangrove": mangrove_gallery(),
        "phase_2_mangrove_grove": mangrove_grove(),
        "phase_2_mangrove_propagules": mangrove_propagule_detail(),
        "phase_2_mangrove_faces": mangrove_faces(),
        "phase_2_mangrove_canopy": mangrove_canopy(),
        "phase_2_mangrove_joins": mangrove_joins(),
    }
    for name, commands in mangrove_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")
    cherry_views = {
        "phase_2_cherry": cherry_gallery(),
        "phase_2_cherry_garden": cherry_garden(),
        "phase_2_cherry_petal_detail": cherry_petal_detail(),
        "phase_2_cherry_faces": cherry_faces(),
        "phase_2_cherry_canopy": cherry_canopy(),
        "phase_2_cherry_joins": cherry_joins(),
    }
    for name, commands in cherry_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")
    bamboo_views = {
        "phase_2_bamboo": bamboo_gallery(),
        "phase_2_bamboo_garden": bamboo_garden(),
        "phase_2_bamboo_leaf_detail": ["tp @s 0.5 202 677.5 facing 0.5 202.1 686"],
        "phase_2_bamboo_scaffolding": bamboo_scaffolding(),
        "phase_2_bamboo_scaffolding_under": ["tp @s 0.5 202 715.5 facing 0.5 205.6 723"],
        "phase_2_bamboo_faces": bamboo_faces(),
        "phase_2_bamboo_joins": bamboo_joins(),
    }
    for name, commands in bamboo_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")
    nether_views = {
        "phase_2_nether_enter": ["gamemode creative @s", "execute in minecraft:the_nether run tp @s 0.5 140 41.5"],
        "phase_2_nether_gallery": nether_gallery(),
        "phase_2_crimson_forest": nether_forest("crimson", "nether_wart_block", 68),
        "phase_2_warped_forest": nether_forest("warped", "warped_wart_block", 96),
        "phase_2_nether_faces": nether_faces(),
        "phase_2_nether_joins": nether_joins(),
        "phase_2_deltas_enter": ["gamemode creative @s", "execute in minecraft:the_nether run tp @s 0.5 140 192.5"],
        "phase_2_nether_masonry": nether_masonry_gallery(),
        "phase_2_basalt_deltas": basalt_deltas(),
        "phase_2_soul_sand_valley": soul_sand_valley(),
        "phase_2_nether_masonry_faces": nether_masonry_faces(),
        "phase_2_blackstone_joins": nether_masonry_joins(
            321, ("blackstone", "polished_blackstone", "polished_blackstone_bricks",
                  "cracked_polished_blackstone_bricks"), cracked_column=3,
        ),
        "phase_2_fortress_joins": nether_masonry_joins(
            355, ("polished_basalt", "nether_bricks", "cracked_nether_bricks", "red_nether_bricks"),
            cracked_column=2,
        ),
        "phase_2_nether_ores_enter": ["gamemode creative @s", "execute in minecraft:the_nether run tp @s 0.5 140 401.5"],
        "phase_2_nether_ores": nether_ores(),
        "phase_2_nether_wart": nether_wart_rows(),
        "phase_2_nether_vines": nether_vines(),
        "phase_2_nether_quartz_faces": nether_quartz_faces(),
        "phase_2_nether_quartz_tops": [
            "fill -1 149 512 1 149 514 minecraft:barrier",
            "tp @s 0.5 150 513.5 facing 0.5 144.5 520",
        ],
        "phase_2_nether_quartz_joins": nether_quartz_joins(),
    }
    for name, commands in nether_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")
    end_views = {
        "phase_2_end_enter": ["gamemode spectator @s", "execute in minecraft:the_end run tp @s 0.5 151 1183.5"],
        "phase_2_end_city": end_city_gallery(),
        "phase_2_end_chorus": end_chorus_garden(),
        "phase_2_end_faces": end_city_faces(),
        "phase_2_end_tops": ["tp @s 0.5 150 1260.5 facing 0.5 144.5 1268"],
        "phase_2_end_joins": end_city_joins(),
    }
    for name, commands in end_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")
    trial_views = {
        "phase_2_trial_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 213 803.5",
        ],
        "phase_2_trial_chambers": trial_chambers_gallery(),
        "phase_2_trial_tuff_faces": trial_tuff_faces(),
        "phase_2_trial_tuff_tops": ["tp @s 0.5 213 838.5 facing 0.5 207.7 850"],
        "phase_2_trial_copper_joins": trial_copper_joins(867, [plain for plain, _, _ in COPPER_FINISHES]),
        "phase_2_trial_cut_copper_joins": trial_copper_joins(902, [cut for _, cut, _ in COPPER_FINISHES]),
        "phase_2_trial_grates": trial_grates(),
        "phase_2_trial_grates_back": [
            "fill -11 202 955 11 209 955 minecraft:air replace minecraft:cyan_concrete",
            "fill -11 202 955 11 209 955 minecraft:air replace minecraft:white_concrete",
            "tp @s 0.5 202 961.5 facing 0.5 204.8 952",
        ],
        "phase_2_trial_grates_under": ["tp @s 0.5 202 948.5 facing 0.5 207 943"],
        "phase_2_copper_joinery_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 213 993.5",
        ],
        "phase_2_copper_doors": copper_door_gallery(),
        "phase_2_copper_doors_open": copper_open_doors(),
        "phase_2_copper_trapdoors": copper_trapdoors(),
        "phase_2_copper_trapdoors_top": ["tp @s 0.5 213 1066.5 facing 0.5 206 1076"],
        "phase_2_copper_powered": copper_powered_hardware(),
        "phase_2_chiseled_copper": copper_chiseled_faces(),
        "phase_2_chiseled_copper_top": ["tp @s 0.5 212 1133.5 facing 0.5 206.5 1141"],
        "phase_2_copper_lighting_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 213 1174.5",
        ],
        "phase_2_copper_bulbs": copper_bulb_gallery(),
        "phase_2_copper_bulb_light_rooms": copper_bulb_light_rooms(),
        "phase_2_copper_bulb_latches": copper_bulb_latches(),
        "phase_2_copper_bulb_faces": copper_bulb_faces(),
        "phase_2_copper_bulb_tops": ["tp @s 0.5 212 1292.5 facing 0.5 207.7 1302"],
        "phase_2_lightning_rod_mounts": lightning_rod_mounts(),
        "phase_2_lightning_rod_mounts_back": ["tp @s 0.5 202 1345.5 facing -0.5 203.5 1338"],
        "phase_2_lightning_rod_pedestal": lightning_rod_pedestal(),
        "phase_2_lightning_strike": ["summon minecraft:lightning_bolt 0.5 204 1367.5"],
    }
    for name, commands in trial_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")
    lush_views = {
        "phase_2_lush_cave_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 1398.5",
        ],
        "phase_2_lush_cave": lush_cave_gallery(),
        "phase_2_lush_azaleas": lush_cave_azaleas(),
        "phase_2_lush_canopies": lush_cave_canopies(),
        "phase_2_lush_canopy_detail": ["tp @s 0.5 202 1479.5 facing 0.5 204.4 1484"],
        "phase_2_lush_vines": lush_cave_vines(),
        "phase_2_lush_blossom_under": ["tp @s 0.5 202 1519.5 facing 0.5 207.5 1520.5"],
        "phase_2_lush_rooted_joins": lush_cave_rooted_joins(),
    }
    for name, commands in lush_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    dripstone_views = {
        "phase_2_dripstone_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 217 1592.5",
        ],
        "phase_2_dripstone_cave": dripstone_cave(),
        "phase_2_dripstone_formations": dripstone_formations(),
        "phase_2_dripleaf_gallery": dripleaf_gallery(),
        "phase_2_dripleaf_tilts": ["tp @s 0.5 207.6 1674.3 facing 0.5 205.0 1682.5"],
        "phase_2_dripleaf_small": ["tp @s -4.4 204.5 1673.3 facing -4.4 202.8 1676.5"],
        "phase_2_dripstone_faces": dripstone_faces(),
        "phase_2_dripstone_top": ["tp @s 3.3 209.8 1719.1 facing 0.5 206.4 1716.5"],
        "phase_2_dripstone_joins": dripstone_joins(),
    }
    for name, commands in dripstone_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_views = {
        "phase_3_workstations_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 1779.5",
        ],
        "phase_3_workstations": workstation_gallery(),
        "phase_3_furnace_fronts": ["tp @s 2.5 202.2 1785.5 facing 2.5 202.2 1791.5"],
        "phase_3_workstation_faces": workstation_faces(),
        "phase_3_workstation_tops": ["tp @s 5 209 1827.5 facing -1.5 206.5 1820.5"],
        "phase_3_workstation_joins": workstation_joins(),
        "phase_3_redstone_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 217 1870.5",
        ],
        "phase_3_redstone": redstone_gallery(),
        "phase_3_observer_outputs": ["tp @s -2 206 1875.5 facing -2 203.4 1868.5"],
        "phase_3_observer_trigger": observer_inputs("gold_block"),
        "phase_3_redstone_wire": ["tp @s -0.5 207.4 1879 facing -0.5 202 1874.5"],
        "phase_3_redstone_rise": ["tp @s -9.8 204 1876.5 facing -5.5 203 1879.6"],
    }
    for name, commands in phase_3_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_detail_views = {
        "phase_3_furnace_variants_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 1904",
        ],
        "phase_3_furnace_variants": furnace_variants(),
        "phase_3_furnace_variant_faces": furnace_variant_faces(),
        "phase_3_furnace_variant_tops": ["tp @s 4.1 208.8 1947.5 facing 0.1 205.9 1941.4"],
        "phase_3_furnace_variant_joins": furnace_variant_joins(),
        "phase_3_relay_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 2018.5",
        ],
        "phase_3_repeaters": repeater_gallery(),
        "phase_3_repeater_locks": [
            "setblock -7 202 2020 minecraft:redstone_block",
            "setblock 4 202 2020 minecraft:redstone_block",
            "tp @s -2.5 204.6 2025 facing -2.5 202.0 2020",
        ],
        "phase_3_comparators": comparator_gallery(),
        "phase_3_redstone_torches": redstone_torch_gallery(),
    }
    for name, commands in phase_3_detail_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_mechanism_views = {
        "phase_3_machines_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s -0.5 215 2078",
        ],
        "phase_3_machine_faces": machine_face_gallery(),
        "phase_3_machine_undersides": ["tp @s -0.5 201.4 2106.3 facing -0.5 205.5 2090"],
        "phase_3_machine_delivery": machine_delivery_gallery(),
        "phase_3_pistons_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 2173",
        ],
        "phase_3_pistons": piston_gallery(),
        "phase_3_pistons_extend": [
            "setblock -6 203 2174 minecraft:redstone_block",
            "setblock 6 203 2174 minecraft:redstone_block",
            "setblock -11 203 2182 minecraft:redstone_block",
            "setblock 11 206 2182 minecraft:redstone_block",
        ],
        "phase_3_pistons_retract": [
            "setblock -6 203 2174 minecraft:air",
            "setblock 6 203 2174 minecraft:air",
            "setblock -11 203 2182 minecraft:air",
            "setblock 11 206 2182 minecraft:air",
        ],
        "phase_3_piston_vertical": ["tp @s 0.5 207.8 2169.0 facing 0.5 204.8 2182.4"],
        "phase_3_piston_faces": ["tp @s -0.5 209 2184 facing -0.5 205.4 2193"],
        "phase_3_mechanism_joins": mechanism_joins(),
    }
    for name, commands in phase_3_mechanism_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_automation_views = {
        "phase_3_automation_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s -0.5 216 2254",
        ],
        "phase_3_hopper_fittings": hopper_fittings(),
        "phase_3_hopper_undersides": ["tp @s -0.5 201.7 2271.8 facing -0.5 205.4 2260"],
        "phase_3_hopper_transfer": hopper_transfer(),
        "phase_3_hopper_unlock": ["setblock 4 203 2285 minecraft:air"],
        "phase_3_crafter_workshop": crafter_workshop(),
        "phase_3_crafter_pulse": [
            "setblock -7 203 2323 minecraft:redstone_block",
            "setblock 4 203 2323 minecraft:redstone_block",
            "setblock 11 205 2326 minecraft:redstone_block",
        ],
        "phase_3_crafter_reset": [
            "setblock -7 203 2323 minecraft:air",
            "setblock 4 203 2323 minecraft:air",
            "setblock 11 205 2326 minecraft:air",
        ],
        "phase_3_crafter_faces": crafter_face_gallery(),
        "phase_3_crafter_backs": ["tp @s -0.5 202.2 2391 facing -0.5 205.2 2370"],
        "phase_3_barrels_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s -0.5 216 2417",
        ],
        "phase_3_barrels": barrel_gallery(),
        "phase_3_barrel_backs": ["tp @s -0.5 201.3 2438 facing -0.5 205.2 2420"],
        "phase_3_automation_joins": automation_joins(),
    }
    for name, commands in phase_3_automation_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_workshop_views = {
        "phase_3_workshop_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 2490.0",
        ],
        "phase_3_workshop": workshop_gallery(),
        "phase_3_workshop_tops": ["tp @s 4 210.2 2509.4 facing -0.5 206.2 2501.4"],
        "phase_3_grindstone_mounts": grindstone_mounts(),
        "phase_3_grindstone_undersides": ["tp @s -0.5 201.4 2564.2 facing -0.5 205.0 2550"],
        "phase_3_stonecutter_facings": stonecutter_gallery(),
        "phase_3_stonecutter_undersides": ["tp @s 0.5 201.1 2594.5 facing 0.5 204.0 2585"],
        "phase_3_workshop_joins": workshop_join_gallery(),
        "phase_3_workshop_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 2646",
        ],
        "phase_3_workshop_use": workshop_interface_gallery(),
    }
    for name, commands in phase_3_workshop_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_guild_views = {
        "phase_3_guild_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 2682.5",
        ],
        "phase_3_guild_workstations": guild_workstations(),
        "phase_3_guild_tops": ["tp @s 4.5 210.3 2706.0 facing -0.5 206.2 2693.4"],
        "phase_3_loom_gallery": loom_gallery(),
        "phase_3_guild_joins": guild_joins(),
        "phase_3_guild_interfaces_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 2821.5",
        ],
        "phase_3_guild_interfaces": guild_interfaces(),
        "phase_3_fletcher_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 2859",
        ],
        "phase_3_fletcher": fletcher_workshop(),
    }
    for name, commands in phase_3_guild_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")
    phase_3_alchemy_views = {
        "phase_3_alchemy_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 2905",
        ],
        "phase_3_alchemy_faces": alchemy_faces(),
        "phase_3_alchemy_tops": ["tp @s 0.5 210.2 2910.1 facing 0.5 206.4 2905.5"],
        "phase_3_brewing_bottles": brewing_bottles(),
        "phase_3_cauldron_fills": cauldron_fills(),
        "phase_3_alchemy_joins": alchemy_joins(),
        "phase_3_alchemy_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 3060",
        ],
        "phase_3_alchemy_use": alchemy_use(),
    }
    for name, commands in phase_3_alchemy_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_library_views = {
        "phase_3_library_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 3106",
        ],
        "phase_3_library_faces": library_faces(),
        "phase_3_library_undersides": ["tp @s 0.5 200.5 3100.1 facing 0.5 204.1 3106.5"],
        "phase_3_library_facings": library_facings(),
        "phase_3_library_joins": library_joins(),
        "phase_3_library_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 2.5 214 3150",
        ],
        "phase_3_library_use": library_use(),
    }
    for name, commands in phase_3_library_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_music_views = {
        "phase_3_music_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 3207.5",
        ],
        "phase_3_music_faces": music_faces(),
        "phase_3_music_undersides": ["tp @s 0.5 201.5 3212.9 facing 0.5 205.1 3207.5"],
        "phase_3_music_joins": music_joins(),
        "phase_3_music_discs": music_disc_gallery(),
        "phase_3_music_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 3270.5",
        ],
        "phase_3_music_use": music_use(),
    }
    for name, commands in phase_3_music_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_record_views = {
        "phase_3_records_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 3331",
        ],
        "phase_3_record_gallery": record_gallery(),
        "phase_3_records_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 3356",
        ],
        "phase_3_records_use": record_collection_use(),
    }
    for name, commands in phase_3_record_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_starter_tools_views = {
        "phase_3_starter_tools_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 3419.5",
        ],
        "phase_3_starter_tools_gallery": starter_tool_gallery(),
        "phase_3_starter_tools_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 3464",
        ],
        "phase_3_starter_tools_use": starter_tool_use(),
    }
    for name, commands in phase_3_starter_tools_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_iron_tools_views = {
        "phase_3_iron_tools_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 3524.5",
        ],
        "phase_3_iron_tools_gallery": iron_tool_gallery(),
        "phase_3_iron_tools_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 3562",
        ],
        "phase_3_iron_tools_use": iron_tool_use(),
    }
    for name, commands in phase_3_iron_tools_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_gold_diamond_views = {
        "phase_3_gold_diamond_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 3638.5",
        ],
        "phase_3_gold_diamond_gallery": gold_diamond_tool_gallery(),
        "phase_3_gold_diamond_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 3675",
        ],
        "phase_3_gold_diamond_use": gold_diamond_tool_use(),
    }
    for name, commands in phase_3_gold_diamond_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_netherite_views = {
        "phase_3_netherite_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 3754.5",
        ],
        "phase_3_netherite_gallery": netherite_gallery(),
        "phase_3_netherite_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 3800",
        ],
        "phase_3_netherite_use": netherite_use(),
    }
    for name, commands in phase_3_netherite_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_ranged_views = {
        "phase_3_ranged_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 3889",
        ],
        "phase_3_ranged_gallery": ranged_gallery(),
        "phase_3_ranged_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 3928",
        ],
        "phase_3_ranged_use": ranged_use(),
    }
    for name, commands in phase_3_ranged_views.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_special_arrows = {
        "phase_3_special_arrows_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 3997",
        ],
        "phase_3_special_arrows_gallery": special_arrows_gallery(),
        "phase_3_special_arrows_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 4028",
        ],
        "phase_3_special_arrows_use": special_arrows_use(),
    }
    for name, commands in phase_3_special_arrows.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_fishing = {
        "phase_3_fishing_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 4089",
        ],
        "phase_3_fishing_gallery": fishing_gallery(),
        "phase_3_fishing_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 4127",
        ],
        "phase_3_fishing_use": fishing_use(),
    }
    for name, commands in phase_3_fishing.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_navigation = {
        "phase_3_navigation_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 4231",
        ],
        "phase_3_navigation_gallery": navigation_gallery(),
        "phase_3_navigation_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 4282",
        ],
        "phase_3_navigation_use": navigation_use(),
    }
    for name, commands in phase_3_navigation.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_geode = {
        "phase_3_geode_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 4374",
        ],
        "phase_3_geode_gallery": geode_gallery(),
        "phase_3_geode_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 4450",
        ],
        "phase_3_geode_use": geode_use(),
    }
    for name, commands in phase_3_geode.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_archaeology = {
        "phase_3_archaeology_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 4540",
        ],
        "phase_3_archaeology_gallery": archaeology_gallery(),
        "phase_3_archaeology_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 4582",
        ],
        "phase_3_archaeology_use": archaeology_use(),
    }
    for name, commands in phase_3_archaeology.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_pottery = {
        "phase_3_pottery_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 4634",
        ],
        "phase_3_pottery_gallery": pottery_gallery(),
        "phase_3_pottery_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 4660",
        ],
        "phase_3_pottery_use": pottery_use(),
        "phase_3_crystal_growth": crystal_growth(),
    }
    for name, commands in phase_3_pottery.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_trail_ruins = {
        "phase_3_trail_ruins_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 4739",
        ],
        "phase_3_trail_ruins_gallery": sherd_gallery(
            "EverforgedTrailRuins", 4741, tuple(name for name, _ in TRAIL_RUINS_SHERDS),
        ),
        "phase_3_trail_ruins_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 4812",
        ],
        "phase_3_trail_ruins_use": sherd_excavation_lane(
            4803, tuple(("gravel", "trail_ruins_rare", seed) for _, seed in TRAIL_RUINS_SHERDS),
        ),
    }
    for name, commands in phase_3_trail_ruins.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_desert_pottery = {
        "phase_3_desert_pottery_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 4875",
        ],
        "phase_3_desert_pottery_gallery": sherd_gallery(
            "EverforgedDesertPottery", 4877, tuple(name for name, _, _ in DESERT_POTTERY_SHERDS),
        ),
        "phase_3_desert_pottery_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 4935",
        ],
        "phase_3_desert_pottery_use": sherd_excavation_lane(
            4926, tuple(("sand", table, seed) for _, table, seed in DESERT_POTTERY_SHERDS),
        ),
    }
    for name, commands in phase_3_desert_pottery.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_ocean_pottery = {
        "phase_3_ocean_pottery_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 5000",
        ],
        "phase_3_ocean_pottery_gallery": sherd_gallery(
            "EverforgedOceanPottery", 5002, tuple(name for name, _, _, _ in OCEAN_POTTERY_SHERDS),
        ),
        "phase_3_ocean_pottery_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 5055",
        ],
        "phase_3_ocean_pottery_use": sherd_excavation_lane(
            5045, tuple((sediment, table, seed) for _, sediment, table, seed in OCEAN_POTTERY_SHERDS),
        ),
    }
    for name, commands in phase_3_ocean_pottery.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_trial_relics = {
        "phase_3_trial_relics_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 5150",
        ],
        "phase_3_trial_relics_gallery": sherd_gallery(
            "EverforgedTrialRelics", 5152, ("flow", "guster", "scrape"),
        ),
        "phase_3_trial_relics_use": [
            "fill -10 201 5161 11 201 5182 minecraft:smooth_stone",
            "fill -10 202 5177 11 207 5177 minecraft:tuff_bricks",
            "place template minecraft:trial_chambers/decor/flow_pot -6 201 5174 clockwise_90",
            "place template minecraft:trial_chambers/decor/guster_pot -3 201 5174 clockwise_90",
            "place template minecraft:trial_chambers/decor/scrape_pot 0 201 5174 clockwise_90",
            "setblock -6 201 5174 minecraft:waxed_oxidized_cut_copper",
            "setblock -3 201 5174 minecraft:waxed_oxidized_cut_copper",
            "setblock 0 201 5174 minecraft:waxed_oxidized_cut_copper",
            "setblock 4 202 5174 minecraft:air",
            "setblock 8 202 5174 minecraft:air",
            'setblock 4 202 5174 minecraft:vault[facing=north,ominous=false]'
            '{config:{key_item:{id:"minecraft:trial_key",count:1},'
            'loot_table:"minecraft:chests/trial_chambers/reward"}}',
            'setblock 8 202 5174 minecraft:vault[facing=north,ominous=true]'
            '{config:{key_item:{id:"minecraft:ominous_trial_key",count:1},'
            'loot_table:"minecraft:chests/trial_chambers/reward_ominous"}}',
            "tp @s 1.5 204 5163 0 14",
            "gamemode creative @s",
        ],
    }
    for name, commands in phase_3_trial_relics.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    vault_gallery = [
        "fill -11 201 5229 11 201 5258 minecraft:smooth_stone",
        "fill -11 202 5242 11 210 5242 minecraft:tuff_bricks",
    ]
    vault_joins = []
    for ominous, height, start_x in (("false", 204, -5), ("true", 207, 1)):
        for index, state in enumerate(("inactive", "active", "unlocking", "ejecting")):
            x = -6 + index * 4
            vault_gallery.append(
                f"setblock {x} {height} 5238 minecraft:vault[facing=north,ominous={ominous},vault_state={state}]"
            )
        vault_joins.append(
            f"fill {start_x} 202 5253 {start_x + 2} 202 5255 "
            f"minecraft:vault[facing=north,ominous={ominous},vault_state=active]"
        )
    phase_3_vaults = {
        "phase_3_vaults_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 5236",
        ],
        "phase_3_vaults_gallery": [
            *vault_gallery,
            "tp @s 0.5 204.4 5226.5 facing 0.5 205.8 5238.5",
        ],
        "phase_3_vaults_top": [
            "tp @s 5.7 212.2 5231.8 facing 0.5 206 5238.5",
        ],
        "phase_3_vaults_under": [
            "tp @s -4 201.55 5231.7 facing 0.5 205.5 5238.5",
        ],
        "phase_3_vaults_joins": [
            *vault_joins,
            "tp @s 4.15 206.25 5247.8 facing 0 202.65 5254.5",
        ],
    }
    for name, commands in phase_3_vaults.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    trial_spawner_states = (
        "inactive", "waiting_for_players", "active", "waiting_for_reward_ejection", "ejecting_reward", "cooldown",
    )
    spawner_gallery = [
        "fill -14 201 5318 14 201 5356 minecraft:smooth_stone",
        "fill -14 202 5334 14 210 5334 minecraft:tuff_bricks",
    ]
    spawner_joins = []
    for ominous, height, start_x in (("false", 204, -5), ("true", 207, 1)):
        for index, state in enumerate(trial_spawner_states):
            spawner_gallery.append(
                f"setblock {-8 + index * 3} {height} 5330 "
                f"minecraft:trial_spawner[ominous={ominous},trial_spawner_state={state}]"
            )
        spawner_joins.append(
            f"fill {start_x} 202 5350 {start_x + 2} 202 5352 "
            f"minecraft:trial_spawner[ominous={ominous},trial_spawner_state=active]"
        )
    spawner_fixture = [
        "difficulty normal",
        "fill -25 201 5374 25 201 5394 minecraft:smooth_stone",
        "fill -25 202 5389 25 207 5389 minecraft:tuff_bricks",
    ]
    for x in (-18, 18):
        # Both test spawners begin regular. Bad Omen converts the second upon player detection.
        lane = f"{x} 202 5384"
        spawn = (
            'spawn_potentials:[{weight:1,data:{entity:{id:"minecraft:silverfish",NoAI:1b,Health:3.0f,'
            f'Pos:[{x + 0.5}d,202.0d,5381.5d],'
            'Tags:["EverforgedTrialTarget"]},custom_spawn_rules:{}}}]'
        )
        settings = "total_mobs:1.0f,simultaneous_mobs:1.0f,total_mobs_added_per_player:0.0f,ticks_between_spawn:20"
        regular_reward = 'loot_tables_to_eject:[{weight:1,data:"minecraft:spawners/trial_chamber/key"}]'
        ominous_reward = 'loot_tables_to_eject:[{weight:1,data:"minecraft:spawners/ominous/trial_chamber/key"}]'
        spawner_fixture.extend([
            f"setblock {lane} minecraft:air",
            f"setblock {lane} minecraft:trial_spawner[trial_spawner_state=waiting_for_players]"
            f"{{normal_config:{{{settings},{spawn},{regular_reward}}},"
            f"ominous_config:{{{settings},{spawn},{ominous_reward}}}}}",
        ])
    phase_3_trial_spawners = {
        "phase_3_trial_spawners_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 5330",
        ],
        "phase_3_trial_spawners_gallery": [
            *spawner_gallery,
            "tp @s 0 204.6 5319 facing 0 205.9 5330.5",
        ],
        "phase_3_trial_spawners_top": [
            "tp @s 6.4 212.45 5323 facing 0 205.9 5330.5",
        ],
        "phase_3_trial_spawners_under": [
            "tp @s -5.9 201.6 5323.9 facing 0 205.3 5330.5",
        ],
        "phase_3_trial_spawners_joins": [
            *spawner_joins,
            "tp @s 4.0 206.0 5345 facing 0 202.7 5351.5",
        ],
        "phase_3_trial_spawners_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 5384",
        ],
        "phase_3_trial_spawners_use": [
            *spawner_fixture,
            "tp @s -17.5 202 5375.0 facing -17.5 202.6 5384.5",
            "gamemode creative @s",
        ],
    }
    for name, commands in phase_3_trial_spawners.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    reward_tag = "EverforgedTrialRewards"
    phase_3_trial_rewards = {
        "phase_3_trial_rewards_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 5454",
        ],
        "phase_3_trial_rewards_gallery": [
            "fill -11 201 5439 11 201 5461 minecraft:smooth_stone",
            "fill -11 202 5458 11 208 5458 minecraft:tuff_bricks",
            f"execute positioned 0.5 204 5455 run kill @e[type=minecraft:item_display,tag={reward_tag},distance=..10]",
            "setblock 0 205 5454 minecraft:heavy_core",
            showcase_item("breeze_rod", reward_tag, -4.4, 205.2, 5454.5, 2.1),
            showcase_item("wind_charge", reward_tag, -1.9, 205.2, 5454.5, 2.1),
            showcase_item("mace", reward_tag, 3.4, 205.2, 5454.5, 2.1),
            "tp @s 0.15 203.85 5446.8 facing 0 205 5454",
        ],
        "phase_3_trial_rewards_core_above": [
            "tp @s 2.25 206.15 5452.65 facing 0.5 203.68 5454.5",
        ],
        "phase_3_trial_rewards_core_below": [
            "tp @s -1.05 202.55 5456.05 facing 0.5 203.60 5454.5",
        ],
        "phase_3_trial_rewards_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 5512",
        ],
        "phase_3_trial_rewards_use": [
            "fill -12 201 5504 14 201 5550 minecraft:smooth_stone",
            "fill 1 202 5545 7 206 5545 minecraft:tuff_bricks",
            "setblock -5 202 5512 minecraft:crafting_table",
            "setblock -9 202 5512 minecraft:smooth_stone",
            "setblock -9 203 5512 minecraft:air",
            "setblock 4 203 5544 minecraft:oak_button[face=wall,facing=north]",
            "execute positioned 11.5 202 5535.5 run kill @e[type=minecraft:husk,tag=EverforgedSmashTarget,distance=..5]",
            'summon minecraft:husk 11.5 202 5535.5 {NoAI:1b,Silent:1b,PersistenceRequired:1b,Tags:["EverforgedSmashTarget"]}',
            "tp @s -4.5 202 5509.4 0 24",
            "gamemode creative @s",
        ],
    }
    for name, commands in phase_3_trial_rewards.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    trim_tag = "EverforgedTrialTrims"
    trim_gallery = [
        "fill -12 201 5595 12 201 5620 minecraft:smooth_stone",
        "fill -12 202 5614 12 207 5614 minecraft:tuff_bricks",
        f"execute positioned 0 204 5610 run kill @e[tag={trim_tag},distance=..12]",
    ]
    for x, pattern, metal, armor, rotation in (
        (-6.5, "bolt", "copper", "iron", 180),
        (-2.5, "bolt", "gold", "netherite", 0),
        (2.5, "flow", "amethyst", "iron", 180),
        (6.5, "flow", "quartz", "netherite", 0),
    ):
        equipment = [
            f'{{id:"minecraft:{armor}_{piece}",count:1,components:'
            f'{{"minecraft:trim":{{material:"minecraft:{metal}",pattern:"minecraft:{pattern}"}}}}}}'
            for piece in ("boots", "leggings", "chestplate", "helmet")
        ]
        trim_gallery.append(
            f'summon minecraft:armor_stand {x} 202 5610.5 {{Tags:["{trim_tag}"],'
            f'NoGravity:1b,NoBasePlate:1b,ShowArms:1b,Rotation:[{rotation}f,0f],ArmorItems:[{",".join(equipment)}]}}'
        )
    trim_gallery.extend([
        showcase_item("bolt_armor_trim_smithing_template", trim_tag, -4.5, 204.9, 5610.5, 1.5),
        showcase_item("ominous_bottle", trim_tag, 0, 204.6, 5610.5, 1.55),
        showcase_item("flow_armor_trim_smithing_template", trim_tag, 4.5, 204.9, 5610.5, 1.5),
    ])
    trial_trim_spawner = (
        'setblock 4 202 5710 minecraft:trial_spawner[trial_spawner_state=waiting_for_players]'
        '{normal_config:{total_mobs:1.0f,spawn_potentials:[{weight:1,data:'
        '{entity:{id:"minecraft:silverfish",NoAI:1b,Tags:["EverforgedOmenTarget"]}}}]}}'
    )
    phase_3_trial_trims = {
        "phase_3_trial_trims_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 5610",
        ],
        "phase_3_trial_trims_gallery": [
            *trim_gallery,
            "tp @s 0 202.25 5602.4 0 0",
        ],
        "phase_3_trial_trims_rotate": [
            f"execute positioned 0 204 5610 as @e[type=minecraft:armor_stand,tag={trim_tag},distance=..13] "
            "at @s run tp @s ~ ~ ~ ~90 ~",
        ],
        "phase_3_trial_trims_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 5684",
        ],
        "phase_3_trial_trims_use": [
            "fill -11 201 5675 11 201 5716 minecraft:smooth_stone",
            "fill -11 202 5714 11 207 5714 minecraft:tuff_bricks",
            "setblock -5 202 5684 minecraft:smithing_table",
            "setblock 4 202 5710 minecraft:air",
            trial_trim_spawner,
            "tp @s -4.5 202 5681.5 0 24",
            "gamemode creative @s",
        ],
    }
    for name, commands in phase_3_trial_trims.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    sculk_gallery = [
        "fill -12 201 5743 12 201 5791 minecraft:smooth_stone",
        "fill -12 202 5763 12 211 5763 minecraft:polished_deepslate",
    ]
    for offset, phase in enumerate(("inactive", "active", "cooldown")):
        x = -8 + 4 * offset
        sculk_gallery.extend([
            f"setblock {x} 205 5758 minecraft:sculk_sensor[sculk_sensor_phase={phase}]",
            f"setblock {x} 208 5758 minecraft:calibrated_sculk_sensor[sculk_sensor_phase={phase},facing=south]",
        ])
    sculk_gallery.extend([
        "setblock 4 208 5758 minecraft:calibrated_sculk_sensor[facing=west]",
        "setblock 8 208 5758 minecraft:calibrated_sculk_sensor[facing=east]",
        "setblock 4 205 5758 minecraft:sculk_shrieker[can_summon=false]",
        "setblock 8 205 5758 minecraft:sculk_shrieker[can_summon=true]",
    ])
    phase_3_sculk = {
        "phase_3_sculk_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 5758",
        ],
        "phase_3_sculk_gallery": [
            *sculk_gallery,
            "tp @s 0.5 205.5 5745.5 0 0",
        ],
        "phase_3_sculk_above": [
            "tp @s 4.85 212.3 5749.1 facing 0.5 205.6 5758.5",
        ],
        "phase_3_sculk_below": [
            "tp @s -4.6 201.85 5750.4 facing 0.5 205.4 5758.5",
        ],
        "phase_3_sculk_joins": [
            "fill -7 202 5784 -5 202 5786 minecraft:sculk_sensor",
            "fill -4 202 5784 -2 202 5786 minecraft:calibrated_sculk_sensor[facing=south]",
            "fill 2 202 5784 4 202 5786 minecraft:sculk_shrieker",
            "tp @s 3.75 206 5777.25 facing -0.8 201.6 5785.5",
        ],
        "phase_3_sculk_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 5825",
        ],
        "phase_3_sculk_use": [
            "fill -24 201 5813 24 201 5840 minecraft:smooth_stone",
            "fill -23 202 5836 23 207 5836 minecraft:polished_deepslate",
            "setblock -16 202 5819 minecraft:lever[face=floor,facing=north,powered=false]",
            "setblock -16 202 5825 minecraft:sculk_sensor",
            "setblock -15 202 5825 minecraft:redstone_lamp",
            "setblock 0 202 5819 minecraft:lever[face=floor,facing=north,powered=true]",
            "setblock 0 202 5825 minecraft:calibrated_sculk_sensor[facing=north]",
            "setblock 1 202 5825 minecraft:redstone_lamp",
            "fill 0 202 5826 0 202 5831 minecraft:redstone_wire",
            "setblock 0 202 5832 minecraft:redstone_block",
            "setblock 16 202 5825 minecraft:sculk_shrieker[can_summon=false]",
            "tp @s -15.5 202 5817.5 0 35",
            "gamemode creative @s",
        ],
    }
    for name, commands in phase_3_sculk.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_sculk_growth = {
        "phase_3_sculk_growth_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 5886",
        ],
        "phase_3_sculk_growth_gallery": [
            "fill -12 201 5871 12 201 5920 minecraft:smooth_stone",
            "fill -12 202 5889 12 209 5889 minecraft:polished_deepslate",
            "setblock -6 204 5885 minecraft:sculk_catalyst[bloom=false]",
            "setblock -2 204 5885 minecraft:sculk_catalyst[bloom=true]",
            "setblock 2 204 5885 minecraft:sculk",
            "setblock 6 204 5885 minecraft:deepslate",
            "setblock 6 205 5885 minecraft:sculk_vein[down=true]",
            "setblock 6 203 5885 minecraft:sculk_vein[up=true]",
            "setblock 6 204 5884 minecraft:sculk_vein[south=true]",
            "setblock 6 204 5886 minecraft:sculk_vein[north=true]",
            "setblock 5 204 5885 minecraft:sculk_vein[east=true]",
            "setblock 7 204 5885 minecraft:sculk_vein[west=true]",
            "tp @s 0.5 203.55 5877.35 0 0",
        ],
        "phase_3_sculk_growth_below": [
            "tp @s -2.1 201.7 5879.35 facing 0.5 203 5885.5",
        ],
        "phase_3_sculk_growth_joins": [
            "fill -8 202 5911 -4 202 5915 minecraft:sculk",
            "fill -8 203 5915 -4 207 5915 minecraft:sculk",
            "fill -3 202 5911 -1 202 5915 minecraft:sculk_catalyst",
            "fill -1 202 5912 -1 202 5914 minecraft:sculk_catalyst[bloom=true]",
            "fill 2 202 5911 7 202 5915 minecraft:deepslate",
            "fill 2 203 5911 7 203 5913 minecraft:sculk_vein[down=true]",
            "fill 2 203 5915 7 207 5915 minecraft:deepslate",
            "fill 2 203 5914 7 203 5914 minecraft:sculk_vein[down=true,south=true]",
            "fill 2 204 5914 7 207 5914 minecraft:sculk_vein[south=true]",
            "tp @s 4.45 207.2 5904.35 facing -0.5 202.65 5914",
        ],
        "phase_3_sculk_growth_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 5970",
        ],
        "phase_3_sculk_growth_use": [
            "difficulty normal",
            "fill -10 201 5957 10 201 5982 minecraft:smooth_stone",
            "fill -8 202 5962 8 206 5978 minecraft:air",
            "fill -8 202 5962 8 202 5978 minecraft:smooth_stone",
            "fill -7 202 5963 0 202 5977 minecraft:stone",
            "fill 1 202 5963 7 202 5977 minecraft:deepslate",
            "setblock 0 203 5970 minecraft:sculk_catalyst",
            "execute positioned 0.5 204 5970.5 run kill @e[type=minecraft:blaze,tag=EverforgedSculkCharge,distance=..12]",
            'summon minecraft:blaze -3.5 203 5967.5 {NoAI:1b,Health:1.0f,Silent:1b,PersistenceRequired:1b,Tags:["EverforgedSculkCharge"]}',
            'summon minecraft:blaze 3.5 203 5972.5 {NoAI:1b,Health:1.0f,Silent:1b,PersistenceRequired:1b,Tags:["EverforgedSculkCharge"]}',
            "tp @s -3.5 203 5965.25 0 15",
            "gamemode creative @s",
        ],
    }
    for name, commands in phase_3_sculk_growth.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_ancient_lighting = {
        "phase_3_ancient_lighting_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 6048",
        ],
        "phase_3_ancient_lighting_gallery": [
            "fill -12 201 6034 12 201 6102 minecraft:smooth_stone",
            "fill -11 202 6054 11 209 6054 minecraft:polished_deepslate",
            "setblock -6 203 6048 minecraft:reinforced_deepslate",
            "setblock -6 204 6048 minecraft:soul_lantern[hanging=false]",
            "setblock -2 206 6048 minecraft:reinforced_deepslate",
            "setblock -2 205 6048 minecraft:soul_lantern[hanging=true]",
            "setblock 2 203 6048 minecraft:reinforced_deepslate",
            "setblock 2 204 6048 minecraft:soul_torch",
            "setblock 6 204 6049 minecraft:reinforced_deepslate",
            "setblock 6 204 6048 minecraft:soul_wall_torch[facing=north]",
            "tp @s -0.4 203.05 6039.55 0 2",
        ],
        "phase_3_ancient_lighting_above": [
            "tp @s 4.6 208.1 6041.55 facing 0.25 203.0 6048.5",
        ],
        "phase_3_ancient_lighting_below": [
            "tp @s -5.15 201.65 6043.35 facing 0.25 203.05 6048.5",
        ],
        "phase_3_ancient_lighting_joins": [
            "fill -8 202 6081 2 202 6087 minecraft:reinforced_deepslate",
            "fill -8 203 6087 2 207 6087 minecraft:reinforced_deepslate",
            "fill 3 202 6081 6 202 6087 minecraft:sculk",
            "fill 3 203 6087 6 207 6087 minecraft:sculk",
            "setblock -7 203 6084 minecraft:soul_lantern",
            "setblock -3 203 6084 minecraft:soul_torch",
            "setblock 1 205 6086 minecraft:soul_wall_torch[facing=north]",
            "tp @s 5.5 207.9 6074.75 facing -0.5 202.9 6084.5",
        ],
        "phase_3_ancient_lighting_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 6150",
        ],
        "phase_3_ancient_lighting_use": [
            "fill -14 201 6140 14 209 6159 minecraft:reinforced_deepslate hollow",
            "setblock -9 202 6150 minecraft:reinforced_deepslate",
            "setblock -3 204 6150 minecraft:reinforced_deepslate",
            "setblock 3 202 6150 minecraft:reinforced_deepslate",
            "setblock 9 203 6150 minecraft:reinforced_deepslate",
            "tp @s -8.5 202 6147.35 0 13",
            "gamemode creative @s",
        ],
    }
    for name, commands in phase_3_ancient_lighting.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    hearth_gallery = [
        "fill -13 201 6194 13 201 6250 minecraft:smooth_stone",
        "fill -12 202 6213 12 209 6213 minecraft:polished_deepslate",
        "setblock -9 202 6207 minecraft:soul_soil",
        "setblock -9 203 6207 minecraft:soul_fire",
        "setblock -6 202 6207 minecraft:soul_sand",
        "setblock -6 203 6207 minecraft:soul_fire",
    ]
    for index, facing in enumerate(("north", "east", "south", "west")):
        x = -3 + 4 * index
        hearth_gallery.extend([
            f"setblock {x} 205 6207 minecraft:soul_campfire[facing={facing},lit=true]",
            f"setblock {x} 203 6207 minecraft:soul_campfire[facing={facing},lit=false]",
        ])
    phase_3_soul_hearth = {
        "phase_3_soul_hearth_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 6207",
        ],
        "phase_3_soul_hearth_gallery": [
            *hearth_gallery,
            "tp @s 0 203.4 6196.5 0 5",
        ],
        "phase_3_soul_hearth_below": [
            "tp @s -5.25 201.45 6201.1 facing 0.5 202.2 6207.5",
        ],
        "phase_3_soul_hearth_joins": [
            "fill -7 202 6238 -3 202 6242 minecraft:soul_soil",
            "fill -7 203 6238 -3 203 6242 minecraft:soul_fire",
            "fill 0 202 6238 5 202 6242 minecraft:reinforced_deepslate",
            "fill 0 203 6239 2 203 6240 minecraft:soul_campfire[facing=north,lit=true]",
            "fill 3 203 6239 5 203 6240 minecraft:soul_campfire[facing=west,lit=false]",
            "tp @s 4.8 208.1 6230.65 facing -0.45 202.3 6241",
        ],
        "phase_3_soul_hearth_animation": [
            "fill -5 201 6261 5 201 6272 minecraft:reinforced_deepslate",
            "fill -5 202 6271 5 207 6271 minecraft:reinforced_deepslate",
            "setblock -2 202 6268 minecraft:soul_soil",
            "setblock -2 203 6268 minecraft:soul_fire",
            "setblock 1 202 6268 minecraft:reinforced_deepslate",
            "setblock 1 203 6268 minecraft:soul_campfire[facing=north,lit=true]",
            "tp @s 0 202.95 6264.8 0 8",
        ],
        "phase_3_soul_hearth_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 6310",
        ],
        "phase_3_soul_hearth_use": [
            "fill -13 201 6301 13 209 6320 minecraft:reinforced_deepslate hollow",
            "setblock -8 202 6310 minecraft:soul_soil",
            "setblock -4 202 6310 minecraft:soul_sand",
            "setblock 2 202 6310 minecraft:reinforced_deepslate",
            "tp @s -7.5 202 6307.35 0 13",
            "gamemode creative @s",
        ],
    }
    for name, commands in phase_3_soul_hearth.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    campfire_gallery = [
        "fill -13 201 6494 13 201 6521 minecraft:smooth_stone",
        "fill -12 202 6513 12 209 6513 minecraft:polished_deepslate",
        "setblock -8 202 6507 minecraft:netherrack",
        "setblock -8 203 6507 minecraft:fire",
    ]
    for index, facing in enumerate(("north", "east", "south", "west")):
        x = -3 + 4 * index
        campfire_gallery.extend([
            f"setblock {x} 205 6507 minecraft:campfire[facing={facing},lit=true]",
            f"setblock {x} 203 6507 minecraft:campfire[facing={facing},lit=false]",
        ])
    phase_3_campfire = {
        "phase_3_campfire_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 6507",
        ],
        "phase_3_campfire_gallery": [
            *campfire_gallery,
            "tp @s 0 203.4 6496.5 0 5",
        ],
        "phase_3_campfire_below": [
            "tp @s -5.25 201.45 6501.1 facing 0.5 202.2 6507.5",
        ],
        "phase_3_campfire_joins_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 6681",
        ],
        "phase_3_campfire_joins": [
            "fill -14 201 6670 14 201 6693 minecraft:smooth_stone",
            "fill -7 202 6678 -3 202 6682 minecraft:netherrack",
            "fill -7 203 6678 -3 203 6682 minecraft:fire",
            "fill -7 203 6685 -3 206 6685 minecraft:stripped_oak_wood",
            "fill -7 204 6684 -3 204 6684 minecraft:fire[south=true]",
            "fill 0 202 6678 5 202 6682 minecraft:reinforced_deepslate",
            "fill 0 203 6679 2 203 6680 minecraft:campfire[facing=north,lit=true]",
            "fill 3 203 6679 5 203 6680 minecraft:campfire[facing=west,lit=false]",
            "tp @s 4.8 208.1 6670.65 facing -0.45 202.9 6681",
        ],
        "phase_3_campfire_animation_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 6868",
        ],
        "phase_3_campfire_animation": [
            "fill -5 201 6861 5 201 6872 minecraft:reinforced_deepslate",
            "fill -5 202 6871 5 207 6871 minecraft:reinforced_deepslate",
            "setblock -2 202 6868 minecraft:netherrack",
            "setblock -2 203 6868 minecraft:fire",
            "setblock 1 202 6868 minecraft:reinforced_deepslate",
            "setblock 1 203 6868 minecraft:campfire[facing=north,lit=true]",
            "tp @s 0 202.95 6864.8 0 8",
        ],
        "phase_3_campfire_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 7020",
        ],
        "phase_3_campfire_use": [
            "fill -13 201 7011 13 209 7030 minecraft:reinforced_deepslate hollow",
            "setblock -8 202 7020 minecraft:netherrack",
            "setblock -4 204 7020 minecraft:oak_log",
            "setblock 2 202 7020 minecraft:reinforced_deepslate",
            "tp @s -7.5 202 7017.35 0 13",
            "gamemode creative @s",
        ],
    }
    for name, commands in phase_3_campfire.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_warm_lights = {
        "phase_3_warm_lights_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 7250",
        ],
        "phase_3_warm_lights_gallery": [
            "fill -14 201 7238 14 201 7261 minecraft:smooth_stone",
            "fill -12 202 7256 12 210 7256 minecraft:polished_deepslate",
            "setblock -8 203 7250 minecraft:reinforced_deepslate",
            "setblock -8 204 7250 minecraft:lantern[hanging=false]",
            "setblock -3 209 7250 minecraft:reinforced_deepslate",
            "fill -3 206 7250 -3 208 7250 minecraft:chain[axis=y]",
            "setblock -3 205 7250 minecraft:lantern[hanging=true]",
            "setblock 2 203 7250 minecraft:reinforced_deepslate",
            "setblock 2 204 7250 minecraft:torch",
            "setblock 7 204 7251 minecraft:reinforced_deepslate",
            "setblock 7 204 7250 minecraft:wall_torch[facing=north]",
            "tp @s -0.15 203.8 7238.55 0 0",
        ],
        "phase_3_warm_lights_above": [
            "tp @s 0 208.0 7241.1 0 24",
        ],
        "phase_3_warm_lights_below": [
            "tp @s 0 201.65 7241.1 0 -12",
        ],
        "phase_3_warm_lights_joins": [
            "fill -10 201 7279 10 201 7299 minecraft:smooth_stone",
            "fill -8 202 7296 8 208 7296 minecraft:polished_deepslate",
            "setblock -4 209 7290 minecraft:reinforced_deepslate",
            "fill -4 204 7290 -4 208 7290 minecraft:chain[axis=y]",
            "setblock -4 203 7290 minecraft:lantern[hanging=true]",
            "fill -1 205 7290 4 205 7290 minecraft:chain[axis=x]",
            "fill 6 204 7289 6 204 7294 minecraft:chain[axis=z]",
            "tp @s 0.6 205.8 7279.5 3 13",
        ],
        "phase_3_warm_lights_animation": [
            "tp @s -2.98 201.93 7288.15 12.5 5",
        ],
        "phase_3_warm_lights_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 7380",
        ],
        "phase_3_warm_lights_use": [
            "fill -14 201 7370 14 209 7392 minecraft:reinforced_deepslate hollow",
            "setblock -9 202 7380 minecraft:reinforced_deepslate",
            "setblock -3 204 7380 minecraft:reinforced_deepslate",
            "setblock 3 202 7380 minecraft:reinforced_deepslate",
            "setblock 9 203 7380 minecraft:reinforced_deepslate",
            "setblock 11 202 7380 minecraft:reinforced_deepslate",
            "setblock 10 203 7384 minecraft:reinforced_deepslate",
            "setblock 10 203 7388 minecraft:reinforced_deepslate",
            "tp @s -8.5 202 7377.35 0 13",
            "gamemode creative @s",
        ],
    }
    for name, commands in phase_3_warm_lights.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_candles = {
        "phase_3_candles_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 7520",
        ],
        "phase_3_candles_cake_faces": [
            "fill -10 201 7591 10 201 7609 minecraft:smooth_stone",
            "setblock 0 205 7602 minecraft:glass",
            "setblock 0 206 7602 minecraft:candle_cake[lit=true]",
            "tp @s 0 203.1 7592.9 0 10",
        ],
        "phase_3_candles_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 7660",
        ],
        "phase_3_candles_use": [
            "fill -10 201 7650 10 209 7670 minecraft:reinforced_deepslate hollow",
            "setblock -3 202 7660 minecraft:reinforced_deepslate",
            "setblock 3 202 7660 minecraft:reinforced_deepslate",
            "tp @s -2.5 202 7657.35 0 13",
            "gamemode creative @s",
        ],
    }
    cake_faces = phase_3_candles["phase_3_candles_cake_faces"]
    for bites in range(7):
        x = 3 * (bites - 3)
        cake_faces.insert(-1, f"setblock {x} 202 7600 minecraft:cake[bites={bites}]")

    palettes = (CANDLE_ITEMS[:5], CANDLE_ITEMS[5:9], CANDLE_ITEMS[9:13], CANDLE_ITEMS[13:])
    for group_index, palette in enumerate(palettes):
        z = 7520 + 20 * group_index
        view = [
            f"fill -11 201 {z - 12} 11 201 {z + 5} minecraft:smooth_stone",
            f"fill -11 202 {z + 3} 11 213 {z + 3} minecraft:polished_deepslate",
        ]
        for cluster_size in range(1, 5):
            shelf_y = 201 + 2 * cluster_size
            view.append(f"fill -10 {shelf_y} {z} 10 {shelf_y} {z} minecraft:polished_deepslate_slab[type=top]")
        for column, candle in enumerate(palette):
            x = 4 * column - 2 * (len(palette) - 1)
            for offset, lit in enumerate(("false", "true")):
                view.append(f"setblock {x + offset} 202 {z} minecraft:{candle}_cake[lit={lit}]")
                for count in range(1, 5):
                    view.append(f"setblock {x + offset} {202 + 2 * count} {z} minecraft:{candle}[candles={count},lit={lit}]")
        view.append(f"tp @s 0.5 204.8 {z - 10.6} 0 2")
        phase_3_candles[f"phase_3_candles_palette_{group_index + 1}"] = view
    for name, commands in phase_3_candles.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    pumpkin_gallery = [
        "fill -14 201 7837 14 201 7862 minecraft:smooth_stone",
        "setblock -9 203 7850 minecraft:pumpkin",
        "setblock -9 206 7850 minecraft:pumpkin",
    ]
    for index, direction in enumerate(("north", "east", "south", "west")):
        x = -5 + 4 * index
        pumpkin_gallery.extend([
            f"setblock {x} 203 7850 minecraft:carved_pumpkin[facing={direction}]",
            f"setblock {x} 206 7850 minecraft:jack_o_lantern[facing={direction}]",
        ])
    phase_3_pumpkins = {
        "phase_3_pumpkins_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 7850",
        ],
        "phase_3_pumpkins_gallery": [
            *pumpkin_gallery,
            "tp @s -0.5 203.05 7839.35 0 1",
        ],
        "phase_3_pumpkins_above": [
            "tp @s 0 208.0 7841.0 0 25",
        ],
        "phase_3_pumpkins_below": [
            "tp @s 0 200.85 7840.2 0 -17",
        ],
        "phase_3_pumpkins_back": [
            "tp @s -0.6 203.25 7860.55 180 0",
        ],
        "phase_3_pumpkins_joins": [
            "fill -12 201 7871 12 201 7896 minecraft:smooth_stone",
            "fill -8 202 7888 -4 205 7888 minecraft:carved_pumpkin[facing=north]",
            "fill -3 202 7888 2 205 7888 minecraft:jack_o_lantern[facing=north]",
            "fill 3 202 7888 7 205 7888 minecraft:pumpkin",
            "fill -7 202 7880 -3 202 7884 minecraft:jack_o_lantern[facing=east]",
            "fill -2 202 7880 2 202 7884 minecraft:pumpkin",
            "fill 3 202 7880 7 202 7884 minecraft:carved_pumpkin[facing=south]",
            "tp @s 3.3 206.1 7873.2 12 20",
        ],
        "phase_3_pumpkins_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 7980",
        ],
        "phase_3_pumpkins_use": [
            "fill -14 201 7970 14 209 7991 minecraft:reinforced_deepslate hollow",
            "setblock -8 202 7980 minecraft:reinforced_deepslate",
            "setblock -8 202 7984 minecraft:reinforced_deepslate",
            "setblock -8 203 7980 minecraft:pumpkin",
            "setblock -8 203 7984 minecraft:pumpkin",
            "setblock -3 202 7980 minecraft:crafting_table",
            "setblock 7 202 7980 minecraft:reinforced_deepslate",
            "tp @s -7.5 202 7977.22 0 0",
            "gamemode creative @s",
        ],
    }
    for name, commands in phase_3_pumpkins.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    light_blocks = ("sea_lantern", "ochre_froglight", "verdant_froglight", "pearlescent_froglight")
    light_axes = ("y", "x", "z")
    aquatic_gallery = ["fill -14 201 8137 14 201 8162 minecraft:smooth_stone"]
    aquatic_joins = ["fill -13 201 8171 13 201 8196 minecraft:smooth_stone"]
    aquatic_water = [
        "fill -12 201 8311 12 209 8331 minecraft:reinforced_deepslate hollow",
        "fill -9 202 8318 9 205 8325 minecraft:glass hollow",
        "fill -8 203 8319 8 204 8324 minecraft:water",
    ]
    for column, block in enumerate(light_blocks):
        x = -9 + 6 * column
        start = -10 + 5 * column
        end = start + 4
        for row, axis in enumerate(light_axes):
            state = block if column == 0 else f"{block}[axis={axis}]"
            y = 203 + 2 * row
            floor_z = 8180 + 2 * row
            aquatic_gallery.append(f"setblock {x} {y} 8150 minecraft:{state}")
            wall_y = 202 + 2 * row
            aquatic_joins.extend([
                f"fill {start} 202 {floor_z} {end} 202 {floor_z + 1} minecraft:{state}",
                f"fill {start} {wall_y} 8190 {end} {wall_y + 1} 8190 minecraft:{state}",
            ])
        water_x = -6 + 4 * column
        aquatic_water.append(f"setblock {water_x} 203 8322 minecraft:reinforced_deepslate")
    phase_3_aquatic_lights = {
        "phase_3_aquatic_lights_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 8150",
        ],
        "phase_3_aquatic_lights_gallery": [
            *aquatic_gallery,
            "tp @s 0.45 203.4 8139.2 0 -1",
        ],
        "phase_3_aquatic_lights_above": [
            "tp @s 0 209.1 8140.0 0 24",
        ],
        "phase_3_aquatic_lights_below": [
            "tp @s 0 200.85 8140.2 0 -20",
        ],
        "phase_3_aquatic_lights_back": [
            "tp @s 0 203.5 8160.75 180 0",
        ],
        "phase_3_aquatic_lights_joins": [
            *aquatic_joins,
            "tp @s 3.3 207.2 8172.75 10 22",
        ],
        "phase_3_aquatic_lights_animation": [
            "fill -6 201 8210 6 201 8222 minecraft:reinforced_deepslate",
            "fill -6 202 8216 6 207 8216 minecraft:reinforced_deepslate",
            "setblock 0 204 8215 minecraft:sea_lantern",
            "setblock 1 204 8215 minecraft:sea_lantern",
            "tp @s 0.78 203.22 8211.45 0 5",
        ],
        "phase_3_aquatic_lights_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 8280",
        ],
        "phase_3_aquatic_lights_use": [
            "fill -15 201 8270 15 209 8293 minecraft:reinforced_deepslate hollow",
            "setblock -12 202 8280 minecraft:reinforced_deepslate",
            "setblock -5 202 8280 minecraft:reinforced_deepslate",
            "setblock 3 203 8280 minecraft:reinforced_deepslate",
            "setblock 9 203 8281 minecraft:reinforced_deepslate",
            "tp @s -11.5 202 8277.35 0 13",
            "gamemode creative @s",
        ],
        "phase_3_aquatic_lights_water": [
            *aquatic_water,
            "tp @s 0.5 202 8314.65 0 2",
        ],
    }
    for name, commands in phase_3_aquatic_lights.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    conduit_frame = [
        (x, 205 + y, 8600 + z)
        for x in range(-2, 3) for y in range(-2, 3) for z in range(-2, 3)
        if max(abs(x), abs(y), abs(z)) == 2 and (x == 0 or y == 0 or z == 0)
    ]
    phase_3_beacon_conduit = {
        "phase_3_beacon_conduit_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 220 8480",
        ],
        "phase_3_beacon_conduit_gallery": [
            "fill -10 201 8470 10 201 8490 minecraft:reinforced_deepslate",
            "fill -14 202 8466 14 205 8494 minecraft:air replace minecraft:water",
            "setblock -3 203 8480 minecraft:beacon",
            "setblock 3 203 8480 minecraft:conduit[waterlogged=false]",
            "tp @s 0.4 202.75 8473.65 0 1",
        ],
        "phase_3_beacon_conduit_faces": [
            "tp @s 0.5 206.3 8475.3 0 47",
        ],
        "phase_3_beacon_conduit_beacons": [
            "fill -12 201 8494 12 201 8522 minecraft:smooth_stone",
            "fill -6 202 8509 -4 202 8511 minecraft:iron_block",
            "fill 4 202 8509 6 202 8511 minecraft:iron_block",
            "setblock -5 203 8510 minecraft:beacon",
            "setblock 5 203 8510 minecraft:beacon",
            "setblock 5 206 8510 minecraft:red_stained_glass",
            "setblock 5 213 8510 minecraft:blue_stained_glass",
            "tp @s 0.5 205.1 8495.5 0 -15",
        ],
        "phase_3_beacon_conduit_tank_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 216 8600",
        ],
        "phase_3_beacon_conduit_tank": [
            "fill -8 201 8591 8 209 8609 minecraft:reinforced_deepslate hollow",
            "fill -4 202 8596 4 208 8604 minecraft:glass hollow",
            "fill -3 203 8597 3 207 8603 minecraft:water",
            "setblock 0 205 8600 minecraft:conduit[waterlogged=true]",
            "tp @s 1.3 203.0 8601.68 146 -32",
        ],
        "phase_3_beacon_conduit_partial": [
            f"setblock {x} {y} {z} minecraft:prismarine"
            for x, y, z in conduit_frame if x == 0
        ],
        "phase_3_beacon_conduit_full": [
            f"setblock {x} {y} {z} minecraft:prismarine" for x, y, z in conduit_frame
        ],
        "phase_3_beacon_conduit_clear": [
            f"setblock {x} {y} {z} minecraft:water" for x, y, z in conduit_frame
        ],
    }
    for name, commands in phase_3_beacon_conduit.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_redstone_lighting = {
        "phase_3_redstone_lighting_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 8760",
        ],
        "phase_3_redstone_lighting_gallery": [
            "fill -12 201 8749 12 201 8770 minecraft:smooth_stone",
            "setblock -8 203 8760 minecraft:redstone_lamp",
            "setblock -3 203 8761 minecraft:redstone_block",
            "setblock -3 203 8760 minecraft:redstone_lamp[lit=true]",
            "setblock 3 202 8760 minecraft:smooth_stone",
            "setblock 8 202 8760 minecraft:smooth_stone",
            "setblock 3 203 8760 minecraft:daylight_detector[inverted=false]",
            "setblock 8 203 8760 minecraft:daylight_detector[inverted=true]",
            "setblock 3 206 8760 minecraft:daylight_detector[inverted=false]",
            "setblock 8 206 8760 minecraft:daylight_detector[inverted=true]",
            "tp @s 0.2 203.25 8750.2 0 3",
        ],
        "phase_3_redstone_lighting_above": [
            "tp @s 0 207.7 8750.7 0 27",
        ],
        "phase_3_redstone_lighting_below": [
            "tp @s 0 201.4 8750.75 0 -9",
        ],
        "phase_3_redstone_lighting_joins": [
            "fill -13 201 8781 13 201 8808 minecraft:smooth_stone",
            "fill -10 201 8792 -6 201 8797 minecraft:redstone_block",
            "fill -10 202 8792 -6 202 8797 minecraft:redstone_lamp[lit=true]",
            "fill -5 202 8792 -1 202 8797 minecraft:redstone_lamp[lit=false]",
            "fill 0 202 8792 0 202 8797 minecraft:air",
            "fill 1 202 8792 5 202 8797 minecraft:daylight_detector[inverted=false]",
            "fill 6 202 8792 10 202 8797 minecraft:daylight_detector[inverted=true]",
            "fill -10 202 8802 -1 205 8802 minecraft:redstone_lamp[lit=false]",
            "fill -10 202 8803 -6 205 8803 minecraft:redstone_block",
            "tp @s 3.1 207.2 8782.0 11 25",
        ],
        "phase_3_redstone_lighting_daylight": [
            "fill -10 202 8840 10 202 8856 minecraft:smooth_stone",
            "setblock -5 203 8850 minecraft:daylight_detector[inverted=false]",
            "setblock -4 203 8850 minecraft:redstone_lamp",
            "setblock 4 203 8850 minecraft:daylight_detector[inverted=true]",
            "setblock 5 203 8850 minecraft:redstone_lamp",
            "tp @s 0.3 203.6 8841.1 0 9",
        ],
        "phase_3_redstone_lighting_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0 215 8930",
        ],
        "phase_3_redstone_lighting_use": [
            "fill -10 201 8920 10 209 8940 minecraft:reinforced_deepslate hollow",
            "setblock -4 202 8930 minecraft:stone",
            "setblock -3 202 8930 minecraft:stone",
            "setblock -3 203 8930 minecraft:lever[face=floor,facing=north,powered=false]",
            "tp @s -3.5 202 8927.35 0 13",
            "gamemode creative @s",
        ],
    }
    for name, commands in phase_3_redstone_lighting.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_nether_devices = {
        "phase_3_nether_devices_enter": [
            "gamemode spectator @s",
            "execute in minecraft:the_nether run tp @s 1 215 9060",
        ],
        "phase_3_nether_devices_gallery": [
            "fill -15 198 9047 15 214 9072 minecraft:smooth_stone hollow",
            *[
                f"setblock {x} 203 9060 minecraft:respawn_anchor[charges={charges}]"
                for charges, x in enumerate(range(-7, 6, 3))
            ],
            "setblock 8 203 9060 minecraft:lodestone",
            "tp @s 1 202.05 9051 0 1",
        ],
        "phase_3_nether_devices_above": [
            "tp @s 1 208.2 9052.4 0 38",
        ],
        "phase_3_nether_devices_below": [
            "tp @s 1 199 9052.1 0 -22",
        ],
        "phase_3_nether_devices_joins": [
            "fill -13 200 9074 13 212 9092 minecraft:smooth_stone hollow",
            "fill -8 201 9080 -5 201 9084 minecraft:respawn_anchor[charges=0]",
            "fill -4 201 9080 -1 201 9084 minecraft:respawn_anchor[charges=4]",
            "fill 1 201 9080 8 201 9084 minecraft:lodestone",
            "fill -8 201 9085 -5 204 9085 minecraft:respawn_anchor[charges=0]",
            "fill -4 201 9085 -1 204 9085 minecraft:respawn_anchor[charges=4]",
            "fill 1 201 9085 8 204 9085 minecraft:lodestone",
            "tp @s 0 205 9075 0 25",
        ],
        "phase_3_nether_devices_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:the_nether run tp @s 0 215 9120",
        ],
        "phase_3_nether_devices_use": [
            "fill -8 202 9113 8 208 9127 minecraft:polished_blackstone hollow",
            "setblock -4 203 9120 minecraft:respawn_anchor[charges=0]",
            "setblock 4 203 9120 minecraft:lodestone",
            "tp @s -3.5 203 9117.35 0 21",
            "gamemode creative @s",
        ],
    }
    for name, commands in phase_3_nether_devices.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    def nether_portal_frame(x, y, z, axis, width=2, height=3, lit=False):
        def position(offset, level):
            return f"{x + (offset if axis == 'x' else 0)} {y + level} {z + (offset if axis == 'z' else 0)}"

        blocks = [
            f"fill {position(-1, -1)} {position(width, -1)} minecraft:obsidian",
            f"fill {position(-1, height)} {position(width, height)} minecraft:obsidian",
            f"fill {position(-1, 0)} {position(-1, height - 1)} minecraft:obsidian",
            f"fill {position(width, 0)} {position(width, height - 1)} minecraft:obsidian",
        ]
        if lit:
            blocks.append(f"fill {position(0, 0)} {position(width - 1, height - 1)} minecraft:nether_portal[axis={axis}]")
        return blocks

    phase_3_nether_portals = {
        "phase_3_nether_portals_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 216 9353.5",
        ],
        "phase_3_nether_portals_gallery": [
            "fill -15 200 9340 15 215 9374 minecraft:smooth_stone hollow",
            "fill -10 201 9373 -3 209 9373 minecraft:light_gray_concrete",
            "fill -10 201 9373 -8 209 9373 minecraft:polished_blackstone",
            "fill -5 201 9373 -3 209 9373 minecraft:polished_blackstone",
            *nether_portal_frame(-8, 203, 9358, "x", width=4, height=5, lit=True),
            *nether_portal_frame(7, 203, 9357, "z", width=4, height=5, lit=True),
            "setblock -9 202 9358 minecraft:crying_obsidian",
            "setblock -4 208 9358 minecraft:crying_obsidian",
            "setblock 0 204 9352 minecraft:crying_obsidian",
            "tp @s -6 204 9351.6 0 1",
        ],
        "phase_3_nether_portals_joins": [
            "fill -3 201 9363 4 201 9368 minecraft:crying_obsidian",
            "fill -3 202 9368 4 205 9368 minecraft:crying_obsidian",
            "tp @s 1.5 205.7 9359.3 0 29",
        ],
        "phase_3_nether_portals_nether_enter": [
            "gamemode spectator @s",
            "execute in minecraft:the_nether run tp @s 0.5 100 1250.5",
        ],
        "phase_3_nether_portals_nether_station": [
            "fill -8 86 1243 8 97 1258 minecraft:polished_blackstone hollow",
            *nether_portal_frame(0, 88, 1250, "z", lit=True),
            "setblock 3 87 1250 minecraft:crying_obsidian",
            "tp @s 3.5 88 1250.5 90 0",
        ],
        "phase_3_nether_portals_overworld_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 10000.5",
        ],
        "phase_3_nether_portals_overworld_station": [
            "fill -8 201 9992 8 212 10008 minecraft:smooth_stone hollow",
            "fill -2 202 9995 3 202 9999 minecraft:smooth_stone",
            *nether_portal_frame(0, 203, 10000, "x"),
            "setblock -7 203 9993 minecraft:crying_obsidian",
            "tp @s 0.5 203 9997.35 0 28",
            "gamemode creative @s",
        ],
    }
    for name, commands in phase_3_nether_portals.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    end_frame_ring = (
        [(x, 3, "north") for x in range(-1, 2)]
        + [(x, -1, "south") for x in range(-1, 2)]
        + [(-2, z, "east") for z in range(3)]
        + [(2, z, "west") for z in range(3)]
    )

    phase_3_end_portals = {
        "phase_3_end_portals_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 216 10316.5",
        ],
        "phase_3_end_portals_gallery": [
            "fill -13 201 10301 13 214 10332 minecraft:smooth_stone hollow",
            *[
                f"setblock {x} 204 {z} minecraft:end_portal_frame[eye={eye},facing={facing}]"
                for z, eye in ((10314, "false"), (10318, "true"))
                for x, facing in zip((-6, -3, 0, 3), ("north", "east", "south", "west"))
            ],
            "setblock 8 204 10318 minecraft:end_gateway{Age:240L}",
            "tp @s -1 208.9 10306.4 0 30",
        ],
        "phase_3_end_portals_below": [
            "tp @s -1 202 10307.3 0 -4",
        ],
        "phase_3_end_portals_joins": [
            *[
                f"setblock {x} 204 {z} minecraft:end_portal_frame[eye={str((x + z) % 2 == 0).lower()},facing={facing}]"
                for z in range(10323, 10327)
                for x, facing in zip((-5, -4, -3, -2), ("north", "east", "south", "west"))
            ],
            "tp @s -3 207.2 10320.6 0 49",
        ],
        "phase_3_end_portals_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 216 10401.5",
        ],
        "phase_3_end_portals_use": [
            "fill -8 202 10393 8 213 10410 minecraft:stone_bricks hollow",
            "fill -2 205 10393 2 205 10395 minecraft:smooth_stone",
            *[
                f"setblock {x} 203 {10400 + z} minecraft:end_portal_frame"
                f"[eye={str((x, z) != (0, -1)).lower()},facing={facing}]"
                for x, z, facing in end_frame_ring
            ],
            "tp @s 0.5 203 10396.55 0 16",
            "gamemode creative @s",
        ],
    }
    for name, commands in phase_3_end_portals.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_end_rewards = {
        "phase_3_end_rewards_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 220 10624.5",
        ],
        "phase_3_end_rewards_gallery": [
            "fill -13 201 10608 13 216 10638 minecraft:smooth_stone hollow",
            "kill @e[tag=everforged_end_reward_sample]",
            "setblock -5 203 10621 minecraft:barrier",
            "setblock -5 204 10621 minecraft:dragon_egg",
            'summon minecraft:end_crystal 2.5 204 10624.5 {ShowBottom:1b,Invulnerable:1b,Tags:["everforged_end_reward_sample"]}',
            'summon minecraft:end_crystal -1.5 204.5 10624.5 {ShowBottom:0b,Invulnerable:1b,Tags:["everforged_end_reward_sample"]}',
            'summon minecraft:end_crystal 8.5 204 10629.5 {ShowBottom:1b,Invulnerable:1b,beam_target:[I;8,214,10632],Tags:["everforged_end_reward_sample"]}',
            'summon minecraft:item_display -7.5 205.3 10625.5 {item:{id:"minecraft:end_crystal",count:1},transformation:{translation:[0f,0f,0f],scale:[1.65f,1.65f,1.65f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},Tags:["everforged_end_reward_sample"]}',
            "tp @s 0.5 205 10614.5 0 3",
        ],
        "phase_3_end_rewards_above": [
            "tp @s -2 209 10617.4 6 41",
        ],
        "phase_3_end_rewards_below": [
            "tp @s -3 200.9 10617.9 5 -23",
        ],
        "phase_3_end_rewards_beam": [
            "tp @s 11 206.6 10619.6 16 -13",
        ],
        "phase_3_end_rewards_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:the_end run tp @s 0.5 221 10740.5",
        ],
        "phase_3_end_rewards_use": [
            "fill -22 196 10718 22 203 10762 minecraft:smooth_stone",
            "fill -11 204 10731 11 211 10752 minecraft:air",
            "setblock -5 204 10740 minecraft:dragon_egg",
            "setblock 6 203 10740 minecraft:obsidian",
            "setblock 3 204 10745 minecraft:torch",
            "tp @s -4.5 204 10737.35 0 14",
            "gamemode creative @s",
        ],
    }
    for name, commands in phase_3_end_rewards.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    shulker_colours = (
        "", "white", "light_gray", "gray", "black", "brown", "red", "orange", "yellow",
        "lime", "green", "cyan", "light_blue", "blue", "purple", "magenta", "pink",
    )
    phase_3_end_storage = {
        "phase_3_end_storage_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 217 10954.5",
        ],
        "phase_3_end_storage_gallery": [
            "fill -13 201 10935 13 216 10975 minecraft:smooth_stone hollow",
            "kill @e[tag=everforged_end_storage_shulker]",
            *[
                f"setblock {x} 204 10947 minecraft:ender_chest[facing={facing}]"
                for x, facing in zip((-7, -3, 1, 5), ("north", "east", "south", "west"))
            ],
            "setblock -1 204 10949 minecraft:ender_chest[facing=north]",
            "setblock 0 204 10949 minecraft:ender_chest[facing=north]",
            *[
                f"setblock {2 * (index % 9) - 8} 204 {10956 + 3 * (index // 9)} minecraft:"
                f"{colour + '_' if colour else ''}shulker_box[facing=up]"
                for index, colour in enumerate(shulker_colours)
            ],
            "fill -4 204 10964 0 204 10966 minecraft:cyan_shulker_box[facing=up]",
            *[
                f"setblock {x} 204 10970 minecraft:{colour}_shulker_box[facing={facing}]"
                for x, colour, facing in zip(range(-6, 6, 2), shulker_colours[11:17],
                                             ("down", "north", "east", "south", "west", "up"))
            ],
            'summon minecraft:shulker 9.5 202 10947.5 {NoAI:1b,Silent:1b,Invulnerable:1b,PersistenceRequired:1b,Peek:100b,Rotation:[180f,0f],Tags:["everforged_end_storage_shulker"]}',
            "tp @s -0.5 205 10938.8 0 15",
        ],
        "phase_3_end_storage_palette": [
            "tp @s 0.5 208.1 10947.8 0 34",
        ],
        "phase_3_end_storage_joins": [
            "tp @s -0.3 207.7 10959.8 21 43",
        ],
        "phase_3_end_storage_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 216 11040.5",
        ],
        "phase_3_end_storage_use": [
            "fill -10 202 11029 11 212 11052 minecraft:smooth_stone hollow",
            "setblock -6 203 11040 minecraft:ender_chest[facing=north]",
            "setblock -2 203 11040 minecraft:ender_chest[facing=north]",
            "setblock 3 203 11040 minecraft:cyan_shulker_box[facing=up]",
            "tp @s -5.5 203 11037.3 0 19",
            "gamemode creative @s",
        ],
    }
    for name, commands in phase_3_end_storage.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    def double_chest(x, y, z, chest, facing):
        dx, dz = {"north": (1, 0), "east": (0, 1), "south": (-1, 0), "west": (0, -1)}[facing]
        return [
            f"setblock {x} {y} {z} minecraft:{chest}[facing={facing},type=left]",
            f"setblock {x + dx} {y} {z + dz} minecraft:{chest}[facing={facing},type=right]",
        ]

    chest_facings = tuple(zip((-10, -4, 2, 8), ("north", "east", "south", "west")))
    phase_3_chests = {
        "phase_3_chests_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 217 11262.5",
        ],
        "phase_3_chests_gallery": [
            "fill -15 201 11245 15 215 11283 minecraft:smooth_stone hollow",
            *double_chest(-4, 204, 11252, "chest", "north"),
            *double_chest(2, 204, 11252, "trapped_chest", "north"),
            *[
                f"setblock {x} 204 {z} minecraft:{chest}[facing={facing},type=single]"
                for z, chest in ((11260, "chest"), (11265, "trapped_chest"))
                for x, facing in chest_facings
            ],
            *[
                command
                for z, chest in ((11270, "chest"), (11275, "trapped_chest"))
                for x, facing in chest_facings
                for command in double_chest(x, 204, z, chest, facing)
            ],
            "tp @s 0 206.6 11246.2 0 32",
        ],
        "phase_3_chests_facings": [
            "tp @s 0 210.4 11255.5 0 25",
        ],
        "phase_3_chests_below": [
            "tp @s 0 201 11246.6 0 -14",
        ],
        "phase_3_chests_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 216 11398.5",
        ],
        "phase_3_chests_use": [
            "fill -11 202 11385 11 212 11408 minecraft:smooth_stone hollow",
            "setblock -7 203 11392 minecraft:chest[facing=north,type=single]",
            "setblock 3 203 11392 minecraft:trapped_chest[facing=north,type=single]",
            *double_chest(-8, 203, 11400, "chest", "north"),
            *double_chest(3, 203, 11400, "trapped_chest", "north"),
            *[
                command
                for wire, lamp, z in ((-6, -5, 11392), (-6, -5, 11400), (4, 5, 11392), (2, 1, 11400), (5, 6, 11400))
                for command in (
                    f"setblock {wire} 203 {z} minecraft:redstone_wire",
                    f"setblock {lamp} 203 {z} minecraft:redstone_lamp",
                )
            ],
            "tp @s -6.5 203 11389.25 0 19",
            "gamemode creative @s",
        ],
    }
    for name, commands in phase_3_chests.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_rails = {
        "phase_3_rails_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 216 11760.5",
        ],
        "phase_3_rails_gallery": [
            "fill -13 201 11744 13 216 11778 minecraft:smooth_stone hollow",
            "kill @e[tag=everforged_rail_gallery]",
            "fill -10 202 11752 10 202 11762 minecraft:smooth_stone",
            "fill -9 203 11754 -6 203 11754 minecraft:rail[shape=east_west]",
            "setblock -5 203 11754 minecraft:rail[shape=south_west]",
            "fill -5 203 11755 -5 203 11756 minecraft:rail[shape=north_south]",
            "setblock -5 203 11757 minecraft:rail[shape=north_east]",
            "fill -4 203 11757 8 203 11757 minecraft:rail[shape=east_west]",
            "setblock -4 203 11757 minecraft:powered_rail[shape=east_west]",
            "setblock -2 202 11757 minecraft:redstone_block",
            "setblock -2 203 11757 minecraft:powered_rail[shape=east_west]",
            "setblock 0 203 11757 minecraft:detector_rail[shape=east_west]",
            "setblock 1 203 11757 minecraft:detector_rail[shape=east_west]",
            "setblock 4 203 11757 minecraft:activator_rail[shape=east_west]",
            "setblock 7 202 11757 minecraft:redstone_block",
            "setblock 7 203 11757 minecraft:activator_rail[shape=east_west]",
            "fill -7 203 11761 4 203 11761 minecraft:rail[shape=east_west]",
            "fill 1 203 11761 4 203 11761 minecraft:smooth_stone",
            "setblock 0 203 11761 minecraft:rail[shape=ascending_east]",
            "fill 1 204 11761 4 204 11761 minecraft:rail[shape=east_west]",
            'summon minecraft:minecart -7.5 203.1 11754.5 {Tags:["everforged_rail_gallery"]}',
            'summon minecraft:chest_minecart 1.5 203.1 11757.5 {Tags:["everforged_rail_gallery"]}',
            'summon minecraft:hopper_minecart -3.5 203.1 11761.5 {Tags:["everforged_rail_gallery"]}',
            'summon minecraft:minecart 9.5 205.2 11767.5 {NoGravity:1b,Tags:["everforged_rail_gallery"]}',
            'summon minecraft:item_display 3.5 205 11768.5 {item:{id:"minecraft:minecart",count:1},Tags:["everforged_rail_gallery"]}',
            'summon minecraft:item_display 0.5 205 11768.5 {item:{id:"minecraft:chest_minecart",count:1},Tags:["everforged_rail_gallery"]}',
            'summon minecraft:item_display -2.5 205 11768.5 {item:{id:"minecraft:hopper_minecart",count:1},Tags:["everforged_rail_gallery"]}',
            "tp @s -1 208 11747.6 0 32",
        ],
        "phase_3_rails_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 216 11849.5",
        ],
        "phase_3_rails_use": [
            "fill -14 202 11834 13 213 11864 minecraft:smooth_stone hollow",
            "setblock -11 203 11840 minecraft:smooth_stone",
            "fill -10 203 11840 -4 203 11840 minecraft:powered_rail[shape=east_west]",
            "setblock -3 203 11840 minecraft:powered_rail[shape=ascending_east]",
            "fill -2 203 11840 4 203 11840 minecraft:smooth_stone",
            "fill -2 204 11840 3 204 11840 minecraft:rail[shape=east_west]",
            "setblock 4 204 11840 minecraft:rail[shape=south_west]",
            "fill 4 203 11841 4 203 11846 minecraft:smooth_stone",
            "fill 4 204 11841 4 204 11845 minecraft:rail[shape=north_south]",
            "setblock 4 204 11846 minecraft:smooth_stone",
            "setblock -11 203 11844 minecraft:smooth_stone",
            "fill -10 203 11844 -7 203 11844 minecraft:powered_rail[shape=east_west]",
            "setblock -4 203 11851 minecraft:detector_rail[shape=east_west]",
            "setblock -4 203 11852 minecraft:redstone_wire",
            "setblock -4 203 11853 minecraft:redstone_lamp",
            "setblock 4 203 11857 minecraft:activator_rail[shape=east_west]",
            "tp @s 0.5 207 11835.8 0 22",
        ],
    }
    for name, commands in phase_3_rails.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_utility_carts = {
        "phase_3_utility_carts_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 218 12006.5",
        ],
        "phase_3_utility_carts_gallery": [
            "fill -13 201 11992 13 216 12023 minecraft:smooth_stone hollow",
            "kill @e[tag=everforged_utility_gallery]",
            "fill -9 202 12001 9 202 12012 minecraft:smooth_stone",
            "fill -8 203 12003 8 203 12003 minecraft:rail[shape=east_west]",
            'summon minecraft:furnace_minecart -4.5 203.1 12003.5 {Tags:["everforged_utility_gallery","everforged_utility_idle"]}',
            'summon minecraft:furnace_minecart 0.5 203.1 12003.5 {Fuel:2400s,Tags:["everforged_utility_gallery","everforged_utility_hot"]}',
            'summon minecraft:tnt_minecart 5.5 203.1 12003.5 {Tags:["everforged_utility_gallery","everforged_utility_tnt"]}',
            "setblock -4 206 12009 minecraft:tnt",
            "fill -1 205 12009 1 205 12010 minecraft:tnt",
            "fill -1 206 12011 1 208 12011 minecraft:tnt",
            'summon minecraft:item_display 7.5 205.5 12014.5 {item:{id:"minecraft:furnace_minecart",count:1},Tags:["everforged_utility_gallery"]}',
            'summon minecraft:item_display 5.5 205.5 12014.5 {item:{id:"minecraft:tnt_minecart",count:1},Tags:["everforged_utility_gallery"]}',
            "tp @s 0.5 204.7 11996.65 0 17",
        ],
        "phase_3_utility_carts_furnace_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 216 12043.5",
        ],
        "phase_3_utility_carts_furnace": [
            "fill -14 202 12033 15 213 12053 minecraft:smooth_stone hollow",
            "kill @e[tag=everforged_furnace_test]",
            "fill -9 203 12041 5 203 12041 minecraft:rail[shape=east_west]",
            "fill -9 203 12046 5 203 12046 minecraft:rail[shape=east_west]",
            "setblock 6 203 12041 minecraft:smooth_stone",
            "setblock 6 203 12046 minecraft:smooth_stone",
            'summon minecraft:furnace_minecart -8.5 203.1 12041.5 {Tags:["everforged_furnace_test","everforged_furnace_moving"]}',
            'summon minecraft:furnace_minecart -8.5 203.1 12046.5 {Tags:["everforged_furnace_test","everforged_furnace_control"]}',
            "tp @s -11.4 203 12041.5 -90 25",
            "gamemode creative @s",
        ],
        "phase_3_utility_carts_tnt_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 218 12088.5",
        ],
        "phase_3_utility_carts_tnt": [
            "fill -10 202 12076 10 214 12100 minecraft:obsidian hollow",
            "kill @e[tag=everforged_tnt_test]",
            "setblock -1 203 12087 minecraft:rail[shape=east_west]",
            "setblock 0 203 12087 minecraft:activator_rail[shape=east_west]",
            "setblock 2 203 12087 minecraft:white_wool",
            'summon minecraft:tnt_minecart 0.5 203.1 12087.5 {Tags:["everforged_tnt_test"]}',
            "tp @s -1.1 204.8 12082.4 -16 29",
        ],
    }
    for name, commands in phase_3_utility_carts.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    command_blocks = ("command_block", "chain_command_block", "repeating_command_block")
    command_gallery = [
        "fill -14 202 12236 14 216 12273 minecraft:smooth_stone hollow",
        "kill @e[tag=everforged_command_gallery]",
        "setblock 0 205 12246 minecraft:command_block[facing=north]",
        "setblock 8 203 12248 minecraft:rail[shape=east_west]",
        'summon minecraft:command_block_minecart 8.5 203.1 12248.5 {Tags:["everforged_command_gallery"]}',
        'summon minecraft:item_display 10.5 204.5 12248.5 {item:{id:"minecraft:command_block_minecart",count:1},Tags:["everforged_command_gallery"]}',
    ]
    for block, x in zip(command_blocks, (-6, -1, 4)):
        command_gallery.append(f"fill {x} 204 12253 {x + 2} 206 12253 minecraft:{block}[facing=east]")
        command_gallery.append(f"fill {x} 204 12254 {x + 2} 204 12256 minecraft:{block}[facing=north]")
        command_gallery.append(f"setblock {x + 1} 209 12250 minecraft:{block}[facing=down]")
    facings = ("up", "east", "north", "south", "west", "down")
    for level, block in enumerate(command_blocks):
        for x, facing in zip(range(-10, 11, 4), facings):
            y = 204 + 3 * level
            for z, conditional in ((12262, "false"), (12266, "true")):
                command_gallery.append(f"setblock {x} {y} {z} minecraft:{block}[facing={facing},conditional={conditional}]")
    command_gallery.append("tp @s 0.5 205 12241.8 0 8")
    command_use = [
        "fill -14 202 12324 14 211 12348 minecraft:smooth_stone hollow",
        "kill @e[tag=everforged_command_test]",
        "gamerule commandBlockOutput false",
        "scoreboard objectives add everforged_cmd dummy",
        "setblock -8 203 12331 air",
        "setblock -8 203 12336 air",
        "setblock 0 203 12335 air",
        "setblock 6 202 12335 minecraft:smooth_stone",
        "setblock 6 203 12335 minecraft:activator_rail[shape=east_west]",
    ]
    for name in ("impulse", "chain", "failed", "skipped", "repeat", "cart"):
        command_use.append(f"scoreboard players set #{name} everforged_cmd 0")
    command_use.extend([
        'setblock -7 203 12331 minecraft:command_block[facing=east]{Command:"scoreboard players add #impulse everforged_cmd 1"}',
        'setblock -6 203 12331 minecraft:chain_command_block[facing=east,conditional=true]{auto:1b,Command:"scoreboard players add #chain everforged_cmd 1"}',
        'setblock -7 203 12336 minecraft:command_block[facing=east]{Command:"execute if score #failed everforged_cmd matches 1 run scoreboard players add #failed everforged_cmd 1"}',
        'setblock -6 203 12336 minecraft:chain_command_block[facing=east,conditional=true]{auto:1b,Command:"scoreboard players add #skipped everforged_cmd 1"}',
        'setblock 0 203 12336 minecraft:repeating_command_block[facing=north]{auto:0b,Command:"scoreboard players add #repeat everforged_cmd 1"}',
        'summon minecraft:command_block_minecart 6.5 203.1 12335.5 {Tags:["everforged_command_test"],Command:"scoreboard players add #cart everforged_cmd 1"}',
        "tp @s 0.5 205.2 12328.3 0 20",
    ])
    phase_3_command_controls = {
        "phase_3_command_controls_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 218 12251.5",
        ],
        "phase_3_command_controls_gallery": command_gallery,
        "phase_3_command_controls_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 215 12335.5",
        ],
        "phase_3_command_controls_use": command_use,
    }
    for name, commands in phase_3_command_controls.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    structure_modes = ("save", "load", "corner", "data")
    jigsaw_orientations = (
        "up_east", "north_up", "east_up", "south_up", "west_up", "up_north",
        "down_east", "down_north", "down_south", "down_west", "up_south", "up_west",
    )
    structure_gallery = [
        "fill -14 202 12512 14 216 12559 minecraft:smooth_stone hollow",
        "kill @e[tag=everforged_structure_gallery]",
    ]
    for index, mode in enumerate(structure_modes):
        x = 5 * index - 8
        structure_gallery.extend([
            f"fill {x} 204 12528 {x + 1} 205 12528 minecraft:structure_block[mode={mode}]{{mode:\"{mode.upper()}\"}}",
            f"fill {x} 204 12529 {x + 1} 204 12530 minecraft:structure_block[mode={mode}]{{mode:\"{mode.upper()}\"}}",
            f'setblock {x} 208 12532 minecraft:structure_block[mode={mode}]{{mode:"{mode.upper()}"}}',
        ])
    for index, orientation in enumerate(jigsaw_orientations):
        x = -10 + 4 * (index % 6)
        y = 204 + 3 * (index // 6)
        structure_gallery.append(f"setblock {x} {y} 12542 minecraft:jigsaw[orientation={orientation}]")
    for x in range(-2, 2):
        orientation = "north_up" if x % 2 else "up_east"
        for y in (204, 205):
            structure_gallery.append(f"setblock {x} {y} 12538 minecraft:jigsaw[orientation={orientation}]")
    for x, item in zip((-3, 0, 3), ("structure_block", "structure_void", "jigsaw")):
        structure_gallery.append(
            f'summon minecraft:item_display {x + 0.5} 204.5 12521.5 '
            f'{{item:{{id:"minecraft:{item}",count:1}},Tags:["everforged_structure_gallery"]}}'
        )
    structure_gallery.append("tp @s 0.5 203.4 12516.8 0 7")

    structure_name = 'name:"everforged:showcase_structure"'
    structure_use = [
        "fill -14 202 12610 14 214 12637 minecraft:smooth_stone hollow",
        "setblock -8 203 12616 air",
        "setblock 3 203 12616 air",
        f'setblock -8 203 12617 minecraft:structure_block[mode=save]{{mode:"SAVE",{structure_name},ignoreEntities:1b}}',
        f'setblock -9 203 12617 minecraft:structure_block[mode=corner]{{mode:"CORNER",{structure_name}}}',
        f'setblock -5 205 12620 minecraft:structure_block[mode=corner]{{mode:"CORNER",{structure_name}}}',
        f'setblock 3 203 12617 minecraft:structure_block[mode=load]{{mode:"LOAD",{structure_name},'
        'posX:0,posY:1,posZ:1,sizeX:3,sizeY:1,sizeZ:2,ignoreEntities:1b}',
        'setblock -12 203 12620 minecraft:structure_block[mode=data]{mode:"DATA",metadata:"Everforged showcase"}',
        "setblock -8 204 12618 minecraft:polished_andesite",
        "setblock -7 204 12618 minecraft:emerald_block",
        "setblock -6 204 12618 minecraft:stone_bricks",
        "setblock -8 204 12619 minecraft:orange_wool",
        "setblock -7 204 12619 minecraft:structure_void",
        "setblock -6 204 12619 minecraft:cut_copper",
        "setblock 4 204 12619 minecraft:diamond_block",
        'setblock 8 204 12627 minecraft:jigsaw[orientation=up_north]{name:"everforged:showcase_connector",'
        'target:"minecraft:entrance_cap",pool:"minecraft:trial_chambers/chamber/entrance_cap",final_state:"minecraft:air",joint:"rollable"}',
        "gamemode creative @s",
        "tp @s -7.5 203 12614.5 0 22",
    ]
    phase_3_structure_controls = {
        "phase_3_structure_controls_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 217 12530.5",
        ],
        "phase_3_structure_controls_gallery": structure_gallery,
        "phase_3_structure_controls_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 216 12623.5",
        ],
        "phase_3_structure_controls_use": structure_use,
    }
    for name, commands in phase_3_structure_controls.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    utility_markers_gallery = [
        "fill -13 202 12844 13 216 12870 minecraft:smooth_stone hollow",
        "kill @e[tag=everforged_utility_markers]",
    ]
    for level in range(16):
        x = 3.5 - (level % 4) * 2
        y = 210.15 - (level // 4) * 1.72
        utility_markers_gallery.append(
            f'summon minecraft:item_display {x} {y:.2f} 12860.5 '
            f'{{item:{{id:"minecraft:light",count:1,components:{{"minecraft:block_state":{{level:"{level}"}}}}}},'
            f'Tags:["everforged_utility_markers","everforged_light_{level:02d}"]}}'
        )
    utility_markers_gallery.extend([
        'summon minecraft:item_display -5.5 207.6 12860.5 {item:{id:"minecraft:barrier",count:1},Tags:["everforged_utility_markers"]}',
        'summon minecraft:item_display 6.5 207.6 12860.5 {item:{id:"minecraft:light",count:1},Tags:["everforged_utility_markers"]}',
        "tp @s 0.5 205.6 12853.1 0 0",
    ])
    phase_3_utility_markers = {
        "phase_3_utility_markers_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 217 12856.5",
        ],
        "phase_3_utility_markers_gallery": utility_markers_gallery,
        "phase_3_utility_markers_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 216 12930.5",
        ],
        "phase_3_utility_markers_use": [
            "fill -14 202 12908 14 213 12951 minecraft:smooth_stone hollow",
            "fill -4 203 12929 -4 212 12950 minecraft:smooth_stone",
            "fill 4 203 12929 4 212 12950 minecraft:smooth_stone",
            "fill -13 203 12929 13 212 12929 minecraft:smooth_stone",
            "fill -4 203 12920 4 205 12920 minecraft:barrier",
            "setblock -8 205 12935 minecraft:light[level=0]",
            "setblock 0 205 12935 minecraft:light[level=7]",
            "setblock 8 205 12935 minecraft:light[level=15]",
            "clear @s",
            "gamemode creative @s",
            "item replace entity @s weapon.mainhand with minecraft:barrier",
            "tp @s .5 203 12916.3 0 -8",
        ],
    }
    for name, commands in phase_3_utility_markers.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    redstone_inputs_gallery = [
        "fill -14 202 13040 14 216 13082 minecraft:smooth_stone hollow",
        "kill @e[tag=everforged_redstone_gallery]",
        "fill -7 204 13056 -4 206 13056 minecraft:target",
        "fill -7 204 13057 -4 204 13060 minecraft:target",
        "fill 4 204 13056 7 206 13056 minecraft:redstone_block",
        "fill 4 204 13057 7 204 13060 minecraft:redstone_block",
        "setblock -5 209 13054 minecraft:target",
        "setblock 5 209 13054 minecraft:redstone_block",
        "fill -1 205 13070 0 205 13070 minecraft:smooth_stone",
        "fill 4 208 13071 5 208 13071 minecraft:smooth_stone",
        'summon minecraft:item_display 8.5 205.2 13071.5 {item:{id:"minecraft:lever",count:1},Tags:["everforged_redstone_gallery"]}',
    ]
    for offset, powered in enumerate(("false", "true")):
        for face, x, y in (("floor", -5, 203), ("wall", -1, 205), ("ceiling", 4, 207)):
            redstone_inputs_gallery.append(
                f"setblock {x + offset} {y} 13071 minecraft:lever[face={face},facing=south,powered={powered}]"
            )
    redstone_inputs_gallery.append("tp @s 0.5 205.5 13047.3 0 8")
    phase_3_redstone_inputs = {
        "phase_3_redstone_inputs_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 217 13054.5",
        ],
        "phase_3_redstone_inputs_gallery": redstone_inputs_gallery,
        "phase_3_redstone_inputs_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 216 13140.5",
        ],
        "phase_3_redstone_inputs_use": [
            "fill -14 202 13127 14 214 13158 minecraft:smooth_stone hollow",
            "kill @e[tag=everforged_redstone_arrow]",
            "setblock -7 202 13137 minecraft:redstone_lamp",
            "setblock 0 204 13138 minecraft:redstone_lamp",
            "setblock 7 206 13137 minecraft:redstone_lamp",
            "setblock -7 203 13137 minecraft:lever[face=floor,facing=north]",
            "setblock 0 204 13137 minecraft:lever[face=wall,facing=north]",
            "setblock 7 205 13137 minecraft:lever[face=ceiling,facing=north]",
            "setblock 12 203 13143 air",
            "setblock 11 203 13143 minecraft:redstone_wire",
            "setblock 12 203 13144 minecraft:redstone_lamp",
            "setblock -2 204 13149 minecraft:target",
            "setblock 2 204 13149 minecraft:target",
            "setblock -2 204 13150 minecraft:redstone_lamp",
            "setblock 2 204 13150 minecraft:redstone_lamp",
            "clear @s",
            "gamemode survival @s",
            "tp @s -6.5 203 13134.4 0 24",
        ],
    }
    for name, commands in phase_3_redstone_inputs.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    phase_3_bell_alarms = {
        "phase_3_bell_alarms_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 217 13261.5",
        ],
        "phase_3_bell_alarms_gallery": [
            "fill -14 202 13242 14 216 13283 minecraft:smooth_stone hollow",
            "kill @e[tag=everforged_bell_gallery]",
            "fill -8 204 13260 -4 204 13260 minecraft:smooth_stone",
            "setblock -7 205 13260 minecraft:bell[attachment=floor,facing=north]",
            "setblock -5 205 13260 minecraft:bell[attachment=floor,facing=east]",
            "setblock -2 205 13261 minecraft:smooth_stone",
            "setblock -2 205 13260 minecraft:bell[attachment=single_wall,facing=north]",
            "setblock 1 206 13260 minecraft:smooth_stone",
            "setblock 3 206 13260 minecraft:smooth_stone",
            "setblock 2 206 13260 minecraft:bell[attachment=double_wall,facing=east]",
            "setblock 6 208 13260 minecraft:smooth_stone",
            "setblock 6 207 13260 minecraft:bell[attachment=ceiling,facing=north]",
            'summon minecraft:item_display 9.5 205.6 13260.5 {item:{id:"minecraft:bell",count:1},Tags:["everforged_bell_gallery"]}',
            "setblock -6 203 13270 minecraft:smooth_stone",
            "setblock 6 203 13270 minecraft:smooth_stone",
            "setblock -5 203 13270 minecraft:tripwire_hook[facing=east]",
            "setblock 5 203 13270 minecraft:tripwire_hook[facing=west]",
            "fill -4 203 13270 4 203 13270 minecraft:tripwire",
            "fill -3 203 13275 3 203 13275 minecraft:tripwire",
            "fill 3 203 13276 3 203 13279 minecraft:tripwire",
            "tp @s .5 206 13251.6 0 8",
        ],
        "phase_3_bell_alarms_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s 0.5 216 13340.5",
        ],
        "phase_3_bell_alarms_use": [
            "fill -14 202 13324 14 214 13355 minecraft:smooth_stone hollow",
            "setblock 0 203 13334 minecraft:bell[attachment=floor,facing=north]",
            "setblock -4 203 13345 minecraft:smooth_stone",
            "setblock 4 203 13345 minecraft:smooth_stone",
            "setblock -3 203 13345 minecraft:tripwire_hook[facing=east]",
            "setblock 3 203 13345 minecraft:tripwire_hook[facing=west]",
            "fill -2 203 13345 2 203 13345 minecraft:tripwire",
            "setblock -3 203 13346 minecraft:bell[attachment=floor,facing=north]",
            "setblock 3 203 13346 minecraft:redstone_lamp",
            "clear @s",
            "gamemode survival @s",
            "tp @s 1.4 203 13332 24 27",
        ],
    }
    for name, commands in phase_3_bell_alarms.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    farm_gallery = [
        "fill -14 202 13440 14 217 13487 minecraft:smooth_stone hollow",
        "kill @e[tag=everforged_farm_gallery]",
        "fill -9 204 13451 8 204 13451 minecraft:smooth_stone",
        "fill -8 204 13460 -5 205 13460 minecraft:composter",
        "fill -8 204 13461 -5 204 13463 minecraft:composter[level=7]",
        "fill 4 204 13460 7 206 13460 minecraft:hay_block[axis=y]",
        "fill 4 204 13461 7 204 13463 minecraft:hay_block[axis=x]",
        "setblock 3 209 13456 minecraft:hay_block[axis=z]",
        "setblock -3 209 13456 minecraft:composter",
        "fill -9 203 13475 9 203 13475 minecraft:smooth_stone",
        'summon minecraft:item_display 9.5 205 13475.5 {item:{id:"minecraft:flower_pot",count:1},Tags:["everforged_farm_gallery"]}',
    ]
    for level in range(9):
        farm_gallery.append(f"setblock {2 * level - 8} 205 13451 minecraft:composter[level={level}]")
    pots = ("flower_pot", "potted_poppy", "potted_fern", "potted_oak_sapling",
            "potted_cactus", "potted_flowering_azalea_bush", "potted_brown_mushroom")
    for index, pot in enumerate(pots):
        farm_gallery.append(f"setblock {2 * index - 7} 204 13475 minecraft:{pot}")
    farm_gallery.append("tp @s .5 207.6 13442.6 0 22")
    phase_3_farm_workshop = {
        "phase_3_farm_workshop_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s .5 218 13460.5",
        ],
        "phase_3_farm_workshop_gallery": farm_gallery,
        "phase_3_farm_workshop_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s .5 218 13546.5",
        ],
        "phase_3_farm_workshop_use": [
            "fill -14 202 13520 14 216 13571 minecraft:smooth_stone hollow",
            "kill @e[type=minecraft:item,x=0,y=204,z=13530,distance=..6]",
            "setblock 0 203 13530 minecraft:composter[level=0]",
            "setblock 0 203 13527 minecraft:smooth_stone",
            "setblock -6 203 13542 minecraft:smooth_stone",
            "setblock -6 204 13542 minecraft:flower_pot",
            "fill 5 202 13557 9 202 13564 minecraft:hay_block[axis=y]",
            "scoreboard objectives add everforged_hay dummy",
            "gamerule fallDamage true",
            "gamerule naturalRegeneration false",
            "clear @s",
            "gamemode survival @s",
            "item replace entity @s weapon.mainhand with minecraft:pumpkin_pie 7",
            "tp @s .5 204 13527.4 0 34",
        ],
    }
    for name, commands in phase_3_farm_workshop.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    sticky_gallery = [
        "fill -14 202 13647 14 217 13697 minecraft:smooth_stone hollow",
        "fill -9 204 13669 -7 206 13669 minecraft:honey_block",
        "fill -1 204 13669 1 206 13669 minecraft:slime_block",
        "fill 7 204 13669 9 206 13669 minecraft:honeycomb_block",
        "fill -9 204 13670 -7 204 13672 minecraft:honey_block",
        "fill -1 204 13670 1 204 13672 minecraft:slime_block",
        "fill 7 204 13670 9 204 13672 minecraft:honeycomb_block",
        "setblock -5 209 13664 minecraft:honey_block",
        "setblock 0 209 13664 minecraft:slime_block",
        "setblock 5 209 13664 minecraft:honeycomb_block",
    ]
    for x in (-6, -2, 2, 6):
        sticky_gallery.extend([
            f"setblock {x} 204 13686 minecraft:white_concrete",
            f"setblock {x + 1} 204 13686 minecraft:black_concrete",
            f"setblock {x} 205 13686 minecraft:black_concrete",
            f"setblock {x + 1} 205 13686 minecraft:white_concrete",
        ])
    for x, block in ((-6, "honey_block"), (-2, "slime_block"), (2, "honeycomb_block")):
        sticky_gallery.append(f"fill {x} 204 13684 {x + 1} 205 13684 minecraft:{block}")
    sticky_gallery.append("tp @s .5 206.25 13659.9 0 8")
    phase_3_sticky_blocks = {
        "phase_3_sticky_blocks_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s .5 218 13669.5",
        ],
        "phase_3_sticky_blocks_gallery": sticky_gallery,
        "phase_3_sticky_blocks_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s .5 218 13748.5",
        ],
        "phase_3_sticky_blocks_use": [
            "fill -14 202 13727 14 217 13776 minecraft:smooth_stone hollow",
            "setblock -8 205 13737 air",
            "setblock 2 205 13737 air",
            "setblock -7 205 13737 minecraft:sticky_piston[facing=east]",
            "setblock 3 205 13737 minecraft:sticky_piston[facing=east]",
            "setblock -6 205 13737 minecraft:honey_block",
            "setblock 4 205 13737 minecraft:slime_block",
            "setblock -6 206 13737 minecraft:honeycomb_block",
            "setblock 4 206 13737 minecraft:polished_andesite",
            "setblock -6 205 13738 minecraft:slime_block",
            "setblock 4 205 13738 minecraft:honey_block",
            "fill -9 202 13759 -6 202 13765 minecraft:slime_block",
            "fill -1 203 13759 -1 213 13765 minecraft:smooth_stone",
            "fill 7 203 13759 7 213 13765 minecraft:honey_block",
            "tp @s .5 207 13729 0 21",
        ],
    }
    for name, commands in phase_3_sticky_blocks.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    water_gallery = ["fill -14 202 13900 14 217 13954 minecraft:smooth_stone hollow"]
    water_materials = ("sponge", "wet_sponge", "ice", "packed_ice", "blue_ice")
    for x, material in zip((-12, -7, -2, 3, 8), water_materials):
        water_gallery.extend([
            f"fill {x} 204 13920 {x + 2} 206 13920 minecraft:{material}",
            f"fill {x} 204 13921 {x + 2} 204 13923 minecraft:{material}",
            f"setblock {x + 1} 209 13916 minecraft:{material}",
        ])
    for x, material in zip((-6, -1, 4), water_materials[2:]):
        water_gallery.extend([
            f"setblock {x} 204 13939 minecraft:white_concrete",
            f"setblock {x + 1} 204 13939 minecraft:black_concrete",
            f"setblock {x} 205 13939 minecraft:black_concrete",
            f"setblock {x + 1} 205 13939 minecraft:white_concrete",
            f"fill {x} 204 13937 {x + 1} 205 13937 minecraft:{material}",
        ])
    water_gallery.append("tp @s .5 206.25 13908.1 0 10")
    phase_3_water_utility = {
        "phase_3_water_utility_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s .5 218 13923.5",
        ],
        "phase_3_water_utility_gallery": water_gallery,
        "phase_3_water_utility_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s .5 218 14029.5",
        ],
        "phase_3_water_utility_use": [
            "fill -14 202 14000 14 216 14067 minecraft:smooth_stone hollow",
            "fill -8 203 14008 -2 204 14014 minecraft:smooth_stone",
            "fill -7 204 14009 -3 204 14013 minecraft:water",
            "fill -11 203 14026 -5 203 14033 minecraft:smooth_stone outline",
            "setblock -8 203 14029 minecraft:ice",
            "setblock 0 203 14029 minecraft:packed_ice",
            "setblock 8 203 14029 minecraft:blue_ice",
            "setblock -8 203 14030 minecraft:glowstone",
            "setblock 0 203 14030 minecraft:glowstone",
            "setblock 8 203 14030 minecraft:glowstone",
            "setblock 0 203 14056 minecraft:ice",
            "setblock 0 206 14020 minecraft:smooth_stone",
            "setblock 4 203 14009 minecraft:furnace[facing=north]",
            "clear @s",
            "gamemode survival @s",
            "item replace entity @s weapon.mainhand with minecraft:sponge",
            "tp @s -4.5 205 14008.42 0 67",
        ],
    }
    for name, commands in phase_3_water_utility.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    kelp_gallery = [
        "fill -14 202 14102 14 216 14155 minecraft:smooth_stone hollow",
        "fill -10 202 14108 10 212 14125 minecraft:glass outline",
        "fill -9 203 14109 9 211 14124 minecraft:water",
        "fill -9 203 14109 9 203 14124 minecraft:sand",
        "kill @e[tag=everforged_kelp_gallery]",
        "fill -4 204 14137 4 206 14137 minecraft:dried_kelp_block",
        "fill -4 204 14138 4 204 14141 minecraft:dried_kelp_block",
        "setblock 0 209 14134 minecraft:dried_kelp_block",
        'summon minecraft:item_display -3.5 205.2 14147.5 {item:{id:"minecraft:kelp",count:1},Tags:["everforged_kelp_gallery"]}',
        'summon minecraft:item_display 3.5 205.2 14147.5 {item:{id:"minecraft:dried_kelp",count:1},Tags:["everforged_kelp_gallery"]}',
    ]
    for x, height in zip((-6, -3, 0, 3, 6), (206, 208, 209, 207, 208)):
        kelp_gallery.extend([
            f"setblock {x} {height} 14117 minecraft:kelp[age=25]",
            f"fill {x} 204 14117 {x} {height - 1} 14117 minecraft:kelp_plant",
        ])
    kelp_gallery.append("tp @s .5 206.1 14110.5 0 -4")
    phase_3_kelp = {
        "phase_3_kelp_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s .5 218 14123.5",
        ],
        "phase_3_kelp_gallery": kelp_gallery,
        "phase_3_kelp_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s .5 218 14228.5",
        ],
        "phase_3_kelp_use": [
            "fill -14 202 14205 14 216 14263 minecraft:smooth_stone hollow",
            "fill -7 203 14213 7 210 14224 minecraft:glass outline",
            "fill -6 204 14214 6 209 14223 minecraft:water",
            "fill -6 203 14214 6 203 14223 minecraft:sand",
            "setblock 0 204 14219 minecraft:kelp[age=0]",
            "setblock 7 203 14236 minecraft:furnace[facing=north]",
            "clear @s",
            "gamemode survival @s",
            "effect give @s minecraft:water_breathing 120 0 true",
            "item replace entity @s weapon.mainhand with minecraft:bone_meal",
            "tp @s .5 204 14216.5 0 22",
        ],
    }
    for name, commands in phase_3_kelp.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    aquarium_gallery = [
        "fill -14 202 14300 14 216 14358 minecraft:smooth_stone hollow",
        "fill -10 203 14308 10 211 14324 minecraft:glass outline",
        "fill -9 204 14309 9 210 14323 minecraft:water",
        "fill -9 203 14309 9 203 14323 minecraft:sand",
        "fill -10 203 14328 10 211 14342 minecraft:glass outline",
        "fill -9 204 14329 9 210 14341 minecraft:water",
        "fill -9 203 14329 9 203 14341 minecraft:sand",
        "fill -8 204 14347 8 204 14347 minecraft:smooth_stone",
        "kill @e[tag=everforged_aquarium_gallery]",
        'summon minecraft:item_display -8.5 205.4 14348.5 {item:{id:"minecraft:seagrass",count:1},Tags:["everforged_aquarium_gallery"]}',
        'summon minecraft:item_display 8.5 205.4 14348.5 {item:{id:"minecraft:sea_pickle",count:1},Tags:["everforged_aquarium_gallery"]}',
    ]
    for x in (-6, -2, 2, 6):
        aquarium_gallery.append(f"setblock {x} 204 14317 minecraft:seagrass")
    for x in (-4, 0, 4):
        aquarium_gallery.extend([
            f"setblock {x} 204 14317 minecraft:tall_seagrass[half=lower]",
            f"setblock {x} 205 14317 minecraft:tall_seagrass[half=upper]",
        ])
    for count, x in enumerate((6, 2, -2, -6), start=1):
        aquarium_gallery.extend([
            f"setblock {x} 204 14337 minecraft:sea_pickle[pickles={count},waterlogged=true]",
            f"setblock {x} 205 14347 minecraft:sea_pickle[pickles={count},waterlogged=false]",
        ])
    aquarium_gallery.append("tp @s .5 204.4 14310.9 0 10")
    aquarium_use = [
        "fill -14 202 14402 14 214 14473 minecraft:smooth_stone hollow",
        "fill -7 203 14407 7 211 14423 minecraft:glass outline",
        "fill -6 204 14408 6 210 14422 minecraft:water",
        "fill -6 203 14408 6 203 14422 minecraft:sand",
        "setblock -3 204 14415 minecraft:seagrass",
        "fill 2 203 14414 4 203 14416 minecraft:brain_coral_block",
        "setblock 3 204 14415 minecraft:sea_pickle[pickles=1,waterlogged=true]",
    ]
    for count in range(1, 5):
        z = 14431 + 10 * (count - 1)
        aquarium_use.extend([
            f"fill -8 202 {z - 3} -2 211 {z + 3} minecraft:smooth_stone hollow",
            f"fill 2 202 {z - 3} 8 211 {z + 3} minecraft:smooth_stone hollow",
            f"fill -7 203 {z - 2} -3 208 {z + 2} minecraft:water",
            f"setblock -5 203 {z} minecraft:sea_pickle[pickles={count},waterlogged=true]",
            f"setblock 5 203 {z} minecraft:sea_pickle[pickles={count},waterlogged=false]",
        ])
    aquarium_use.extend([
        "clear @s",
        "gamemode survival @s",
        "effect give @s minecraft:water_breathing 120 0 true",
        "item replace entity @s weapon.mainhand with minecraft:bone_meal 2",
        "tp @s -2.5 204 14412.5 0 22",
    ])
    phase_3_aquarium_plants = {
        "phase_3_aquarium_plants_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s .5 218 14324.5",
        ],
        "phase_3_aquarium_plants_gallery": aquarium_gallery,
        "phase_3_aquarium_plants_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s .5 218 14432.5",
        ],
        "phase_3_aquarium_plants_use": aquarium_use,
    }
    for name, commands in phase_3_aquarium_plants.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    prismarine_gallery = [
        "fill -14 201 14499 14 216 14551 minecraft:smooth_stone hollow",
    ]
    for x, material in zip((-9, 0, 9), ("prismarine", "prismarine_bricks", "dark_prismarine")):
        staircase = "prismarine_brick" if material == "prismarine_bricks" else material
        prismarine_gallery.extend([
            f"fill {x - 3} 203 14508 {x + 3} 203 14514 minecraft:{material}",
            f"fill {x - 3} 204 14515 {x + 3} 209 14515 minecraft:{material}",
            f"setblock {x} 207 14526 minecraft:{material}",
            f"fill {x - 2} 203 14533 {x + 2} 203 14537 minecraft:{material}",
            f"fill {x - 2} 204 14535 {x} 204 14535 minecraft:{staircase}_stairs[facing=south]",
            f"setblock {x + 1} 204 14535 minecraft:{staircase}_stairs[facing=east]",
            f"setblock {x + 2} 204 14535 minecraft:{staircase}_stairs[facing=south,half=top]",
            f"setblock {x - 2} 204 14537 minecraft:{staircase}_slab[type=top]",
            f"setblock {x - 1} 204 14537 minecraft:{staircase}_slab[type=bottom]",
            f"setblock {x} 204 14537 minecraft:{staircase}_slab[type=double]",
        ])
    prismarine_gallery.extend([
        "fill -6 203 14540 6 203 14543 minecraft:prismarine",
        "fill -5 204 14542 5 204 14542 minecraft:prismarine_wall",
        "setblock 0 204 14541 minecraft:prismarine_wall",
        "setblock 0 204 14543 minecraft:prismarine_wall",
        "tp @s .5 205.2 14503.8 0 10",
    ])
    phase_3_prismarine = {
        "phase_3_prismarine_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s .5 218 14522.5",
        ],
        "phase_3_prismarine_gallery": prismarine_gallery,
        "phase_3_prismarine_above": ["tp @s .5 212.7 14519.8 0 45"],
        "phase_3_prismarine_below": ["tp @s .5 201.9 14517.9 0 -25"],
        "phase_3_prismarine_back": ["tp @s .5 205.1 14538.2 180 0"],
        "phase_3_prismarine_shapes": ["tp @s .5 205.3 14547 180 14"],
        "phase_3_prismarine_use_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s .5 218 14563.5",
        ],
        "phase_3_prismarine_use": [
            "fill -10 202 14554 10 213 14575 minecraft:smooth_stone hollow",
            "fill -9 203 14555 9 203 14574 minecraft:prismarine_bricks",
            "fill 1 204 14557 8 210 14571 minecraft:glass outline",
            "fill 2 204 14558 7 209 14570 minecraft:water",
            "fill 2 203 14558 7 203 14570 minecraft:dark_prismarine",
            "setblock -4 204 14566 minecraft:prismarine_brick_slab[type=bottom]",
            "clear @s",
            "gamemode survival @s",
            "effect give @s minecraft:water_breathing 120 0 true",
            "item replace entity @s weapon.mainhand with minecraft:prismarine_brick_slab",
            "tp @s -3.5 204 14562.5 0 16",
        ],
    }
    for name, commands in phase_3_prismarine.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    coral_types = ("tube", "brain", "bubble", "fire", "horn")
    coral_blocks = [
        "fill -16 200 14597 16 216 14641 minecraft:smooth_stone hollow",
        "fill -15 201 14598 15 215 14640 minecraft:water",
    ]
    coral_forms = [
        "fill -16 200 14644 16 214 14688 minecraft:smooth_stone hollow",
        "fill -15 201 14645 15 213 14687 minecraft:water",
        "fill -15 203 14652 15 203 14684 minecraft:smooth_stone",
        "fill -14 204 14675 14 207 14675 minecraft:smooth_stone",
        "setblock 0 205 14682 minecraft:prismarine",
    ]
    coral_drying = [
        "fill -16 202 14696 16 213 14734 minecraft:smooth_stone hollow",
        "fill -15 203 14716 15 212 14732 minecraft:glass outline",
        "fill -14 204 14717 14 211 14731 minecraft:water",
        "fill -14 203 14717 14 203 14731 minecraft:smooth_stone",
        "fill -14 203 14704 14 203 14713 minecraft:smooth_stone",
    ]
    for x, species in zip((-12, -6, 0, 6, 12), coral_types):
        base = f"{species}_coral"
        coral_blocks.extend([
            f"fill {x - 2} 207 14613 {x + 2} 209 14613 minecraft:{base}_block",
            f"fill {x - 2} 203 14613 {x + 2} 205 14613 minecraft:dead_{base}_block",
            f"fill {x - 2} 202 14609 {x + 2} 202 14612 minecraft:{base}_block",
            f"setblock {x - 1} 207 14628 minecraft:{base}_block",
            f"setblock {x + 1} 207 14628 minecraft:dead_{base}_block",
        ])
        for display_x, prefix in ((x - 1, ""), (x + 1, "dead_")):
            coral = f"minecraft:{prefix}{base}"
            coral_forms.extend([
                f"setblock {display_x} 204 14659 {coral}[waterlogged=true]",
                f"setblock {display_x} 204 14666 {coral}_fan[waterlogged=true]",
                f"setblock {display_x} 205 14674 {coral}_wall_fan[facing=north,waterlogged=true]",
            ])
        for z, waterlogged in ((14706, "false"), (14721, "true")):
            coral_drying.extend([
                f"setblock {x} 205 {z + 6} minecraft:smooth_stone",
                f"setblock {x} 204 {z} minecraft:{base}_block",
                f"setblock {x} 204 {z + 2} minecraft:{base}[waterlogged={waterlogged}]",
                f"setblock {x} 204 {z + 4} minecraft:{base}_fan[waterlogged={waterlogged}]",
                f"setblock {x} 205 {z + 5} minecraft:{base}_wall_fan[facing=north,waterlogged={waterlogged}]",
            ])
    for x, z, facing in ((0, 14681, "north"), (1, 14682, "east"),
                         (0, 14683, "south"), (-1, 14682, "west")):
        coral_forms.append(
            f"setblock {x} 205 {z} minecraft:tube_coral_wall_fan[facing={facing},waterlogged=true]"
        )
    coral_blocks.append("tp @s .5 203.1 14598.5 0 0")
    coral_forms.append("tp @s .5 203.4 14646.5 0 4")
    coral_drying.append("tp @s .5 206.8 14698.8 0 23")
    phase_3_coral = {
        "phase_3_coral_enter": [
            "gamemode spectator @s",
            "effect give @s minecraft:night_vision 480 0 true",
            "execute in minecraft:overworld run tp @s .5 218 14617.5",
        ],
        "phase_3_coral_blocks": coral_blocks,
        "phase_3_coral_faces": ["tp @s .5 209.3 14617.2 0 14"],
        "phase_3_coral_undersides": ["tp @s .5 201.6 14638.8 180 -17"],
        "phase_3_coral_forms_enter": ["execute in minecraft:overworld run tp @s .5 218 14667.5"],
        "phase_3_coral_forms": coral_forms,
        "phase_3_coral_floor_fans": ["tp @s .5 207 14655 0 18"],
        "phase_3_coral_wall_fans": ["tp @s .5 205.1 14660.4 0 6"],
        "phase_3_coral_wall_rotations": ["tp @s 4.1 207 14679.1 44 32"],
        "phase_3_coral_drying_enter": ["execute in minecraft:overworld run tp @s .5 218 14714.5"],
        "phase_3_coral_drying": coral_drying,
        "phase_3_coral_water_row": ["tp @s .5 206.8 14717.3 0 29"],
    }
    for name, commands in phase_3_coral.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    mineral_blocks = (
        "iron_block", "gold_block", "diamond_block", "emerald_block", "netherite_block",
        "coal_block", "lapis_block", "raw_iron_block", "raw_gold_block", "raw_copper_block",
    )
    mineral_gallery = [
        "fill -16 201 14749 16 201 14824 minecraft:smooth_stone",
    ]
    for index, block in enumerate(mineral_blocks):
        x = -12 + 6 * (index % 5)
        wall = 14768 if index < 5 else 14796
        y = 205 if index < 5 else 211
        mineral_gallery.extend([
            f"fill {x - 2} 204 {wall} {x + 2} 207 {wall} minecraft:{block}",
            f"fill {x - 2} 203 {wall - 5} {x + 2} 203 {wall - 1} minecraft:{block}",
            f"setblock {x} {y} 14815 minecraft:{block}",
        ])
    phase_3_mineral_storage = {
        "phase_3_mineral_storage_enter": [
            "gamemode spectator @s",
            "execute in minecraft:overworld run tp @s .5 219 14781.5",
        ],
        "phase_3_mineral_storage_gallery": [
            *mineral_gallery,
            "effect give @s minecraft:night_vision 240 0 true",
            "tp @s .5 206.7 14754 0 11",
        ],
        "phase_3_mineral_storage_geology": ["tp @s .5 206.7 14782 0 11"],
        "phase_3_mineral_storage_faces": ["tp @s .5 211.5 14802.5 0 12"],
        "phase_3_mineral_storage_undersides": ["tp @s .5 201.8 14825.5 180 -25"],
        "phase_3_mineral_storage_use_enter": [
            "effect clear @s minecraft:night_vision",
            "execute in minecraft:overworld run tp @s .5 219 14862.5",
        ],
        "phase_3_mineral_storage_use": [
            "fill -10 203 14849 10 203 14873 minecraft:smooth_stone",
            "fill -1 204 14861 1 204 14863 minecraft:iron_block",
            "setblock -1 204 14861 minecraft:gold_block",
            "setblock 1 204 14861 minecraft:diamond_block",
            "setblock -1 204 14863 minecraft:emerald_block",
            "setblock 1 204 14863 minecraft:netherite_block",
            "setblock 0 205 14862 minecraft:beacon",
            "setblock 8 204 14856 minecraft:furnace[facing=north]",
            "item replace block 8 204 14856 container.0 with minecraft:raw_iron",
            "item replace block 8 204 14856 container.1 with minecraft:coal_block",
            "tp @s 4.8 206.3 14855.5 33 14",
        ],
        "phase_3_mineral_storage_raw_base": ["setblock -1 204 14861 minecraft:raw_gold_block"],
        "phase_3_mineral_storage_refined_base": ["setblock -1 204 14861 minecraft:gold_block"],
    }
    for name, commands in phase_3_mineral_storage.items():
        function.with_name(f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")

    for value in (0, 1, 3, 4, 6, 7, 8, 9, 10, 11, 12, 14, 15):
        write_json(output / "data" / "everforged" / "predicate" / f"light_level_{value}.json", {
            "condition": "minecraft:location_check",
            "predicate": {"light": {"light": value}},
        })
    print(output)


if __name__ == "__main__":
    main()
