"""Regression checks for settings shared with the shell."""
from pathlib import Path
import runpy
import tempfile
import tomllib

save = runpy.run_path(str(Path(__file__).resolve().parents[1] / "modules/switcher/settings.py"))["save"]
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory) / "shell.toml"
    save(path, "layout", "row")
    assert tomllib.loads(path.read_text()) == {"fathom": {"layout": "row"}}
    path.write_text('[other]\nlayout = "mine"\n[fathom] # settings\nlayout = "row" # keep\nunknown = 7\n[next]\nx = true\n')
    save(path, "layout", "stack")
    save(path, "card-padding", "0")
    save(path, "open-on-single", "true")
    assert tomllib.loads(path.read_text())["fathom"] == {
        "layout": "stack", "unknown": 7, "card-padding": 0, "open-on-single": True}
    save(path, "reset")
    assert "# keep" in path.read_text()
    assert tomllib.loads(path.read_text()) == {
        "other": {"layout": "mine"}, "fathom": {"unknown": 7}, "next": {"x": True}}
    link = path.with_name("linked")
    link.symlink_to(path)
    for target, key, value in [(link, "layout", "row"), (path, "layout", "other"),
                               (path, "unknown", "0"), (path, "card-padding", "-1")]:
        before = path.read_bytes()
        try:
            save(target, key, value)
        except ValueError:
            pass
        else:
            raise AssertionError(key)
        assert path.read_bytes() == before
    path.write_text("[broken")
    try:
        save(path, "layout", "row")
    except ValueError:
        pass
    else:
        raise AssertionError("Malformed TOML was accepted")
    assert path.read_text() == "[broken"
print("Switcher settings passed")
