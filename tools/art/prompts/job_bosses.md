# Task: the three BIG bosses

Read `tools/art/prompts/common.md` first and follow it.

The owner asked for BIG bosses. They tower over the road and fill the top of the screen. They are the
most detailed models in the game: up to 120k triangles each, 4K textures for the full-detail file.
No crowd version and no `_frames.glb` are needed for bosses; skip those deliverables. Each boss is
one skinned glb with several named animations. Use `closeup.png` for the head and shoulders.

1. `warden` — "The Warden". About 6 m tall. A gigantic zombified riot officer: cracked riot
   helmet with a shattered visor showing a rotten face, bulging body bursting out of plated riot
   armour, a huge battered riot shield fused to one arm and a massive baton or torn-off lamp post in
   the other. Animations: `Idle` (loop, ~2 s), `Charge` (wind-up then a lunge forward, ~1.4 s),
   `Hit` (short flinch, ~0.3 s), `Death` (collapse, ~2 s).
2. `brood` — "Brood Mother". About 6.5 m tall and very wide. A swollen hive of a zombie: enormous
   distended abdomen covered in pulsing egg-like sacs with shapes inside, several extra withered
   arms, small skull-like head, trailing tendrils. Glowing sickly amber sacs. Animations: `Idle`
   (loop with pulsing sacs, ~2 s), `Spawn` (heaves and bursts sacs forward, ~1.2 s), `Hit`, `Death`.
3. `colossus` — "The Colossus". About 9 m tall. Many bodies fused into one giant: torsos, arms and
   faces visibly merged into the limbs and chest, two massive fists, exposed spine of fused
   vertebrae, rebar and concrete chunks embedded. Animations: `Idle` (loop, ~2.4 s), `Slam` (raises
   both fists and smashes the ground, ~1.6 s), `Hit`, `Death`.

Glowing parts (eyes, sacs) should use emission so they bloom in the game's dark dusk scene.

When all are done, write `assets/renders/bosses_summary.md` listing each file, triangle count and
animation frame ranges.
