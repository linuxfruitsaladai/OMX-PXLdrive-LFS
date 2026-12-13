import json
import os
import subprocess
import runpy
import tempfile
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
import native_build
installer = runpy.run_path(str(root / "install.py"))


def install_fixture(home):
    # Exercise the transaction without compiling the entire compositor in every unit test.
    with tempfile.TemporaryDirectory() as tmp:
        outputs = Path(tmp)
        hashes = {}
        for name in native_build.NAMES:
            (outputs / name).write_text("fixture " + name)
            hashes[name] = native_build.digest(outputs / name)
        record = {"commit": "a" * 40, "sha256": hashes}
        (outputs / "native-build.json").write_text(json.dumps(record))
        installer["install"](home, outputs, record)
        native_build.verify(home / ".local/lib/hyprdrive", record)


with tempfile.TemporaryDirectory() as tmp:
    home = Path(tmp)
    shell = home / ".config/omarchy/shell.json"
    lua = home / ".config/hypr/hyprland.lua"
    for p in [shell, lua]:
        p.parent.mkdir(parents=True, exist_ok=True)
    shell.write_text('{"version":1,"bar":{"layout":{"left":[{"id":"io.github.macleodwalker.omalattice"}],"tray":[{"id":"dragos.hyprdrive"},{"id":"io.github.denonmaryland.tricky-tiles"}]}},"plugins":[{"id":"other"},{"id":"io.github.mtolhuys.fathom"}],"disabledPlugins":["dragos.hyprdrive"]}')
    lua.write_text('require("default.hypr.omarchy")\n')
    for _ in range(2):
        install_fixture(home)
        settings = json.loads(shell.read_text())
        assert settings["plugins"][0]["id"] == "other"
        assert not settings["disabledPlugins"]
        assert shell.read_text().count("omx.pxldrive") == 1
        assert not any(name in shell.read_text() for name in installer["LEGACY"])
        plugins = home / ".config/omarchy/plugins"
        manifest = plugins / "omx.pxldrive/manifest.json"
        assert list(plugins.rglob("manifest.json")) == [manifest]
        for file in json.loads(manifest.read_text())["entryPoints"].values():
            assert (manifest.parent / file).is_file()
        assert "omx.pxldrive/modules/switcher" in (lua.parent / "lattice-overview.lua").read_text()
        for marker in ["default.hypr.omarchy", "hypr.hyprdrive", "tricky-tiles.lua", "hypr.lattice-overview"]:
            assert lua.read_text().count(marker) == 1
        assert (home / ".local/bin/hyprdrive").is_file()
        assert str(home) in (home / ".local/state/hyprdrive/stacks").read_text()
        assert "workspace_swipe = false" in (home / ".config/omalattice/config.lua").read_text()
    assert len(list((home / ".local/state").glob("pxldrive-backup-*/.config/omarchy/shell.json"))) == 2
    print("Install and repeat install passed")
    assert not (manifest.parent / "modules/overview/tests").exists()
    assert not (manifest.parent / "assets").exists()
    subprocess.run([root / "tests/qml.sh"], env={**os.environ, "PXL_ROOT": str(manifest.parent)}, check=True)
    linked = manifest.parent / "Panel.qml"
    linked.unlink()
    linked.symlink_to(home / "do-not-touch")
    try:
        install_fixture(home)
    except ValueError as error:
        assert "linked file" in str(error)
    else:
        raise AssertionError("linked file was accepted")
    assert linked.is_symlink()
    print("Runtime filter and symlink guard passed")


def check_recovery(mode):
    from unittest.mock import patch
    import shutil

    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        shell = home / ".config/omarchy/shell.json"
        lua = home / ".config/hypr/hyprland.lua"
        binary = home / ".local/lib/hyprdrive/hyprdrive.so"
        link = home / ".local/bin/hyprdrive"
        for path in (shell, lua, binary, link):
            path.parent.mkdir(parents=True, exist_ok=True)
        shell.write_text("{}")
        lua.write_text("-- existing config")
        binary.write_bytes(b"old library")
        binary.chmod(0o750)
        link.symlink_to("../old-cli")

        def snapshot():
            return {p: os.readlink(p) if p.is_symlink() else (p.read_bytes(), p.stat().st_mode)
                    for p in home.rglob("*") if (p.is_file() or p.is_symlink())
                    and not any(part.startswith("pxldrive-backup-") for part in p.parts)}

        before = snapshot()
        replace, copy = os.replace, shutil.copy2
        writes = []

        def checked_replace(src, dst):
            writes.append(dst)
            if dst == lua and mode == "rename":
                raise OSError("injected failure")
            replace(src, dst)
            if dst == lua and mode == "interrupt" and src.name == "replacement":
                raise KeyboardInterrupt

        def checked_copy(src, dst, **kwargs):
            if mode == "copy" and src == lua:
                raise OSError("injected failure")
            return copy(src, dst, **kwargs)

        with patch.object(os, "replace", checked_replace), patch.object(shutil, "copy2", checked_copy):
            try:
                install_fixture(home)
            except (OSError, KeyboardInterrupt) as error:
                assert isinstance(error, KeyboardInterrupt) if mode == "interrupt" else str(error) == "injected failure"
            else:
                raise AssertionError("Expected injected failure")
        assert (not writes) if mode == "copy" else (shell in writes and binary in writes)
        assert snapshot() == before, mode
        backup = next((home / ".local/state").glob("pxldrive-backup-*"))
        assert (backup / binary.relative_to(home)).read_bytes() == b"old library"


for mode in ("copy", "rename", "interrupt"):
    check_recovery(mode)
print("Staging failure, late rename failure and interrupt recovery passed")

with tempfile.TemporaryDirectory() as tmp:
    directory = Path(tmp)
    hashes = {}
    for name in native_build.NAMES:
        (directory / name).write_text(name)
        hashes[name] = native_build.digest(directory / name)
    record = {"commit": "b" * 40, "sha256": hashes}
    receipt = directory / "native-build.json"
    receipt.write_text(json.dumps(record))
    native_build.verify(directory, record)
    for name in native_build.NAMES:
        path = directory / name
        path.write_text("modified")
        # A modified local receipt must not authorize changed bytes.
        receipt.write_text(json.dumps({"sha256": {name: native_build.digest(path)}}))
        try:
            native_build.verify(directory, record)
        except ValueError as error:
            assert name in str(error)
        else:
            raise AssertionError("Altered native file accepted")
        path.write_text(name)
print("Both native file tamper checks passed")
