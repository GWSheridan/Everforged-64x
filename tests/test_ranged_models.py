import json
from collections import Counter
from itertools import product
from pathlib import Path
import unittest

from PIL import Image

from tools.packlib import CANDLE_ITEMS

ASSETS = Path(__file__).resolve().parents[1] / "source/1.21.1/shared/assets/minecraft"
ROOT_MODELS = (
    "bow", "crossbow", "fishing_rod", "carrot_on_a_stick", "warped_fungus_on_a_stick", "brush",
    "breeze_rod", "wind_charge", "mace", "end_crystal",
    "minecart", "chest_minecart", "hopper_minecart", "furnace_minecart", "tnt_minecart",
    "command_block_minecart", "structure_void", "barrier", "lever", "bell", "flower_pot", "kelp", "dried_kelp", "seagrass", "sea_pickle",
    "bolt_armor_trim_smithing_template", "flow_armor_trim_smithing_template", "ominous_bottle",
    "lantern", "torch", "chain", "soul_lantern", "soul_torch", "campfire", "soul_campfire",
    "cake", *CANDLE_ITEMS,
)
SIDES = {"west": (-1, 0), "east": (1, 0), "up": (0, -1), "down": (0, 1)}


def covered_cells(direction, x0, y0, x1, y1):
    columns = range(x0, x1)
    rows = range(y0, y1)
    bounds = {
        "north": (columns, rows), "south": (columns, rows),
        "west": ((x0,), rows), "east": ((x1 - 1,), rows),
        "up": (columns, (y0,)), "down": (columns, (y1 - 1,)),
    }
    return product(*bounds[direction])


class RangedSideFaceTest(unittest.TestCase):
    def test_all_ranged_item_surfaces_are_closed_and_opaque(self):
        for root in ROOT_MODELS:
            base = json.loads((ASSETS / f"models/item/{root}.json").read_bytes())
            states = [f"item/{root}", *(override["model"] for override in base.get("overrides", []))]
            for state in states:
                with self.subTest(state=state):
                    self.check_model(state)

    def test_item_variants_share_closed_case_geometry(self):
        for family in ("compass", "recovery_compass", "clock", "light"):
            with self.subTest(family=family):
                root = f"item/{family}"
                base = json.loads((ASSETS / f"models/{root}.json").read_bytes())
                shell = f"minecraft:item/everforged_{family}_case"
                self.assertEqual(base["parent"], shell)
                self.check_model(root, shell.removeprefix("minecraft:"))
                mask = self.alpha_mask(base)
                states = {override["model"] for override in base["overrides"]}
                for state in states:
                    model = json.loads((ASSETS / f"models/{state}.json").read_bytes())
                    self.assertEqual(model["parent"], shell)
                    self.assertEqual(self.alpha_mask(model), mask)

    def alpha_mask(self, model):
        layer = model["textures"]["layer0"].removeprefix("minecraft:")
        with Image.open(ASSETS / f"textures/{layer}.png") as sprite:
            self.assertEqual(sprite.size, (64, 64))
            return sprite.getchannel("A").tobytes()

    def check_model(self, state, geometry=None):
        model = json.loads((ASSETS / f"models/{state}.json").read_bytes())
        layer = model["textures"]["layer0"].removeprefix("minecraft:")
        with Image.open(ASSETS / f"textures/{layer}.png") as sprite:
            alpha = sprite.getchannel("A")
        width, height = alpha.size
        texels_per_unit = width / 16
        opaque = {(x, y) for x in range(width) for y in range(height) if alpha.getpixel((x, y)) == 255}
        filled = opaque | {
            (x, y) for x in range(1, width - 1) for y in range(1, height - 1)
            if all((x + dx, y + dy) in opaque for dx, dy in SIDES.values())
        }
        expected = Counter((direction, x, y) for x, y in filled for direction in ("north", "south"))
        expected.update((direction, x, y) for x, y in filled
                        for direction, (dx, dy) in SIDES.items() if (x + dx, y + dy) not in filled)

        actual = Counter()
        geometry = json.loads((ASSETS / f"models/{geometry}.json").read_bytes()) if geometry else model
        for element in geometry["elements"]:
            left, bottom, back = element["from"]
            right, top, front = element["to"]
            self.assertEqual((back, front), (7.5, 8.5))
            x0, y0, x1, y1 = (round(value * texels_per_unit) for value in (left, 16 - top, right, 16 - bottom))
            for direction, face in element["faces"].items():
                actual.update((direction, x, y) for x, y in covered_cells(direction, x0, y0, x1, y1))
                self.assertEqual(face["texture"], "#layer0")
                u0, v0, u1, v1 = (int(value * texels_per_unit) for value in face["uv"])
                sampled = product(range(min(u0, u1), max(u0, u1) + 1), range(min(v0, v1), max(v0, v1) + 1))
                for texel in sampled:
                    self.assertIn(texel, opaque, f"{direction} samples a transparent texel")
        self.assertEqual(actual, expected)
