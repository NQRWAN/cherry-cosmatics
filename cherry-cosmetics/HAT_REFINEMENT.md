# Cherry Sakura 1.2.0 — refined hats and height control

Eight hats now use separate, original textured polygon meshes instead of visibly stepped cuboids. The golden straw and sunwoven hats have rounded crowns, woven broad brims and individually shaped straw ends. All three Kasa hats have continuous low-poly slopes, narrow support ribs and rolled edges. The Azure Ray, Autumn Fox and Coral Axolotl have new shaped fins/ears and refined textures. Previous cuboid models remain as fallback assets. Other cosmetics, capes, default elytra and category selections stay unchanged.

## Height slider
In Head or Sakura, select a hat. The height slider appears beneath the grid; moving it right raises the hat and moving it left lowers it. Reset returns to the original position. The range is +/-4 model pixels, in 0.25-pixel increments. The value is independent for each hat, saved in the same local config. Equip the hat and use F5 in the game to inspect its actual position. The catalog thumbnails are static meshes on a neutral mannequin, not a live preview and not affected by the offset. Face and back models are not moved.

## Verification
Java syntax and mesh structure/UV/normal validation were checked locally. The vertex consumer, custom render queue and GUI input signatures were checked against Yarn 1.21.11 build.4. The full Gradle build must be run via the existing GitHub Actions workflow, since dependency loading from the local Java environment was unavailable. No claim is made that the new renderer was tested in NoRisk.
- CI build successful: download 1.2.0 artifact and remove old 1.1.0 from the profile.
- Equip each mesh hat, use F5 and look left/right/up/down.
- Move the hat slider to both ends, reset, change selected hat, restart and verify independent stored offsets.
- Confirm all 5 categories, capes, vanilla wing texture, glasses and back accessories still work.

To regenerate developer assets: python tools/refine_hats.py (Pillow + numpy). The generated mesh JSON and PNGs are checked in; Gradle does not need Python.
