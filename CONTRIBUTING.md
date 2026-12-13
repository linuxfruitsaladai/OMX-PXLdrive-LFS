# Contributing to PXLdrive

PXLdrive is a modified version of Hyprdrive by dragosol. Work from the repository root. Keep one manifest and one installed plugin ID. Include all runtime dependencies in the same release and avoid component-level network updates.

1. Change the relevant module and add a regression test. Preserve the upstream notices, settings signature, author links and [credits](CREDITS.md).
2. Run `tests/check.sh` on Omarchy with Python 3, Lua, Qt 6 tools, Quickshell, g++ and hyprutils. Run `./install.py` to check the current compositor. Tests stage installation under a temporary home.
3. For native changes use a clean checkout with matching Hyprland development headers. Run `SCROLLOVERVIEW_BUILD_VERSION=0.2.1 make -C modules/overview hyprdrive.so`, then run scripts/symcheck.sh and scripts/keycheck.sh from modules/overview. Strip the verified build into runtime/hyprdrive.so in the checkout. Never overwrite a mapped library in place. Refresh hyprland.json only after testing the target build.
4. In a disposable compositor session check Super, Super + Tab, Alt + Tab in both directions, drag to an empty cell, dock settings, workspace changes and gesture reloads. Include the compositor version and test results with your change.
5. Update the version, changelog, attribution and SHA256SUMS before release. Verify the archive from a clean clone. Keep private window titles, machine paths and session data out of commits.

Run `tests/motion.sh` for offscreen, JavaScript, Lua and native motion tests. After reviewing payload changes run `tests/inventory.sh`, stage the release, then run `python3 tests/audit.py`. Refresh the full inventory using `git ls-files -z -- ':!SHA256SUMS' | LC_ALL=C sort -z | xargs -0 sha256sum > SHA256SUMS`. Check the staged diff before committing.

## Runtime map

| Area | Start here | What to follow |
| --- | --- | --- |
| Shell registration | `manifest.json`, `Panel.qml` | Three entry points share one enabled ID. The bar holds the launcher and child controls. |
| Configuration | `install.py`, `config/hypr/hyprdrive.lua` | Profile placement, backup, numbered native fragments, motion loader and final shortcut bridge. |
| Grid | `modules/grid/Service.qml`, `integration/plugin.lua` under that module | Bootstrap on shell start and compositor reload, restore workspace selection, register grid behavior and publish state. |
| Overview | `modules/overview/src/overview/` | Open and close lifecycle, workspace cards, previews and drag targets. |
| Switcher | `modules/switcher/hypr/fathom.lua`, `modules/switcher/src/Fathom.qml` | Alt chord, temporary submap, focus history, capture tickets and overlay lifetime. |
| Motion | `modules/motion/TrickyTiles.qml`, `helpers/control.py`, `hypr/module.lua` under that module | The panel edits the model. The helper renders the Lua rules. The preview uses the shared spring equations. |

### Startup and ownership

The native fragment loader reads numbered Lua files in order. The 00 fragment loads the native library during config parsing and defines the loaded check. Theme, geometry, rules and keys follow. The 40 fragment contains generated panel bindings. The separate motion loader applies switching preferences. The final lattice bridge loads switcher keys, exposes the native overview function and binds Super + Tab when the plugin is present.

The shell loads the grid service independently of the bar. Its delayed bootstrap invokes the layout integration through Hyprland and repeats after config reload. The switcher overlay stays available to receive shortcuts. Keep the shell ID, native plugin name, Lua layout ID and IPC targets distinct. Renaming just one of these without updating its callers can disable input even when the UI still loads.

### Preview and drag invariants

- `OverviewOpen.cpp` selects the native mode. The `apps all` action requests the application layer across participating monitors. `toggle all` requests the full view. Keep the saved strip preference intact while the application mode is active.
- `LatticeFit.hpp` computes one bounding rectangle from valid target geometry. Scaling both axes uniformly preserves relative positions and holes. `GridLayout.cpp` and `OverviewStrip.cpp` use the spatial path only on matching workspaces. Test a tall grid as well as a wide one.
- `OverviewStrip.cpp` shares a fit during a cell traversal. Drawing and pointer hit testing must use the same coordinate system. Avoid retaining compositor window references after the pass.
- `OverviewDrag.cpp` and `LatticeDrop.hpp` choose horizontal and vertical anchors independently for same-workspace grid drops. Check empty cells, occupied cells, outside edges, a window closing during dragging and cross-workspace drops. Keep the standard non-grid path working.
- The layout's own thumbnail view and the native application layer have independent rendering paths. A change to fallback tile sizing may have no effect on the native overview.

### CPU and memory checks

Keep the grid refresh timer dormant while the layout overlay is closed. Preserve the event-driven refresh on entry and during gestures. Switcher grabs finish asynchronously. Reject outdated results after a window has closed or an address has been reused. The 16-entry snapshot bound applies to retained images and is separate from in-flight work. Motion preview settings should update when the controls change without recalculating the spring definition every frame.

Use the [sampling guide](README.md#measure-cpu-memory-and-animation) with a fixed output configuration. Compare before and after with the same windows. Report the build that actually loaded, the sampling interval, CPU units and memory metric. Separate desktop-wide results from isolated tests. A passing math test cannot establish on-screen frame pacing.

## Native rebuild

Build from an independent checkout. Use a C++23 compiler supporting the Makefile's embed flags, GNU Make, pkg-config, binutils and matching Hyprland development headers. The Makefile queries pixman, DRM, Hyprland, Pango/Cairo, libinput, udev, Wayland, xkbcommon, systemd, GIO and Lua. Its Lua detection script selects the ABI used by the compositor. The input helper also needs Wayland client development files and the protocol scanner.

The release path is [native_build.py](native_build.py). It exports the selected commit’s Makefile, Hyprland version file, scripts, C++ sources, embedded assets, C helper and Wayland protocol definitions. GNU Make builds the library and helper in one temporary tree. A build-local precompiled header speeds up C++ compilation. The build runs symbol and key checks, strips both outputs and checks their ELF stack and RELRO flags. No existing build directory or runtime binary is reused.

Use a clean checkout of the independently reviewed 40-character commit. Run the following in a compatible Omarchy session to exercise two fresh builds against an isolated test home. It takes longer than the fixture-based installer suite.

```bash
tests/native.sh "$reviewed"
```

The integration test compares both installed binaries with the second build. The compiler, system headers, linker, scanner, Git and local OS remain trusted inputs. This is local rebuild verification. The JSON record is unsigned. Follow the [installed verification steps](README.md#verify-both-installed-native-files) for a real profile.

For a different Hyprland build, review API changes before compiling and test against that exact running compositor. Record the tested version and commit in `hyprland.json`. Keep the manifest, native build version and CLI version strings synchronized. The integration patches are historical records. Do not apply them again.

## Test and release sequence

| Command | Coverage |
| --- | --- |
| `tests/inventory.sh` | Regenerates the installable file list and digests. Review every new file, including assets matched by globs. |
| `tests/check.sh` | Temporary-home install and migration, repeat installation, destination link guard, Quickshell loading, manifest, Lua and geometry checks. |
| `tests/motion.sh` | Node logic and spring tests, offscreen switcher and drag tests, Lua layout checks and native motion and grid tests. |
| `python3 tests/audit.py` | Checks tracked files, basic file permissions and types, local paths, script syntax and root document links, and rejects tracked ELF files. Run after staging new files. |
| `./install.py` | Validates the shell manifest, live Hyprland version and commit, and release payload. No deployment occurs without the apply flag. |

The root README, credits, changelog, audit and contribution guide are installed files. A documentation-only change to any of them requires both checksum lists to be refreshed. Generate the payload list first. Stage all intended files, then generate the repository inventory last so it includes the updated payload list. Inspect the staged diff and run `sha256sum --quiet -c SHA256SUMS` from a clean clone. The full list deliberately excludes itself.

For a bug report include the exact revision, layout, number of outputs, scaling, refresh rate, action sequence, expected behavior and actual behavior. Redact window titles, personal paths and private workspace names. For motion issues include the test duration, frame percentiles and whether the problem occurs on AC, battery or both.
