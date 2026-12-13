#!/usr/bin/env python3
"""Install the captured PXLdrive profile into an existing Omarchy home."""
import argparse
from contextlib import ExitStack
import signal
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import native_build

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


def install(home, outputs, record):
    native_build.verify(outputs, record)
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
    native_dir = home / ".local/lib/hyprdrive"
    for name in (*native_build.NAMES, "native-build.json"):
        dst = native_dir / name
        if dst in files:
            raise ValueError(f"Native files cannot come from the payload: {name}")
        files[dst] = outputs / name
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
    # Prepare replacements and rollback copies on each destination filesystem.
    # Keep the permanent backup independent of the temporary rollback files.
    with ExitStack() as stack:
        staged = []
        with (backup / "created.txt").open("w") as created:
            for dst, source in files.items():
                relative = dst.relative_to(home)
                dst.parent.mkdir(parents=True, exist_ok=True)
                tmp = Path(stack.enter_context(tempfile.TemporaryDirectory(dir=dst.parent)))
                previous = None
                if dst.exists() or dst.is_symlink():
                    old = backup / relative
                    old.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(dst, old, follow_symlinks=False)
                    previous = tmp / "previous"
                    shutil.copy2(old, previous, follow_symlinks=False)
                else:
                    print(relative, file=created)
                new = tmp / "replacement"
                if source is None:
                    new.symlink_to("../lib/hyprdrive/hyprdrive")
                elif isinstance(source, Path):
                    shutil.copy2(source, new)
                else:
                    new.write_text(source)
                    new.chmod(0o600)
                if dst.parent == native_dir and dst.name in native_build.NAMES:
                    if native_build.digest(new) != record["sha256"][dst.name]:
                        raise ValueError(f"Staged binary differs from build: {dst}")
                staged.append((dst, new, previous))

        attempted = []
        try:
            for entry in staged:
                dst, new, previous = entry
                attempted.append(entry)
                os.replace(new, dst)
            native_build.verify(native_dir, record)
        except BaseException as failure:
            errors = []
            for dst, new, previous in reversed(attempted):
                try:
                    # A signal can arrive after rename but before Python returns.
                    if os.path.lexists(new):
                        continue
                    if previous is None:
                        dst.unlink(missing_ok=True)
                    else:
                        os.replace(previous, dst)
                except OSError as error:
                    errors.append(f"{dst}: {error}")
            if errors:
                raise RuntimeError(f"Rollback incomplete. Restore from {backup}: " +
                                   " | ".join(errors)) from failure
            raise


def interrupt_install(signum, frame):
    raise InterruptedError(f"Installation interrupted by signal {signum}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--verify-native", action="store_true", help="rebuild and compare installed native files")
    parser.add_argument("--commit", help="independently reviewed full Git commit ID")
    action.add_argument("--apply", action="store_true", help="write profile and back up replaced files")
    args = parser.parse_args()
    subprocess.run(["omarchy-plugin-validate", str(ROOT)], check=True)
    expected = json.loads((ROOT / "hyprland.json").read_text())
    live = json.loads(subprocess.check_output(["hyprctl", "-j", "version"]))
    if any(live.get(k) != v for k, v in expected.items()):
        parser.error("Hyprland build differs from the captured native plugin. Rebuild first.")
    list(payload())
    if args.apply or args.verify_native:
        if not args.commit or len(args.commit) != 40 or native_build.git("rev-parse", "HEAD") != args.commit:
            parser.error("Pass --commit with the full reviewed SHA matching this checkout.")
        if native_build.git("status", "--porcelain", "--untracked-files=all"):
            parser.error("Use a clean checkout of the reviewed commit.")
        for sig in (signal.SIGTERM, signal.SIGHUP):
            signal.signal(sig, interrupt_install)
        with tempfile.TemporaryDirectory(prefix="pxldrive-native-") as folder:
            outputs = Path(folder)
            record = native_build.build(outputs, args.commit)
            print(json.dumps(record, indent=2))
            if args.verify_native:
                native_build.verify(Path.home() / ".local/lib/hyprdrive", record)
                print("Both installed native files match the fresh build.")
            else:
                install(Path.home(), outputs, record)
                print("Log out and back in to activate PXLdrive.")
    else:
        print("Manifest and Hyprland build match. Use --apply --commit <reviewed-sha> to build and install.")
