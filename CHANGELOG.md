# PXLdrive changes

PXLdrive is a modified version of Hyprdrive by dragosol.

## 0.2.2

- Build the compositor library and input helper from the selected commit, with an independent rebuild check for installed files.
- Open all four components from one PXLdrive bar icon and searchable sidebar.
- Add a Window Switcher editor with per-user TOML overrides and theme reset.
- Keep both overview launch actions in the context menu and preserve the existing shortcuts.

## 0.2.1

- Suspend background grid polling and share workspace bounds across previews.
- Limit retained snapshots to 16, keep the 640-pixel edge and reuse preview spring parameters.
- Install only release files, check their hashes and exclude standalone updater logic from the installed CLI.

## 0.2.0

- One plugin ID, one bar entry, one service and one switcher overlay in a single checkout.
- Unified controls and local contribution guide with original author credits.
- Installer migrates the previous four shell entries and supports repeat installation.
- Preserves the spatial layout, application-only view and gesture fix from 0.1.0.
