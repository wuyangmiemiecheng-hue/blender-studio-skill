# 从毫米尺寸生成可编辑木作

> 3.6 米整墙，窗洞净宽 2.4 米，左右各留 600 毫米通高书格。窗下四扇门等宽，周边和扇间都留 3 毫米。台面与窗台齐平。窗上做一道向上开口的长槽。

从技能目录运行 [joinery.py](../scripts/joinery.py)。示例输入是 [window-seat.json](../assets/window-seat.json)。所有长度用毫米，轴向顺序 X、Y、Z。输出选择新目录。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/joinery.py -- --config assets/window-seat.json --out ./wall-v01 --preview
blender -b --factory-startup --disable-autoexec ./wall-v01/assembly.blend --python-exit-code 1 -P scripts/inspect_scene.py -- --json ./wall-v01/check.json
```

在 `assembly.blend` 展开 Joinery。六个空物体控制整组移动，子网格可独立编辑，倒角仍是修改器。`parts.json` 含输入和各件的名义尺寸、父级原点、转角、局部最小角点及实际对象名。`--preview` 会用 Cycles 渲染一张轴测图。

## 配置规则

根节点 `components` 为数组。每组有唯一 `id`、类型 `kind` 与世界坐标 `at`。可选 `yaw` 为绕局部原点、从 +Z 俯视逆时针的角度。局部 X 向右，Y 从正面向后，Z 向上。常规组件原点在左前下方。`size` 顺序为宽、深、高。可用 `finish` 统一指定 lime、oak、stone、shadow 或 sage 示意色。

| kind | 参数 | 构造 |
|---|---|---|
| wall | size，可选 opening = [距左, 离地, 洞宽, 洞高] | 单个矩形开口，左右和上下墙段分别成体。离地为 0 可作门洞。多个洞口先按实墙分段。 |
| cabinet | size，bays 默认 1，shelves 默认 0，panel 默认 18，doors 默认 false，gap 默认 3 | 各列等宽，每列设同样数量的中间层板。总深含背板及可选门板。侧板、背板、分隔板、顶底、层板与门板同厚。 |
| panel | size | 单块台板、垫板、封边或补板。 |
| channel | length，clearance = [净宽, 净高]，rim，base | 原点在墙面与底板底的交线左端。向 −Y 外挑，墙作内壁，底和外沿独立。沿顶标高减净高和底厚得到原点 Z。 |

## 用尺寸复核

- 墙高 2800。洞口底标高 900，洞高 1550，顶标高 2450。台面厚 40，低柜高 860。侧柜进深 365，低柜 520，台面 550，前缘挑出 30。
- 四扇门共有五道缝，单扇宽 (2400 − 5 × 3) ÷ 4 = 596.25。柜内五块竖板各厚 18，单格净宽 (2400 − 5 × 18) ÷ 4 = 577.5。门板和柜内开间分开核算。
- 墙槽长 2400，净宽 100、净高 80、外沿厚 20、底厚 20。总挑出 120，总高 100，底标高 2540。底板占满外挑，外沿从底板顶开始，两件无体积重叠。
- 按示例应有 51 个网格。规格改成三扇门时只改 Base 的 `bays` 为 3，重新生成到新路径，单扇变为 796 mm。墙洞和台板仍保持原宽。调整窗洞总宽时另算左右书格、柜宽和台板，跨组件尺寸不会自动联动。

## 加到已有文件

```sh
blender -b --factory-startup --disable-autoexec ./room.blend --python-exit-code 1 -P scripts/joinery.py -- --config ./my-wall.json --out ./room-v02
```

在副本中添加组件，按场景 `scale_length` 换算，保留原机位和灯光。此时省略 `--preview`。脚本只追加，重复试算从原基线重跑，避免重叠。参数保存在 JSON，编辑 JSON 后需要重新生成。板件清单不含五金、封边扣量、加工余量、受力或安装校核，只用于方案与可视化。
