# PXLdrive 0.2.1 review

This review covers the tracked repository, installer and animation paths. It combines automated file checks, manual inspection of selected code, offscreen tests and native math tests. It does not certify the code or measure whole-desktop CPU usage, GPU memory, latency or dropped frames.

## Installation and repository

- The old installer copied the whole working tree, including local extras, tests and media. The installer now reads [the runtime inventory](PAYLOAD.sha256) and verifies its hashes before writing. A changed, missing or linked source fails preflight. Destination checks reject linked files except the managed CLI link and reject parent paths resolving outside the home. Updates still require a trusted checkout. A checksum shipped beside its files cannot authenticate the publisher.
- The installed native helper now loads from the user library directory. The installed CLI no longer includes the standalone project's download, install or update commands. The original development tools are retained in the source tree.
- Repository inspection checks file types, permissions, links, local home paths, scripting syntax, root documentation links and rejects tracked ELF binaries. The installer builds the compositor library and input helper from the pinned commit, checks ELF protection flags and records both hashes. [Independent verification](README.md#verify-both-installed-native-files) rebuilds and compares both installed files directly. The 13 PE files are small identity-test fixtures excluded from installation.
- A detect-secrets scan and manual triage found no confirmed credentials. Entropy hits included the Hyprland commit, C++ symbol names and fixture data. Scanners can miss credentials.
- The shell and native library run with user privileges. Window previews can display private content. The optional online icon browser contacts external services. Profile application stages the files and rolls back failed replacements. A forced kill or power loss may require manual recovery. Review the backup instructions before applying.

## Animation work

| Path | Change | Trade-off or scope |
| --- | --- | --- |
| Grid service | Gate the 180 ms timer and event refreshes on open or dragging state. Refresh on entry and coalesce events. | Removes about 5.6 timer ticks per second while closed. Each tick previously requested monitor, workspace and window lists. Startup and drop events still refresh. |
| Grid thumbnails | Index windows by address and avoid restarting a transition already headed to the same endpoint. | One lookup table per refresh replaces repeated linear searches. |
| Native strip | Fit bounds once per workspace cell traversal and reuse them for matching thumbnails and hit tests. | For 20 ordinary previews in one lattice cell, the fit scans the window list once instead of 20 times. Scratchpad and exceptional windows use the fallback. |
| Switcher | Keep 16 snapshots instead of 24, still up to 640 pixels per edge. | At 640 × 640 and four bytes per pixel, the maximum raw retained image estimate drops from 37.5 to 25 MiB. Older windows may need a fresh capture. This excludes pending grabs and texture overhead. |
| Motion panel | Bind the spring specification to duration and bounce. | Avoids recreating the parameter object every animation tick. Keeps the original timing, easing and overshoot. |

## Reproduce

Run `python3 tests/audit.py`, `tests/check.sh` and `tests/motion.sh` from a clone. Run `sha256sum --quiet -c SHA256SUMS` to verify the release inventory. Tests require the Omarchy shell, Quickshell, Lua, Qt 6 tools, Node, a C++23 compiler and hyprutils. The mock tests do not exercise real compositor input. For live evaluation use a disposable session on the matching build and compare idle, switching and dragging under identical workloads.
