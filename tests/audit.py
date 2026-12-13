"""Repository hygiene checks. Run from the project root after staging."""
import ast
import hashlib
import json
import os
from pathlib import Path
import subprocess
from collections import Counter

files = [Path(p) for p in subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0") if p]
counts = Counter()
for path in files:
    if path.is_symlink() or not path.is_file() or path.stat().st_mode & 0o6002:
        raise ValueError(f"Unexpected permissions or type: {path}")
    data = path.read_bytes()
    if os.fsencode(Path.home()) + b"/" in data:
        raise ValueError(f"Local home path: {path}")
    if data.startswith(b"\x7fELF"):
        counts["ELF"] += 1
        if str(path) not in {"runtime/hyprdrive.so", "runtime/hyprdrive-ime"}:
            raise ValueError(path)
        headers = subprocess.check_output(["readelf", "-Wl", path])
        assert b"GNU_RELRO" in headers
        assert all(b"RWE" not in l for l in headers.splitlines() if b"GNU_STACK" in l)
    elif data.startswith(b"MZ"):
        counts["PE fixtures"] += 1
        assert path.is_relative_to("modules/overview/tests/fixtures/identity")
    elif path.suffix == ".py" or data.startswith(b"#!/usr/bin/env python3"):
        ast.parse(data, filename=str(path))
        counts["Python"] += 1
    elif data.startswith((b"#!/bin/bash", b"#!/usr/bin/env bash")):
        subprocess.run(["bash", "-n", path], check=True)
        counts["Bash"] += 1
    elif path.suffix == ".lua":
        subprocess.run(["luac", "-p", path], check=True)
        counts["Lua"] += 1
    elif path.suffix == ".json":
        json.loads(data)
        counts["JSON"] += 1
    if path.suffix == ".md" and path.parent == Path("."):
        import re
        for link in re.findall(r'(?:\]\(|src=")([^)"\s]+)', data.decode()):
            if not link.startswith(("http", "#")):
                assert Path(link.split("#")[0]) in files, link
print(len(files), "files checked", dict(counts))
