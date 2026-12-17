# Cherry Cosmetics — Sakura Edition 1.1.0

Minecraft 1.21.11 / Yarn 1.21.11+build.4. The Fabric dependencies and the original K shortcut are unchanged.

## New cosmetics
The sixteen wearable entries use original cuboid geometry and generated pixel textures. All assets are local, not downloaded from any other client.
- Golden Straw: layered woven brim, red ribbon, gold clasp.
- Sunwoven Hat: lavender-band variation.
- Amber, Ivory and Ink Kasa: wide stepped silhouettes with radial support ribs.
- Azure Ray: pale underside, shaped fins and small dorsal ornaments.
- Royal Monocle: octagonal gold frame, transparent lens and gold chain.
- Cinema Glasses, Coral Axolotl, Autumn Fox.
- Kitsune Mask, Ember Oni and Sakura Pin.
- Bamboo Staff, Sakura Fan and Paper Lantern (back slot).

Capes retain their original selection and texture. The Elytra now explicitly uses the normal Minecraft wings asset when a Cherry cape is active. The Sakura tab filters the same head, face and back slots, not a second equip state, so two hats cannot accidentally be worn simultaneously. Selected items continue to be saved locally; only the local player sees these cosmetics.

The preview cards are static orthographic renders of the actual model geometry on an original neutral mannequin, **not** live images of the user's skin. The existing background and petals remain.
A secondary renderer-state mixin reapplies the selected cape after vanilla updates the player state. This is intended to improve compatibility, not a guarantee against other mods overriding or replacing the renderer.

## Test checklist (on Minecraft 1.21.11)
- CI: GitHub Actions must show a green build. Download only the new JAR (1.1.0); move the old 1.0.0 JAR outside the mods folder first.
- Launch a single-player world in the intended Fabric profile, open Cherry with K; all five tabs should show.
- Equip Golden Straw and Royal Monocle, press F5; confirm both follow head motion and do not appear on other players.
- Try each Kasa, Azure Ray, Sakura mask and the back items. Confirm geometry, textures, scrolling and no crashes.
- Equip a head item using Sakura, then select another using Head. Only one head cosmetic should show.
- Equip a cape with Skin Customization > Cape enabled. Confirm visibility in third person; equip an Elytra and confirm the default wing texture. Unequip and confirm ordinary skin cosmetics are restored.
- Restart Minecraft and verify each slot persists. If any issue occurs, retain latest.log and the GitHub build output.
- Compare NoRisk and a clean Fabric profile if a rendering conflict persists.

## Asset workflow
Optional development script: `python tools/generate_sakura.py` with Pillow and numpy. All generated JSON and PNG files are already checked in; regular Gradle builds need no Python or texture generation.

## Validation status
The Java source was parsed using the Java 21 compiler, and all 16 model definitions, 481 cuboid UV bounds, textures, previews, JSON files and capes were checked. The local Gradle build could not resolve the Fabric Loom plugin because the Java dependency network was unreachable. The CI build and in-game NoRisk test remain required.
