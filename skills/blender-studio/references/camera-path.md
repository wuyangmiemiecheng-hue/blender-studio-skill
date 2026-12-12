# 用自定义机位生成可编辑的运镜

先确定摄影机经过哪里、各帧看向哪里，再把世界坐标填写到 [camera-path.json](../assets/camera-path.json) 的副本里。[camera_path.py](../scripts/camera_path.py) 会在独立后台生成相机、注视目标和逐帧记录。示例适配 [午后壁龛](demo.md)，以 24 mm 镜头在 8 秒内向右移动，视线逐渐转向左侧。

## 在有家具的房间里试拍

从技能根目录执行。下面先生成演示房间，再在工程副本里加一条新运镜，最后重开副本检查。已有工程可以跳过第一行，把第二行里的 `./room/studio.blend` 替换成要用的文件。输出目录须为新路径。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/studio_demo.py -- --out ./room
blender -b --factory-startup --disable-autoexec ./room/studio.blend --python-exit-code 1 -P scripts/camera_path.py -- --config assets/camera-path.json --out ./take-01
blender -b --factory-startup --disable-autoexec ./take-01/camera-path.blend --python-exit-code 1 -P scripts/inspect_scene.py -- --json ./take-01/check.json --motion --moving 1:192 --allow-hold 176:192 --max-step-m 0.03 --max-turn-deg 0.3 --clearance-m 0.05 --subject Paper --min-visible 0.5
python scripts/plot_report.py ./take-01/camera-path.json --svg ./take-01/chart.svg
```

第三行的 `Paper`、运动时段与阈值针对本例，换工程后按[验收指南](quality.md)更换。第四行用系统 Python 生成[轨迹与速度图](../scripts/plot_report.py)，左侧同一坐标系显示镜心与目标，右侧分别画出每步平移和转角乘帧率后的速度。默认每 Blender 单位 1 米，使用其他单位时传入 `--metres-per-unit` 加实际比例。若俯视图机位重叠，按 JSON 帧号核对三维坐标。SVG 是生成时的快照。

只需摄影机和注视目标时，省略输入工程。空场景不含家具和灯光。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/camera_path.py -- --config assets/camera-path.json --out ./rig-01
```

## 改成自己的镜头

| 参数 | 填法 |
| --- | --- |
| `fps`、`end_frame` | 从第 1 帧开始播放。帧率取 1–240 的整数，尾帧取 2–100000 的整数。示例 192 帧 ÷ 24 fps = 8 秒。 |
| `resolution`、`lens_mm` | 宽和高各 4–65536 像素，方形像素，100% 输出。焦距固定在 1–5000 mm 之间，使用 Blender 默认传感器和自动适配。竖幅可用 `[720, 1280]`，切换后要重看构图。 |
| `waypoints` | 至少两个点，每个点都填 `frame`、`eye`、`look_at`。帧号为严格递增的整数，限于播放范围。坐标按世界 X、Y、Z 填写，单位与工程内部单位一致，示例每单位 1 米。 |
| 起停和中途停留 | 首点之前与末点之后保持姿态。中途想停 10 帧，可复制 F85 的完整坐标并在它后面新增 F95。只重复 `eye`、改变 `look_at` 就能原地摇镜。 |

示例从 F1 出发，F85 经过正中，F175 抵达，F176–192 静止。若只想让相机绕单件家具移动，把所有 `look_at` 设成家具中心。改时长时一起改各点帧号，单独增加尾帧只会加长停留。

## 编辑和复核

重开副本时默认选中新相机。看时间线时以 `Path F1`、`Path F85`、`Path F175` 为准。旧版壁龛的 `Niche` 与 `Settle` 标记仍然保留，其中 `Settle` 位于新播放范围之外。

- 打开 `camera-path.blend`，在 `Studio - Camera path` 集合中选 `Path - Camera` 调整位置，选 `Path - Look at` 调整视线。相机通过 Track To 朝向目标。在曲线编辑器中调整两组位置通道，每个机位各有一组贝塞尔关键帧。左右手柄用相同斜率连接，折返或相邻位置重复时速度可降为零。移动关键帧后记得复查两侧手柄。
- `camera-path.json` 记录输入、实际对象名和 Blender 求值后的每帧位置、目标、视线 `forward`、相邻位移 `step`、每秒速度 `speed`、姿态变化角度 `turn_deg`。示例全程约 3.605 米，最高约 0.694 米/秒。复开报告 `check.json` 中的 `motion.summary.cuts` 应为空，`pose_hold_to` 应仅有 F176–192。手工改动后另存工程，换新报告名重跑检查。
- 旧工程只读取磁盘版本。副本保留原相机和时间标记，解除当前场景的旧标记相机绑定，详情见 `summary.unbound_markers`。副本会采用新画幅、时间范围、帧率及 `//frames/path_` 输出前缀，重置时间映射并关闭预览范围、局部渲染、序列编辑器输出和合成输出。需要旧后期效果时，先检查相关节点和输出路径再重新启用。外部资产仍需保留。
- 这是平滑插值，速度会随点距和帧距变化。弯道可能越出两点之间的范围。脚本检查整数帧上的目标指向，镜心与目标重合或视线几乎垂直时会报错。没有自动避障，也不保证子帧上的姿态稳定。至少复看起点、转折、终点和临近家具的画面。含模拟的场景逐帧求值可能较慢。
