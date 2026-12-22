# Deadlane in the browser (phones and tablets)

## Build

    python tools/build_web.py

This copies the game into `build/web_src/` with smaller textures, exports it to `build/web/`, and
zips that into `build/Deadlane-web.zip` for upload. The PC project is not changed. The first build
takes a few minutes; later builds only re-import what changed. If textures or models were
replaced, delete `build/web_src/.godot` first.

## Put it on itch.io

The game page is https://henke350.itch.io/deadlane (a draft: only you, or people with its secret
link, can open it). To upload a new version:

    python tools/build_web.py --push --version=1.2

This builds the game and uploads `build/web` with butler, itch.io's upload tool
(`%USERPROFILE%\butler\butler.exe`), to the `html5` channel. The page keeps playing that
channel's newest build, so nothing has to be changed on the page. If butler says it isn't
signed in, run `%USERPROFILE%\butler\butler.exe login` and approve it in the browser.

Page settings, in case the page is ever set up again: kind HTML, the `html5` upload ticked as
"played in the browser", viewport 540 x 960, mobile friendly, portrait, fullscreen button, no
SharedArrayBuffer. The cover and screenshots are in `docs/itch/`.

## Controls on a touchscreen

- Drag anywhere to steer: the squad follows your finger left and right.
- **BOMB** (bottom right) throws a bomb.
- **FIRE** (bottom left) appears while you have a power-up weapon; hold it to fire.
- **II** (top right) pauses. Switching to another app or tab also pauses.

## Testing on a PC

- `python tools/build_web.py --serve`, then open http://localhost:8060.
- Add `?touch` to the address to get the touch buttons with the mouse.
- Add `?low` to get the phone graphics (no glow, no shadows, lower 3D resolution); phones and
  tablets get these on their own.
- In the PC game, `--touch` and `--low` do the same.

## Sizes

About 80 MB to download: game data 70 MB and engine 10 MB, compressed.
