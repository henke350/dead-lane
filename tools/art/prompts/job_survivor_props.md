# Task: the survivor squad member, road objects and environment

Read `tools/art/prompts/common.md` first and follow it.

## 1. `survivor` (character, all standard deliverables including `_frames.glb`)
The player's squad is up to 150 copies of this soldier, seen small from above and behind. About
1.8 m. A survivor in improvised tactical gear: helmet, vest, backpack, rifle held forward at the
hip/shoulder. Dominant colour BRIGHT BLUE (vest, helmet, shoulder pads) with small glowing cyan
strips, so the squad always stands out against grey-green zombies on a dark road. Full detail under
30k triangles, crowd version under 2.5k. Animation: `RunShoot` (running loop with the rifle up,
~0.6 s) — this is the loop for the frames file. Faces +Y in Blender (away from the zombies' facing).

## 2. Road objects (static, one glb each in `assets/models/props/`, renders in `assets/renders/props/`)
Each under 8k triangles, 1024 textures, origin on the ground at the centre.
- `gate_frame.glb` — a 5 m wide, 3 m tall scavenged steel gantry/arch that spans half the road. The
  game puts a glowing translucent panel and a number inside it, so leave the middle open.
- `barrier.glb` — a 4.4 m wide, 1.3 m tall barricade of wrecked car parts, concrete and barbed wire.
- `cage.glb` — a 2.2 m cube cage of welded rebar and chains with a padlock, open enough to see the
  power-up inside. Separate meshes named `cage_bars` and `cage_base` so the game can blow the bars off.
- Power-ups, each about 1.2 m, bold and readable, with emissive accents: `pu_minigun.glb`,
  `pu_rocket.glb` (rocket launcher), `pu_flame.glb` (flamethrower with tank), `pu_reinforce.glb`
  (a blue squad flag or dog-tag crate), `pu_airstrike.glb` (a radio beacon with antenna and flare),
  `pu_shield.glb` (a riot shield with a glowing rim).

## 3. Environment (static, in `assets/models/env/`, renders in `assets/renders/env/`)
Dark post-apocalyptic city at dusk. Each piece tiles or repeats along the road.
- `road_tile.glb` — a 10 m wide, 20 m long cracked asphalt road section with kerbs, worn lane
  markings, stains and debris, tiling seamlessly along its length. 2K textures.
- `building_a.glb`, `building_b.glb`, `building_c.glb` — ruined building fronts, 8–16 m tall, about
  8 m wide, with broken windows (a few lit with emissive warm light), fire escapes, damage. Under
  12k triangles each.
- `props_roadside.glb` — a set of separate meshes: wrecked car, burnt-out bus front, street lamp
  (one with emissive lit head), jersey barrier, oil drum with fire glow, rubble pile.

Write `assets/renders/props_env_summary.md` listing every file and triangle count.
