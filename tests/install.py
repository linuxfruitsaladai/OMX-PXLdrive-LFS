import json
import os
import subprocess
import runpy
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
installer = runpy.run_path(str(root / "install.py"))
with tempfile.TemporaryDirectory() as tmp:
    home = Path(tmp)
    shell = home / ".config/omarchy/shell.json"
    lua = home / ".config/hypr/hyprland.lua"
    for p in [shell, lua]:
        p.parent.mkdir(parents=True, exist_ok=True)
    shell.write_text('{"version":1,"bar":{"layout":{"left":[{"id":"io.github.macleodwalker.omalattice"}],"tray":[{"id":"dragos.hyprdrive"},{"id":"io.github.denonmaryland.tricky-tiles"}]}},"plugins":[{"id":"other"},{"id":"io.github.mtolhuys.fathom"}],"disabledPlugins":["dragos.hyprdrive"]}')
    lua.write_text('require("default.hypr.omarchy")\n')
    for _ in range(2):
        installer["install"](home)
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
        installer["install"](home)
    except ValueError as error:
        assert "linked file" in str(error)
    else:
        raise AssertionError("linked file was accepted")
    assert linked.is_symlink()
    print("Runtime filter and symlink guard passed")
