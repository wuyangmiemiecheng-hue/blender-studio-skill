# Blender Studio · 空间建模与运镜

让 Agent 从参考图、尺寸图和 PDF 出发，和你一起做可编辑的 Blender 工程。可以从一面墙的剖面开始，也可以接手续稿、校准机位，最后交付白模动画、材质渲染或能在 Blender 里走动的住宅。

[安装和连接](skills/blender-studio/references/setup.md) · [提示词库](skills/blender-studio/references/prompts.md) · [建模](skills/blender-studio/references/modeling.md) · [运镜](skills/blender-studio/references/camera.md) · [渲染验收](skills/blender-studio/references/delivery.md)

![午后壁龛，木作、长凳与纸灯的实渲画面](examples/studio.jpg)

**午后壁龛**　[下载 13 秒演示](examples/studio-arc.mp4?raw=true) · [看同机位白模](examples/clay.jpg) · [自己生成工程](skills/blender-studio/references/demo.md)

一个脚本生成房间、弧顶木作、家具、装饰、灯光和可编辑的相机动画。镜头沿弧线向右走，视线向左转。留意前景圆桌和后墙画框的相对位移。演示视频为 768×432、24 fps、312 帧，支持另出竖屏和可逆白模。

## 把这句话发给你的 Agent

> 请从 https://github.com/wuyangmiemiecheng-hue/blender-studio-skill 安装 `skills/blender-studio` 这个技能。先只读检测本机 Blender 和 MCP。确实没装 Blender 时可以尝试使用本机包管理器安装，失败就告诉我具体手动步骤。保留已打开的工程和现有配置。然后用午后壁龛生成一个可编辑工程，先给我首、中、尾三帧和复开检查结果。

有工具权限的 Agent 才能执行本机命令。只下载技能不会自动运行安装器。新装实时协作优先使用 [wuyangmiemiecheng-hue/mcp-blender](https://github.com/wuyangmiemiecheng-hue/mcp-blender)，个人版不可用时先验证本机已有的配套 MCP。仅做离线建模、预览和批渲染可以直接调用 Blender。

<details>
<summary><strong>自己安装或检查目录</strong></summary>

下载 ZIP 或使用下面的命令，把完整的 `skills/blender-studio` 文件夹复制到 Agent 的技能目录，保持 `SKILL.md`、`agents`、`references`、`scripts` 在一起。若已有同名目录，先比较版本，不要直接覆盖。Codex 用户级目录参考 [Skills 文档](https://developers.openai.com/codex/skills/)。

```powershell
git clone https://github.com/wuyangmiemiecheng-hue/blender-studio-skill.git
$Skills = Join-Path $HOME '.agents/skills'
New-Item -ItemType Directory -Force -Path $Skills | Out-Null
if (-not (Test-Path "$Skills/blender-studio")) {
    Copy-Item -LiteralPath ./blender-studio-skill/skills/blender-studio -Destination $Skills -Recurse
}
```

```sh
git clone https://github.com/wuyangmiemiecheng-hue/blender-studio-skill.git
mkdir -p "$HOME/.agents/skills"
test -e "$HOME/.agents/skills/blender-studio" || cp -R blender-studio-skill/skills/blender-studio "$HOME/.agents/skills/"
```

重新加载技能或新开会话后，用 `$blender-studio` 调用。其他 Agent 可以直接读取 [SKILL.md](skills/blender-studio/SKILL.md) 并按相对路径访问脚本和文档。仓库的 `examples` 是阅读用预览，不影响单独安装技能。

</details>

### 先做一次小测试

在 `skills/blender-studio` 目录运行。找不到 `blender` 命令时用探测到的完整可执行路径。`--out` 需要尚不存在的目录。建议把输出放在项目工作区。

```sh
python scripts/doctor.py
python scripts/doctor.py --probe
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/studio_demo.py -- --out ./alcove-v01 --preview
blender -b --factory-startup --disable-autoexec ./alcove-v01/studio.blend --python-exit-code 1 -P scripts/inspect_scene.py -- --json ./alcove-v01/check.json --motion
```

没有系统 Python、未装 Blender、使用便携版或有多个版本时，看 [分系统安装、首次设置与故障排查](skills/blender-studio/references/setup.md)。实时 MCP 需要带界面的 Blender。配套安装脚本会在独立目录构建指定提交，补上公开源码缺失的最小配置并关闭这份服务端的遥测。启用插件和接入客户端是另外两步。请只在可信本机运行。

## 实战一 · 四个机位如何共用三处空间

| 卧室窗边书桌 | 客厅双人窗座 | 楼梯展示龛 | 共享岛台 |
|---|---|---|---|
| ![书桌](examples/home-1.jpg) | ![窗座](examples/home-2.jpg) | ![端龛](examples/home-3.jpg) | ![岛台](examples/home-4.jpg) |

第三、第四张看的是同一个餐厨空间。转到岛台另一端，楼梯、高柜与龙头仍能对上。第一张书桌最初显得太宽，继续缩桌会把窗洞与柜体的比例一起带偏。把转角墙和帘盒关系还原后，再校准相机。

| 第一版 | 第二版 | 第三版 |
|---|---|---|
| ![初稿书桌](examples/desk-v1.jpg) | ![调整窗帘和墙体](examples/desk-v2.jpg) | ![收窄与对位后的书桌](examples/home-1.jpg) |

[查看四机位参数、三轮提示词和复开验收](skills/blender-studio/references/residence.md)

## 实战二 · 让第二张参考图成为经过点

![弧线运镜第一帧、中间第144帧和落幅第363帧](examples/arc.jpg)

> 13 秒竖屏，经过中间构图时继续往前走，同时向右摇。不要在中间拐角、停下来再转。最后给展架留一点稳定时间。

这个历史镜头使用 30 fps。第 144 帧通过中间构图，第 363 帧到位，保持到第 390 帧。下面的路径图与速度线来自实测轨道。用 [重放脚本](skills/blender-studio/references/arc-replay.md) 可单独生成原相机、可编辑轨道、三个方向标记与检查报告，不依赖原项目家具。

![弧线相机俯视轨迹与速度图](examples/arc-map.svg)

[六组运镜实战](skills/blender-studio/references/motion-cases.md) 还包括 4 秒隔断环绕、7 秒厨房推进、玻璃门入场、局部左摇和静帧分镜。每组写明改了什么、哪些画面保持原样、怎样核对接缝。

## 实战三 · 从木作细节到整栋住宅

| 胡桃木与台面的通长收口 | 梳妆区与隔断的反面 |
|---|---|
| ![木收口](examples/trim.jpg) | ![梳妆区](examples/vanity.jpg) |
| **镜墙起居室的剖切轴测** | **两层别墅的庭院与入口** |
| ![轴测](examples/living.jpg) | ![别墅](examples/villa.jpg) |

[八组建模案例](skills/blender-studio/references/modeling-cases.md) 覆盖槽口剖面、餐厨收口、镜墙、卧室、住宅、茶座、共居客厅与别墅。[交付指南](skills/blender-studio/references/delivery.md) 另有 16 点 8K 全景、原生行走、缓存与内存、材质还原和整片解码的处理方法。

## 实测范围

在 Windows 和 Blender 5.2.4 LTS 验证过后台探测、CPU 与 OptiX 示例、实景案例轨道复现、工程复开和 MP4 解码。个人版服务端 2.5.2 配套插件 2.3 已在独立 Blender 实例完成握手、场景查询与只读 Python 调用。现有服务端 2.2.7 配套插件 1.8 也通过了状态和场景查询。macOS、Linux 及从零安装 Blender 的系统包管理器分支未在本次实机测试。

案例使用去掉项目身份信息的建模结果和参数。历史参考原图、客户 PDF、原始工程、个人配置和私有贴图未随仓库分发。示例脚本可在本机生成新工程。
