# 从参考图反求机位，再用独立点检查透视

已有可量测的三维锚点时，用 [match_camera.py](../scripts/match_camera.py) 同时求相机位置、旋转与焦距。若只有一张照片，先按[建模与校准](modeling.md)建立有尺度的灰模，再做对应点。镜头匹配需要已有的三维坐标，无法靠一张无标注照片恢复真实进深。

## 用午后壁龛做一次盲测

> 给出取整到像素的 12 对锚点，隐藏相机参数。先反求一台定焦相机。把装饰画的太阳、踢脚线和近处书角留到最后，检验新机位能否同时对准三个深度。

从技能根目录执行。系统 Python 需 NumPy、SciPy 和 OpenCV，Blender 不需要安装这些包。先试 `python -c "import cv2, numpy, scipy"`。若缺依赖，可在独立虚拟环境执行 `python -m pip install numpy scipy opencv-python-headless`。已有提供 `cv2` 的 OpenCV 时保留原包。各 `--out` 指向尚不存在的目录。已生成[默认横版预览](demo.md)时跳过第一行并替换文件路径。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/studio_demo.py -- --out ./alcove-v01 --preview
python scripts/match_camera.py assets/calibration.json --out ./match --max-error 1
python scripts/plot_report.py ./match/camera.json --svg ./match/anchors.svg
blender -b --factory-startup --disable-autoexec ./alcove-v01/studio.blend --python-exit-code 1 -P scripts/apply_camera.py -- --fit ./match/camera.json --out ./aligned
blender -b --factory-startup --disable-autoexec ./aligned/aligned.blend --python-exit-code 1 --python-expr "import bpy; bpy.context.scene.cycles.samples=16" -o "//render_####" -f 157
python scripts/compare_views.py ./alcove-v01/middle.png ./alcove-v01/start.png --out ./before
python scripts/compare_views.py ./alcove-v01/middle.png ./aligned/render_0157.png --out ./after --tolerance 2 --min-coverage 0.95
```

**实测条件。** [校准样例](../assets/calibration.json)来自 F157 的几何投影取整，预览为 768×432。原镜头 24 mm，求得 23.835 mm。拟合点均方根误差 0.332 px，3 个留验点为 0.624 px，最大留验偏差 0.754 px。将结果写入 Blender 后，重新投影与计算值相差不足 0.001 px。这里检验的是已知几何下的解算与坐标转换。实拍误差还取决于选点、畸变和建模精度。

| 参考图固定为 F157 | 参考边缘在 2 px 内找到渲染边缘 | 反向覆盖 | 通道平均绝对差，满量程 255 |
| --- | ---: | ---: | ---: |
| 用 F1 作错位对照 | 25.36% | 27.11% | 36.44 |
| 拟合后重渲 F157 | 99.06% | 97.79% | 1.37 |

上述图像数据来自 Blender 5.2.4 LTS、Cycles CPU、16 采样的同场景实测。降噪、渲染设备或版本变化会影响边缘位置。对实拍与白模，先看轮廓和独立锚点，谨慎使用色差与覆盖率门槛。

## 换成自己的空间

用浏览器打开 [plot_report.py](../scripts/plot_report.py) 输出的 `anchors.svg`。左边按画幅定位绿色拟合点与橙色留验点，右边按误差列出最大的四项。若偏差集中在同一深度，先核对相机位置与焦距。图中点位名称可来自输入 JSON，外发前检查是否含项目名称。

1. 复制样例 JSON。填入原图像素 `size: [宽, 高]`。每行 `xyz` 是 Blender 世界坐标，使用工程原有单位；`uv` 是从左上角起算的连续像素，右下边界为宽、高。统一 EXIF 方向、裁切与缩放。当前模型假设主点在画幅中心、方形像素、透视镜头、无畸变。移轴、偏心裁切、鱼眼与全景需另行校准。
2. 选至少 6 个不同且不共面的拟合点。分散在近、中、远景和画面四周，优先门框、柜角与固定节点。另用 `"check": true` 标出不参与求解的留验点。不要用反射中的虚像。若焦距已知，可在顶层加入 `"focal_px": 512` 固定像素焦距。水平适配时，像素焦距等于镜头毫米数乘以画幅像素宽度，再除以传感器宽度。
3. 求解器用 EPnP 初始化，以稳健最小二乘拟合。未知焦距时在图宽的 0.2–6 倍范围内求解。输出 `camera.json` 含 Blender 世界变换、按水平传感器宽 36 mm 换算的等效焦距、逐点残差、拟合与留验统计。指定 `--max-error` 时，任何点超限都会保存报告并以非零状态退出。先查看最差点，排查误标、镜头模型及景深分布，勿靠删除不利点过关。
4. [apply_camera.py](../scripts/apply_camera.py) 在独立后台读取已有工程，为活动场景新增静态相机并设为活动机位，调整分辨率、像素比例与渲染边界，写到新的 `aligned.blend`。原相机和动画保留。若有相机绑定标记、锚点超出裁剪范围或投影核对失败，将停止保存。实际项目先核对动画帧、其他场景、合成器、序列编辑器及外部写盘节点。
5. [compare_views.py](../scripts/compare_views.py) 比较同尺寸、方向已归一的 8 位不透明 RGB 图，不自动缩放或平移。先看 `overlay.png` 的双影，再看 `edges.png` 中的青色参考线、橙色渲染线与白色重合线。`difference.png` 用每像素最大的通道绝对差着色，越亮差异越大。`report.json` 分别统计两组 Canny 边缘到对方最近边缘的中位数、95 分位距离和容差内比例。默认容差 2 px。可选 `--min-coverage` 取 0–1，任一方向不达标时保留报告并返回非零。重复格栅、光影和材质都可能干扰匹配，仍要对照主体和遮挡关系。
