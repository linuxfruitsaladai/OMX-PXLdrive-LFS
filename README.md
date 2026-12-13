<p align="center">
  <img src="assets/pxldrive.png" width="100%" alt="A lime on roller skates and a peach on a hoverboard deliver windows through the PXLdrive galaxy">
</p>

<h1 align="center">🥗🛼 PXLdrive</h1>
<p align="center">
  <b>You left the terminal two windows east and one peach south.</b><br>
  A spatial desktop for Omarchy with one grid, one switcher and a very busy lime.<br>
  <sub>Quattro · <code>omx.pxldrive</code> · 0.2.2 · LinuxFruitSalad-HAZK</sub><br>
  <sub>PXLdrive is a modified version of Hyprdrive by dragosol.</sub>
</p>

<p align="center">
  <a href="#install">Install</a> · <a href="#showcase">Take a lap</a> · <a href="AUDIT.md">Under the hood</a> · <a href="#credits">Meet the growers</a>
</p>

**Guide** · [First five minutes](#first-five-minutes) · [Controls](#controls) · [Customization](#customization) · [Health checks](#health-checks) · [Troubleshooting](#troubleshooting) · [Benchmark](#measure-cpu-memory-and-animation) · [Update](#update) · [Rollback](#rollback) · [Source](#source)

### 🧪 What's in the fruit bowl?

```toml
[recipe]
lime  = "Super opens every workspace. Yes, even the one you forgot."
peach = "Super + Tab keeps the apps and peels off the workspace strip."
plum  = "Alt + Tab dives back through recently used windows."
spring = "360 ms, 25% bounce, 45% workspace travel"
```

## Showcase

Start with the keyboard shortcuts below. For illustrated settings demos, jump to [grid spacing](#grid-settings), [Alt + Tab layouts](#switcher-appearance) or [motion presets](#animation-and-power).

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

**Check compatibility first.** The source build targets one Hyprland 0.57.2 build on x86-64. This changes your Hyprland configuration and loads native code into the compositor. Inspect the source and [audit notes](AUDIT.md) first. Use the complete checkout with Git and Python 3.12 or newer.

### Select a reviewed commit

For both installation and updates, obtain the full 40-character commit ID from an approved marketplace snapshot or a revision you have independently reviewed. A pending submission has no marketplace approval. Never substitute a branch, tag or the latest upstream revision. The bundled checksums detect corruption but cannot establish who reviewed a revision.

In Bash, replace the placeholder below with that ID. This creates a new directory and checks out only the selected commit. It runs no project code. Stop if any command fails.

```bash
reviewed='REPLACE_WITH_REVIEWED_COMMIT'
[[ "$reviewed" =~ ^[0-9a-f]{40}$ ]] &&
mkdir "PXLdrive-$reviewed" &&
cd "PXLdrive-$reviewed" &&
git init -q &&
git fetch --no-tags --depth=1 https://github.com/linuxfruitsaladai/OMX-PXLdrive-LFS.git "$reviewed" &&
git checkout --detach FETCH_HEAD &&
test "$(git rev-parse HEAD)" = "$reviewed" &&
test -z "$(git status --porcelain)" &&
printf 'Checked out %s\n' "$reviewed"
```

Continue only if the printed ID matches your independent record. Keep this terminal open for the next steps.

The installer checks release files, the manifest and running compositor build. Applying the profile installs one shell folder at ~/.config/omarchy/plugins/omx.pxldrive and the required Hyprland configuration and native helpers under ~/.config and ~/.local. It replaces legacy shell entries, leaving their original folders available for rollback. Existing shortcuts, dock pins and animation preferences managed by this profile are replaced with the packaged settings. Save work and sign out and back in to activate the new native build.

### Compatibility and preflight

Use the regular user account that owns the running Hyprland session. Keep the clone separate from the installed plugin directory. The profile assumes standard home directories, a working Omarchy shell, Quickshell, a Lua Hyprland configuration and access to the running compositor through hyprctl. A standalone plugin folder cannot install the native library or desktop bindings.

The installer compiles both native files locally. Use a clean Git checkout with matching Hyprland headers, GCC with C++23 and `#embed` support, Make, binutils, pkgconf, the Wayland scanner and the [development libraries](CONTRIBUTING.md#native-rebuild). A source ZIP alone lacks the Git objects needed for verification. Allow several minutes for compilation.

Run these checks inside the checkout before applying the profile. The last command checks release files and compatibility without installing.

```bash
uname -m
python3 --version
command -v hyprctl omarchy-plugin-validate qs git gcc g++ make pkg-config strip readelf wayland-scanner
test -f ~/.config/omarchy/shell.json && test -f ~/.config/hypr/hyprland.lua && echo "Desktop files found"
hyprctl -j version
cat hyprland.json
[[ "$reviewed" =~ ^[0-9a-f]{40}$ ]] &&
test "$(git rev-parse HEAD)" = "$reviewed" &&
test -z "$(git status --porcelain)" &&
sha256sum --quiet -c SHA256SUMS &&
./install.py
```

This profile supports x86-64, Hyprland 0.57.2, commit `11cbc6c577b84ffb1edf4df3fc5b6128c3ae6947`. The installer compares the version and commit. Check architecture separately. If these differ, stop before applying. See the [native build notes](CONTRIBUTING.md) for the development route. Changing the recorded commit alone cannot make a library compatible.

### Apply the profile

Review the file list below and save any custom preferences you want to merge later. Once preflight passes, run this from the checkout as your normal user.

```bash
[[ "$reviewed" =~ ^[0-9a-f]{40}$ ]] &&
test "$(git rev-parse HEAD)" = "$reviewed" &&
test -z "$(git status --porcelain)" &&
./install.py --apply --commit "$reviewed"
```

Keep the printed backup path. After signing out and back in, [check the installation](#health-checks) and try the [five-minute walkthrough](#first-five-minutes).

### Verify both installed native files

PXLdrive ships no precompiled compositor library or input helper. Before writing to your profile, the installer exports the native sources from the specified Git commit, compiles both files in a fresh directory, and checks their staged and installed SHA-256 digests. It records the commit, source tree, compiler version and both digests in `~/.local/lib/hyprdrive/native-build.json`.

To check the installed files independently, use the same reviewed commit from a clean checkout on the same toolchain. Keep the independently selected `reviewed` value from the installation steps.

```bash
./install.py --verify-native --commit "$reviewed"
```

This rebuilds both files without installing anything. It compares the new output directly to the installed `hyprdrive.so` and `hyprdrive-ime`, then checks the build record. The record alone cannot prove provenance. Changes to headers, system libraries or compilers can cause differences. Investigate any mismatch before loading the plugin. An older installation needs a source-based installation before this check can pass.

### Files affected by installation

All paths in this table are relative to your home directory. The installer reads the selected files from [PAYLOAD.sha256](PAYLOAD.sha256). The repository-wide checksum list is separate. Both detect accidental changes when the reference list is trusted.

| Location | What happens |
| --- | --- |
| `.config/omarchy/shell.json` | Replaces old component entries with one bar entry. Keeps the existing PXLdrive position where possible, otherwise uses the first legacy position or the left section. Other widgets remain. |
| `.config/omarchy/plugins/omx.pxldrive/` | Receives the manifest, bar controls, grid service, switcher overlay, settings helpers, documentation and licenses. |
| `.config/hypr/hyprland.lua` | Adds missing loader lines for the overview, motion and shortcut bridge. Check manual overrides for duplicate bindings. |
| `.config/hypr/hyprdrive.lua`, `.config/hypr/hyprdrive/` | Provides the native loader, theme, geometry, rules, keys and panel fragments. Additional user fragments can still be sourced. |
| `.config/hypr/lattice-overview.lua` | Loads the switcher bindings and selects the apps-only dispatcher when supported. |
| `.config/hypr/tricky-tiles.lua`, `.config/omarchy/tricky-tiles.json` | Replaces the generated animation rules and their editable preferences. |
| `.config/omalattice/config.lua`, `.local/state/omalattice/workspaces` | Sets the gesture override and initial workspace selection. Saved window layouts are separate. |
| `.local/lib/hyprdrive/`, `.local/bin/hyprdrive` | Installs the native library, input helper, panel tools and control link. |
| `.local/state/hyprdrive/` | Writes dock apps, folder pins, stacks and panel preferences. |

Save the **Backup** path printed by the installer. With several installations, the newest backup may contain a previous PXLdrive release. The first installation's backup is the one that contains your pre-PXLdrive settings.

## First five minutes

Start on workspace 1 or 2 with three ordinary tiled windows. The profile selects the spatial layout on these two workspaces. It does not launch applications or recreate the author's session.

1. Tap and release **Super** without another key. The full overview shows workspace previews, the current application's neighbors, search and the dock. Click a window to return to it.
2. From the desktop press **Super + Tab**. The workspace strip disappears. Look for the same relative window positions and the empty cells between them. Search and the dock remain available.
3. Drag a preview to an empty position. PXLdrive chooses the nearest column and row independently. For example, a browser can sit under the editor and beside a terminal even when no window previously occupied that intersection. Drop on an occupied grid cell to exchange positions. Use the full view for a workspace target.
4. Hold **Alt** and press **Tab** twice. Release Alt to focus the highlighted window. A quick tap can switch immediately without drawing the field. This view follows focus history, so its order will differ from your spatial arrangement.
5. Click the **PXLdrive** bar icon and select **Spatial Layout**. Adjust the horizontal gap and move focus with **Super + Arrow**. The spacing changes while the relative order stays intact.

If the grid does not appear, run `hyprctl activeworkspace` and look for `tiledLayout: lua:omalattice`. Use **Super + L** on a regular workspace to cycle through dwindle, scrolling and the spatial grid. Ordinary scrolling is a separate layout.

## Controls

### Desktop and overview

| Input | Result |
| --- | --- |
| Tap Super or choose Open Overview | Toggle the full overview. Super used as a modifier should leave the tap action alone. |
| Super + Tab or choose Applications Only | Toggle the application layer on the active workspace of each participating monitor. |
| Super + M | Request the full native overview when the bridge is active. The fallback opens the layout's own 2D view. |
| Super + L | Rotate the current workspace layout. Newly selected grid workspaces are remembered. |
| Super + Arrow | Focus a neighbor in that direction. |
| Super + Shift + Arrow | Move the focused window or swap it with a neighbor. |
| Super + Ctrl + Arrow | Pan the spatial camera. This changes which part of the grid you see. |
| Super + minus / equals | Grow / shrink the width by one preset. |
| Super + Shift + minus / equals | Shrink / grow the height by one preset. |
| Super + mouse wheel | Visit the next or previous desktop, including empty ones. |
| Super + D | Show desktop using the bundled panel binding. |
| Super + 1 through 0 | Keep Omarchy's workspace bindings. Dock hotkeys are off in this profile. |

The resize bindings use keycodes 20 and 21, usually minus and equals on a US keyboard. Focus, move and resize actions fall back to the normal desktop actions outside a grid. Native overview input uses the `hyprdrive` submap. A global binding might only work after closing that view.

### Switcher

Keep Alt down while navigating. With only one window, the default configuration can skip opening the switcher.

| Input | Result |
| --- | --- |
| Tab / Shift + Tab | Move to the next older or newer entry, wrapping at the ends. |
| Down / Up or wheel | Move through recent windows. |
| Right / Left | Jump to the most recent window on the next or previous workspace. |
| 1–9 | Select the most recent window on that workspace. |
| Home / End | Go to the front or back. |
| Page Down / Page Up | Jump five positions. |
| Type | Filter by application, title or workspace. Space separates terms during filtering. |
| Space with no filter | Pin the switcher open so you can release Alt. |
| Enter, click a card or release Alt in hold mode | Focus the selection. |
| Escape | Clear the filter first, then cancel. Clicking empty space also cancels. |

### Touchpad

The grid requests three fingers for free two-axis panning and four fingers for a vertical overview gesture. With the native bridge active, the four-finger gesture requests open or close on release. The layout fallback can track progress directly. Natural scrolling affects the direction of a pan.

The native overview also has three-finger defaults. Omarchy and custom gesture rules may claim individual directions. Check **Overview settings → Gestures** and the grid input settings together if the wrong action wins. Keep Motion swipes off until you deliberately assign them. The shipped `workspace_swipe = false` avoids removing a combined horizontal gesture on systems that provide separate left and right bindings.

## Customization

### Find the right control

Left-click the **PXLdrive** icon for settings. Right-click it for **Open Overview**, **Applications Only**, settings, About PXLdrive or the option to hide the icon. To recover a hidden icon, run `omarchy-shell omx.pxldrive open` and turn on **General → Show tray icon**.

Scroll the sidebar or use the arrow keys to select a page. **Alt + 1** through **Alt + 9** jump to the first nine pages. **Ctrl + F** searches overview settings and the titles and descriptions of the integrated pages. Press **Escape** to leave search or close the panel.

| Sidebar | What it changes |
| --- | --- |
| General, Overview, Dock, Icons, Search | Desktop strip, dock, app icons, appearance and search behavior. |
| Spatial Layout | Peeks, gaps, hover behavior, size presets, grid gestures and fallback thumbnails. Reset keeps workspace swipe disabled. |
| Window Switcher | Alt + Tab layout, card shape and padding, backgrounds, scratchpads, single-window behavior, corners and borders. |
| Window Motion | Window and workspace movement, battery profiles, animation comparisons and optional swipes. |
| Animation, Motion blur, Performance | Overview effects, transitions and power settings. |
| Gestures, Keybinds, Mosaic | Overview input, shortcuts and the experimental Mosaic layout. |
| About PXLdrive | Installed version, keyboard shortcuts and a link to [contributors and licenses](CREDITS.md). |

**Overview and dock.** In Overview, keep **Tap Super to open** and **Desktop strip** enabled for the standard full view. The application layer suppresses the strip independently. The bundled overview scale is 0.82 and workspace gap is 40. Adjust **Overview size** for card size and **Search and strip size** for those controls. Window menus and hold-to-swap have separate switches. The experimental Mosaic layout is independent of the spatial grid.

The initial dock references Google Chrome, Foot, ChatGPT and Downloads. The installer expands your home directory for the folder. It does not install pinned applications. Replace missing launchers with the applications you use. The native panel has automatic AC and battery profile selection, initially with empty overrides. The online icon browser is optional and makes external requests.

### Grid settings

Open **Spatial Layout → Horizontal gap**. Each click on **+** adds 2 px between columns. The windows stay in their assigned cells.

<p align="center"><img src="assets/spacing.gif" width="640" alt="Horizontal gap increases from 12 to 24 pixels while three apps keep their order"></p>

Spatial Layout writes differences from the defaults into `~/.config/omalattice/config.lua`. This profile overrides one upstream default, `workspace_swipe`. Keep it when copying an example. Values below describe the shipped profile.

| Option | Initial value | Meaning |
| --- | --- | --- |
| `peek_x`, `peek_y` | 96, 32 | Horizontal and vertical space reserved for seeing neighbors. |
| `gap_x`, `gap_y` | 12, 12 | Separation between tiled windows. |
| `hover_focus_peeks`, `hover_focus_delay` | true, 150 ms | Hover to focus a visible neighbor. Turn off to require a click. |
| `width_steps`, `height_steps` | 0.50, 0.67, 0.85, 1.00 | Fractions of the available cell area used by resize shortcuts. |
| `default_width_step`, `default_height_step` | 4, 4 | Start on the fourth size preset. |
| `gesture_fingers`, `three_finger_pan`, `swipe_distance` | 3, true, 300 | Grid gesture finger count, free panning and swipe travel setting. |
| `overview_gesture_fingers` | 4 | Use a different count from pan. Zero disables this grid gesture. |
| `workspace_swipe` | false | Do not suspend and restore a generic horizontal workspace swipe. |
| `overview_thumbnails`, `overview_autoscroll_speed` | true, 900 | Thumbnail rendering and edge scrolling in the layout's own overview. |
| `overview_min_width`, `overview_min_height` | 0.25, 0.25 | Minimum tile fractions in the layout fallback. Native preview sizing uses the overview panel. |

For a quieter grid, merge these fields into the existing Lua return table. Use one return table per file.

```lua
return {
    workspace_swipe = false,
    hover_focus_peeks = false,
    gap_x = 16,
    gap_y = 16,
}
```

Use **Reload Hyprland** in Spatial Layout after changing gesture registration. Most other adjustments from this page apply directly. The layout remembers cell positions, size presets and camera location in `~/.local/state/omalattice/layouts`. It matches returning applications by class and prefers matching titles. Multiple indistinguishable windows may return to different cells. This local file can contain private titles.

### Switcher appearance

Turn on **Window Switcher → Arrange cards in a row**, then hold **Alt** and tap **Tab**. The selection stays centered. Turn it off to return to the stack.

<p align="center"><img src="assets/row-view.gif" width="640" alt="The Alt + Tab stack spreads into a row with the selected window in the center"></p>

Use **Window Switcher** to edit the eight options below. **Restore theme settings** removes those overrides while preserving unrelated keys. The editor requires a regular file with valid TOML and a standard `[fathom]` section if one already exists. To configure manually, merge the following example into `~/.config/omarchy/shell.toml`. If the section exists, edit it in place. The installer leaves this file alone.

```toml
[fathom]
layout = "row"
card-fit = "window"
card-padding = 6
card-background = true
show-scratchpads = false
open-on-single = true
corner-radius = 12
border-width = 2
```

The standard layout is a depth stack. The example centers the selection in a row and sizes cards to each window. The default fit follows the screen. Padding, radius and idle border width use nonnegative pixels. Omit them to follow inherited styling. Hiding scratchpads removes them from the stack while keeping them on the map. Remove the overrides to restore the theme.

### Animation and power

In **Window Motion**, switch from **Lively** to **Snappy**. The duration drops from 360 to 210 ms and bounce drops from 25% to 5%. Use **Compare** to see the difference.

<p align="center"><img src="assets/presets.gif" width="640" alt="A browser moves between two positions with Lively and Snappy spring presets"></p>

The default **Lively** preset uses 45% workspace travel, horizontal movement and focus fade. Power saver and swipe management start off. **Try it on my desktop** steps through real windows and workspaces.

- For minimal motion, try Reduced. For movement without overshoot, try Glide.
- For shorter transitions, try Snappy. For more visible bounce, try Lively. The duration control describes the spring, so visible settling also depends on bounce.
- For battery use, select Reduced or Snappy as a power-saver override. Use the native **Performance** and **Motion blur** controls separately for overview effects.
- If only the overview feels slow, adjust its native effects before changing desktop motion. If only Alt + Tab feels busy, try the row layout first.

## Health checks

Run these from a terminal in the desktop session after signing back in. These commands inspect state without moving windows.

```sh
hyprctl configerrors
hyprctl plugin list
hyprctl activeworkspace
hyprctl submap
"$HOME/.local/bin/hyprdrive" status
omarchy-shell fathom state
```

Expect no config errors, a native plugin named `hyprdrive`, and the `default` submap with both views closed. Check the **version** alongside the plugin name. A previous installation can report loaded even when the new build is not in use. The switcher reports its own build identity and counts. It does not report the version of the combined extension.

### Troubleshooting

| Symptom | What to check |
| --- | --- |
| Installer reports a different Hyprland build | Compare both fields in `hyprctl -j version` with `hyprland.json`. Matching the version number alone is insufficient. Use a build compiled and tested for your exact compositor. |
| Missing file or checksum error | Run `git status --short` and `sha256sum --quiet -c SHA256SUMS` from a full clone. Save any edits and compare with a clean checkout. Do not regenerate checksums to silence the warning. |
| Installer rejects a linked file | Check `ls -l` on the reported path. Dotfile managers can make the target a symlink. Keep a copy and decide how your dotfile manager should own the real file before retrying. |
| PXL button appears, but Super does nothing | Check the native module and **Tap Super to open**. The bar can load even when the compositor library is absent. Check for another launcher bound to a lone Super tap. |
| Super + Tab opens the full strip | Verify the modified native build is actually loaded. The Lua bridge can fall back to the regular overview if the apps action is unavailable. Inspect `hyprctl binds` for duplicate Tab shortcuts. |
| Windows look like ordinary columns | Confirm the current workspace uses `lua:omalattice`. Use Super + L to select it. Test with tiled windows on a regular workspace. |
| Gesture removal error | Confirm the grid override contains `workspace_swipe = false`. Check for custom gesture files, including `35-gestures.lua`. Separate left and right bindings do not register a generic horizontal binding. |
| Alt + Tab appears to do nothing | Try holding Alt with two eligible windows. Check `omarchy-shell fathom state`, the enabled bar entry and other Alt + Tab overrides. |
| Keys remain captured after closing | Press Escape, release modifiers and check `hyprctl submap`. If it still reports an overview or switcher submap, save your work and reload configuration with `hyprctl reload`. Check errors again. |
| Cards appear blank or old | A window outside the rendered area may lack a live frame. Focus it once, reopen the switcher and inspect `omarchy-shell fathom captures`. Snapshots can be reused for 30 seconds. |
| Missing dock shortcuts | Check the initial app IDs against installed desktop files. Replace unavailable pins through the dock. |
| Settings changed after an update | Compare managed files with the backup from that application. Merge the settings you want to keep. Reapplying the profile restores the shipped preferences. |

### Measure CPU, memory and animation

For comparable runs keep the same monitor, refresh rate, scaling, power mode and applications. Pause video and builds. Record a closed desktop, full overview, application grid, repeated switching and a second closed sample. Keep each phase long enough to separate the opening transition from steady rendering.

```sh
ps -C Hyprland,quickshell,hyprdrive-ime -o pid,comm,rss,pcpu
```

This is a quick inventory. RSS is in KiB and includes shared memory. The CPU column is a lifetime average. For interval sampling on Linux, use the following in a terminal, then enter the view you want to measure during the three-second delay. Verify the process list first if you run several shells. The sampler measures all matching processes owned by your account and never changes the desktop.

```sh
python3 - <<'PY'
from pathlib import Path
import os, statistics, time

processes = {}
for p in Path("/proc").glob("[0-9]*"):
    try:
        name = (p / "comm").read_text().strip()
        if p.stat().st_uid == os.getuid() and name in {"Hyprland", "quickshell", "hyprdrive-ime"}:
            processes[p] = name
    except (FileNotFoundError, PermissionError):
        pass
if not processes:
    raise SystemExit("No desktop processes found")

def sample(p):
    fields = (p / "stat").read_text().rsplit(")", 1)[1].split()
    cpu = (int(fields[11]) + int(fields[12])) / os.sysconf("SC_CLK_TCK")
    lines = (p / "smaps_rollup").read_text().splitlines()
    pss = next(int(line.split()[1]) for line in lines if line.startswith("Pss:")) / 1024
    return cpu, pss

time.sleep(3)
start = time.monotonic()
rows = []
for i in range(21):
    time.sleep(max(0, start + i * 0.5 - time.monotonic()))
    rows.append([sample(p) for p in processes])
elapsed = time.monotonic() - start
for p, values in zip(processes, zip(*rows)):
    cpu, mem = zip(*values)
    print(processes[p], p.name, f"{100*(cpu[-1]-cpu[0])/elapsed:.2f}% CPU",
          f"{statistics.mean(mem):.1f} MiB mean PSS")
PY
```

100% CPU means one logical processor. Proportional set size (PSS) divides shared pages among users of those pages. It excludes some graphics allocations. Sum the mean PSS values to compare these processes as a group. The compositor and shell host other plugins, so the group total cannot be attributed solely to PXLdrive.

The switcher also has an active test. The following opens the field, steps every 250 ms for ten seconds and closes it. Run it while you can spare the screen. It can show previews of private applications.

```sh
omarchy-shell fathom bench 10
sleep 11
omarchy-shell fathom stats
```

Compare swapped FPS with the display refresh rate. At 60 Hz a frame lasts about 16.7 ms. At 120 Hz it lasts about 8.3 ms. Check the 95th and 99th percentile times, late frames and time to first content. The test measures switcher activity, not native overview rendering. See the [audit](AUDIT.md) for the performance changes and their limits.

## Update

Use [the same pinned installation procedure](#select-a-reviewed-commit) with the new reviewed commit ID from a fresh parent directory. Keep the previous checkout and profile backup until you have verified the new installation. Review the changes and run preflight before explicitly applying the profile. The earlier automatic updater has been removed. Do not run it from an older checkout or use the standalone module installers.

## Rollback

Before replacing any file, the installer stages the entire profile and prepares rollback copies. If replacement fails or a normal interrupt occurs, it restores earlier files in reverse order and removes newly installed files. Power loss, a forced kill or a second failure during recovery can still require manual restoration. Empty directories may remain.

Each application backs up replaced files under ~/.local/state/pxldrive-backup-* and records new paths in created.txt. Review that list before removing added files, restore the saved .config and .local trees into your home, then sign out and back in. Changes made after the backup must be merged manually.

### Inspect before restoring

List the backups and choose one by its contents. Replace the example directory below with the path printed during installation. The commands only inspect files.

```sh
ls -ldt "$HOME"/.local/state/pxldrive-backup-*
backup="$HOME/.local/state/pxldrive-backup-REPLACE_ME"
cat "$backup/created.txt"
diff -u "$backup/.config/hypr/hyprland.lua" "$HOME/.config/hypr/hyprland.lua"
diff -u "$backup/.config/omarchy/shell.json" "$HOME/.config/omarchy/shell.json"
```

1. Keep a separate copy of any newer edits. If the original shell or Hyprland configuration changed since installation, merge only the relevant entries.
2. Close the graphical session before replacing a loaded native library. Work from a separate login if needed. Restore backed-up files to the same relative paths under your home, preserving modes and links.
3. For files listed in `created.txt`, remove only the new files you verified belong to this install. The log records intended additions and an interrupted installation may leave some paths missing.
4. Sign back in and check shortcuts and `hyprctl configerrors`. Confirm the previous widgets are back before archiving the backup.

There is no automated full uninstall. Removing only the shell widget leaves native includes, profile files and bindings in place. The component uninstallers expect different layouts. Keep backups private because they can contain your complete shell configuration.

## Source

The [single manifest](manifest.json) loads Panel.qml, the layout service in modules/grid and the overlay in modules/switcher. modules/overview includes the modified native sources. modules/motion provides the animation controls. Native ABI names, Lua layout IDs, settings paths and shortcut protocol names are kept compatible with the original desktop. The old manifests under attribution are provenance records only. The patches are historical integration diffs already incorporated into the source.

See the [contributor guide](CONTRIBUTING.md) for the startup sequence, rendering and drop paths, rebuild steps, tests and release checks. Use the root instructions for this distribution. The module READMEs document their standalone versions.


## Credits

PXLdrive combines the work of the projects below. The distributed settings panel retains the original Hyprdrive name, signature and links under its [attribution terms](modules/overview/NOTICE.md). These labels live inside the single PXLdrive plugin. You do not need to install any of the four projects separately.

| Ingredient | Creator |
| --- | --- |
| [Hyprdrive](https://github.com/dragosol/hyprdrive-omarchy) · overview, dock and settings | [dragosol](https://github.com/dragosol), Hypr Development and scrolloverview contributors |
| [Omalattice](https://github.com/MaCleodWalker/omalattice) · grid and minimap | [MaCleod Walker](https://github.com/MaCleodWalker) and contributors, building on [kirollosatef’s Hyprscroll2D](https://github.com/kirollosatef/hyprscroll2d) |
| [Fathom](https://github.com/mtolhuys/fathom) · switcher | [Maarten Tolhuijs](https://github.com/mtolhuys) |
| [Tricky Tiles](https://github.com/denonmaryland/omarchy-tricky-tiles) · springs and previews | [denonmaryland](https://github.com/denonmaryland) |

The gallery images and motion comparisons come from those projects. The banner and six animated diagrams were created for PXLdrive. [Licenses and credits](CREDITS.md) · [Contribute](CONTRIBUTING.md) · [Changes](CHANGELOG.md)
