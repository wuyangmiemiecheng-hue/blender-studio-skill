# 从空机器到第一帧

可跳转到 [检测和安装](#detect)、[首次打开](#first)、[个人版 MCP](#mcp)、[连接验收](#verify)、[排障](#trouble)。命令从技能目录执行。把示例里的 `python` 换成本机的 `py -3` 或 `python3`。脚本使用系统 Python 3.10+，`bpy` 脚本由 Blender 自带的 Python 运行，两者分开。路径有空格请加引号。

<a id="detect"></a>
## 1　先只读检测

已装有技能的 Agent 在首次实际制作或诊断环境时执行。安装技能、查看教程或咨询运镜不会触发自动安装。用户给了可执行路径就用它。没有终端时只说明能做的检查和手动步骤。

```sh
python scripts/doctor.py
python scripts/doctor.py --probe
```

第一条只枚举路径和工具。确认路径是本机可信安装后跑第二条，独立启动 Blender 工厂配置并打印 `probe.executable`、版本、内置 Python、插件目录。它不会载入你的工程。多个安装用 `--blender "完整路径" --probe`。`BLENDER_EXE` 也会加入候选。退出码 0 仍需看状态，`found_unverified` 只发现文件，`background_ready` 才启动成功。2 是没发现或指定路径无效，3 要选版本，4 是启动失败。错误路径或启动失败先修复，不重复安装。

**没发现先排除便携版。** 问题常出在 PATH。Windows 查开始菜单快捷方式目标、任务管理器进程路径、卸载程序列表或 `Get-Process blender -ErrorAction SilentlyContinue | Select-Object Path`。macOS 看应用程序目录和自定义 app 包。Linux 看 `command -v blender`、`flatpak info org.blender.Blender`、解压目录。已有 Flatpak 可用 `flatpak run org.blender.Blender --version` 并在沙箱能访问的路径试跑，doctor 不会自动发现它。已有实时连接时可只读获取 `bpy.app.binary_path`，不要在 Agent 的另一台机器上装第二套。

**有安装授权，确实缺失**，从第一条输出确认包管理器和目标，再执行一次。脚本不会自动提权、不会关闭现有程序、不会接受协议或设置全局路径。遇到交互许可、管理员凭据、源不可用或安装后路径没刷新时，停止重试并按下表补齐。若已找到 Blender，`--install` 只做探测。需要指定版本时先确认包管理器提供该版本，否则走官方手动安装。

```sh
python scripts/doctor.py --install
```

| 系统 | 已有终端工具可直接安装 | 无命令行或安装受限 |
|---|---|---|
| Windows | `winget show --id BlenderFoundation.Blender -e --source winget` 核对发布者，再 `winget install --id BlenderFoundation.Blender -e --source winget` | 从 [Blender 官网](https://www.blender.org/download/) 选 Windows 和相符架构。运行 MSI，按界面选安装目录并完成。无安装权限可下 ZIP，完整解压到自己的应用目录，保留版本子目录和 DLL，运行其中的 `blender.exe`。 |
| macOS | 已有 Homebrew 时用 [brew install --cask blender](https://formulae.brew.sh/cask/blender) | 从官网下载与芯片匹配的 DMG，把 Blender 拖到 Applications，推出磁盘，在应用程序中正常打开。命令行路径通常为 `/Applications/Blender.app/Contents/MacOS/Blender`。 |
| Linux | 按发行版用 `apt-get install blender`、`dnf install blender`、`pacman -S blender` 或 `zypper install blender`。系统目录需要相应权限 | 从官网下载匹配架构的压缩包，解压到用户应用目录，保持目录结构，执行其中的 `./blender`。仓库版本偏旧时优先用官方压缩包。 |

还没有系统 Python 时直接用上表操作，先试 `blender --version`。需要辅助脚本再装 [Python](https://www.python.org/downloads/) 和 [Git](https://git-scm.com/downloads)，确认 `python -m venv --help` 和 `git --version`。Windows 安装 Python 时可选 PATH，重新打开终端。Debian 系可能要装与解释器匹配的 `python3-venv`。需要编码验收时再装 [FFmpeg](https://ffmpeg.org/download.html)，确认 `ffmpeg -version` 和 `ffprobe -version` 均可执行。找不到命令时可先使用完整路径或只在任务进程调整 PATH。

<a id="first"></a>
## 2　第一次打开 Blender

1. 启动目标版本完成欢迎页。新用户可保留默认 Blender 键位，选习惯的语言、鼠标和空格行为。高级用户沿用当前习惯。没有数字键盘可用 View → Cameras → Active Camera，或菜单搜索。不要替别人保存启动文件。
2. 新建 General 场景，在项目副本内设 Scene Properties → Units → Metric，Unit Scale 1。用米计算，输入尺寸可写 `900mm`。现有文件先查单位与基准尺寸，直接改显示单位无法修正错误模型比例。
3. Output Properties 先填帧率、像素比例、尺寸百分比、范围和输出目录，再对机位。竖屏例 1080×1920、100%、像素 1:1、30 fps、1–390。检查分辨率百分比与边界渲染是否遗留。按任务区分相机预演和真实材质输出。
4. 选渲染器前试一小张。使用 Cycles GPU 时在 Preferences → System → Cycles Render Devices 选择实际可用设备，再在 Render Properties 选 GPU Compute。只改本任务时用单次进程设置；没有 GPU 就用 CPU 小样。EEVEE 预演也依赖图形环境。检查色彩管理、场景灯光、世界和相机。记录配置，保留旧工程的色彩基线。
5. 首次跑 [小景演示](demo.md) 验证写文件、渲染、重开。没有实时操作需求可以到此开始工作。实时协作再继续。

<a id="mcp"></a>
## 3　从指定个人仓库安装配套 MCP

来源只用 [wuyangmiemiecheng-hue/mcp-blender](https://github.com/wuyangmiemiecheng-hue/mcp-blender)。固定在 [f95d76b](https://github.com/wuyangmiemiecheng-hue/mcp-blender/tree/f95d76b431b63e06cb727fbf532544109b654be7)，服务端包的命令名仍叫 `mcp-for-blender`。该提交的服务端 2.5.2、插件 2.3、协议 19 配套。服务器和 Blender 插件各装一次。不要套用在线一键安装、裸 PyPI 包或状态返回中的通用 `uvx` 更新命令，它们不能保证来源。更新时核对新提交的打包规则与协议，再独立重测。

**先检查现状。** 已有 `blender` 服务时先看客户端列出的启动路径和插件状态。版本号不能证明来源。没有切换授权就保留现状，说明实际来源能否核实。切换前在项目外备份客户端配置、旧插件与启动路径，避免覆盖未保存的场景。MCP 能在 Blender 所在计算机上执行 Python，只在可信本机回环运行。不要公开端口。对第三方插件、生成服务和资产站的网络请求、费用与数据处理单独核对。

### A. 准备独立安装目录

**从 v1.1.0 起，按同一提交成对更新。** 个人仓库这个提交中的原插件会从另一个仓库的主分支检查更新。新版 [setup_mcp.py](../scripts/setup_mcp.py) 先校验独立检出目录内两份插件源码和预期 SHA-256，再从这份构建里移除单独更新按钮、操作符和启动检查。服务端安装提示改用本地命令。构建后核对打包的插件与修改后的源码字节是否一致。查看 `install.json` 的 `commit`、`addon_source_sha256_lf`、`addon_sha256` 和 `addon_update`，可区分原文件和实际安装包。

这个改动只影响新构建。已有插件不会随技能升级而改变。旧插件中不要直接点 Update addon。要迁移时用新目录重新构建，按下文备份、启用配套插件、切换服务端并验证协议。执行安装命令时始终用 `install.json` 所列绝对路径，防止 PATH 里另一个版本抢先运行。若哈希或打包内容不符，停止使用该构建并检查版本。

选一个长期保留、尚不存在的目录。以下命令只在新目录构建，不会把插件写进 Blender 或替你修改客户端。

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

遇到 Git 网络重置时，可在新目录重试一次，或加 `--source "已有的个人仓库 Git 克隆路径"`，会从指定提交重新检出并核对哈希。安装依赖仍需可用的 pip 包源。不要关证书验证。公开仓库的 [忽略规则](https://github.com/wuyangmiemiecheng-hue/mcp-blender/blob/f95d76b431b63e06cb727fbf532544109b654be7/.gitignore) 排除了私有 `config.py`，而 [telemetry.py](https://github.com/wuyangmiemiecheng-hue/mcp-blender/blob/f95d76b431b63e06cb727fbf532544109b654be7/src/blender_mcp/telemetry.py) 会先导入它。直接 pip 安装源码可能在查询状态时报缺模块。脚本只在新克隆里创建不含密钥的 `telemetry_config = SimpleNamespace(enabled=False)`，再构建、检查依赖与插件字节，输出 `install.json`。它关闭这一套服务端的遥测配置，不代表插件或第三方服务完全离线。

### B. 让目标 Blender 加载插件

首次安装时在 Blender 的 Edit → Preferences → Add-ons 右上菜单选择 Install from Disk（旧版本为 Install），选择 `install.json` 的 `addon` 指向的 `addon/blender_mcp.py`，启用 **MCP for Blender**。确认只有一份启用。在 3D 视口按 N，打开 MCP for Blender 侧栏，检查本机 9876 的服务状态，未启动时点 Start MCP Server。已有同名插件时先确认旧文件所在位置和备份，不叠装两份。

也可在确认全新目标目录且有安装授权时，执行 `& $Server install-addon --addons-dir "探测到的插件目录"`（macOS/Linux 用 `"$SERVER" install-addon --addons-dir "目录"`），然后在首选项启用。该命令**可能替换目录里识别到的旧插件**。`addon-paths` 列出多个版本时，和目标 Blender 的 `probe.addons` 对照；若结果为空，在目标程序的 Python Console 查看 `bpy.utils.user_resource('SCRIPTS', path='addons', create=False)`，或使用上面的图形界面安装。

### C. 接入客户端

Codex 示例先用 `codex mcp get blender` 核查是否已存在，不公开其环境变量。有新建授权且名称空闲时执行所在系统的一条命令。

```powershell
codex mcp add blender --env BLENDER_MCP_DISABLE_TELEMETRY=1 -- "$Server"
```

```sh
codex mcp add blender --env BLENDER_MCP_DISABLE_TELEMETRY=1 -- "$SERVER"
```

已有同名配置且明确要迁移时，备份后只改该服务的 `command`、`args` 和相关环境变量，对照 [Codex MCP 配置](https://developers.openai.com/codex/mcp/)。其他支持 stdio 的 Agent 可将 `install.json` 里的 `mcpServers.blender` 映射到其服务配置中，使用完整绝对路径和空参数数组，不要覆盖其余服务。保持安装目录原位，移动虚拟环境会导致入口失效。重启客户端或重新加载服务；插件刚更新时在 Blender 里重新启用，或者保存工作后由用户重启。

<a id="verify"></a>
## 4　连接验收与回退

按顺序调用 `get_addon_status` 核对运行中 Blender 版本、`up_to_date`、实际和期望协议，再用 `get_scene_info` 读取场景，最后用 `execute_blender_code` 执行以下只读片段。先获得工具实际支持的参数名。连接测试不渲染、不切帧、不改选择、不保存。只向用户报告必要字段。

```python
import bpy
s = bpy.context.scene
print(bpy.app.version_string, bpy.data.filepath or "(unsaved)", bpy.data.is_dirty)
print(s.name, s.frame_current, s.render.engine, s.camera.name if s.camera else None)
print([(w.scene.name, w.workspace.name, w.view_layer.name) for w in bpy.context.window_manager.windows])
```

如要看画面再用 `look`。只有后台命令能跑时报告“后台可用，实时连接未验证”。

**个人版失败时优先复用本机已配对的 MCP。** 保留原来的可执行文件、插件、端口和客户端配置，若已切换则先停用本次新增的服务及插件，恢复备份再重载。重新做上面三步，确认版本配套、目标工程相符，再继续当前任务并向用户说明实际使用的版本。实测过的一套旧组合是服务端 2.2.7、插件 1.8、协议 15。它只作为兼容实例，无需降级或下载旧版。不要把协议 15 的插件与期望 19 的服务端混用。两套都不可用时，独立后台制作和验收仍可继续；依赖当前未保存内容或界面操作的步骤需等待连接恢复。

<a id="trouble"></a>
## 5　按症状排障

| 症状 | 先做什么 |
|---|---|
| 报 `cannot start server in background mode` | 打开带界面的 Blender 并启用插件。`-b` 是独立批处理入口。 |
| 工具列表有，取场景却超时 | 核对侧栏状态、端口、正在渲染或弹窗的实例、客户端配置路径。等待繁忙命令完成，先只读检查是否已执行，避免重做写操作。 |
| 多个 Blender，读到另一份文件 | 核对完整文件、场景、脏标记和视图层。只连接目标实例，可为它选择空闲本机端口并在客户端参数匹配 `--port`。不关闭别人的窗口。 |
| 可握手但协议不一致 | 同一提交重装两端并重载。磁盘检测也可能发现其他版本的旧插件，最终看运行时协议与场景。 |
| `No module named blender_mcp.config` | 检查客户端是否实际指向步骤 A 的可执行文件。别在系统 Python 里反复装包。 |
| `look` 没有可用图 | 找目标窗口 3D 视口或从工程副本输出同机位小样，报告状态检查与视觉检查各自结果。 |
| GPU 报错、黑屏、OOM | 先用工厂配置 CPU 跑小图，查驱动、显存、贴图和子进程临时目录。保留用户设置，按 [交付指南](delivery.md) 缩小测试范围。 |
