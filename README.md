<p align="center">
  <img src="assets/pxldrive.png" width="100%" alt="A lime on roller skates and a peach on a hoverboard deliver windows through the PXLdrive galaxy">
</p>

<h1 align="center">🥗🛼 OMX-PXLdrive-LFS</h1>
<p align="center">
  <b>You left the terminal two windows east and one peach south.</b><br>
  A spatial desktop for Omarchy with one grid, one switcher and a very busy lime.<br>
  <sub>Quattro · <code>omx.pxldrive</code> · 0.2.1 · LinuxFruitSalad-HAZK</sub><br>
  <sub>PXLdrive is a modified version of Hyprdrive by dragosol.</sub>
</p>

<p align="center">
  <a href="#install">Install</a> · <a href="#showcase">Take a lap</a> · <a href="AUDIT.md">Under the hood</a> · <a href="#credits">Meet the growers</a>
</p>

### 🧪 What's in the fruit bowl?

```toml
[recipe]
lime  = "Super opens every workspace. Yes, even the one you forgot."
peach = "Super + Tab keeps the apps and peels off the workspace strip."
plum  = "Alt + Tab dives back through recently used windows."
spring = "360 ms, 25% bounce, 45% workspace travel"
```

## Showcase

These three animated diagrams show the controls. The gallery below shows the original projects in action.

<p align="center"><img src="assets/overview.gif" width="76%" alt="Super fits the current grid below the workspace strip"></p>

| 🍑 Move in two dimensions | 🫐 Follow your focus history |
| --- | --- |
| ![Moving a browser preview into an empty cell](assets/grid.gif) | ![Stepping through recent windows in depth](assets/switcher.gif) |
| **Super + Tab** opens just the application layer. Drag a preview into an empty cell. Occupied cells swap. | **Alt + Tab** moves forward. Add **Shift** to reverse. Release **Alt** to focus. |

### From the original kitchens

| Hyprdrive · overview | Omalattice · 2D layout |
| --- | --- |
| ![Hyprdrive overview](modules/overview/preview.png) | ![Omalattice grid](modules/grid/preview.png) |
| **Fathom · window switching** | **Tricky Tiles · motion controls** |
| ![Fathom demo](modules/switcher/docs/media/demo.webp) | ![Tricky Tiles panel](modules/motion/preview.png) |

<details>
<summary>🍮 Wiggle test · two more motion comparisons and a settings tour</summary>

**Window movement**

![Window animation comparison](modules/motion/docs/before-after-windows.gif)

**Workspace movement**

![Workspace animation comparison](modules/motion/docs/before-after-workspaces.gif)

![Animation settings tabs](modules/motion/docs/panel-tabs.png)

</details>

## Install

**Check compatibility first.** The bundled native library targets one Hyprland 0.57.2 build on x86-64. This changes your Hyprland configuration and loads native code into the compositor. Inspect the source and [audit notes](AUDIT.md) first. Use the complete checkout with Python 3.11 or newer.

```sh
git clone https://github.com/linuxfruitsaladai/OMX-PXLdrive-LFS.git
cd OMX-PXLdrive-LFS
./install.py
./install.py --apply
```

The installer checks release files, the manifest and running compositor build. Applying the profile installs one shell folder at ~/.config/omarchy/plugins/omx.pxldrive and the required Hyprland configuration and native helpers under ~/.config and ~/.local. It replaces legacy shell entries, leaving their original folders available for rollback. Existing shortcuts, dock pins and animation preferences managed by this profile are replaced with the packaged settings. Save work and sign out and back in to activate the new native build.

## Update

Run `./update.sh` from a clone with a configured upstream. It pulls one repository with fast-forward only and applies the profile. An extracted archive has no Git upstream. For archive installs, extract the next release and rerun its installer. Do not use the embedded projects' standalone installers or update scripts. Their READMEs and test fixtures document upstream history.

## Rollback

Each application backs up replaced files under ~/.local/state/pxldrive-backup-* and records new paths in created.txt. Review that list before removing added files, restore the saved .config and .local trees into your home, then sign out and back in. Changes made after the backup must be merged manually.

## Source

The single manifest loads Panel.qml, the layout service in modules/grid and the overlay in modules/switcher. modules/overview includes the modified native sources. modules/motion provides the animation controls. Native ABI names, Lua layout IDs, settings paths and shortcut protocol names are kept compatible with the original desktop. The old manifests under attribution are provenance records only. The patches are historical integration diffs already incorporated into the source.


## Credits

| Ingredient | Creator |
| --- | --- |
| [Hyprdrive](https://github.com/dragosol/hyprdrive-omarchy) · overview, dock and settings | [dragosol](https://github.com/dragosol), Hypr Development and scrolloverview contributors |
| [Omalattice](https://github.com/MaCleodWalker/omalattice) · grid and minimap | [MaCleod Walker](https://github.com/MaCleodWalker) and contributors, building on [kirollosatef’s Hyprscroll2D](https://github.com/kirollosatef/hyprscroll2d) |
| [Fathom](https://github.com/mtolhuys/fathom) · switcher | [Maarten Tolhuijs](https://github.com/mtolhuys) |
| [Tricky Tiles](https://github.com/denonmaryland/omarchy-tricky-tiles) · springs and previews | [denonmaryland](https://github.com/denonmaryland) |

The gallery images and motion comparisons come from those projects. The banner and three animated diagrams were created for PXLdrive. [Licenses and credits](CREDITS.md) · [Contribute](CONTRIBUTING.md) · [Changes](CHANGELOG.md)
