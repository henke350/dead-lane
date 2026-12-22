"""Builds the browser version of Deadlane into build/web/.

The PC project is left alone: the game is copied to build/web_src/, its textures are
re-imported smaller (1024 px colour maps, 512 px normal and
roughness maps) in Basis Universal format, which each device
converts to the format its graphics chip reads (Android, iPhone or PC), and the copy is
exported with Godot's Web template, and zipped into build/Deadlane-web.zip for itch.io.

    python tools/build_web.py            # copy, import, export
    python tools/build_web.py --serve    # then serve build/web on http://localhost:8060
    python tools/build_web.py --push --version=1.2   # then upload it to itch.io with butler
"""
import fnmatch
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "build", "web_src")
OUT = os.path.join(ROOT, "build", "web")
GODOT = r"C:\Program Files\Godot\Godot_v4.7.2-stable_win64_console.exe"
TEXTURE_LIMIT = 1024
BUTLER = os.path.expanduser(r"~\butler\butler.exe")
ITCH_TARGET = "henke350/deadlane:html5"

# Not part of the game: sources, renders, docs, tests and the unit models the game doesn't load
# (the same list the Windows preset leaves out).
UNITS = ["walker", "runner", "brute", "spitter", "bloater", "survivor"]
SKIP = [".godot", "build", "docs", "tools", "tests", "assets/renders", "*.blend", "*.blend1",
        "export_presets.cfg", ".claude", "*.tmp"]
for u in UNITS:
    SKIP += [f"assets/models/{u}/{u}.glb*", f"assets/models/{u}/{u}_lod*",
             f"assets/models/{u}/{u}_{u}_*"]
SKIP.append("assets/models/walker/walker_W*")

PRESET = """[preset.0]

name="Web"
platform="Web"
runnable=true
dedicated_server=false
custom_features=""
export_filter="all_resources"
include_filter=""
exclude_filter=""
export_path="../web/index.html"
encryption_include_filters=""
encryption_exclude_filters=""
encrypt_pck=false
encrypt_directory=false

[preset.0.options]

custom_template/debug=""
custom_template/release=""
variant/extensions_support=false
variant/thread_support=false
vram_texture_compression/for_desktop=true
vram_texture_compression/for_mobile=false
html/export_icon=true
html/custom_html_shell=""
html/head_include="<meta name=\\"theme-color\\" content=\\"#1a1f22\\">"
html/canvas_resize_policy=2
html/focus_canvas_on_start=true
html/experimental_virtual_keyboard=false
progressive_web_app/enabled=false
"""


def skipped(rel: str) -> bool:
    rel = rel.replace("\\", "/")
    return any(fnmatch.fnmatch(rel, p) or rel.startswith(p + "/") for p in SKIP)


def copy_project() -> None:
    """Mirror the game files into build/web_src, copying only what changed."""
    keep = set()
    for d, dirs, files in os.walk(ROOT):
        rel_d = os.path.relpath(d, ROOT)
        dirs[:] = [x for x in dirs if not skipped(os.path.normpath(os.path.join(rel_d, x)))]
        for f in files:
            rel = os.path.normpath(os.path.join(rel_d, f))
            if skipped(rel):
                continue
            src, dst = os.path.join(ROOT, rel), os.path.join(SRC, rel)
            keep.add(os.path.normcase(dst))
            if rel.endswith(".import"):
                continue  # written by web_imports()
            if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src) \
                    or os.path.getsize(dst) != os.path.getsize(src):
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src, dst)
    web_imports(keep)
    # Drop files that left the game since the last build (never touches .godot).
    for d, dirs, files in os.walk(SRC):
        dirs[:] = [x for x in dirs if x != ".godot"]
        for f in files:
            p = os.path.join(d, f)
            if os.path.normcase(p) not in keep and f != "export_presets.cfg":
                os.remove(p)
    with open(os.path.join(SRC, "export_presets.cfg"), "w", encoding="utf-8") as fh:
        fh.write(PRESET)


def web_imports(keep: set) -> None:
    """Copy each .import file, turning textures into small Basis Universal ones."""
    for d, dirs, files in os.walk(ROOT):
        rel_d = os.path.relpath(d, ROOT)
        dirs[:] = [x for x in dirs if not skipped(os.path.normpath(os.path.join(rel_d, x)))]
        for f in files:
            rel = os.path.normpath(os.path.join(rel_d, f))
            if not f.endswith(".import") or skipped(rel):
                continue
            text = open(os.path.join(ROOT, rel), encoding="utf-8-sig").read()
            if 'importer="texture"' in text:
                # Godot re-imports from the source file; only the parameters matter.
                params = text[text.index("[params]"):]
                params = re.sub(r"(?m)^compress/mode=.*$", "compress/mode=4", params)
                # Colour maps keep 1024 px; normal and roughness maps go to 512.
                low = re.search(r"(?i)normal|orm", f) is not None
                params = re.sub(r"(?m)^process/size_limit=.*$",
                                f"process/size_limit={TEXTURE_LIMIT // 2 if low else TEXTURE_LIMIT}",
                                params)
                # A little rate-distortion loss lets the files compress far better.
                params = re.sub(r"(?m)^compress/rdo_quality_loss=.*$",
                                "compress/rdo_quality_loss=1.5", params)
                if "compress/rdo_quality_loss" not in params:
                    params += "compress/rdo_quality_loss=1.5\n"
                uid = re.search(r'(?m)^uid=".*"$', text)
                text = '[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n' \
                    + (uid.group(0) + "\n" if uid else "") + "\n" + params
            dst = os.path.join(SRC, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            old = open(dst, encoding="utf-8-sig").read() if os.path.exists(dst) else None
            if old != text:
                with open(dst, "w", encoding="utf-8") as fh:
                    fh.write(text)
            keep.add(os.path.normcase(dst))


def run(args: list) -> None:
    print(">", " ".join(args[1:]), flush=True)
    p = subprocess.run(args, cwd=SRC, capture_output=True, text=True, errors="replace")
    errors = [l for l in (p.stdout + p.stderr).splitlines() if "ERROR" in l]
    for l in errors[:15]:
        print("  ", l)
    if p.returncode != 0:
        sys.exit(f"failed with exit code {p.returncode}")


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    copy_project()
    run([GODOT, "--headless", "--path", ".", "--import"])
    run([GODOT, "--headless", "--path", ".", "--export-release", "Web", os.path.join(OUT, "index.html")])
    total = 0
    for f in sorted(os.listdir(OUT)):
        n = os.path.getsize(os.path.join(OUT, f))
        total += n
        print(f"  {n / 1e6:8.1f} MB  {f}")
    print(f"  {total / 1e6:8.1f} MB  total")
    # One zip to upload to itch.io.
    import zipfile
    zpath = os.path.join(ROOT, "build", "Deadlane-web.zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(os.listdir(OUT)):
            z.write(os.path.join(OUT, f), f)
    print(f"  {os.path.getsize(zpath) / 1e6:8.1f} MB  {zpath}")
    if "--push" in sys.argv:
        # Upload to itch.io with butler (itch.io's upload tool; signed in once with `butler login`).
        version = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--version=")), None)
        args = [BUTLER, "push", OUT, ITCH_TARGET] + (["--userversion", version] if version else [])
        print(">", " ".join(args[1:]), flush=True)
        if subprocess.run(args).returncode != 0:
            sys.exit("butler push failed")
    if "--serve" in sys.argv:
        os.chdir(OUT)
        subprocess.run([sys.executable, "-m", "http.server", "8060"])


if __name__ == "__main__":
    main()
