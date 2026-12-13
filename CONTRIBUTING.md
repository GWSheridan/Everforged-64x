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

The functions place the panels at fixed coordinates. Use a disposable world so the structures and test settings are isolated. Run `/function everforged:phase_2` from the first review room to place the Phase 2 masonry and spruce displays. Then run `/function everforged:phase_2_grove` to inspect the plants. From that grove, `/function everforged:phase_2_birch` places the birch and masonry gallery. Use `/function everforged:phase_2_birch_grove` and `/function everforged:phase_2_birch_faces` to inspect plant cutouts and elevated block undersides. From the underside view, run `/function everforged:phase_2_canopies` to compare neighboring birch, spruce and oak leaf blocks, then `/function everforged:phase_2_canopy_detail` to inspect each interior.

From the canopy detail platform, run `/function everforged:phase_2_jungle` to place the jungle gallery. Its `phase_2_jungle_garden`, `phase_2_jungle_faces`, `phase_2_jungle_canopy` and `phase_2_jungle_cocoa_detail` functions position the camera for each review. Run `/function everforged:phase_2_continuity` from the cocoa view to place the grass and masonry swatches.

From the continuity review, run `/function everforged:phase_2_acacia` to place the savanna gallery. Use `phase_2_acacia_plants` and `phase_2_acacia_faces` for the planting and underside views, then use `phase_2_acacia_canopy` and `phase_2_acacia_joins` to compare adjoining leaf blocks and building surfaces.

From the savanna joins, run `/function everforged:phase_2_dark_oak` to place the dark forest gallery. Use `phase_2_dark_oak_mushrooms` and `phase_2_dark_oak_faces` to inspect both mushroom sizes and the exposed faces, then use `phase_2_dark_oak_canopy` and `phase_2_dark_oak_joins` to inspect foliage depth and adjoining materials. Use `phase_2_dark_oak_tile_detail` for a close view of the tile joints.

From the deepslate tile detail, run `/function everforged:phase_2_mangrove` to place the mangrove gallery. Use `phase_2_mangrove_grove` for the pool and `phase_2_mangrove_propagules` for all five hanging growth stages and the planted forms. Then use `phase_2_mangrove_faces`, `phase_2_mangrove_canopy`, and `phase_2_mangrove_joins` to inspect exposed faces, inset foliage, and adjoining surfaces.

From the mangrove joins, run `/function everforged:phase_2_cherry` to place the cherry gallery. Use `phase_2_cherry_garden` and `phase_2_cherry_petal_detail` to inspect petal densities and rotations. Use `phase_2_cherry_faces`, `phase_2_cherry_canopy`, and `phase_2_cherry_joins` to check exposed faces, blossom interiors, and adjoining floors and walls.

From the cherry joins, run `/function everforged:phase_2_bamboo` to place the bamboo gallery. Use `phase_2_bamboo_garden` and `phase_2_bamboo_leaf_detail` to inspect shoots and stalk growth. Use `phase_2_bamboo_scaffolding` and `phase_2_bamboo_scaffolding_under` to inspect the deck and braces, then use `phase_2_bamboo_faces` and `phase_2_bamboo_joins` to check exposed faces and adjoining floors and walls.

Run `/function everforged:phase_2_nether_enter` to enter the Nether review area. Once the surrounding chunks load, use `phase_2_nether_gallery` for the paired stem and building panels. Use `phase_2_crimson_forest` and `phase_2_warped_forest` to inspect both forest biomes by shroomlight, then `phase_2_nether_faces` and `phase_2_nether_joins` for the exposed faces and adjoining surfaces.

Run `/function everforged:phase_2_deltas_enter` to reach the second Nether review area. After the chunks load, use `phase_2_nether_masonry` for the full material palette, then `phase_2_basalt_deltas` and `phase_2_soul_sand_valley` to review terrain and glowstone under Nether lighting. Use `phase_2_nether_masonry_faces` for exposed ends and undersides, then `phase_2_blackstone_joins` and `phase_2_fortress_joins` for matching floors and walls.

Run `/function everforged:phase_2_nether_ores_enter` and then `phase_2_nether_ores` to compare the ore deposits against their host rock in the Nether Wastes. Use `phase_2_nether_wart` for all four crop ages and `phase_2_nether_vines` for repeated hanging and climbing segments. Use `phase_2_nether_quartz_faces`, `phase_2_nether_quartz_tops`, and `phase_2_nether_quartz_joins` for exposed faces and the repeated wall and floor panels.

Run `/function everforged:phase_2_end_enter` to enter the End as a spectator while the review chunks load. Run `phase_2_end_city` to build the gate and return to Creative, then use `phase_2_end_chorus` to inspect sideways and upright chorus connections and blossom ages. Use `phase_2_end_faces`, `phase_2_end_tops`, and `phase_2_end_joins` to inspect cut ends and repeated masonry.

Run `/function everforged:phase_2_trial_enter` to load the Trial Chambers review area, then use `phase_2_trial_chambers` to compare all four copper finishes and their waxed variants. Use `phase_2_trial_tuff_faces` and `phase_2_trial_tuff_tops` for carvings and exposed faces, and `phase_2_trial_copper_joins` and `phase_2_trial_cut_copper_joins` for large tiled surfaces. Use `phase_2_trial_grates`, `phase_2_trial_grates_back`, and `phase_2_trial_grates_under` to check openings from both sides and below.

Run `/function everforged:phase_2_copper_joinery_enter` followed by `phase_2_copper_doors` to inspect adjoining door halves and paired hinges. Use `phase_2_copper_doors_open` for all facings, `phase_2_copper_trapdoors` and `phase_2_copper_trapdoors_top` for cutouts, and `phase_2_copper_powered` to set up the redstone samples. For chiseled faces use `phase_2_chiseled_copper` and `phase_2_chiseled_copper_top`.

Run `/function everforged:phase_2_copper_lighting_enter` and then `phase_2_copper_bulbs` for the four-state lighting gallery. Use `phase_2_copper_bulb_light_rooms` to compare the isolated light sources and `phase_2_copper_bulb_latches` for redstone tests. Use `phase_2_copper_bulb_faces` and `phase_2_copper_bulb_tops` for exposed faces. Use `phase_2_lightning_rod_mounts` and `phase_2_lightning_rod_mounts_back` for all six mounting directions. Build the pedestal with `phase_2_lightning_rod_pedestal` before running `phase_2_lightning_strike` in the disposable world.

Run `/function everforged:phase_2_lush_cave_enter`, then `phase_2_lush_cave` for the planted Lush Caves scene. Use `phase_2_lush_azaleas` for planted and potted azaleas and `phase_2_lush_canopies` and `phase_2_lush_canopy_detail` to compare fullness and interior leaves. Use `phase_2_lush_vines` and `phase_2_lush_blossom_under` for ceiling attachments and `phase_2_lush_rooted_joins` for the adjacent rooted dirt faces.

Run `/function everforged:phase_2_dripstone_enter` and then `phase_2_dripstone_cave` to open the cave showcase. Use `phase_2_dripstone_formations` to inspect rising, hanging and merged columns. Build the pool with `phase_2_dripleaf_gallery`, then use `phase_2_dripleaf_tilts` and `phase_2_dripleaf_small` for closer views. Use `phase_2_dripstone_faces`, `phase_2_dripstone_top` and `phase_2_dripstone_joins` for the cube and repeated wall and floor surfaces.

Run `/function everforged:phase_3_workstations_enter`, then `phase_3_workstations` to build the crafting tables and start the fueled furnace. Use `phase_3_furnace_fronts` for the lit and unlit fireboxes, `phase_3_workstation_faces` and `phase_3_workstation_tops` for the six faces, and `phase_3_workstation_joins` for the repeated walls and floors.

Run `/function everforged:phase_3_redstone_enter` and then `phase_3_redstone` to build the observer and wiring gallery. Use `phase_3_observer_outputs` to inspect signal indicators and run `phase_3_observer_trigger` to pulse the six demonstration observers. Use `phase_3_redstone_wire` for powered and unpowered lines and their junctions, and `phase_3_redstone_rise` for vertical dust. Change the block north of the separate observer at `9 202 1864` to trigger a pulse in its output line.

Run `/function everforged:phase_3_furnace_variants_enter`, then `phase_3_furnace_variants` for active and inactive blast furnaces and smokers. Use `phase_3_furnace_variant_faces` and `phase_3_furnace_variant_tops` for exposed faces. Use `phase_3_furnace_variant_joins` to compare the three stacked furnace surfaces and their tiled floors.

Run `/function everforged:phase_3_relay_enter`, then `phase_3_repeaters` to compare the four delay settings and both power states. Use `phase_3_repeater_locks` to activate both side-lock circuits. Use `phase_3_comparators` for compare and subtract, then `phase_3_redstone_torches` for lit and unlit standing and wall torches.

Run `/function everforged:phase_3_machines_enter`, then `phase_3_machine_faces` for the dispenser and dropper facings and `phase_3_machine_undersides` to compare their lower faces. Use `phase_3_machine_delivery` to build the water placement and chest delivery fixtures.

Run `/function everforged:phase_3_pistons_enter`, then `phase_3_pistons` to build the piston stations. Use `phase_3_pistons_extend` and `phase_3_pistons_retract` to compare pushing and pulling. Use `phase_3_piston_vertical` for the vertical mechanisms, `phase_3_piston_faces` for the base orientations, and `phase_3_mechanism_joins` for repeated surfaces.

Run `/function everforged:phase_3_automation_enter`, then `phase_3_hopper_fittings` for the five hopper outlets and `phase_3_hopper_undersides` for the metal underside and pipe. Use `phase_3_hopper_transfer` to feed three barrel routes and `phase_3_hopper_unlock` to start the locked route.

Run `phase_3_crafter_workshop` to prepare the three automatic crafting routes. Let the hopper feed the first crafter before running `phase_3_crafter_pulse`. Run `phase_3_crafter_reset` to remove the input power. Use `phase_3_crafter_faces` and `phase_3_crafter_backs` to inspect different orientations.

Run `/function everforged:phase_3_barrels_enter`, then `phase_3_barrels` for open and closed barrel faces, or `phase_3_barrel_backs` for the undersides. Use `phase_3_automation_joins` to inspect adjoining barrel, crafter and hopper surfaces.

Run `/function everforged:phase_3_workshop_enter`, then `phase_3_workshop` and `phase_3_workshop_tops` to inspect opposite faces. Use `phase_3_grindstone_mounts` and `phase_3_grindstone_undersides` for the three mount types, and `phase_3_stonecutter_facings` and `phase_3_stonecutter_undersides` for the saw and its base. Use `phase_3_workshop_joins` for adjoining smithing and stonecutting surfaces.

Run `/function everforged:phase_3_workshop_use_enter` and `phase_3_workshop_use` to place the three stations for manual recipe testing.

Run `/function everforged:phase_3_guild_enter`, then `phase_3_guild_workstations` and `phase_3_guild_tops` to inspect the loom, cartography table and fletching table from opposite sides. Use `phase_3_loom_gallery` for the four loom orientations and `phase_3_guild_joins` for repeated faces.

Run `/function everforged:phase_3_guild_interfaces_enter` and `phase_3_guild_interfaces` for the loom and cartography stations. Run `/function everforged:phase_3_fletcher_enter` and `phase_3_fletcher` during daytime in the disposable world to watch a villager claim the fletching table.

Run `/function everforged:phase_3_alchemy_enter`, then `phase_3_alchemy_faces` and `phase_3_alchemy_tops` for the brewing stand, cauldron and enchanting table. Use `phase_3_brewing_bottles` for all eight bottle arrangements, `phase_3_cauldron_fills` for the eight fill states, and `phase_3_alchemy_joins` to inspect the repeated rims, sides and worktops.

Run `/function everforged:phase_3_alchemy_use_enter` and `phase_3_alchemy_use` to place the three stations for filling, brewing and enchanting in a disposable world.

Run `/function everforged:phase_3_library_enter`, then `phase_3_library_faces`, `phase_3_library_undersides`, `phase_3_library_facings`, and `phase_3_library_joins` to inspect the bookshelves and lecterns. Run `/function everforged:phase_3_library_use_enter`, then `phase_3_library_use` for book storage, reading, comparator output, and the enchanting setup in a disposable world.

Run `/function everforged:phase_3_music_enter`, then `phase_3_music_faces`, `phase_3_music_undersides`, `phase_3_music_joins`, and `phase_3_music_discs` to inspect the music blocks and record sprites. Run `/function everforged:phase_3_music_use_enter`, then `phase_3_music_use` to set up the tuned note blocks and the jukebox with a comparator in a disposable world.

Run `/function everforged:phase_3_records_enter`, then `phase_3_record_gallery` to see all 19 record sprites and the fragment. Run `/function everforged:phase_3_records_use_enter`, then `phase_3_records_use` to place the collection chest, crafting table and jukebox test circuit in a disposable world.

Run `/function everforged:phase_3_starter_tools_enter`, then `phase_3_starter_tools_gallery` to inspect the wooden and stone tool sets. Run `/function everforged:phase_3_starter_tools_use_enter`, then `phase_3_starter_tools_use` for the inventory chest, crafting table and tool-use targets in a disposable world.

Run `/function everforged:phase_3_iron_tools_enter`, then `phase_3_iron_tools_gallery` to inspect the seven sprites. Run `/function everforged:phase_3_iron_tools_use_enter`, then `phase_3_iron_tools_use` to build the inventory chest, crafting table, tool targets and obsidian frame in a disposable world.

Run `/function everforged:phase_3_gold_diamond_enter`, then `phase_3_gold_diamond_gallery` to inspect both tool sets. Run `/function everforged:phase_3_gold_diamond_use_enter`, then `phase_3_gold_diamond_use` to build the crafting and tool-use fixtures in a disposable world.

Run `/function everforged:phase_3_netherite_enter`, then `phase_3_netherite_gallery` to see the tools and upgrade items. Run `/function everforged:phase_3_netherite_use_enter`, then `phase_3_netherite_use` to build the blast furnace, crafting and smithing fixtures in a disposable world.

Run `/function everforged:phase_3_ranged_enter`, then `phase_3_ranged_gallery` to compare bows, arrows and crossbow loads. Run `/function everforged:phase_3_ranged_use_enter`, then `phase_3_ranged_use` to build the firing range in a disposable world.

Run `/function everforged:phase_3_special_arrows_enter`, then `phase_3_special_arrows_gallery` to compare ordinary, spectral and potion-tipped arrows. The `phase_3_special_arrows_use_enter` and `phase_3_special_arrows_use` functions set up two target lanes and two mob effect trials in a disposable world.

Run `/function everforged:phase_3_fishing_enter`, then `phase_3_fishing_gallery` to see the rod and riding lures. The `phase_3_fishing_use_enter` and `phase_3_fishing_use` functions build the pond and riding lanes in a disposable world.

Run `/function everforged:phase_3_navigation_enter`, then `phase_3_navigation_gallery` to compare the compass, recovery compass and clock. The `phase_3_navigation_use_enter` and `phase_3_navigation_use` functions build a lodestone station in a disposable world.

Run `/function everforged:phase_3_geode_enter`, then `phase_3_geode_gallery` to compare the amethyst tiles, buds, cluster and spyglass. The `phase_3_geode_use_enter` and `phase_3_geode_use` functions build the harvesting, crafting and zoom fixtures in a disposable world.

Run `/function everforged:phase_3_archaeology_enter`, then `phase_3_archaeology_gallery` for the excavation stages and pottery. The `phase_3_archaeology_use_enter` and `phase_3_archaeology_use` functions set up a brush crafting table and two seeded excavation blocks in a disposable world.

Run `/function everforged:phase_3_pottery_enter`, then `phase_3_pottery_gallery` to compare plain and patterned pots. Use `phase_3_pottery_use_enter` and `phase_3_pottery_use` for the crafting and placement area, or `phase_3_crystal_growth` for the isolated budding amethyst fixture.

Run `/function everforged:phase_3_trail_ruins_enter`, then `phase_3_trail_ruins_gallery` to compare all seven Trail Ruins sherds and their pot motifs. The `phase_3_trail_ruins_use_enter` and `phase_3_trail_ruins_use` functions set up seven seeded vanilla loot-table digs and a crafting table.

Run `/function everforged:phase_3_desert_pottery_enter`, then `phase_3_desert_pottery_gallery` to compare the six desert sherds and pots. The `phase_3_desert_pottery_use_enter` and `phase_3_desert_pottery_use` functions set up Survival digs with the native desert pyramid and desert well loot tables.

Run `/function everforged:phase_3_ocean_pottery_enter`, then `phase_3_ocean_pottery_gallery` to compare the seven ocean ruins sherds and pots. The `phase_3_ocean_pottery_use_enter` and `phase_3_ocean_pottery_use` functions set up seeded digs in suspicious sand and gravel with the corresponding warm and cold ocean ruins loot tables.

Run `/function everforged:phase_3_trial_relics_enter`, then `phase_3_trial_relics_gallery` to compare the three Trial Chambers sherds and their pots. The `phase_3_trial_relics_use` function places the native pot templates and both vault variants for gameplay checks. Set Survival mode before checking pot drops and key consumption.

Run `/function everforged:phase_3_vaults_enter`, then `/tick freeze` and `/function everforged:phase_3_vaults_gallery` to hold both vault variants in all four states. Use `phase_3_vaults_top`, `phase_3_vaults_under` and `phase_3_vaults_joins` to inspect covers, bases and touching blocks. Run `/tick unfreeze` to resume normal ticks before opening vaults in `phase_3_trial_relics_use`.

Run `/function everforged:phase_3_trial_spawners_enter`, then `/tick freeze` and `/function everforged:phase_3_trial_spawners_gallery` to compare all six states for regular and ominous trial spawners. The `phase_3_trial_spawners_top`, `phase_3_trial_spawners_under` and `phase_3_trial_spawners_joins` functions show the covers, grilles and touching blocks. Run `/tick unfreeze`, then `phase_3_trial_spawners_use_enter` and `phase_3_trial_spawners_use` to set up two one-mob trials on Normal difficulty at X −18 and 18, Z 5384. Switch to Survival to activate the first, and enter the second with Bad Omen to test its conversion.

Run `/function everforged:phase_3_trial_rewards_enter`, then `phase_3_trial_rewards_gallery` to see the Breeze Rod, Wind Charge, Heavy Core and Mace. Use `phase_3_trial_rewards_core_above` and `phase_3_trial_rewards_core_below` to inspect the core faces. The `phase_3_trial_rewards_use_enter` and `phase_3_trial_rewards_use` functions set up the recipe, wind switch and smash tests in the QA world.

Run `/function everforged:phase_3_trial_trims_enter`, then `phase_3_trial_trims_gallery` to compare Bolt and Flow on complete armor sets. Run `phase_3_trial_trims_rotate` to turn the stands a quarter turn. The `phase_3_trial_trims_use_enter` and `phase_3_trial_trims_use` functions set up the smithing table and a trial spawner for checking the Ominous Bottle in Survival.

Run `/function everforged:phase_3_sculk_enter`, then `/tick freeze` and `phase_3_sculk_gallery` to compare both sensor types and shrieker interiors. Use `phase_3_sculk_above`, `phase_3_sculk_below` and `phase_3_sculk_joins` to inspect the faces. Run `/tick unfreeze` before `phase_3_sculk_use_enter` and `phase_3_sculk_use`. The first lever drives the ordinary sensor, the second tests both frequencies at the calibrated sensor, and the placed shrieker at the far end responds when stepped on in Survival.

Run `/function everforged:phase_3_sculk_growth_enter`, then `/tick freeze` and `phase_3_sculk_growth_gallery` to compare catalyst states and vein orientations. Use `phase_3_sculk_growth_below` and `phase_3_sculk_growth_joins` to inspect undersides, repeated sculk and veins across floor and wall corners. Run `/tick unfreeze` before `phase_3_sculk_growth_use_enter` and `phase_3_sculk_growth_use`. In the QA world on Normal difficulty, defeat the two test blazes in Survival to feed the catalyst and watch it spread over stone and deepslate.

Run `/function everforged:phase_3_ancient_lighting_enter`, then `phase_3_ancient_lighting_gallery` to review reinforced deepslate and soul lights. Use `phase_3_ancient_lighting_above`, `phase_3_ancient_lighting_below` and `phase_3_ancient_lighting_joins` for the other faces and repeated blocks. The `phase_3_ancient_lighting_use_enter` and `phase_3_ancient_lighting_use` functions set up a dark room for placing the lanterns and torches and measuring their light.

Run `/function everforged:phase_3_soul_hearth_enter`, then `phase_3_soul_hearth_gallery` to compare standalone soul fire and all four campfire orientations. Use `phase_3_soul_hearth_below`, `phase_3_soul_hearth_joins` and `phase_3_soul_hearth_animation` to see the log undersides, adjacent flame bases and flame loops. The `phase_3_soul_hearth_use_enter` and `phase_3_soul_hearth_use` functions set up a sealed QA room for ignition, extinguishing and campfire cooking.

Run `/function everforged:phase_3_campfire_enter`, then `phase_3_campfire_gallery` to see all four campfire directions in both states. Use `phase_3_campfire_below` to see the lower faces. Run `phase_3_campfire_joins_enter` before `phase_3_campfire_joins`, and `phase_3_campfire_animation_enter` before `phase_3_campfire_animation`, to load the areas for the adjoining flames and close-up animation. The `phase_3_campfire_use_enter` and `phase_3_campfire_use` functions set up a sealed room for igniting regular fire, placing and relighting a campfire, and cooking.

Run `/function everforged:phase_3_warm_lights_enter`, then `phase_3_warm_lights_gallery` to see both lantern and torch mounts. Use `phase_3_warm_lights_above` and `phase_3_warm_lights_below` to see the caps and undersides. Use `phase_3_warm_lights_joins` to compare vertical and horizontal chains, then `phase_3_warm_lights_animation` for a close-up of the lantern loop. The `phase_3_warm_lights_use_enter` and `phase_3_warm_lights_use` functions set up a dark room for placing the lights and chains.

Run `/function everforged:phase_3_candles_enter` to load the candle gallery. Use `phase_3_candles_palette_1` through `phase_3_candles_palette_4` to compare every colour in lit and unlit pairs, from candle cakes through four-candle clusters. Use `phase_3_candles_cake_faces` to see the cake undersides and bite stages. The `phase_3_candles_use_enter` and `phase_3_candles_use` functions set up a dark room for stacking and lighting candles and adding them to cakes.

Run `/function everforged:phase_3_pumpkins_enter`, then `phase_3_pumpkins_gallery` to compare plain pumpkins, carved pumpkins and jack-o'-lanterns in all four directions. Use `phase_3_pumpkins_above`, `phase_3_pumpkins_below` and `phase_3_pumpkins_back` to inspect the remaining faces. Use `phase_3_pumpkins_joins` for adjoining floor and wall blocks. The `phase_3_pumpkins_use_enter` and `phase_3_pumpkins_use` functions set up a dark room for carving pumpkins, crafting jack-o'-lanterns and checking their light.

Run `/function everforged:phase_3_aquatic_lights_enter`, then `phase_3_aquatic_lights_gallery` to compare sea lanterns and all three axes of each froglight. Use `phase_3_aquatic_lights_above`, `phase_3_aquatic_lights_below`, and `phase_3_aquatic_lights_back` to inspect the remaining faces, then `phase_3_aquatic_lights_joins` and `phase_3_aquatic_lights_animation` to see adjoining blocks and the sea lantern glow loop. The `phase_3_aquatic_lights_use_enter`, `phase_3_aquatic_lights_use` and `phase_3_aquatic_lights_water` functions set up dry and submerged lighting tests.

Run `/function everforged:phase_3_beacon_conduit_enter`, then `phase_3_beacon_conduit_gallery` to inspect the inactive beacon and conduit. Use `phase_3_beacon_conduit_faces` for exposed caps and `phase_3_beacon_conduit_beacons` for working clear and stained beam fixtures. The `phase_3_beacon_conduit_tank_enter` and `phase_3_beacon_conduit_tank` functions set up the underwater test. Use `phase_3_beacon_conduit_partial` for a 16-block frame, `phase_3_beacon_conduit_full` for a 42-block frame, and `phase_3_beacon_conduit_clear` to remove the frame.

Run `/function everforged:phase_3_redstone_lighting_enter`, then `phase_3_redstone_lighting_gallery` to compare both lamp and detector states. Use `phase_3_redstone_lighting_above` and `phase_3_redstone_lighting_below` for the exposed faces, then `phase_3_redstone_lighting_joins` for adjoining materials. Run `phase_3_redstone_lighting_daylight` and change the time to compare the day and inverted circuits. The `phase_3_redstone_lighting_use_enter` and `phase_3_redstone_lighting_use` functions set up a dark room for testing light with a lever.

Run `/function everforged:phase_3_nether_devices_enter`, then `phase_3_nether_devices_gallery` to see all five anchor charge states and the lodestone. Use `phase_3_nether_devices_above`, `phase_3_nether_devices_below` and `phase_3_nether_devices_joins` for the remaining faces and adjoining blocks. The `phase_3_nether_devices_use_enter` and `phase_3_nether_devices_use` functions set up a Nether room for charging the anchor and binding a compass. Use a copy of the QA world to check respawning. Enable Night Vision to inspect the uncharged surfaces.

In a copy of the QA world, run `/function everforged:phase_3_nether_portals_enter`, then `phase_3_nether_portals_gallery` to inspect the portal on both axes and the crying obsidian sample. Run `phase_3_nether_portals_joins` for the repeated solid block faces. To test travel, run `phase_3_nether_portals_nether_enter` and `phase_3_nether_portals_nether_station` first. Then run `phase_3_nether_portals_overworld_enter` and `phase_3_nether_portals_overworld_station`, light the frame and enter it in Survival.

Run `/function everforged:phase_3_end_portals_enter`, then `phase_3_end_portals_gallery` to see the eight frame states and the End gateway. Use `phase_3_end_portals_below` for the undersides and `phase_3_end_portals_joins` for adjoining frames. In a copy of the QA world, run `phase_3_end_portals_use_enter` and `phase_3_end_portals_use`, then insert an Eye of Ender in the remaining socket and enter the portal in Survival.

Run `/function everforged:phase_3_end_rewards_enter`, then `phase_3_end_rewards_gallery` to compare the Dragon Egg, both End crystal base states and the item. Use `phase_3_end_rewards_above`, `phase_3_end_rewards_below` and `phase_3_end_rewards_beam` for the exposed faces and beam. In a copy of the QA world, run `phase_3_end_rewards_use_enter` and `phase_3_end_rewards_use` to test egg relocation, torch recovery and crystal placement on obsidian in the End.

Run `/function everforged:phase_3_end_storage_enter`, then `phase_3_end_storage_gallery` to see the Ender Chests, all shulker box colours and the living shulker. Use `phase_3_end_storage_palette` and `phase_3_end_storage_joins` for the full palette and adjoining shells. In a copy of the QA world, run `phase_3_end_storage_use_enter` and `phase_3_end_storage_use` to test shared Ender Chest contents and verify that a mined and replaced shulker box retains its items in Survival.

Run `/function everforged:phase_3_chests_enter`, then `phase_3_chests_gallery` to compare both chest families and inspect the double joins. Use `phase_3_chests_facings` and `phase_3_chests_below` for the rotated models and undersides. In a copy of the QA world, run `phase_3_chests_use_enter` and `phase_3_chests_use` to open and close the single and double chests in Survival and compare the adjacent dust and lamps.

Run `/function everforged:phase_3_rails_enter`, then `phase_3_rails_gallery` to compare straight and curved joins, the slope, all three redstone rail states and the cart art. In a copy of the QA world, `phase_3_rails_use_enter` and `phase_3_rails_use` build the powered route, the unpowered control, the detector lamp and the activator pickup bay.

Run `/function everforged:phase_3_utility_carts_enter`, then `phase_3_utility_carts_gallery` to inspect both furnace states, TNT faces and the cart items. In a copy of the QA world, use `phase_3_utility_carts_furnace_enter` and `phase_3_utility_carts_furnace` for the fuelled and control lanes. The `phase_3_utility_carts_tnt_enter` and `phase_3_utility_carts_tnt` functions set up the enclosed activator-rail test.

Run `/function everforged:phase_3_command_controls_enter`, then `phase_3_command_controls_gallery` to inspect the animated lamps, conditional chevrons, joins and command block minecart. In a copy of the QA world, run `phase_3_command_controls_use_enter` and `phase_3_command_controls_use`. Power the impulse and repeating blocks and the activator rail, then check the `everforged_cmd` scoreboard.

Run `/function everforged:phase_3_structure_controls_enter`, then `phase_3_structure_controls_gallery` to see the four structure modes, jigsaw orientations and inventory models. In a copy of the QA world, run `phase_3_structure_controls_use_enter` and `phase_3_structure_controls_use`. Use **Detect** in the Save block, then power Save and Load in order to compare the copied blocks and the retained diamond block. Set the jigsaw to one level, turn **Keep Jigsaws** off, then use **Generate** to place a trial chamber panel.

Run `/function everforged:phase_3_utility_markers_enter`, then `phase_3_utility_markers_gallery` to see every Light level beside the barrier item. In a copy of the QA world, run `phase_3_utility_markers_use_enter` and `phase_3_utility_markers_use`. Hold a barrier in Creative to see the wall markers. The sealed rooms contain Light blocks at levels 0, 7 and 15. Hold a Light item and use one of those blocks to change its level.

Run `/function everforged:phase_3_redstone_inputs_enter`, then `phase_3_redstone_inputs_gallery` to view the target and redstone block joins and all six lever poses. In a copy of the QA world, run `phase_3_redstone_inputs_use_enter` and `phase_3_redstone_inputs_use`. Switch the levers in Survival, place a redstone block next to the dust, and compare centre and edge hits on the targets.

Run `/function everforged:phase_3_bell_alarms_enter`, then `phase_3_bell_alarms_gallery` to see all four bell mounts, the item and the wire joins. In a copy of the QA world, run `phase_3_bell_alarms_use_enter` and `phase_3_bell_alarms_use`. Use the first floor bell by hand, then cross the wire to ring the second bell and switch on the lamp.

Run `/function everforged:phase_3_farm_workshop_enter`, then `phase_3_farm_workshop_gallery` to see the composter levels, hay faces and flower pot variants. In a copy of the QA world, run `phase_3_farm_workshop_use_enter` and `phase_3_farm_workshop_use`. Fill the composter with the supplied pies, then wait for it to mature and harvest the bone meal. Plant and remove a flower, and compare equal-height landings on stone and hay.

Run `/function everforged:phase_3_sticky_blocks_enter`, then `phase_3_sticky_blocks_gallery` to see all faces, joins and the checkerboard behind the translucent blocks. In a copy of the QA world, run `phase_3_sticky_blocks_use_enter` and `phase_3_sticky_blocks_use`. Power both pistons at the back to compare the cargo and the adjacent gel. The slime pad, stone wall and honey wall are in the far end of the room.

Run `/function everforged:phase_3_water_utility_enter`, then `phase_3_water_utility_gallery` to see the dry and wet sponge joins, all three kinds of ice and the contrast backdrop. In a copy of the QA world, run `phase_3_water_utility_use_enter` and `phase_3_water_utility_use`. Place a sponge against the bottom of the tank, dry a wet sponge in the furnace, and compare the three glowstone samples with the shaded ice.

Run `/function everforged:phase_3_kelp_enter`, then `phase_3_kelp_gallery` to inspect the underwater animation, bale joins and items. In a copy of the QA world, run `phase_3_kelp_use_enter` and `phase_3_kelp_use`. Apply bone meal to the underwater tip. Use a dried kelp block as furnace fuel to smelt a fresh kelp item.

Run `/function everforged:phase_3_aquarium_plants_enter`, then `phase_3_aquarium_plants_gallery` to see both grass heights and all four dry and wet pickle counts. In a copy of the QA world, run `phase_3_aquarium_plants_use_enter` and `phase_3_aquarium_plants_use`. Apply bone meal to the short grass and the single pickle on live coral. The separate sealed rooms contain matching dry and waterlogged pickle counts for light measurements.

Run `/function everforged:phase_3_prismarine_enter`, then `phase_3_prismarine_gallery` to compare tiled walls and floors. Use `phase_3_prismarine_above`, `phase_3_prismarine_below` and `phase_3_prismarine_back` for the exposed faces and `phase_3_prismarine_shapes` for the stairs, slabs and wall. Use `phase_3_prismarine_use_enter` and `phase_3_prismarine_use` in a copy of the QA world. Merge the dry brick slab and place dark prismarine stairs in the tank to check waterlogging.

Run `/function everforged:phase_3_coral_enter`, then `phase_3_coral_blocks` to see all five live and dead blocks in tiled panels. Use `phase_3_coral_faces` and `phase_3_coral_undersides` to see the exposed sides. Run `phase_3_coral_forms_enter`, then `phase_3_coral_forms` to see the plants, and use `phase_3_coral_floor_fans`, `phase_3_coral_wall_fans` and `phase_3_coral_wall_rotations` for the fans. In a copy of the QA world, run `phase_3_coral_drying_enter`, `/tick freeze`, and `phase_3_coral_drying`. Use `/tick unfreeze` to watch the dry samples change, then run `phase_3_coral_water_row` to compare the living underwater samples.

Run `/function everforged:phase_3_mineral_storage_enter`, then `phase_3_mineral_storage_gallery` to inspect tiled refined blocks. Use `phase_3_mineral_storage_geology` for coal, lapis and raw metals, and `phase_3_mineral_storage_faces` and `phase_3_mineral_storage_undersides` to inspect the exposed cubes. In a copy of the QA world, run `phase_3_mineral_storage_use_enter` and `phase_3_mineral_storage_use` to build the five-material beacon base and start the furnace. Use `phase_3_mineral_storage_raw_base` to swap in a raw gold block and `phase_3_mineral_storage_refined_base` to restore the working base.

After editing the navigation frames or numbered Light sprites, run `python tools/navigation_models.py build/client/1.21.1.jar` to bake each item's closed case and verify that every frame or level uses the same silhouette.

If you edit a bow, crossbow, rod, riding lure, brush, trial key, wind charge, mace, End crystal, minecart, chest minecart, hopper minecart, furnace minecart, TNT minecart, command block minecart, structure void, barrier, lever, bell, flower pot, kelp, dried kelp, seagrass, sea pickle, trial trim template, ominous bottle, torch, lantern, chain, soul lantern, soul torch, campfire, soul campfire, cake or candle sprite, regenerate the closed side faces with `python tools/ranged_models.py build/client/1.21.1.jar` and run the test suite. Use the pinned client from `python tools/everforged.py fetch-client`.

Pass solid block IDs to the face audit when checking full replacement coverage. The audit follows blockstates and inherited model texture references and checks opacity in the built archive.

```console
python tools/audit_faces.py path/to/1.21.1.jar path/to/preview.zip birch_log sandstone sandstone_stairs quartz_block
```
