"""Build both desktop executables from Git objects in a fresh directory."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tarfile

ROOT = Path(__file__).resolve().parent
NAMES = ("hyprdrive.so", "hyprdrive-ime")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=ROOT, text=True).strip()


def build(work, revision):
    if git("rev-parse", "HEAD") != revision or len(revision) != 40:
        raise ValueError("Checkout differs from the selected commit")
    archive = work / "source.tar"
    with archive.open("xb") as output:
        subprocess.run(["git", "--no-replace-objects", "archive", revision + ":modules/overview",
                        "Makefile", "HYPRLAND_VERSION", "scripts", "src", "assets", "ui/ime"],
                       cwd=ROOT, stdout=output, check=True)
    source = work / "source"
    with tarfile.open(archive) as bundle:
        for item in bundle:
            if not (item.isfile() or item.isdir()):
                raise ValueError(f"Unexpected native source entry: {item.name}")
        bundle.extractall(source, filter="data")
    # Reuse the forced header only inside this new build. Keep temporary paths
    # out of debug data and __FILE__ so a second build can be compared.
    (source / "release.mk").write_text("""include Makefile
CXXFLAGS := $(filter-out -g,$(CXXFLAGS)) -ffile-prefix-map=$(CURDIR)=.
CC := gcc -ffile-prefix-map=$(CURDIR)=.
$(OBJS): | src/core/HyprCompat.hpp.gch
src/core/HyprCompat.hpp.gch: src/core/HyprCompat.hpp | $(VERSION_HEADER)
	$(CXX) $(filter-out -include src/core/HyprCompat.hpp,$(CXXFLAGS)) -x c++-header $< -o $@
""")
    env = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "SOURCE_DATE_EPOCH": "0",
           "SCROLLOVERVIEW_BUILD_VERSION": json.loads(git("show", revision + ":manifest.json"))["version"]}

    def run(*args):
        subprocess.run(args, cwd=source, env=env, check=True)

    expected = json.loads(git("show", revision + ":hyprland.json"))["version"]
    run("pkg-config", "--exact-version=" + expected, "hyprland")
    print(f"Building native files from {revision} in {source}", flush=True)
    run("make", "-s", "-f", "release.mk", "-j" + str(min(6, os.cpu_count() or 1)),
        "hyprdrive.so", ".build/hyprdrive-ime")
    run("bash", "scripts/symcheck.sh")
    run("bash", "scripts/keycheck.sh")
    for name, obj in zip(NAMES, ("hyprdrive.so", ".build/hyprdrive-ime")):
        path = work / name
        run("strip", "--strip-unneeded", "-o", str(path), obj)
        path.chmod(0o755)
        headers = subprocess.check_output(["readelf", "-Wl", path], env=env)
        if b"GNU_RELRO" not in headers or not any(b"GNU_STACK" in line and b"RWE" not in line
                                                  for line in headers.splitlines()):
            raise ValueError(f"Unexpected ELF protection flags for {name}")
    record = {
        "commit": revision,
        "overview_tree": git("rev-parse", revision + ":modules/overview"),
        "hyprland": expected,
        "compiler": subprocess.check_output(["g++", "-dumpfullversion"], env=env, text=True).strip(),
        "sha256": {name: digest(work / name) for name in NAMES},
    }
    (work / "native-build.json").write_text(json.dumps(record, indent=2) + "\n")
    return record


def verify(directory, record):
    for name in NAMES:
        path = directory / name
        if path.is_symlink() or not path.is_file() or digest(path) != record["sha256"][name]:
            raise ValueError(f"Native build mismatch: {path}")
    receipt = directory / "native-build.json"
    if receipt.is_symlink() or json.loads(receipt.read_text()) != record:
        raise ValueError(f"Build record mismatch: {receipt}")
