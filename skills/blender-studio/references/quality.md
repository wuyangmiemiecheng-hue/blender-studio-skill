# 自动定位停顿、跳变、穿墙、遮挡和闪帧

先明确哪些帧要求连续移动，主体是哪一个网格，允许多大步长。按需启用以下检查。省略这些选项时保留[原有报告](delivery.md#video)，停顿和视频重复帧仍只供参考。命令从 `skills/blender-studio` 运行，已有工程只读复开，新目录与报告文件请换用未占用的名称。

## 先跑一条已知的镜头

以下命令生成[午后壁龛](demo.md)的可编辑工程，检查 312 帧，再解码仓库自带的视频。单独安装技能时没有 `examples`，最后一条换成自己的成片和相应规格。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/studio_demo.py -- --out ./qa-alcove
blender -b --factory-startup --disable-autoexec ./qa-alcove/studio.blend --python-exit-code 1 -P scripts/inspect_scene.py -- --json ./qa-alcove/shot.json --motion --moving 1:312 --max-step-m 0.05 --max-turn-deg 2 --clearance-m 0.05 --subject "Paper" --min-visible 0.25
python scripts/video_check.py ../../examples/studio-arc.mp4 --size 768x432 --fps 24 --frames 312 --silent --moving 1:312 --flash-threshold 24 --json ./qa-alcove/video.json
```

在 Windows 与 Blender 5.2.4 的一次复测中，峰值位移约 0.0173 m/帧，峰值转角约 0.1725°/帧，画纸网格最低可见比例约 75%。前面的阈值为本例留了余量。不同镜头要按速度、构图和帧率重定阈值。以预期最高 1.2 m/s、24 fps 为例，单步上限可先取 1.2 ÷ 24 = 0.05 m。

## 怎样填写帧号

**如何解释画纸只看见约四分之三。** 在[8 秒壁龛运镜](camera-path.md)中，`Paper` 是装饰画的纸面。翻查 `blocked_by`，先命中的是贴在纸面上的太阳和线条，即 `Ocher sun` 与 `Contour` 系列。图案本身也有几何厚度。要检查家具是否挡住画作，应复核这些名称与实渲图，别把所有未命中的样本都算成家具遮挡。

- 工程使用 Blender 帧号。视频从解码第一帧开始默认编号 1，若对应工程 F101，加 `--first-frame 101`。仅适用于逐帧一一对应的镜头。旧字段 `adjacent_exact_repeats_to_zero_based` 和抽帧表索引仍从 0 开始。
- `--moving A:B` 检查 A→A+1 到 B−1→B。可重复指定多个区间，分开写能跳过切点。工程要求镜心每步至少平移 0.000001 m，纯摇镜、变焦或固定机位不要套用。视频要求相邻解码像素不完全相同。两种检查分别针对相机与画面。
- `--allow-hold A:B` 豁免到达帧在 A 至 B 的停顿或重复，可重复指定，须和 `--moving` 一起用。它不要求该段保持静止，也不豁免跳变、穿墙、遮挡或闪帧。各区间不得越界。
- 例如[历史弧线](arc-replay.md)到 F363 已落稳。以下命令允许 F363→364 起的 27 个静止间隔。去掉 `--allow-hold 364:390` 可复现一次验收失败，换新报告文件后再运行。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/arc_replay.py -- --out ./qa-arc
blender -b --factory-startup --disable-autoexec ./qa-arc/arc-replay.blend --python-exit-code 1 -P scripts/inspect_scene.py -- --json ./qa-arc/shot.json --motion --moving 1:390 --allow-hold 364:390 --max-step-m 0.05 --max-turn-deg 2
```

## 读报告并复核现场

显式启用的检查发现异常时先写 JSON 再返回非零。Blender 命令须保留 `--python-exit-code 1` 并放在 `-P` 前。参数、读写、解码错误可能没有报告。两份脚本都依赖同目录的 `scene_qa.py`。

| 检查范围 | 报告位置与判读 |
|---|---|
| 工程运动 | `motion.qa.findings` 中 `translation_hold` 是平移停顿。`step_jump` 和 `turn_jump` 是单步距离或转角超过各自上限。跳变按整段检查，活动相机切换时跳过跨镜头一步。单台相机的有意硬切应分段复核。 |
| 镜心与几何 | `--clearance-m` 在每帧检查镜心到求值后网格表面的距离，过近报 `low_clearance`。相邻帧的镜心连线用到达帧的场景试射，首次碰撞报 `path_crossing`，附物体和世界坐标。距离按场景单位比例换算成米。 |
| 主体 | `--subject` 可多次指定不同网格，名称要精确。`--min-visible` 对每个主体和每帧都生效，默认 0.5。透视相机下，在包围盒投影内取 9×9 条射线。分母为能命中单独主体的样本，分子为画幅和裁剪范围内首先命中主体的样本。见 `motion.frames[].visibility` 的 `ratio` 和 `blocked_by`。低于阈值报 `subject_visibility`。包围盒跨近裁面或无有效样本时记 0，并给出原因。 |
| 成片 | `qa.unexpected_repeats_to` 列出意外完全重复的到达帧。压缩噪声会让肉眼静止的画面不再完全相同。`qa.flash_candidates` 列出可疑帧号与前中后三个平均灰度值。画面缩至 32×18 的 8 位灰度，前后变化反向且两侧差值均达到 `--flash-threshold` 才标记。全片检查，首尾帧缺少双侧参照。闪光灯和快切可能触发，局部闪烁、持续多帧的曝光变化可能漏过。 |

**几何检查的边界**　使用当前视图层的求值几何，和最终渲染的可见性可能不同。玻璃也可能挡射线。细线、空框、实例、透明材质、镜中主体和景深要看实渲。净空只检查镜心，未覆盖近裁面四角、人物体积、实体内部判定、帧间曲线和快速移动障碍。大场景建议先在副本缩短帧段。报告通过后仍要回放转折、最窄处和遮挡变化。

## 把修改前后的速度画在一张图上

先完整运行[8 秒演示](camera-path.md)，得到 `room/studio.blend` 与 `take-01/check.json`。复制 [camera-path.json](../assets/camera-path.json) 为 `pause.json`，将 F85 这一整项复制到它和 F175 之间，仅把新项的 `frame` 改为 95。两点眼位和注视点完全相同，形成 10 个静止间隔。

```sh
blender -b --factory-startup --disable-autoexec ./room/studio.blend --python-exit-code 1 -P scripts/camera_path.py -- --config ./pause.json --out ./pause
blender -b --factory-startup --disable-autoexec ./pause/camera-path.blend --python-exit-code 1 -P scripts/inspect_scene.py -- --json ./pause/check.json --moving 1:192 --allow-hold 176:192
```

第二条应当返回 1。查看报告，确认失败原因是 F86–95 的 `translation_hold`。然后执行下面的比较命令。

```sh
python scripts/plot_report.py ./take-01/check.json --before ./pause/check.json --svg ./revision.svg
```

[绘图脚本](../scripts/plot_report.py) 从两次复开的工程报告读取实际步长、单位比例、帧率和意外停顿。帧区间、帧率、移动区间与允许停顿配置要一致。活动相机发生切换时应拆镜再比。橙线代表改前，绿线代表改后。图例只计未获豁免的静止间隔，跳变和遮挡仍要看原始报告。

## 运行正反例

仓库根目录执行 `python -B tests/qa_checks.py`。需 Python 3.10+、FFmpeg、FFprobe 和 Blender。若 Blender 不在 PATH，可在 PowerShell 当前会话设置 `$env:BLENDER = 'D:\Blender\blender.exe'`，按实际路径替换。测试在系统临时目录生成独立练习场景和无损视频，验证通过与失败退出码、异常帧号、允许停留和旧版行为，不操作当前 Blender 窗口。
