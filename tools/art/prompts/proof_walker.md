# Task: art-quality proof — "Walker" zombie, built in Blender

You are the 3D artist for an original zombie lane-shooter game (Godot 4.7, Windows).
Design doc: `docs/superpowers/specs/2026-12-19-zombie-lane-shooter-design.md` (read the Art section).
This task is a quality proof for one character. The owner rejected simple, blocky art and wants it
as close to AAA quality as possible. Primitives stuck together (spheres, capsules, boxes) will be rejected.

## Tools
- Blender 5.3: `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`. Run it headless:
  `blender.exe --background --python <script.py>`. Check the Blender 5.x Python API as you go
  (`bpy.app.version`, `dir()`), since operators and node names have changed between versions.
- Write Python scripts to `tools/art/blender/`. Do not touch files outside this project folder
  except Blender's own temp files. Do not read or print `.env`.

## What to build
A shambling "Walker" zombie, original design (not based on any existing game's character):
- Believable human anatomy and proportions: build from a proper base mesh (skin modifier or metaball
  blockout, then remesh), then sculpt-level detail through modifiers/displacement and procedural
  detail — gaunt face with brow, eye sockets, nose, torn mouth and teeth, ears, hands with fingers,
  ribs showing through one side, a wound or two, asymmetric posture.
- Clothing as separate geometry: torn shirt and trousers with folds, one shoe missing.
- PBR materials: mottled decayed skin with subsurface, veins and bruising, wet blood, dirty cloth.
  Use procedural shader nodes, then BAKE to texture maps (base colour, normal, roughness, AO) at 2K
  with a clean UV unwrap, so the result exports to glTF and looks the same in Godot.
- An armature with a sensible humanoid rig and automatic weights, plus a short looping "shamble"
  walk action (about 1 second).
- Game-ready: high-detail version under about 40k triangles, and a crowd LOD under about 4k
  triangles sharing the same textures.

## Deliverables
- `assets/models/walker/walker.glb` (high detail, rigged, animated, textures embedded)
- `assets/models/walker/walker_lod.glb`
- `assets/models/walker/walker.blend`
- `assets/renders/walker/` — Cycles or EEVEE renders, 1024x1024 PNG, moody three-point lighting on a
  dark ground: `front.png`, `three_quarter.png`, `side.png`, `back.png`, `face_closeup.png`,
  and `lod_three_quarter.png`.
- `assets/renders/walker/NOTES.md` — triangle counts, what worked, and an honest list of what still
  falls short of AAA quality.

## How to work
- Iterate: render, LOOK at your own renders (open the PNGs), critique them like an art director,
  fix, and re-render. Do at least three critique passes. Do not stop at the first result.
- Re-import the exported `.glb` into a fresh Blender scene once to verify it loads with textures,
  rig and animation.
- Keep every script re-runnable from the command line.
