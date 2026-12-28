# orca_learning_note

OrcaLab / MuJoCo 学习笔记。每个目录对应一个主题，笔记文件与目录同名。

## 全景图

```
OrcaLab       界面：菜单栏、大纲栏、视图栏、编辑栏、资产栏
              场景由资产组成；编辑栏里的参数面板描述每个实体
   ↑ ↓        gRPC（127.0.0.1:50051）
OrcaGym       OrcaGymScene：生成场景
              OrcaGymEulerEnv：仿真环境（Env 接口）
   ↑ ↓
物理引擎       MuJoCo（CPU）或 Euler（GPU）
              模型用 MJCF 描述：worldbody → body → joint、geom、site …
```

围绕这套底层有两个应用：OrcaPlayground 是入门课程，OrcaManipulation 是数据采集和增强的流水线。

一句话理解整套系统：**在 OrcaLab 里用资产摆出场景，OrcaGym 把场景交给物理引擎仿真，MJCF 是描述场景的底层语言。**

## 目录索引

### 平台

| 笔记 | 内容 |
|---|---|
| [orcalab.md](00-orca/orcalab/orcalab.md) | OrcaLab 总览：界面、实体模型、MCP 接口、启动配置 |
| [basics.md](00-orca/orcalab/basics.md) | 基本操作：视图操作、快捷键、大纲、编辑栏、菜单栏、资产与终端面板 |
| [panel.md](00-orca/orcalab/panel.md) | 属性面板详解：变换、网格、材质、标记点、碰撞体的每个字段 |
| [simulation.md](00-orca/orcalab/simulation.md) | 仿真运行：仿真程序的配置、启动与停止、运行状态 |
| [mcp-cli.md](00-orca/orcalab/mcp-cli.md) | 用 MCP 和 CLI 自动操作 OrcaLab |
| [asset-library.md](00-orca/asset-library/asset-library.md) | 资产库：分类、搜索、订阅、AI 生成资产、机器人适配工具 |
| [sensors.md](00-orca/sensors/sensors.md) | 传感器：OrcaSensorSDK、RGB 鱼眼相机 |
| [data-collection.md](00-orca/data-collection/data-collection.md) | 数据采集：VR 遥操作采集流程和任务配置文件 |
| [orcagym.md](00-orca/orcagym/orcagym.md) | OrcaGym：场景接口、仿真环境接口、和 OrcaLab 的连接 |
| [core-concepts.md](00-orca/orcagym/core-concepts.md) | OrcaGym 核心概念：架构、数据流、model / data / sim_config |
| [tutorial-map.md](00-orca/orcagym/tutorial-map.md) | OrcaGym 教程地图：每篇官方教程教什么 |
| [OrcaPlayground.md](00-orca/OrcaPlayground/OrcaPlayground.md) | 官方入门课程：课程地图和运行方法 |
| [OrcaManipulation.md](00-orca/OrcaManipulation/OrcaManipulation.md) | 遥控采集、数据增强、回放检查 |

### MuJoCo 与 MJCF

| 笔记 | 内容 |
|---|---|
| [mujoco.md](mujoco/mujoco.md) | MuJoCo 的核心概念、MJCF 顶层结构、面板字段与 MuJoCo 属性对照 |
| [worldbody.md](xml/worldbody/worldbody.md) | 世界根节点、静止与运动的区别、frame、include |
| [body.md](xml/body/body.md) | 刚体 `body` |
| [joint.md](xml/joint/joint.md) | 关节 `joint` |
| [geom.md](xml/geom/geom.md) | 几何体 `geom`：形状、尺寸、质量、碰撞规则 |
| [site.md](xml/site/site.md) | 标记点 `site` |
| [camera.md](camera/camera.md) | 相机 `camera` |
| [light.md](xml/light/light.md) | 光源 `light` |
| [asset.md](xml/asset/asset.md) | MJCF 的资源区：mesh、texture、material |
| [default.md](xml/default/default.md) | 默认值 `default` 和默认值类 |
| [option.md](xml/option/option.md) | 全局选项 `option`、`compiler`、`size` |
| [contact.md](xml/contact/contact.md) | 手动控制碰撞：`exclude`、`pair` |
| [equality.md](xml/equality/equality.md) | 等式约束 |
| [tendon.md](xml/tendon/tendon.md) | 肌腱 |
| [actuator.md](xml/actuator/actuator.md) | 执行器 |
| [sensor.md](xml/sensor/sensor.md) | 传感器 |
| [keyframe.md](xml/keyframe/keyframe.md) | 关键帧、custom、extension |
| [visual.md](xml/visual/visual.md) | 显示设置 `visual`、统计信息 `statistic`、柔体 `deformable` |
| [group.md](group/group.md) | `group` 分组，以及它和碰撞过滤的区别 |
| [python-api.md](mujoco/python-api.md) | 用 Python 读取和控制仿真：位置、关节、接触力、传感器、外力 |

### 场景、资产与环境

| 笔记 | 内容 |
|---|---|
| [scene.md](scene/scene.md) | 场景的组成和操作 |
| [assert.md](assert/assert.md) | OrcaLab 资产库和 `.spawnable`（目录名按内容应为 asset） |
| [conda.md](conda/conda.md) | conda 的用法、为什么不用 Docker、本机现有的环境 |
| [env.md](env/env.md) | 「环境」的两个含义：Python 环境和强化学习环境 |
| [glossary.md](glossary/glossary.md) | 术语表：全部英文单词的音标和含义 |

## 可运行的例子

MJCF 示例文件是 [croissant_on_table.xml](examples/croissant_on_table.xml)：一张桌子、一个用三个椭球拼成的可颂、一扇带铰链的门。它用到了笔记里讲过的大部分 MJCF 区块。

| 脚本 | 作用 | 需要 OrcaLab |
|---|---|---|
| [py/inspect_mjcf.py](py/inspect_mjcf.py) | 打印一个 MJCF 模型里的刚体、关节、碰撞体、标记点、执行器、传感器 | 否 |
| [py/simulate_mjcf.py](py/simulate_mjcf.py) | 运行示例场景：可颂落到桌上，门被执行器打开；加 `--viewer` 打开查看窗口 | 否 |
| [py/build_mjcf.py](py/build_mjcf.py) | 用 Python 生成一个 MJCF 场景并仿真 | 否 |
| [py/read_state.py](py/read_state.py) | 读取仿真中的位置、关节角度、接触力和传感器读数 | 否 |
| [py/apply_force.py](py/apply_force.py) | 给物体加外力、直接改写位置 | 否 |
| [py/experiment_friction.py](py/experiment_friction.py) | 实验：摩擦系数决定物体在斜面上会不会滑动 | 否 |
| [py/experiment_contact.py](py/experiment_contact.py) | 实验：Solref 和 Solimp 决定接触有多硬 | 否 |
| [py/flex_demo.py](py/flex_demo.py) | 对比刚体和柔体：刚体球、1D 绳、2D 布、3D 软块 | 否 |
| [py/orcagym_spawn_scene.py](py/orcagym_spawn_scene.py) | 用 OrcaGym 在 OrcaLab 里生成一个场景 | 是 |
| [py/orcagym_step_env.py](py/orcagym_step_env.py) | 连接 OrcaLab 的当前场景并让仿真走起来 | 是 |

前八个脚本只需要安装了 `mujoco` 的 Python 环境，后两个需要在 conda 环境 `orca` 里运行：

```bash
conda activate orca
python py/simulate_mjcf.py
python py/experiment_friction.py
```

`orcagym_spawn_scene.py` 会替换 OrcaLab 里的当前场景，运行前请确认场景里没有需要保留的东西。

## 学习顺序

1. **建立整体认识**：本文件的全景图 → [mujoco.md](mujoco/mujoco.md) → [orcalab.md](00-orca/orcalab/orcalab.md)
2. **学会操作软件**：[basics.md](00-orca/orcalab/basics.md)，对着 OrcaLab 的界面逐项练习
3. **看懂属性面板**：[panel.md](00-orca/orcalab/panel.md)，对着面板逐项对照
4. **理解模型**：[worldbody.md](xml/worldbody/worldbody.md) → [body.md](xml/body/body.md) → [joint.md](xml/joint/joint.md) → [geom.md](xml/geom/geom.md) → [site.md](xml/site/site.md)
5. **动手运行**：`py/` 下的 MuJoCo 脚本，再读 [examples/croissant_on_table.xml](examples/croissant_on_table.xml) 和 [python-api.md](mujoco/python-api.md)
6. **进阶的 MJCF 区块**：asset、default、option、contact、equality、tendon、actuator、sensor、keyframe、visual
7. **跑通仿真**：[simulation.md](00-orca/orcalab/simulation.md) → [orcagym.md](00-orca/orcagym/orcagym.md) → 两个 OrcaGym 脚本 → [OrcaPlayground.md](00-orca/OrcaPlayground/OrcaPlayground.md)
8. **数据和训练**：[env.md](env/env.md) → [data-collection.md](00-orca/data-collection/data-collection.md) → [OrcaManipulation.md](00-orca/OrcaManipulation/OrcaManipulation.md)

## 本机的相关资源

| 路径 | 内容 |
|---|---|
| [docs.orca3d.cn](https://docs.orca3d.cn/) | 官方文档：OrcaLab、资产库、OrcaGym 的使用说明 |
| `/home/user/OrcaGym` | OrcaGym 源码，中文文档在 `docs/zh/` |
| `/home/user/OrcaPlayground` | 官方入门课程 |
| `/home/user/OrcaManipulation` | 数据采集和增强项目 |
| `/home/user/Orca/OrcaLab` | OrcaLab 的安装目录 |
| `/home/user/miniconda3/envs/orca` | conda 环境 `orca` |

## 约定

- MJCF 的属性类型和默认值以 MuJoCo 官方 XML Reference 为准，标注「较新」的属性在旧版本里可能不存在。
- OrcaLab 面板里来自 MuJoCo 的字段，会写出对应的 MuJoCo 属性名，方便查官方文档；OrcaLab 自己扩展的字段会单独说明。
