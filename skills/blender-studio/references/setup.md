# From a clean workstation to the first frame

Jump to [detection and installation](#detect), [first launch](#first), [MCP setup](#mcp), [connection checks](#verify), or [troubleshooting](#trouble). Run the commands from the skill directory. Substitute `py -3` or `python3` for `python` as appropriate for the workstation. The helper scripts use system Python 3.10 or later. Blender runs scripts that import `bpy` with its own Python interpreter. Quote paths that contain spaces.

<a id="detect"></a>
## 1. Check the installation without making changes

Once the skill is installed, run these checks on the first production task or when diagnosing the environment. Installing the skill, reading a tutorial, or discussing camera moves does not trigger a Blender installation. Use the executable path supplied by the user if available. If there is no terminal access, describe the checks you can perform and provide manual steps.

```sh
python scripts/doctor.py
python scripts/doctor.py --probe
```

The first command only lists paths and tools. Once you recognize a trusted local installation, run the second command. It starts a separate Blender process with factory settings, leaves the project unopened, and reports `probe.executable`, the Blender version, bundled Python version, and add-on directory. For multiple installations, select one with `--blender "full path" --probe`. The candidate list also includes `BLENDER_EXE`.

Check the status even when the exit code is 0. The status `found_unverified` means the executable was found. The status `background_ready` confirms a successful launch. Exit code 2 means the executable was missing or the specified path was invalid, 3 means a version must be selected, and 4 indicates a launch failure. Correct path or startup problems before considering another installation.

**Check for a portable installation first.** The executable may simply be missing from PATH. On Windows, check the Start menu shortcut target, the process path in Task Manager, the installed apps list, or run `Get-Process blender -ErrorAction SilentlyContinue | Select-Object Path`. On macOS, check Applications and any custom app bundles. On Linux, try `command -v blender`, `flatpak info org.blender.Blender`, and directories containing extracted releases. The doctor script does not automatically discover Flatpak. For an existing Flatpak installation, run `flatpak run org.blender.Blender --version` and test in a directory accessible to the sandbox. If a live connection already works, read `bpy.app.binary_path` through it. Avoid installing another copy on a separate machine running the agent.

**Install only when Blender is missing and the user has authorized installation.** Check the package manager and target in the first command’s output, then run the install command once. The script never elevates privileges automatically, closes running applications, accepts agreements, or sets global paths. If installation needs interactive license acceptance or administrator credentials, the package source is unavailable, or the new path has yet to appear, stop retrying and use the table below. If Blender is already present, `--install` only probes it. For a specific release, check that the package manager offers it. Otherwise use the official manual installer.

```sh
python scripts/doctor.py --install
```

| Platform | With an existing package manager | Manual installation or restricted access |
|---|---|---|
| Windows | Verify the publisher with `winget show --id BlenderFoundation.Blender -e --source winget`, then run `winget install --id BlenderFoundation.Blender -e --source winget`. | Choose Windows and the correct architecture on the [Blender download page](https://www.blender.org/download/). Run the MSI, choose the installation directory, and finish the wizard. Without installer privileges, download the ZIP and extract the entire archive to your own applications directory. Keep the version subdirectory and DLLs intact and run `blender.exe` from the extracted folder. |
| macOS | If Homebrew is already installed, use [brew install --cask blender](https://formulae.brew.sh/cask/blender). | Download the official DMG for your processor, drag Blender to Applications, eject the disk image, and open Blender from Applications. The usual command-line path is `/Applications/Blender.app/Contents/MacOS/Blender`. |
| Linux | Depending on the distribution, use `apt-get install blender`, `dnf install blender`, `pacman -S blender`, or `zypper install blender`. System directories require the appropriate permissions. | Download the official archive for your architecture, extract it to your own applications directory, preserve the folder structure, and run `./blender` from that directory. Prefer the official archive if your distribution ships an older release. |

If system Python is missing, use the table above and test `blender --version` first. For the helper scripts, install [Python](https://www.python.org/downloads/) and [Git](https://git-scm.com/downloads), then check `python -m venv --help` and `git --version`. On Windows, you can select the PATH option in the Python installer and reopen the terminal. Debian-based systems may require the `python3-venv` package matching the interpreter. Install [FFmpeg](https://ffmpeg.org/download.html) when you need video encoding or verification. Check that both `ffmpeg -version` and `ffprobe -version` run. If a command cannot be found, use its full path or adjust PATH for the task process only.

<a id="first"></a>
## 2. Launch Blender for the first time

1. Start the intended version and complete the welcome screen. New users can keep the default Blender keymap and choose their preferred language, mouse settings, and Spacebar action. Retain existing preferences for experienced users. Without a numeric keypad, use View → Cameras → Active Camera or Menu Search. Never save a startup file on someone else’s behalf.
2. Create a General scene. In a project copy, set Scene Properties → Units to Metric and Unit Scale to 1. Calculate in meters and enter dimensions such as `900mm` directly. In existing projects, check the units and a known reference dimension first. Changing display units alone cannot fix incorrect model scale.
3. Before camera matching, set the frame rate, pixel aspect ratio, resolution percentage, frame range, and output directory in Output Properties. A typical portrait setup is 1080 × 1920 at 100%, square pixels (1:1), 30 fps, and frames 1–390. Check for leftover resolution scaling or a render region. Choose settings appropriate to a camera preview or a fully shaded render.
4. Test a small image before committing to a render engine. For Cycles GPU rendering, select an available device in Preferences → System → Cycles Render Devices, then choose GPU Compute in Render Properties. For changes limited to one task, configure the current process only. Without a GPU, make a small CPU test render. EEVEE previews also depend on the graphics environment. Check color management, scene lights, World, and camera. Record the settings and preserve the color baseline of existing projects.
5. Run the [Afternoon Alcove demo](demo.md) to verify file output, rendering, and reopening. You can start production here if the task only needs background processing. Continue below for live collaboration.

<a id="mcp"></a>
## 3. Set up the Blender MCP server and add-on

The [MIT License](../LICENSE) covers the original skill and its setup script. The script fetches the MCP server and add-on separately. The pinned project declares [GPL-3.0-or-later](https://github.com/wuyangmiemiecheng-hue/mcp-blender/blob/f95d76b431b63e06cb727fbf532544109b654be7/pyproject.toml) and retains its own [license](https://github.com/wuyangmiemiecheng-hue/mcp-blender/blob/f95d76b431b63e06cb727fbf532544109b654be7/LICENSE) and [attribution notices](https://github.com/wuyangmiemiecheng-hue/mcp-blender/blob/f95d76b431b63e06cb727fbf532544109b654be7/NOTICE.md).

Use only [wuyangmiemiecheng-hue/mcp-blender](https://github.com/wuyangmiemiecheng-hue/mcp-blender), pinned to [f95d76b](https://github.com/wuyangmiemiecheng-hue/mcp-blender/tree/f95d76b431b63e06cb727fbf532544109b654be7). The server package still uses the command `mcp-for-blender`. This commit pairs server 2.5.2 with add-on 2.3 and protocol 19. Install the server and Blender add-on once each. Avoid online one-click installers, a direct PyPI package install, and generic `uvx` update commands returned in status messages. They cannot guarantee the intended source. Before updating, review the new commit’s packaging rules and protocol, then retest the pair separately.

**Inspect the existing setup first.** If a `blender` service already exists, check the executable path listed by the client and the add-on status. Version numbers alone do not establish provenance. Without authorization to switch, preserve the installation and explain whether you can verify its source. Before switching, back up the client configuration, old add-on, and launch path outside the project. Protect unsaved scenes. MCP can execute Python on the computer running Blender. Use it only over a trusted local loopback connection and keep the port private. Check network requests, charges, and data handling separately for third-party add-ons, generation services, and asset sites.

### A. Prepare an isolated installation directory

**Starting with v1.1.0, update the server and add-on together from the same commit.** At the pinned commit, the original add-on checks another repository’s main branch for updates. The revised [setup_mcp.py](../scripts/setup_mcp.py) first verifies both copies of the add-on source in an isolated checkout against the expected SHA-256 hashes. It then removes the standalone update button, operator, and startup check from this build. The server’s installation guidance uses local commands. After building, the script compares the packaged add-on byte for byte with the modified source. To distinguish the original source from the installed package, inspect `commit`, `addon_source_sha256_lf`, `addon_sha256`, and `addon_update` in `install.json`.

This change affects new builds only. Updating the skill leaves installed add-ons untouched. Avoid clicking Update addon in an older build. To migrate, rebuild in a new directory, make the backups described here, enable the matching add-on, switch the server, and verify the protocol. Always run installation commands using the absolute path listed in `install.json` so another version on PATH cannot take precedence. If a hash or packaged file differs from the expected content, stop using that build and check the version.

Choose a permanent location that does not yet exist. The following commands build only in that new directory. They leave Blender’s add-ons and the client configuration untouched.

```powershell
$Root = Join-Path $HOME 'BlenderTools/studio-mcp-v110'
python scripts/setup_mcp.py --out "$Root"
$Info = Get-Content -LiteralPath "$Root/install.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$Server = $Info.mcpServers.blender.command
& $Server addon-paths
```

```sh
ROOT="$HOME/BlenderTools/studio-mcp-v110"
python3 scripts/setup_mcp.py --out "$ROOT"
SERVER="$ROOT/venv/bin/mcp-for-blender"
"$SERVER" addon-paths
```

If Git reports a connection reset, retry once in a new directory or add `--source "path to an existing Git clone of mcp-blender"`. The script checks out the pinned commit afresh and verifies the hashes. Installing dependencies still requires access to a pip package source. Keep certificate verification enabled.

The public repository’s [ignore rules](https://github.com/wuyangmiemiecheng-hue/mcp-blender/blob/f95d76b431b63e06cb727fbf532544109b654be7/.gitignore) exclude the private `config.py`, which [telemetry.py](https://github.com/wuyangmiemiecheng-hue/mcp-blender/blob/f95d76b431b63e06cb727fbf532544109b654be7/src/blender_mcp/telemetry.py) imports at startup. A direct pip install from source can therefore raise a missing-module error during a status query. The setup script creates a configuration containing `telemetry_config = SimpleNamespace(enabled=False)` and no API keys in the new clone only. It then builds the package, checks dependencies and add-on bytes, and writes `install.json`. This disables telemetry for this server installation. The add-on and third-party services may still use the network.

### B. Load the add-on in the intended Blender installation

For a first installation, open Edit → Preferences → Add-ons and choose Install from Disk in the upper-right menu (Install in older versions). Select the `addon/blender_mcp.py` file referenced by the `addon` field in `install.json`, then enable **MCP for Blender**. Confirm that only one copy is enabled. Press N in the 3D Viewport, open the MCP for Blender sidebar, and check the local service on port 9876. If it is stopped, click Start MCP Server. If an add-on with the same name already exists, locate and back up the old file first. Avoid installing overlapping copies.

With installation authorization and a verified fresh target directory, you can also run `& $Server install-addon --addons-dir "detected add-on directory"` on Windows or `"$SERVER" install-addon --addons-dir "directory"` on macOS or Linux. Then enable the add-on in Preferences. This command **can replace an older add-on it recognizes in the directory**. If `addon-paths` lists multiple versions, compare the directories with `probe.addons` for the intended Blender version. If the list is empty, inspect `bpy.utils.user_resource('SCRIPTS', path='addons', create=False)` in that Blender installation’s Python Console or use the graphical installation method above.

### C. Connect the client

For Codex, first run `codex mcp get blender` to check for an existing entry. Keep its environment variables private. If the name is available and you have authorization to create the entry, run the command for your platform.

```powershell
codex mcp add blender --env BLENDER_MCP_DISABLE_TELEMETRY=1 -- "$Server"
```

```sh
codex mcp add blender --env BLENDER_MCP_DISABLE_TELEMETRY=1 -- "$SERVER"
```

If the entry exists and the user explicitly wants to migrate it, make a backup and change only that service’s `command`, `args`, and relevant environment variables. See the [Codex MCP configuration guide](https://developers.openai.com/codex/mcp/). For other agents that support stdio, map `mcpServers.blender` from `install.json` to the client’s service configuration. Use the full absolute path and an empty argument array. Preserve all other services. Keep the installation directory in place because moving the virtual environment can break the entry point. Restart the client or reload the service. After updating the add-on, re-enable it in Blender or have the user save their work and restart Blender.

<a id="verify"></a>
## 4. Verify the connection and recover if needed

Check the argument names supported by the available tools. First call `get_addon_status` to confirm the running Blender version, `up_to_date`, and actual and expected protocol versions. Next use `get_scene_info` to read the scene. Finally run this read-only snippet through `execute_blender_code`. During the connection test, leave rendering, the current frame, selection, and files untouched. Report only the fields the user needs.

```python
import bpy
s = bpy.context.scene
print(bpy.app.version_string, bpy.data.filepath or "(unsaved)", bpy.data.is_dirty)
print(s.name, s.frame_current, s.render.engine, s.camera.name if s.camera else None)
print([(w.scene.name, w.workspace.name, w.view_layer.name) for w in bpy.context.window_manager.windows])
```

Use `look` if you also need a visual check. If only background commands work, report “Background processing is available. The live connection remains unverified.”

**If the designated build fails, first try the existing local MCP pair.** Preserve the original executable, add-on, port, and client configuration. If you have already switched, disable the newly added service and add-on, restore the backups, and reload. Repeat the three checks above. Confirm compatibility and the target project before continuing the task. Tell the user which versions you actually used. One previously tested combination used server 2.2.7, add-on 1.8, and protocol 15. This is a compatibility example. No downgrade or older download is required. Never pair a protocol 15 add-on with a server expecting protocol 19. If neither pair works, continue independent background production and verification. Steps that require unsaved changes in the current session or direct interface interaction must wait for live access.

<a id="trouble"></a>
## 5. Troubleshoot by symptom

| Symptom | First checks |
|---|---|
| `cannot start server in background mode` | Open Blender with its graphical interface and enable the add-on. Use `-b` for separate batch jobs. |
| Tools are listed, but scene queries time out | Check sidebar status, port, any instance busy rendering or showing a dialog, and the path in the client configuration. Wait for busy operations to finish. Use a read-only check to see whether an operation already ran before repeating a write. |
| A query returns the wrong file when several Blender instances are open | Check the full file path, scene, unsaved-change flag, and view layer. Connect only to the intended instance. If necessary, assign it an available local port and match the client’s `--port` argument. Leave other users’ windows open. |
| The handshake succeeds but protocols differ | Reinstall both components from the same commit and reload. Disk scans may find older add-ons for other versions. Confirm the runtime protocol and scene. |
| `No module named blender_mcp.config` | Check that the client actually points to the executable built in step A. Avoid repeatedly installing packages into system Python. |
| `look` returns no usable image | Find a 3D Viewport in the target window or render a small preview from the same camera in a project copy. Report status checks and visual checks separately. |
| GPU errors, a black frame, or an out-of-memory error | Try a small CPU render with factory settings first. Check drivers, GPU memory, textures, and the subprocess temporary directory. Preserve user settings and narrow the test as described in the [delivery guide](delivery.md). |
