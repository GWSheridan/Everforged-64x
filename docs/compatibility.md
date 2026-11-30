# Compatibility

Minecraft Java Edition 1.21.1 uses resource pack format 34. The archive validator checks this against Mojang's installed client. The port to 26.3 is scheduled after the three 1.21.1 editions complete release testing.

| Environment | Current evidence |
| --- | --- |
| Vanilla 1.21.1, shaders disabled | All three 0.25.0-dev ZIPs loaded. Standard received an in-world Fancy graphics review of the exposed surfaces and joins for brewing stands, cauldrons and enchanting tables. Minecraft rendered all eight bottle arrangements, all eight cauldron fill states and the animated enchanting book. The live scenarios filled and drew water, brewed three awkward potions and enchanted a book. PBR and Ultimate reached GUI atlas initialization. |
| NeoForge, Forge and Fabric | Runtime verification pending |
| Iris and OptiFine | Material rendering verification pending |
| Complementary Reimagined, Complementary Unbound, BSL, Kappa, Nostalgia, Arc and AstraLex | Version-specific shader and feature checks pending |
| Multiplayer | Verification pending |

PBR and Ultimate carry their own diffuse artwork. For compatible PBR loaders, the material declaration is `assets/minecraft/optifine/texture.properties` with LabPBR 1.3. The current maps and synchronized animation are limited to magma. Shader settings and resulting effects depend on the selected shader. [OptiFine texture properties](https://github.com/sp614x/optifine/blob/master/OptiFineDoc/doc/texture.properties)

The release matrix will record loader and shader versions, normal and specular response, emissions, parallax, transparency, weather, dimensions and animated maps. Performance figures require a controlled capture with hardware, resolution, render distance and shader settings recorded.
