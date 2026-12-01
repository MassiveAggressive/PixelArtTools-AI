"""pixelart CLI: build sprites from specs, bind them into Godot resources, capture the game, set up a project."""

import argparse
import json
import os
import runpy
import shutil
import subprocess
import sys

from .canvas import Canvas
from .godot import TEXTURE, Raw, set_properties
from .palette import Palette
from .sheet import contact_sheet

TOOL_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_NAME = "pixelart.json"


# --- project config ---
class Project:
    def __init__(self, root):
        self.root = root
        with open(os.path.join(root, CONFIG_NAME), encoding="utf-8") as f:
            self.config = json.load(f)
        self.specs = self.path(self.config.get("specs", "Art/Sprites"))
        self.out = self.path(self.config.get("out", "Resource/Sprites"))
        self.preview = self.path(self.config.get("preview", ".pixelart"))

    @classmethod
    def find(cls, start):
        d = os.path.abspath(start)
        while True:
            if os.path.isfile(os.path.join(d, CONFIG_NAME)):
                return cls(d)
            parent = os.path.dirname(d)
            if parent == d:
                sys.exit(f"No {CONFIG_NAME} found from {start} upwards; run 'pixelart init <project>' first.")
            d = parent

    def path(self, rel):
        if rel.startswith("res://"):
            rel = rel[len("res://"):]
        return os.path.normpath(os.path.join(self.root, rel))

    def res(self, abs_path):
        return "res://" + os.path.relpath(abs_path, self.root).replace("\\", "/")

    def palette(self):
        return Palette.load(self.path(self.config.get("palette", "Art/palette.json")))

    def all_specs(self):
        names = []
        for d, _, files in os.walk(self.specs):
            for f in files:
                if f.endswith(".py") and not f.startswith("_"):
                    names.append(os.path.relpath(os.path.join(d, f[:-3]), self.specs).replace("\\", "/"))
        return sorted(names)

    def load_spec(self, name):
        path = os.path.join(self.specs, name + ".py")
        if not os.path.isfile(path):
            sys.exit(f"No spec {path}.")
        spec = runpy.run_path(path, init_globals={"TEXTURE": TEXTURE, "Raw": Raw})
        for key in ("SIZE", "draw"):
            if key not in spec:
                sys.exit(f"{path}: missing {key}.")
        return spec


# --- commands ---
def build(args):
    project = Project.find(args.project)
    palette = project.palette()
    names = [n.removesuffix(".py") for n in args.names] or project.all_specs()
    built = []
    for name in names:
        spec = project.load_spec(name)
        width, height = spec["SIZE"]
        canvas = Canvas(width, height, palette.extended(spec.get("COLORS")))
        spec["draw"](canvas)
        img = canvas.to_image(spec.get("ANCHOR"))
        out = os.path.join(project.out, name + ".png")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        img.save(out)
        line = f"{name}: {project.res(out)} {img.width}x{img.height}"
        if not args.no_bind:
            for target, props in (spec.get("BIND") or {}).items():
                changed = set_properties(project.path(target), props, project.res(out))
                line += f" | {target}: {'bound' if changed else 'unchanged'}"
        print(line)
        built.append((name, img))

    if not args.no_sheet and built:
        os.makedirs(project.preview, exist_ok=True)
        sheet_path = os.path.join(project.preview, "sheet.png")
        contact_sheet(built).save(sheet_path)
        print(f"sheet: {sheet_path}")


def capture(args):
    project = Project.find(args.project)
    preset = dict(project.config.get("capture", {}))
    godot = args.godot or project.config.get("godot")
    if not godot:
        sys.exit("Set 'godot' (the editor executable) in pixelart.json or pass --godot.")

    target = None
    if args.name:
        bind = project.load_spec(args.name).get("BIND") or {}
        target = project.res(project.path(next(iter(bind)))) if bind else None

    scene = args.scene or preset.get("scene")
    if not scene:
        sys.exit("No scene: pass --scene or set capture.scene in pixelart.json.")
    sets = dict(preset.get("set", {}))
    for item in args.set or []:
        key, _, value = item.partition("=")
        sets[key] = value
    if any(v == "$target" for v in sets.values()) and not target:
        sys.exit("The capture preset needs a sprite name whose spec has a BIND target.")
    sets = {k: (target if v == "$target" else v) for k, v in sets.items()}

    os.makedirs(project.preview, exist_ok=True)
    stem = "capture_" + (args.name.replace("/", "_") if args.name else "scene")
    out = os.path.abspath(os.path.join(project.preview, stem + ".png"))
    frames = args.frames or preset.get("frames", 60)
    cmd = [godot, "--path", project.root, "-s", os.path.join(TOOL_ROOT, "godot", "capture.gd"), "--",
           f"--scene={scene}", f"--frames={frames}", f"--out={out}"]
    cmd += [f"--set={k}={v}" for k, v in sets.items()]
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if not os.path.isfile(out) or result.returncode != 0:
        print(result.stdout[-2000:], result.stderr[-2000:], sep="\n")
        sys.exit(f"Capture failed (exit {result.returncode}).")

    crop = args.crop if args.crop is not None else preset.get("crop", 0)
    if crop:
        from PIL import Image
        img = Image.open(out)
        cx, cy = img.width // 2, img.height // 2
        img.crop((cx - crop // 2, cy - crop // 2, cx + crop // 2, cy + crop // 2)).save(out)
    print(f"capture: {out}")


def init(args):
    root = os.path.abspath(args.project)
    if not os.path.isfile(os.path.join(root, "project.godot")):
        sys.exit(f"{root} is not a Godot project (no project.godot).")
    templates = os.path.join(TOOL_ROOT, "templates")
    tool = os.path.relpath(os.path.join(TOOL_ROOT, "pixelart.py"), root).replace("\\", "/")
    copies = {
        "pixelart.json": CONFIG_NAME,
        "palette.json": "Art/palette.json",
        "ART.md": "Docs/ART.md",
        "SKILL.md": ".claude/skills/pixel-art/SKILL.md",
    }
    for src, dst in copies.items():
        target = os.path.join(root, dst)
        if os.path.exists(target) and not args.force:
            print(f"kept {dst} (exists)")
            continue
        os.makedirs(os.path.dirname(target), exist_ok=True)
        if src == "pixelart.json":
            with open(os.path.join(templates, src), encoding="utf-8") as f:
                config = json.load(f)
            config["tool"] = tool
            with open(target, "w", encoding="utf-8", newline="\n") as f:
                json.dump(config, f, indent=2)
                f.write("\n")
        else:
            shutil.copyfile(os.path.join(templates, src), target)
        print(f"wrote {dst}")
    os.makedirs(os.path.join(root, "Art", "Sprites"), exist_ok=True)

    gitignore = os.path.join(root, ".gitignore")
    existing = open(gitignore, encoding="utf-8").read() if os.path.isfile(gitignore) else ""
    if ".pixelart/" not in existing.split():
        with open(gitignore, "a", encoding="utf-8", newline="\n") as f:
            f.write(("" if existing.endswith("\n") or not existing else "\n") + ".pixelart/\n")
        print("added .pixelart/ to .gitignore")
    print(f"Done. Tool path for this project: {tool}")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="pixelart", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("build", help="Build sprites from specs (all if none named), bind them, write a contact sheet.")
    p.add_argument("names", nargs="*", help="Spec names relative to the specs folder, e.g. Weapons/Minigun.")
    p.add_argument("--project", default=".")
    p.add_argument("--no-bind", action="store_true")
    p.add_argument("--no-sheet", action="store_true")
    p.set_defaults(func=build)

    p = sub.add_parser("capture", help="Run a scene in Godot (windowed) and save a screenshot.")
    p.add_argument("name", nargs="?", help="Spec whose BIND target fills $target in the capture preset.")
    p.add_argument("--project", default=".")
    p.add_argument("--scene")
    p.add_argument("--set", action="append", help="Property=value on the scene root (res:// paths are loaded).")
    p.add_argument("--frames", type=int)
    p.add_argument("--crop", type=int, help="Square size cut from the centre; 0 keeps the whole frame.")
    p.add_argument("--godot")
    p.set_defaults(func=capture)

    p = sub.add_parser("init", help="Set up a Godot project: config, palette, style guide, Claude skill.")
    p.add_argument("project")
    p.add_argument("--force", action="store_true", help="Overwrite existing files.")
    p.set_defaults(func=init)

    args = parser.parse_args(argv)
    args.func(args)
