"""Regression checks for inherited face coverage and opaque pack textures."""

from contextlib import contextmanager
from io import BytesIO
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from audit_faces import audit
from packlib import json_bytes
from validate import FACE_NAMES


@contextmanager
def archive(entries):
    buffer = BytesIO()
    with ZipFile(buffer, "w") as writer:
        for name, data in entries.items():
            writer.writestr(name, data)
    with ZipFile(buffer) as reader:
        yield reader


class SolidFaceAuditTests(unittest.TestCase):
    def audit_block(self, packaged_alpha, height=64, metadata=None):
        block = "assets/minecraft/"
        top = block + "textures/block/example_top.png"
        side = block + "textures/block/example_side.png"
        asset_definitions = {
            block + "blockstates/example.json": json_bytes({
                "variants": {"axis=x": {"model": "block/example", "x": 90},
                             "axis=y": {"model": "block/example"}},
            }),
            block + "models/block/example.json": json_bytes({
                "parent": "block/example_parent",
                "textures": {"surface": "block/example_side", "end": "block/example_top"},
            }),
            block + "models/block/example_parent.json": json_bytes({
                "textures": {"sides": "#surface"},
                "elements": [{
                    "faces": {
                        direction: {"texture": "#end" if direction in ("up", "down") else "#sides"}
                        for direction in FACE_NAMES
                    },
                }],
            }),
            side: self.png(255),
        }
        replacements = {top: self.png(255)}
        if packaged_alpha is not None:
            replacements[side] = self.png(packaged_alpha, height)
        if metadata is not None:
            replacements[side + ".mcmeta"] = json_bytes(metadata)
        with archive(asset_definitions) as vanilla, archive(replacements) as pack:
            return audit(vanilla, pack, ["example"])

    @staticmethod
    def png(alpha, height=64):
        image = Image.new("RGBA", (64, height), (30, 60, 90, 255))
        image.putpixel((0, height - 1), (30, 60, 90, alpha))
        data = BytesIO()
        image.save(data, "PNG")
        return data.getvalue()

    def test_inherited_aliases_cover_all_variant_faces(self):
        self.assertEqual(self.audit_block(255), (2, 1, 2))

    def test_fallback_to_vanilla_fails(self):
        with self.assertRaisesRegex(ValueError, "example_side.png falls back to vanilla"):
            self.audit_block(None)

    def test_one_transparent_pixel_fails(self):
        with self.assertRaisesRegex(ValueError, "example_side.png must cover"):
            self.audit_block(254)

    def test_animated_solid_frames_require_valid_metadata_and_full_opacity(self):
        metadata = {"animation": {"frametime": 10, "interpolate": True}}
        self.assertEqual(self.audit_block(255, 320, metadata), (2, 1, 2))
        with self.assertRaisesRegex(ValueError, "example_side.png must cover"):
            self.audit_block(255, 320)
        with self.assertRaisesRegex(ValueError, "example_side.png must cover"):
            self.audit_block(254, 320, metadata)
        with self.assertRaisesRegex(ValueError, "frame 5 is out of range"):
            self.audit_block(255, 320, {"animation": {"frames": [5]}})

    def test_multipart_can_cover_directions_across_components(self):
        block = "assets/minecraft/"
        cap = {"up", "down"}
        definitions = {
            block + "blockstates/wall_example.json": json_bytes({
                "multipart": [{"apply": {"model": "block/cap"}}, {"apply": {"model": "block/side"}}],
            }),
        }
        for name, directions in (("cap", cap), ("side", FACE_NAMES - cap)):
            definitions[block + f"models/block/{name}.json"] = json_bytes({
                "elements": [{"faces": {
                    direction: {"texture": "block/wall_example"} for direction in directions
                }}],
            })
        replacement = {block + "textures/block/wall_example.png": self.png(255)}
        with archive(definitions) as vanilla, archive(replacement) as pack:
            self.assertEqual(audit(vanilla, pack, ["wall_example"]), (2, 2, 1))

    def test_rotated_mushroom_faces_cover_all_directions(self):
        block = "assets/minecraft/"
        cap_faces = [
            {"model": "block/cap", **rotation}
            for rotation in ({}, {"y": 90}, {"y": 180}, {"y": 270}, {"x": 90}, {"x": 270})
        ]
        choices = cap_faces + [{"model": "block/inside", "x": 90}]
        definitions = {
            block + "blockstates/mushroom_example.json": json_bytes({
                "multipart": [{"apply": choice} for choice in choices],
            }),
        }
        for model in ("cap", "inside"):
            definitions[block + f"models/block/{model}.json"] = json_bytes({
                "elements": [{"faces": {"north": {"texture": f"block/{model}"}}}],
            })
        cap = {block + "textures/block/cap.png": self.png(255)}
        inside = {block + "textures/block/inside.png": self.png(255)}
        with archive(definitions) as vanilla, archive(cap | inside) as pack:
            self.assertEqual(audit(vanilla, pack, ["mushroom_example"]), (7, 2, 2))
        with archive(definitions) as vanilla, archive(cap) as pack:
            with self.assertRaisesRegex(ValueError, r"inside\.png falls back to vanilla \(mushroom_example down\)"):
                audit(vanilla, pack, ["mushroom_example"])


if __name__ == "__main__":
    unittest.main()
