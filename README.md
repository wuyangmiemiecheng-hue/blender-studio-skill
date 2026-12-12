# Blender Studio · 建筑空间复刻与摄影机运镜

**从一张有尺寸的剖面图，到一条能在 Blender 里继续修改的镜头。** Blender Studio 是给 Codex 等智能体使用的建筑可视化技能。它把空间建模、机位校准、摄影机动画和交付检查放在同一套工作流程中，保留模型、材质、相机与测量依据。

[安装与试跑](#start)　·　[木作剖面](#millwork)　·　[相机校准](#match)　·　[自定义运镜](#path)　·　[改稿对比](#revision)　·　[客厅长弧](#arc)　·　[住宅四机位](#home)

![午后壁龛，窗光照亮木饰面与前景圆桌](examples/studio.jpg)

**午后壁龛**　[观看 13 秒演示](examples/studio-arc.mp4?raw=true)　·　[对照同机位白模](examples/clay.jpg)　·　[从空场景生成工程](skills/blender-studio/references/demo.md)

留意画面底部的圆桌。镜头向右走、视线向左转时，圆桌从右侧移到左侧，远处的画框仍留在壁龛中央。房间、家具、纸灯、程序木纹和灯光都由脚本在本地生成。下文用这个房间试拍另一条 8 秒镜头，再用同一套几何反求摄影机。

## 拿到不同资料，先做哪一步

| 你手上有 | 第一次值得看的结果 | 后续交付 |
|---|---|---|
| 标注图、平面、PDF | 一份区分实测和推定的尺寸表，同机位灰模 | [分层空间与木作](skills/blender-studio/references/modeling.md)、轴测、局部节点 |
| 参考照片和已有模型 | 对应点误差、参考图和试渲轮廓 | [可编辑匹配相机](skills/blender-studio/references/alignment.md)、叠图和偏差报告 |
| 一个已保存的 .blend | 起点、经过点、落幅三帧和速度曲线 | [相机与目标动画](skills/blender-studio/references/camera-path.md)、工程副本和逐帧数据 |
| 需要复核的运镜或 MP4 | 中途停顿、跳变、遮挡或异常亮帧的位置 | [工程与视频报告](skills/blender-studio/references/quality.md)、问题帧复查清单 |
| 想自己在房子里走 | 从指定房间的平视高度进入视口 | [原生行走工程或离线全景导览](skills/blender-studio/references/delivery.md#tour) |

脚本适合重复计算和检查。照片里看不到的背面、相互矛盾的图纸和光照选择仍需要结合项目判断。遇到单张照片，先找可测量的尺度和透视线索。没有可靠依据的尺寸在交付时单列。

<a id="millwork"></a>
## 01　窗下柜怎样对齐窗台

> 整墙 3.6 米，窗洞净宽 2.4 米。左右做开放格，窗下四扇门等宽，每条缝 3 毫米。上面那条长槽要朝上开口，墙面就是内壁。

![窗墙立面与 A 处放大剖面，标注 2400 毫米洞宽、100 毫米槽净宽及 120 毫米总外挑](examples/window-detail.svg)

先读右边的剖面。槽内需要 **100 × 80 mm** 的净空，外沿和底板各厚 20 mm，因此总外挑为 120 mm，总高为 100 mm。底板伸到外沿下方，外沿从底板顶面起算。两块板单独建模，侧视可以直接看出开口朝向。

回到左边的立面。柜高 860 mm，加 40 mm 台板，刚好与 900 mm 的窗台齐平。四扇门之间有三道缝，两端还各有一道，每扇门宽 **(2400 − 5 × 3) ÷ 4 = 596.25 mm**。柜内要扣除五块 18 mm 竖板，所以单格净宽为 577.5 mm。

<details>
<summary><strong>展开看 Blender 轴测实渲和改成三扇门的方法</strong></summary>

![墙、侧书格、窗下四门柜、石材台板和上开口灯槽的独立轴测](examples/joinery.png)

本例用六组组件生成 51 个独立网格。将 [尺寸配置](skills/blender-studio/assets/window-seat.json) 中 Base 的 `bays` 改为 3，重建后每扇门宽 796 mm，窗洞和台面不动。每个面板都能单选，名义尺寸另存到 `parts.json`。清单用于方案核对，生产下料还要考虑封边、五金和加工余量。

</details>

[运行参数化木作](skills/blender-studio/references/joinery.md)　·　[墙洞、柜体、台板和 L 形槽源码](skills/blender-studio/scripts/joinery.py)　·　[八组建模改稿案例](skills/blender-studio/references/modeling-cases.md)

<a id="match"></a>
## 02　焦距未知，怎样判断机位是否对上

> 我有一张壁龛的正面参考。拱顶、画框和长凳要对齐，近处书角也得落在原来的位置。先别动家具，看看只改摄影机能做到哪一步。

我们把默认演示第 157 帧的相机参数藏起来，将 15 个已知三维点的投影取整到像素。用其中 12 个点解算机位，留下画中太阳、踢脚线和前景书角三个点检验结果。这样即便远处墙面看起来吻合，也能用近处的书角发现透视偏差。

![校准报告，绿色为十二个拟合点，橙色为三个独立检验点，右侧为重投影误差](examples/calibration.svg)

| 参考帧对照原镜头起点 | 参考帧对照反求机位重渲 |
|---|---|
| ![青色和橙色边缘错位](examples/edges-before.png) | ![匹配后大部分轮廓重合](examples/edges-matched.png) |
| 参考边缘匹配率 **25.36%** | 参考边缘匹配率 **99.06%** |

图中青色来自参考帧，橙色来自试渲，重合处显示为白色。匹配率统计参考轮廓中能在 2 像素内找到试渲边缘的比例。反向再算一次，校准后为 **97.79%**，用来检查画面是否多出轮廓。

本次从 768 × 432 的画幅求得 **23.835 mm**，原镜头为 24 mm。三个独立点的最大偏差为 0.754 像素。这组数据来自同一模型的合成测试。实拍项目还要处理镜头畸变、裁切、移轴和几何误差。

[复现相机盲测](skills/blender-studio/references/alignment.md)　·　[查看 15 组坐标](skills/blender-studio/assets/calibration.json)　·　[生成叠图、边缘图和差异热图](skills/blender-studio/scripts/compare_views.py)

<a id="path"></a>
## 03　把三张构图连成一条 8 秒镜头

> 从花瓶一侧开场，走到壁龛正中时画纸居中，继续向右看见书架。中间只经过一次，最后留一点时间看清空间。

| F1　起步 | F85　经过 | F175　落幅 |
|---|---|---|
| ![起点花瓶在左侧](examples/take-0001.jpg) | ![画纸经过中央](examples/take-0085.jpg) | ![终点书架与侧墙](examples/take-0175.jpg) |

这条镜头沿用上面的房间，新建一台摄影机和一个独立的注视目标。每个机位只需给出帧号、眼位 `eye` 和目标 `look_at`。调整视线可以只改目标，调整移动路径可以只改摄影机。两组关键帧都保留在 Blender 里。

![八秒运镜，左图显示俯视轨迹与视线目标，右图为每帧的行进速度和角速度](examples/path-analysis.svg)

俯视图中，绿色是相机走过的 **3.605 米**，橙色是视线与目标。右侧两条曲线分别表示平移速度和转动速度。第 85 帧速度回落到约 0.490 m/s，摄影机仍在移动和转向。第 175 帧抵达后，剩余 17 个帧间隔保持稳定。

**换成自己的房间**　从[机位配置](skills/blender-studio/assets/camera-path.json)开始，按场景坐标调整位置和目标，增删机位或改帧号。脚本会在新副本中生成动画，保留原相机。竖幅项目要重新检查画面边缘和前景遮挡。

[观看 8 秒成片](examples/take-8s.mp4?raw=true)　·　[在已有工程中试拍](skills/blender-studio/references/camera-path.md)　·　[查看插值与逐帧求值](skills/blender-studio/scripts/camera_path.py)　·　[生成 SVG 图表](skills/blender-studio/scripts/plot_report.py)

<a id="revision"></a>
## 04　同样是 8 秒，为什么中间顿了一下

> 三个机位的静帧都对，但走到正中时像停了半拍。保留起点、正中和落幅的时间，把多出来的停顿找出来。

为了复现这个问题，我们把第 85 帧的眼位和目标再写到第 95 帧。总帧数、画幅、焦距和落幅时间保持不变。两份工程分别关闭后重开，逐帧读取摄影机在世界坐标中的实际位置。

![橙线在第 86 到 95 帧跌至零，绿线持续通过，最后两条线同时归零](examples/motion-review.svg)

橙线中段落到零，检查器标出 **F86–95 的 10 个静止间隔**，约 0.42 秒。删掉重复机位后，绿线连续通过。两条曲线末尾都为零，因为 F176–192 已明确允许停留。用同一条规则复核，意外停顿从 10 个间隔降到 0。

| 检查层级 | 在本例中怎么查 | 发现异常后看哪里 |
|---|---|---|
| 相机运动 | 指定必须移动的区间、允许停留的区间和单步上限 | 报告中的到达帧、前后两步的位移与转角 |
| 净空和穿墙 | 检查镜心离网格表面的距离，并沿帧间连线试射 | 首次碰到的物体、坐标和附近帧 |
| 主体遮挡 | 在画纸投影范围内按 9 × 9 采样 | 遮挡者名单。本例中纸面上的太阳和线条也会挡住纸面 |
| 成片 | 完整解码，核对帧数、时间戳、重复帧与单帧亮度突变 | 回放异常帧前后，区分预期闪光、切点和渲染故障 |

[重做一次故障演练](skills/blender-studio/references/quality.md)　·　[查看正反例测试](tests/qa_checks.py)　·　[渲染与交付检查](skills/blender-studio/references/delivery.md)

<a id="arc"></a>
## 05　13 秒客厅长弧，边后拉边向右摇

![客厅白模的起点、中间构图和落幅](examples/arc.jpg)

> 13 秒竖屏，经过中间构图时继续往前走，同时向右摇。不要在中间拐角、停下来再转。最后给展架留一点稳定时间。

旧稿在 F117–186 原地转向。修改时把第二张参考图作为轨道必须经过的位置，改在 **F144** 命中构图。这一段的 69 个帧间隔都发生了平移和右摇，行进约 1.743 米，同时右转约 11.80°。到 F363 才真正停稳。

![真实客厅运镜的三点轨道、视线方向、经过时间和速度平台](examples/arc-map.svg)

这条历史轨道为 **1080 × 1920、30 fps、390 帧**。它采用 Follow Path 约束，路径和朝向可分开修改。重放脚本只重建摄影机、轨道、三个方向标记和时间线，不包含原项目的家具和贴图。要直接看到室内画面，请从前面的午后壁龛开始。

[生成原轨道](skills/blender-studio/references/arc-replay.md)　·　[计算经过点与速度](skills/blender-studio/references/camera.md)　·　[另看隔断环绕、厨房推进和进门左摇](skills/blender-studio/references/motion-cases.md)

<a id="home"></a>
## 06　住宅四机位，先找出哪些画面共享结构

| 卧室窗边书桌 | 客厅双人窗座 | 楼梯展示龛 | 共享岛台 |
|---|---|---|---|
| ![书桌](examples/home-1.jpg) | ![窗座](examples/home-2.jpg) | ![端龛](examples/home-3.jpg) | ![岛台](examples/home-4.jpg) |

> 窗边的书桌看起来太宽。调整后要保留转角墙、窗帘和柜体的关系。餐厨的另外两张图也要能从同一个模型拍出来。

第三、第四张看的是同一个餐厨空间。转到岛台另一端，楼梯、高柜与龙头仍然能对上。第一张书桌需要先检查墙体转折和窗帘盒，再调镜头与桌宽。下方保留了三次试拍，便于区分模型改动和取景变化。

| 初稿 | 修正窗帘和墙体 | 收窄并重新对位 |
|---|---|---|
| ![初稿书桌](examples/desk-v1.jpg) | ![调整窗帘和墙体](examples/desk-v2.jpg) | ![最终书桌](examples/home-1.jpg) |

[四台相机参数、三轮提示词与复开验收](skills/blender-studio/references/residence.md)

<details>
<summary><strong>更多案例 · 从台面收口到能自己走动的两层住宅</strong></summary>

| 胡桃木与台面的通长收口 | 梳妆区与隔断的反面 |
|---|---|
| ![木收口](examples/trim.jpg) | ![梳妆区](examples/vanity.jpg) |
| **镜墙起居室的剖切轴测** | **两层别墅的庭院与入口** |
| ![轴测](examples/living.jpg) | ![别墅](examples/villa.jpg) |

[建模实战](skills/blender-studio/references/modeling-cases.md)记录了怎么判断黑缝缺的是结构、收口还是光照，以及怎么检查侧面与镜中区域。[漫游交付](skills/blender-studio/references/delivery.md#tour)还包括 Blender 内行走、16 个 8K 全景点位和 30 条方向跳转的做法。

</details>

<a id="start"></a>
## 安装和第一次试跑

把下面这段发给有本机命令权限的 Agent。已经装过同名技能时先检查版本，避免并存两份。

> 请从 https://github.com/wuyangmiemiecheng-hue/blender-studio-skill 安装 `skills/blender-studio`。先检查已有技能和 Blender 环境。保留正在使用的工程和 MCP 配置。用「午后壁龛」生成可编辑房间，按自定义 8 秒机位试拍，给我 F1、F85、F175 三张图、速度曲线和复开检查报告。

**已安装时**，直接用 `$blender-studio` 加项目要求即可。[更多委托范例](skills/blender-studio/references/prompts.md)包含局部修订、白模恢复材质和交互漫游。

| 功能 | 本机环境 |
|---|---|
| 建模、摄影机动画、工程复开 | Blender 自带 Python。示例使用 Blender 5.2.4 LTS |
| 环境检测和图表 | 系统 Python 3.10+，标准库即可 |
| 机位解算与图像对比 | 系统 Python 加 NumPy、SciPy、OpenCV，见[独立安装方法](skills/blender-studio/references/alignment.md) |
| MP4 验收 | 系统 Python 加 FFmpeg 和 FFprobe |
| 操作正在使用的 Blender 窗口 | [配套 MCP](skills/blender-studio/references/setup.md#mcp)。独立后台制作可直接运行 |

<details>
<summary><strong>手动安装 · Windows、macOS、Linux</strong></summary>

下载 ZIP 或执行以下命令。保留完整目录，包括 `SKILL.md`、`agents`、`assets`、`references` 和 `scripts`。如有自定义技能目录，也请先查重。仓库中的 `examples` 与 `tests` 供阅读和复测，独立安装时可省略。

```powershell
git clone https://github.com/wuyangmiemiecheng-hue/blender-studio-skill.git
$Skills = Join-Path $HOME '.agents/skills'
$Legacy = Join-Path $HOME '.codex/skills/blender-studio'
if ((Test-Path "$Skills/blender-studio") -or (Test-Path $Legacy)) {
    Write-Output '已发现同名技能，请先核对现有版本。'
} else {
    New-Item -ItemType Directory -Force -Path $Skills | Out-Null
    Copy-Item -LiteralPath ./blender-studio-skill/skills/blender-studio -Destination $Skills -Recurse
}
```

```sh
git clone https://github.com/wuyangmiemiecheng-hue/blender-studio-skill.git
if test -e "$HOME/.agents/skills/blender-studio" || test -e "$HOME/.codex/skills/blender-studio"; then
    echo '已发现同名技能，请先核对现有版本。'
else
    mkdir -p "$HOME/.agents/skills" && cp -R blender-studio-skill/skills/blender-studio "$HOME/.agents/skills/"
fi
```

重新加载技能或开启新会话。其他 Agent 可直接读取 [SKILL.md](skills/blender-studio/SKILL.md) 并使用相对路径。

</details>

<details>
<summary><strong>终端试跑 · 从干净场景到八秒镜头和报告</strong></summary>

从 `skills/blender-studio` 目录执行。确保各输出目录尚不存在。若 `blender` 不在 PATH，用检测到的完整可执行路径。PowerShell 的带空格路径前加 `&`。多个 Blender 版本用 `--blender` 选一个可信的路径。

```sh
python scripts/doctor.py
python scripts/doctor.py --probe
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/studio_demo.py -- --out ./room
blender -b --factory-startup --disable-autoexec ./room/studio.blend --python-exit-code 1 -P scripts/camera_path.py -- --config assets/camera-path.json --out ./take
blender -b --factory-startup --disable-autoexec ./take/camera-path.blend --python-exit-code 1 -P scripts/inspect_scene.py -- --json ./take/check.json --moving 1:192 --allow-hold 176:192 --clearance-m 0.05 --subject Paper --min-visible 0.5
python scripts/plot_report.py ./take/camera-path.json --svg ./take/shot.svg
blender -b --factory-startup --disable-autoexec ./take/camera-path.blend -o "//frames/view_####" -F PNG -f 1,85,175
```

打开 `take/camera-path.blend` 修改新相机和目标，`take/shot.svg` 查看轨迹，`take/check.json` 查看检查结果。检查触发时先看报告中的帧号和物体名。手动改过工程后要另存再检查，原始生成报告不会跟着变动。

</details>

### 版本与验证范围

**v1.1.0** 在 Windows、Blender 5.2.4 LTS 上验证了参数化建模、机位反求、轮廓比较、运镜重开、几何检查和视频解码。两条壁龛视频均为 768 × 432、24 fps，原版 13 秒共 312 帧，新版 8 秒共 192 帧。新版实渲到 F175，用落幅静帧保持至 F192。两条视频都完成了全片解码。

新版 [MCP 构建脚本](skills/blender-studio/scripts/setup_mcp.py) 固定使用[个人仓库的指定提交](https://github.com/wuyangmiemiecheng-hue/mcp-blender/tree/f95d76b431b63e06cb727fbf532544109b654be7)，在独立目录配对构建服务端与插件，移除插件单独从上游更新的入口。已验证构建、插件字节与后台注册、注销。实时握手需要在目标设备另行验证。已有插件和客户端配置不会随技能升级改变。

[环境安装与故障排查](skills/blender-studio/references/setup.md)　·　[仓库复测脚本](tests)

macOS、Linux、全新系统安装与实拍畸变校正未在本次验证。案例仅公开可分享的建模结果、演示资产和参数，未附客户 PDF、原工程、私有贴图或个人配置。
