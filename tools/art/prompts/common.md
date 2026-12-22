# Shared rules for every Deadlane art task

You are the 3D artist for Deadlane, an original zombie lane-shooter (Godot 4.7, Windows).
Design doc: `docs/superpowers/specs/2026-12-19-zombie-lane-shooter-design.md` (read the Art section).
The owner approved the quality of the first character, the Walker. Match or beat it.
Study how it was made before you start: `tools/art/blender/walker.py`, `assets/renders/walker/NOTES.md`
and the renders in `assets/renders/walker/`. Reuse its approach (voxel-remeshed anatomy, separate
garments, procedural materials baked to 2K PBR maps, generated rig and weights, glTF export,
clean re-import check).

## Rules
- Blender 5.3: `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`, headless
  (`--background --factory-startup --python <script>`).
- Other art tasks run AT THE SAME TIME in this folder. Only create or edit files whose names start
  with your task's asset names. Never edit `walker.py` or another task's files; import shared
  helpers from it or copy what you need into your own script. Put intermediate files in
  `tools/art/blender/tmp_<asset>/`.
- Stay inside this project folder. Never read or print `.env`. No downloads.
- Original designs only; do not base anything on an existing game's characters.
- Primitives stuck together will be rejected.
- Iterate: render, open and LOOK at your renders, critique like an art director, fix, re-render.
  At least three critique passes per asset.
- The camera in the game is high above and behind the squad, looking up the road, so the
  silhouette and the top/front read matter most. Units are seen small; bosses are seen large.
- World scale: 1 Blender unit = 1 metre in game, feet on the ground at z=0 (Blender), facing -Y in
  Blender so it faces +Z after glTF export (toward the player's squad, which the zombies walk at).
  Survivors face the opposite way (+Y in Blender).

## Deliverables per character `<name>`
- `assets/models/<name>/<name>.glb` — full detail, rigged, animated, textures embedded.
- `assets/models/<name>/<name>_lod.glb` — crowd version, same textures.
- `assets/models/<name>/<name>_frames.glb` — for crowd drawing without skeletons: the CROWD mesh
  with the main loop animation baked into 8 evenly spaced static meshes named `frame_0` ..
  `frame_7` (no armature, no animation, modifiers applied, all sharing ONE material and one set of
  embedded textures, all at the origin). Keep the texture size at 1024 for this file.
- `assets/models/<name>/<name>.blend`
- `assets/renders/<name>/` — 1024x1024 PNG: `front.png`, `three_quarter.png`, `side.png`,
  `back.png`, `closeup.png`, `lod_three_quarter.png`, plus `NOTES.md` (triangle counts, animations
  with frame ranges, honest list of what falls short).
- Scripts re-runnable from the command line in `tools/art/blender/<name>.py`.
