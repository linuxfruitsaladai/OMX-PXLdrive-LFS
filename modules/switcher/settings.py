"""Edit the simple [fathom] table consumed by Omarchy's Color singleton."""
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import tomllib

CHOICES = {"layout": ("row", "stack"), "card-fit": ("window", "screen")}
FLAGS = {"show-scratchpads", "open-on-single", "card-background"}
SIZES = {"border-width", "corner-radius", "card-padding"}
KEYS = FLAGS | SIZES | CHOICES.keys()


def update(source, key, value=""):
    expected = tomllib.loads(source)
    if key == "reset" and "fathom" not in expected:
        return source
    table = expected.setdefault("fathom", {})
    if not isinstance(table, dict):
        raise ValueError("Expected a [fathom] table")
    if key == "reset":
        for name in KEYS:
            table.pop(name, None)
    elif key in CHOICES and value in CHOICES[key]:
        table[key] = value
    elif key in FLAGS and value in ("true", "false"):
        table[key] = value == "true"
    elif key in SIZES and value.isdecimal() and 0 <= int(value) <= 512:
        table[key] = int(value)
    else:
        raise ValueError("Invalid switcher setting")

    lines = source.splitlines(keepends=True)
    start = next((i+1 for i, line in enumerate(lines)
                  if re.fullmatch(r"\[fathom\]\s*(?:#.*)?", line.strip())), None)
    newline = "\r\n" if "\r\n" in source else "\n"
    if start is None:
        lines.append((newline if source else "") + "[fathom]" + newline)
        start = len(lines)
    found = False
    for i in range(start, len(lines)):
        if lines[i].lstrip().startswith("["):
            break
        match = re.match(r"^([ \t]*)([\w-]+)([ \t]*=[ \t]*)([^#\r\n]*?)([ \t]*(?:#.*)?)$", lines[i].rstrip("\r\n"))
        if not match:
            continue
        indent, name, sep, _, tail = match.groups()
        if name in KEYS and key == "reset":
            lines[i] = indent + tail.lstrip() + newline if "#" in tail else ""
        elif name == key and key in KEYS:
            lines[i] = indent + key + sep + json.dumps(table[key]) + tail + newline
            found = True
    if key != "reset" and not found:
        if not lines[start-1].endswith("\n"):
            lines[start-1] += newline
        lines.insert(start, f"{key} = {json.dumps(table[key])}{newline}")
    result = "".join(lines)
    if tomllib.loads(result) != expected:
        raise ValueError("Unsupported shell.toml format")
    return result


def save(path, *args):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError("Expected a regular file")
    original = path.read_bytes() if path.exists() else None
    data = update((original or b"").decode(), *args).encode()
    if data == (original or b""):
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temporary = Path(tmp.name)
        try:
            tmp.write(data)
            tmp.flush()
            if path.is_symlink() or (path.read_bytes() if path.exists() else None) != original:
                raise ValueError("Configuration changed during edit")
            if original is not None:
                temporary.chmod(stat.S_IMODE(path.stat().st_mode) & 0o777)
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    try:
        save(Path.home() / ".config/omarchy/shell.toml", *sys.argv[1:])
    except (OSError, ValueError, TypeError) as error:
        sys.exit(str(error))
