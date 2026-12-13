# PXLdrive 0.2.0

PXLdrive is a modified version of Hyprdrive by dragosol. One Omarchy extension, `omx.pxldrive`, combines the workspace overview, spatial grid, window switcher and motion controls. See [credits](CREDITS.md) and [contributing](CONTRIBUTING.md).

| Control | Action |
| --- | --- |
| Super or click PXL | Full workspace overview with live previews, dock and search |
| Super + Tab or right-click PXL | Application grid with drag and drop, without the workspace strip |
| Alt + Tab / Alt + Shift + Tab | Switch windows forward / backward |
| Grid, P and motion buttons | Layout, overview and spring settings |

The captured profile uses workspaces 1 and 2, Lively motion at 360 ms with 25% bounce and 45% travel, and no motion-plugin swipes. The grid uses workspace_swipe = false because this Omarchy setup has separate left and right gestures. Personal window titles and session history are excluded.

## Install from a single checkout

Clone the PXLdrive repository once or extract the complete archive. Run these commands in its root on an existing Omarchy desktop with Python 3 and the Lua configuration. The included native library requires the Hyprland 0.57.2 build recorded in hyprland.json.

```sh
./install.py
./install.py --apply
```

The first command validates the manifest and running compositor build. The second installs one shell folder at ~/.config/omarchy/plugins/omx.pxldrive and the required Hyprland configuration and native helpers under ~/.config and ~/.local. It replaces legacy shell entries, leaving their original folders available for rollback. Existing shortcuts, dock pins and animation preferences managed by this profile are replaced with the packaged settings. Save work and sign out and back in to activate the new native build.

## Update

Run `./update.sh` from a clone with a configured upstream. It pulls one repository with fast-forward only and applies the profile. An extracted archive has no Git upstream. For archive installs, extract the next release and rerun its installer. Do not use the embedded projects' standalone installers or update scripts. Their READMEs and test fixtures document upstream history.

## Rollback

Each application backs up replaced files under ~/.local/state/pxldrive-backup-* and records new paths in created.txt. Review that list before removing added files, restore the saved .config and .local trees into your home, then sign out and back in. Changes made after the backup must be merged manually.

## Source

The single manifest loads Panel.qml, the layout service in modules/grid and the overlay in modules/switcher. modules/overview includes the modified native sources. modules/motion provides the animation controls. Native ABI names, Lua layout IDs, settings paths and shortcut protocol names are kept compatible with the original desktop. The old manifests under attribution are provenance records only. The patches are historical integration diffs already incorporated into the source.
