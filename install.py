#!/usr/bin/env python3
"""Install the captured PXLdrive profile into an existing Omarchy home."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / "config"
ID = "omx.pxldrive"
LEGACY = {json.loads(p.read_text())["id"] for p in (ROOT / "attribution").glob("*.json")}


def payload():
    # Only the release inventory is installable, even in a dirty checkout.
    for line in (ROOT / "PAYLOAD.sha256").read_text().splitlines():
        digest, name = line.split("  ", 1)
        rel = Path(name)
        path = ROOT / rel
        if rel.is_absolute() or ".." in rel.parts or path.resolve() != path:
            raise ValueError(f"Invalid release path: {name}")
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(f"Modified release file: {name}")
        yield rel


def merge(shell):
    sections = shell.setdefault("bar", {}).setdefault("layout", {})
    old = LEGACY | {ID}
    placement = None
    for section, group in sections.items():
        for index, entry in enumerate(group):
            if entry.get("id") == ID or (placement is None and entry.get("id") in LEGACY):
                placement = (section, index)
        group[:] = [e for e in group if e.get("id") not in old]
    section, index = placement or ("left", len(sections.get("left", [])))
    sections.setdefault(section, []).insert(index, {"id": ID})
    shell["plugins"] = [e for e in shell.get("plugins", []) if e.get("id") not in old]
    shell["disabledPlugins"] = [i for i in shell.get("disabledPlugins", []) if i not in old]
    return json.dumps(shell, indent=2, ensure_ascii=False) + "\n"


def install(home):
    config = home / ".config"
    state = home / ".local/state"
    shell = config / "omarchy/shell.json"
    hypr = config / "hypr/hyprland.lua"
    settings = merge(json.loads(shell.read_text()))
    lua = hypr.read_text().replace("-- Tricky Tiles (remove via its panel)", "-- PXLdrive Motion (remove via its panel)")
    motion = 'dofile(os.getenv("HOME") .. "/.config/hypr/tricky-tiles.lua")'
    loader = 'do local p = os.getenv("HOME") .. "/.config/hypr/tricky-tiles.lua"; local f = io.open(p); if f then f:close(); dofile(p) end end -- PXLdrive Motion (remove via its panel)'
    lua = lua.replace("\n" + motion + "\n", "\n" + loader + "\n")
    for marker, line in [
        ("hypr.hyprdrive", 'require("hypr.hyprdrive")'),
        ("tricky-tiles.lua", loader),
        ("hypr.lattice-overview", 'require("hypr.lattice-overview")'),
    ]:
        if not any(marker in row.split("--")[0] for row in lua.splitlines()):
            lua += "\n" + line + "\n"

    files = {}
    destination = config / "omarchy/plugins" / ID
    if destination.is_symlink():
        raise ValueError("PXLdrive destination must be a real directory")
    for rel in payload():
        path = ROOT / rel
        if rel.parts[0] == "runtime":
            files[home / ".local/lib/hyprdrive" / rel.name] = path
        elif rel.parts[:2] == ("config", "hypr"):
            files[config / rel.relative_to("config")] = path
        elif rel.parts[0] != "config" and ROOT != destination.resolve():
            files[destination / rel] = path
    files[config / "omarchy/tricky-tiles.json"] = CONFIG / "tricky-tiles.json"
    files[config / "omalattice/config.lua"] = CONFIG / "omalattice/config.lua"
    files[state / "omalattice/workspaces"] = CONFIG / "omalattice/workspaces"
    for name in ("dock-apps", "dock-folders", "panel.json", "stacks"):
        path = CONFIG / "hyprdrive" / name
        files[state / "hyprdrive" / path.name] = path.read_text().replace("@HOME@", str(home))
    files[home / ".local/bin/hyprdrive"] = None
    files[shell] = settings
    files[hypr] = lua
    # Complete the preflight before changing any destination.
    for dst in files:
        if not dst.parent.resolve().is_relative_to(home.resolve()):
            raise ValueError(f"Destination outside the home directory: {dst}")
        if dst.is_symlink() and dst != home / ".local/bin/hyprdrive":
            raise ValueError(f"Refusing to replace a linked file: {dst}")
        if dst.is_dir():
            raise ValueError(f"Expected a file: {dst}")
    state.mkdir(parents=True, exist_ok=True)
    backup = Path(tempfile.mkdtemp(prefix="pxldrive-backup-", dir=state))
    print("Backup", backup)
    with (backup / "created.txt").open("w") as created:
        for dst, source in files.items():
            relative = dst.relative_to(home)
            if dst.exists() or dst.is_symlink():
                old = backup / relative
                old.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(dst, old, follow_symlinks=False)
            else:
                print(relative, file=created)
            dst.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=dst.parent) as tmp:
                new = Path(tmp) / dst.name
                if source is None:
                    new.symlink_to("../lib/hyprdrive/hyprdrive")
                elif isinstance(source, Path):
                    shutil.copy2(source, new)
                else:
                    new.write_text(source)
                    new.chmod(0o600)
                os.replace(new, dst)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="write profile and back up replaced files")
    args = parser.parse_args()
    subprocess.run(["omarchy-plugin-validate", str(ROOT)], check=True)
    expected = json.loads((ROOT / "hyprland.json").read_text())
    live = json.loads(subprocess.check_output(["hyprctl", "-j", "version"]))
    if any(live.get(k) != v for k, v in expected.items()):
        parser.error("Hyprland build differs from the captured native plugin. Rebuild first.")
    list(payload())
    if args.apply:
        install(Path.home())
        print("Log out and back in to activate PXLdrive.")
    else:
        print("Manifest and Hyprland build match. Use --apply to install.")
