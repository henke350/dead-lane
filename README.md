# Deadlane

A lane-runner crowd shooter made with Godot 4.7. Steer a squad of survivors down a three-lane
road, shoot gates to raise their numbers, pick one per row, free power-up weapons from their
cages, and fight three big bosses that change tactics at half health.

A browser version (phone, tablet or PC) is being tested on itch.io and isn't public yet.

## Controls

| | PC | Phone or tablet |
|---|---|---|
| Steer | mouse or A / D | drag anywhere |
| Power-up weapon | hold Space or right mouse | hold FIRE |
| Bomb | E or left click | tap BOMB |
| Pause | Esc | II button |
| Main menu button | Enter | tap it |

## Run and build

- Open the folder in Godot 4.7.2, or run `godot --path .`.
- Windows exe: `godot --headless --path . --export-release "Windows Desktop" build/windows/Deadlane.exe`.
- Browser version and itch.io upload: see [docs/WEB.md](docs/WEB.md).
- Tests: `godot --headless --path . -s tests/run_sim.gd` (also `run_rows`, `run_trigger`, `run_bomb`,
  `run_boss`, `run_targets`).

## Layout

- `scripts/sim.gd`: the game rules (no drawing); `view.gd` draws, `hud.gd` shows the HUD,
  `audio.gd` plays sound, `main.gd` runs the game, `bot.gd` is the auto-player used by tests.
- `assets/`: models (made in Blender), textures, sounds and music (made with ElevenLabs).
- `tools/`: the Blender scripts and the web build script.

The Blender `.blend` source files are not in the repository; the exported `.glb` models are.

Most of the code, models, sounds and music were made with generative AI tools.
