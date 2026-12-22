# Zombie lane shooter — design

Date: 2026-12-19. Working title: **Deadlane** (my call; change freely).

## Intent

A game to play on the owner's own Windows PC: a lane-runner crowd shooter in a
zombie setting. A squad of survivors runs up a road firing automatically; the
player only steers left and right, grows the squad through gates, mows down
different kinds of undead, and ends each level against a very large boss.

It is an original game in an existing genre. It must not copy any specific
existing game's name, characters, art, levels or look.

## Goals

- Feels good within seconds: steer, shoot, squad grows, horde melts.
- Zombie theme, with undead types that behave visibly differently.
- Bosses that are BIG: they fill the top of the screen and tower over the squad.
- Art made by Codex, with Blender used for the 3D models.
- Sound effects made with ElevenLabs.

## Non-goals (first version)

- Phones, touch controls, web export, multiplayer.
- Shop, currency, upgrades between levels, saved progress beyond best score.
- Ads, accounts, online anything. The game never calls a network service.

## Anti-goals

- A recognisable copy of an existing game.
- Art that looks like placeholder shapes or a cheap mobile clone.
- Art so heavy that crowds of 100+ units drop below 60 fps on a normal PC.

## Constraints

- Godot 4 (latest stable), GDScript, Windows desktop. Godot is not yet
  installed on the machine and must be installed first.
- Blender 5.3 is installed at `C:\Program Files\Blender Foundation\Blender 5.3`.
- Codex CLI is installed and is the tool that produces the graphics.
- ElevenLabs key is in `.env` (git-ignored). Never print or commit it.

## Approaches considered

1. **3D in Godot 4, Blender low-poly models (picked).** Gives the look the
   genre depends on: a road receding into the distance, crowds, towering
   bosses. Blender models import directly as glTF.
2. **2D top-down in Godot.** Simpler and faster to build, but bosses can't
   loom and the crowd loses its depth. Rejected: works against "BIG bosses".
3. **Browser game (three.js).** No install, but Blender pipeline and large
   crowds are harder, and nothing here needs the web. Rejected.

The owner asked for Godot "if it makes sense" and handed over the how; 3D
Godot is my call.

## The game

### Screen and controls

- Tall 9:16 window (default 540x960, resizable, keeps aspect), camera behind
  and above the squad looking up the road.
- Steer with the mouse (squad follows the pointer's horizontal position) or
  A/D and arrow keys. Esc pauses. No other inputs during play.

```
+----------------------+
| [boss health bar]    |
|        BOSS          |
|    z  z Z  z  z      |
|  [+5]      [x2]      |   gates span half the road each
|     [barrier 12]     |
|                      |
|        ooooo         |   squad, count shown above
|         ooo          |
+----------------------+
```

### Core loop

- The squad moves up the road at constant speed and fires straight ahead
  automatically. More members means more bullets.
- **Gates:** "+N" and "xN" gates add to or multiply the squad. Some gates
  start low or negative and gain value for each bullet that hits them before
  the squad arrives.
- **Barriers:** numbered blocks that take that many hits. Running into one
  costs squad members equal to its remaining number.
- **Locked power-ups** (owner's request): big, eye-catching power-ups sit on
  the road locked inside a crate, cage or chains with a hit counter. The
  squad has to shoot the counter down to zero before reaching it; the
  power-up then breaks free and is collected by running through it. If the
  squad arrives while it is still locked, it is lost (no penalty beyond
  missing it). They are large, glowing and visible from far off, and often
  placed opposite a gate so the player must choose what to shoot and where
  to steer. Types (my call):

  | Power-up | Effect |
  |----------|--------|
  | Minigun | Much faster fire rate for a few seconds |
  | Rocket launcher | Shots explode and damage a small area, for a few seconds |
  | Flamethrower | Short-range wide cone that shreds packs, for a few seconds |
  | Reinforcements | Instantly adds a large batch of squad members |
  | Airstrike | Clears most zombies currently on screen; heavy damage to a boss |
  | Shield | The squad ignores the next few hits |

  One timed weapon is active at a time; a new one replaces the old. A HUD
  icon with a timer shows the active one.
- **Squad size** is capped (builder picks, around 150) and drawn efficiently.
- Lose when the squad reaches zero. Win when the level's boss dies.

### Undead types

| Type | Behaviour | Threat |
|------|-----------|--------|
| Walker | Slow, comes in big packs | Each one that reaches the squad kills one member |
| Runner | Fast, low health, zig-zags | Arrives before you can thin it out |
| Brute | Large, slow, lots of health | Kills several members on contact; shields those behind it |
| Spitter | Stays back, lobs acid at a marked spot on the road | Forces the player to steer away |
| Bloater | Slow; explodes when killed or on contact | Blast kills squad members nearby, and also nearby zombies |

Later levels mix more types and bigger packs.

### Bosses

Each boss stands several times the height of a Brute, has a health bar across
the top of the screen, and backs away up the road as the squad keeps firing.
Each has one signature attack the player dodges by steering, telegraphed by a
marking on the road.

| Level | Boss | Signature attack |
|-------|------|------------------|
| 1 | The Warden — a huge riot-armoured zombie | Charges down one half of the road |
| 2 | Brood Mother — a swollen hive of a zombie | Throws out waves of Walkers and Bloaters |
| 3 | The Colossus — many bodies fused into one giant | Ground slam sending a shockwave with a gap to steer through |

### Structure

- Title screen, three levels played in order, win and lose screens with
  retry, score (zombies killed plus squad left at the end), best score kept
  locally.
- Levels are data (a list of what appears at which distance), so more can be
  added without new code.

## Art

- **Target (owner's request, replaces the earlier low-poly call): as close
  to AAA quality as this pipeline can reach.** Detailed sculpted-looking
  models with believable anatomy, PBR materials (albedo, normal, roughness,
  ambient occlusion maps baked in Blender), torn clothing, wounds, grime;
  bosses with the most detail of all. In Godot: Forward+ renderer, real-time
  shadows, SDFGI or baked lighting, volumetric fog, glow, SSAO, tone
  mapping, particle effects for muzzle flashes, blood, fire and explosions,
  screen shake and hit flashes. Dark, moody post-apocalyptic city at dusk.
  Graphics are made by Codex running the `gpt-6.3-astra` model, driving
  Blender.
- Readability still wins: survivors wear a bright contrasting colour so the
  squad reads against the horde; gates glow blue (good) or red (bad).
- Crowd units need a lower-detail version (LOD) of each model so 100+ on
  screen still hold 60 fps; bosses and close-ups use the full-detail one.
- Each model is accepted only after a rendered turnaround is reviewed
  against this target; anything that looks like primitives stuck together
  is rejected and redone.
- Codex writes and runs Blender Python scripts that build and export each
  model as glTF into the project: survivor, five zombie types, three bosses,
  road section, roadside props, barrier, gate frame, the power-up crate/cage
  and one model per power-up. Simple animations
  (run, shamble, attack, die) are made in Blender where practical, otherwise
  done in code.
- Codex also produces the 2D pieces: title logo, icons, UI panels.
- Claude writes the game code and reviews each asset in-engine.

## Sound

Generated once with ElevenLabs sound effects and saved as files in the
project; the game plays files only. List: gunfire, bullet hit, zombie groans
per type, Bloater explosion, Spitter acid, gate pass (good and bad), barrier
break, power-up cage breaking and pickup, minigun, rocket, flamethrower,
airstrike, squad member lost, boss roar per boss, boss attack, win and lose
stings, a looping tense ambience. A short generation script loads the key
from `.env`.

## Calls made after review (all mine; the owner can overrule any)

- **Boss fights.** When the boss appears, gates, barriers and power-ups stop.
  The boss holds a fixed distance ahead (the squad can never touch it) while
  the road keeps scrolling. Pressure comes from its signature attack on a
  repeating timer plus a thin trickle of Walkers; attacks get faster as its
  health drops. No fail timer. An attack kills every squad member standing
  in the marked area when it lands. The Brood Mother is the deliberate
  exception: her "attack" is waves of Walkers and Bloaters that the player
  shoots and steers around, with no road marking.
- **Between levels.** Every level starts with the same small squad; nothing
  carries over. Retry restarts the failed level only. Score is per level;
  the best score is stored per level.
- **Squad.** Members are simulated individually, so attacks cause partial
  losses. The formation is capped at about a third of the road's width and
  grows deeper, not wider, so attacks stay dodgeable at any squad size.
- **2D art.** Codex makes the logo, icons and UI panels as flat vector art
  (SVG), with icons of 3D things rendered from the Blender models, so
  everything matches the 3D art. No AI-generated raster images. The
  asset and sound pipelines may use the network at build time; the game
  itself never does.
- **Delivered as** a Godot project that runs from the editor and an exported
  Windows `.exe` that starts with a double-click. The 60 fps target is
  measured on the owner's own PC.

## Changes asked for during the build (owner's requests)

- **Three lanes.** The road has three marked lanes. Gates, barriers and cages
  each fill one lane. Steering stays smooth, not snapped (my call). The
  Warden charges the lane the squad is in; the Colossus slams two lanes and
  leaves one safe.
- **Layout and feel like the reference screenshot** (genre layout only, not
  its art): camera close behind the squad, daylight haze instead of dusk, an
  elevated road with rails and a city either side, bigger units, chunky
  glowing gate blocks. Squad cap lowered to 80, five wide, to suit.
- **Meaningful, difficult choices.** Levels are built from rows that offer
  three different things, each with a price: soldiers (guns and lives) versus
  lasting upgrades (damage, fire rate, pierce, shield); doubles behind
  barriers or brutes; upgrades that cost soldiers; gates to shoot up while a
  horde arrives; a bonus strip with a brute walking down it; a last pick
  before the boss. Zombies toughen toward the end of a level so upgrades
  matter, and a barrier costs at most half the squad.

## Left to the builder

- All numbers: speeds, health, gate values, level layouts, squad cap.
- How crowds are drawn fast (for example MultiMesh).
- Project layout, scene structure, test approach.
- Exact models, palettes and sound prompts, within the style above.
