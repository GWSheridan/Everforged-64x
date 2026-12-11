"""Targeted regressions for frame layout, material alignment and model validation."""

from io import BytesIO
from pathlib import Path
import sys
import unittest

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from packlib import LABPBR, TEXTURES, json_bytes, pixel_hash
from validate import validate_animation, validate_pack, validate_references


def encode(image):
    output = BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()


class AnimationTests(unittest.TestCase):
    def test_flowing_liquid_keeps_double_tile_frames(self):
        self.assertEqual(validate_animation((128, 4096), {"animation": {}}), (128, 128))

    def test_invalid_frame_indices_and_times(self):
        for frame in (2, -1, {"index": 0, "time": 0}, {"index": True}):
            with self.subTest(frame=frame):
                with self.assertRaises(ValueError):
                    validate_animation((64, 128), {"animation": {"frames": [frame]}})


class PackTests(unittest.TestCase):
    def setUp(self):
        self.base = TEXTURES + "block/magma.png"
        self.normal = TEXTURES + "block/magma_n.png"
        self.specular = TEXTURES + "block/magma_s.png"
        icon = Image.new("RGB", (128, 128), "grey")
        icon.putpixel((0, 0), (30, 30, 40))
        diffuse = Image.new("RGB", (64, 128), "black")
        diffuse.putpixel((32, 32), (100, 70, 20))
        self.files = {
            "pack.mcmeta": json_bytes({"pack": {"pack_format": 34}}),
            "pack.png": encode(icon),
            self.base: encode(diffuse),
            self.base + ".mcmeta": json_bytes({"animation": {"frametime": 2}}),
        }
        self.config = {"pack_format": 34, "project_version": "0.1.0-dev", "release_ready": {"standard": False}}
        self.inventory = {
            "textures": {self.base: {
                "target_layout": [64, 64],
                "vanilla_size": [16, 48],
                "alpha": "opaque",
                "animation": {"frametime": 8},
                "metadata_sections": [],
                "pixel_sha256": pixel_hash(Image.new("RGB", (16, 48), "red")),
            }},
            "resources": [self.base, self.base + ".mcmeta"],
        }

    def add_material(self):
        self.files[self.normal] = encode(Image.new("RGBA", (64, 128), (128, 128, 255, 255)))
        self.files[self.specular] = encode(Image.new("RGBA", (64, 128), (80, 10, 25, 0)))
        for path in (self.normal, self.specular):
            self.files[path + ".mcmeta"] = self.files[self.base + ".mcmeta"]
        self.files[LABPBR] = b"format=lab-pbr/1.3\n"

    def errors(self, edition, release=False):
        return validate_pack(self.files, self.config, edition, self.inventory, {}, release)[0]

    def test_preview_succeeds_and_release_rejects_unapproved_assets(self):
        self.assertEqual(self.errors("standard"), [])
        self.assertTrue(any("release approval" in error for error in self.errors("standard", release=True)))

    def test_animated_respawn_anchor_cap_requires_an_opaque_replacement(self):
        anchor = TEXTURES + "block/respawn_anchor_top.png"
        self.config["minecraft_version"] = "1.21.1"
        self.files[anchor] = self.files.pop(self.base)
        self.files[anchor + ".mcmeta"] = self.files.pop(self.base + ".mcmeta")
        native = self.inventory["textures"].pop(self.base)
        self.inventory["textures"][anchor] = {**native, "alpha": "transparency"}
        self.inventory["resources"] = [anchor, anchor + ".mcmeta"]
        self.assertEqual(self.errors("standard"), [])

        replacement = Image.open(BytesIO(self.files[anchor])).convert("RGBA")
        replacement.putpixel((32, 32), (100, 70, 20, 160))
        self.files[anchor] = encode(replacement)
        self.assertTrue(any("translucent replacement pixels" in error for error in self.errors("standard")))

    def test_standard_forbids_materials(self):
        self.add_material()
        self.assertTrue(any("cannot contain PBR" in error for error in self.errors("standard")))

    def test_materials_require_matching_animation(self):
        self.add_material()
        self.assertEqual(self.errors("pbr"), [])
        self.files[self.specular + ".mcmeta"] = json_bytes({"animation": {"frametime": 7}})
        self.assertTrue(any("animation metadata differs" in error for error in self.errors("pbr")))

    def test_missing_blockstate_model_fails(self):
        blockstate = {"variants": {"": [{"model": "everforged:block/missing", "weight": 1}]}}
        with self.assertRaisesRegex(ValueError, "missing models reference"):
            validate_references("assets/minecraft/blockstates/stone.json", blockstate, set(), {})


if __name__ == "__main__":
    unittest.main()
