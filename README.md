# Everforged 64x

![Everforged 64x concept illustration](docs/media/everforged-banner.webp)

Everforged is an original 64× Minecraft Java Edition resource pack in development. The first target is 1.21.1, resource pack format 34. The preview covers parts of the terrain, ore, timber, vegetation, masonry and item families. See [Compatibility](docs/compatibility.md) for the tested scope.

## Editions

| Edition | In the current preview | Full-edition direction |
| --- | --- | --- |
| Standard | Original 64× textures, animated magma and a recessed chiseled-brick model | Full base artwork, interface, native animations and selected models |
| PBR | Standard artwork and LabPBR 1.3 maps for magma | Material maps timed to the animations and tested with supported shaders |
| Ultimate | PBR artwork and a weighted stone variant using native blockstates | Connected materials, additional models, creature variants and optional client integrations |

Each archive is self-contained. A preview uses Minecraft's normal resource fallback for the parts of the game still in development.

## Install a development preview

1. Open Minecraft Java Edition 1.21.1.
2. Choose **Options → Resource Packs → Open Pack Folder**.
3. Place one edition ZIP in that folder and enable it in the Resource Packs screen.
4. For a fresh comparison, review the texture under daylight before changing the lighting or enabling shaders.

The normal diffuse artwork is visible with shaders off. For material testing, install a shader loader compatible with your client and select a shader with LabPBR support. Enable its material features, then test each individually. See the [LabPBR material specification](https://shaderlabs.org/wiki/LabPBR_Material_Standard) and [Iris material documentation](https://shaders.properties/current/how-to/pbr_standards/).

## Build from source

Python 3.12 and the pinned Pillow dependency are used by the tooling.

```console
python -m pip install -r requirements.txt
python tools/everforged.py inventory --client path/to/1.21.1.jar
python tools/everforged.py build
python tools/everforged.py status
python tools/everforged.py contact --edition standard
```

The inventory command verifies the installed client JAR against Mojang's published digest. Alternatively, `python tools/everforged.py fetch-client` fetches that exact JAR into the local build directory. The ZIPs and SHA-256 manifest are written to a project-version subdirectory under `build/preview/1.21.1/`. Source layers are version-specific and composed into standalone editions. `build --release` checks for full inventory coverage and current asset approval.

See [the contribution guide](CONTRIBUTING.md) for asset registration and the in-game review room. For bugs, include the edition, archive version, Minecraft and loader versions, steps, and the relevant screenshot or log. Remove credentials and account details from logs.
