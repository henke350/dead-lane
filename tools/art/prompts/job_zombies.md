# Task: the remaining crowd zombies

Read `tools/art/prompts/common.md` first and follow it.

Build four more undead, each clearly different from the Walker and from each other in silhouette,
so the player can tell them apart at a glance from above. Each gets full detail (under 40k
triangles; Brute may use 60k), a crowd version (under 4k; Brute 8k), and the `_frames.glb`.

1. `runner` — lean, fast, almost skeletal sprinter. Bare torso with stretched pale skin, long limbs,
   head thrust forward, clawed hands. About 1.75 m tall. Animation: `Run` (fast loop, ~0.5 s).
2. `brute` — a hulking mass, about 3 m tall and very wide. Overgrown asymmetric muscle, one giant
   club-like arm, small head sunk between the shoulders, scraps of a butcher's or docker's apron,
   chains. Animation: `Stomp` (heavy walk loop, ~1.4 s).
3. `spitter` — hunched, about 1.6 m, with a grotesquely swollen glowing green throat sac and a
   split-open jaw; acid stains down the chest. Sickly purple-grey skin so it reads differently in
   colour as well. Animations: `Idle` (swaying loop, ~1.2 s; this is the loop for the frames file)
   and `Spit` (lunge forward, ~0.6 s).
4. `bloater` — a round, distended, about 2 m tall walking bomb: stretched translucent yellow-green
   belly with dark veins and glowing boils, small limbs, waddling. Must read as "this will burst".
   Animation: `Waddle` (loop, ~1.1 s).

Also, for the existing Walker (do not rebuild it or edit `walker.py`): write
`tools/art/blender/walker_frames.py` that opens `assets/models/walker/walker.blend` and exports
`assets/models/walker/walker_frames.glb` as described in common.md (8 baked frames of `Shamble` on
the crowd mesh, 1024 textures).

None of the zombies may wear orange or bright blue as a dominant colour: bright blue is reserved for
the player's squad.

When all are done, write `assets/renders/zombies_summary.md` listing each file and triangle count.
