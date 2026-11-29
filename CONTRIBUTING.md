# Contributing

Choose a texture or family from the target inventory under `build/inventory/`. Inspect its vanilla layout, metadata and usage locally. Add Everforged artwork and definitions under the appropriate layer in `source/1.21.1/`.

| Layer | Purpose |
| --- | --- |
| `shared` | Base assets installed by every edition |
| `standard` | Standard-only additions when needed |
| `pbr` | Maps and settings installed by PBR and Ultimate |
| `ultimate` | Ultimate-only artwork and definitions |
| `icons` | Edition-specific source for the root pack icon |

Record each asset's provenance, stage and current SHA-256 in `source/1.21.1/asset-records.json`. A stage reflects evidence for the exact bytes in that record. Keep high-resolution generation inputs and rejects in the ignored build area. Client JARs and extracted textures stay local.

```console
python -m unittest discover -s tests
python tools/everforged.py validate
python tools/everforged.py contact --edition standard
python tools/everforged.py status
```

Inspect repeatable surfaces as a tiled field. Compare tintable flora across biomes, alpha assets against bright and dark backgrounds, and each model from all exposed sides. Compare ore against its host rock in the same light. For animated materials, review default and shader-enabled renderers, including a complete loop.

To make the review room, create a disposable Creative world with commands enabled and make the following datapack inside its `datapacks` directory. In that world, run `/reload`, enable the pack if necessary, then run `/function everforged:showcase`.

```console
python tools/showcase.py "path/to/QA World/datapacks/everforged"
```

The functions place the panels at fixed coordinates. Use a disposable world so the structures and test settings are isolated. Run `/function everforged:phase_2` from the first review room to place the Phase 2 masonry and spruce displays. Then run `/function everforged:phase_2_grove` to inspect the plants.
