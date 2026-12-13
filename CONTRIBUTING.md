# Contributing to PXLdrive

PXLdrive is a modified version of Hyprdrive by dragosol. Work from the repository root. Keep one manifest and one installed plugin ID. Include all runtime dependencies in the same release and avoid component-level network updates.

1. Change the relevant module and add a regression test. Preserve the upstream notices, settings signature, author links and [credits](CREDITS.md).
2. Run `tests/check.sh` on Omarchy with Python 3, Lua, Qt 6 tools, Quickshell, g++ and hyprutils. Run `./install.py` to check the current compositor. Tests stage installation under a temporary home.
3. For native changes use a clean checkout with matching Hyprland development headers. Run `SCROLLOVERVIEW_BUILD_VERSION=0.2.1 make -C modules/overview hyprdrive.so`, then run scripts/symcheck.sh and scripts/keycheck.sh from modules/overview. Strip the verified build into runtime/hyprdrive.so in the checkout. Never overwrite a mapped library in place. Refresh hyprland.json only after testing the target build.
4. In a disposable compositor session check Super, Super + Tab, Alt + Tab in both directions, drag to an empty cell, dock settings, workspace changes and gesture reloads. Include the compositor version and test results with your change.
5. Update the version, changelog, attribution and SHA256SUMS before release. Verify the archive from a clean clone. Keep private window titles, machine paths and session data out of commits.

Run `tests/motion.sh` for offscreen, JavaScript, Lua and native motion tests. After reviewing payload changes run `tests/inventory.sh`, stage the release, then run `python3 tests/audit.py`. Refresh the full inventory using `git ls-files -z -- ':!SHA256SUMS' | LC_ALL=C sort -z | xargs -0 sha256sum > SHA256SUMS`. Check the staged diff before committing.
