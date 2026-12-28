# OrcaPlayground

**OrcaPlayground** 是 Orca 官方的入门课程仓库，叫做「机器人仿真新手村」。它用一系列小例子，一步一步教你用 OrcaGym 在 OrcaLab 里搭场景、跑仿真、控制机器人。

- 本机源码：`/home/user/OrcaPlayground`
- 仓库：[openverse-orca/OrcaPlayground](https://github.com/openverse-orca/OrcaPlayground)

## 课程地图

课程在 `examples/euler/beginner/` 下，按阶段分文件夹，每一课一个文件夹。目前已经写好 30 课。

| 阶段 | 学什么 | 课程文件夹 |
|---|---|---|
| `stage1_scene_basics` | 场景基础：把物体和机器人放进场景 | 01 `hello_world`、02 `load_object`、03 `load_robot`、04 `load_scene`、05 `compose_scene`、06 `identify_object` |
| `stage2_scene_editing` | 编辑场景：移动、旋转、缩放、改颜色、复制、删除 | 07 `move_object`、08 `rotate_object`、09 `scale_object`、10 `color_object`、11 `duplicate_objects`、12 `delete_object` |
| `stage3_simulation_time` | 仿真时间：推进、重置、读取状态、改重力和时间步长 | 13 `step_simulation`、14 `reset_simulation`、15 `read_state`、16 `change_gravity`、17 `change_timestep`、18 `scripted_motion` |
| `stage4_physics_interaction` | 物理交互：碰撞、质量、摩擦、堆叠 | 19 `block_arm`、20 `dual_joint`、21 `arm_push`、22 `compare_mass`、23 `friction_slide`、24 `stack_blocks` |
| `stage5_joint_control` | 关节控制：位置、速度、力矩、PD 控制 | 25 `inspect_joint`、26 `set_joint_pose`、27 `position_control`、28 `velocity_control`、29 `torque_control`、30 `pd_control` |

每一课的文件夹里有：

| 文件 | 内容 |
|---|---|
| `run.py` | 这一课的代码，可以直接运行 |
| `README.md` | 这一课的讲解 |
| `example.yaml` | 这一课的场景配置 |

各课共用的工具在 `_common/` 文件夹里：

| 文件 | 作用 |
|---|---|
| `scene_recipe.py` | 生成场景：把资产按配方摆放到场景里 |
| `sim_link.py` | 连接仿真：把当前场景连接到 OrcaGym 的仿真环境 |

## 准备工作

1. OrcaLab 已经安装并且正在运行。
2. 在资产库里订阅新手村的配套资产包，然后在 OrcaLab 里同步资产。
3. 进入装有 OrcaGym 的 Python 环境：`conda activate orca`。

## 怎么运行一节课

在仓库根目录下，用「模块」的方式运行某一课：

```bash
conda activate orca
cd /home/user/OrcaPlayground
python -m examples.euler.beginner.stage1_scene_basics.lesson_01_hello_world.run --addr localhost:50051
```

地址只写「主机:端口」，不要加 `http://`。不写 `--addr` 时，默认就是 `localhost:50051`。

把最后一段换成别的课程的阶段和文件夹名，就能运行那一课。

每一课的场景有三种准备方式：

| 方式 | 做法 |
|---|---|
| 手动 | 在 OrcaLab 里把课程要求的资产拖进场景，再运行脚本 |
| 自动 | 运行脚本时加上 `--default-scene`，由脚本自动把教学场景摆好 |
| 自定义 | 把课程里的资产换成自己的资产，运行时用 `--asset` 指定；不是每一课都支持 |

## 三个核心概念

### 1. 场景由「配方」生成

生成场景分三步：

```python
recipe = [...]                         # 1. 配方：有哪些资产、放在哪里
for actor in recipe:
    scene.add_actor(actor)             # 2. 把每个实体加入场景
scene.publish_scene()                  # 3. 发布：OrcaLab 里出现这些实体
```

### 2. 实体用 Actor 描述

一个 `Actor` 描述一个要放进场景的实体：

| 字段 | 含义 |
|---|---|
| `name` | 实体的名字 |
| `asset_path` | 资产在资产库里的路径 |
| `position` | 位置，形状是 `(3,)` 的数组 |
| `rotation` | 朝向，四元数 `(w, x, y, z)` |
| `scale` | 缩放 |

### 3. 连接仿真后场景才会动起来

```python
env = connect_simulation_env(addr)     # 从 OrcaLab 拉取当前场景，连接仿真环境
env.do_simulation(ctrl, n_frames=1)    # 推进仿真
env.render()                           # 把结果显示到 OrcaLab 的视口里
```

没有连接仿真时，OrcaLab 里的物体只是摆在那里，不会下落。

## 注意

- `publish_scene()` 会替换 OrcaLab 里的当前场景，原有的实体会被清除。
- 发布场景之后，引擎需要几秒钟初始化，这时连接仿真可能失败，稍等后重试即可。
- 课程里的场景通常没有执行器，所以控制量是长度为 0 的数组。

## 和本笔记的关系

| 课程内容 | 对应的笔记 |
|---|---|
| 场景、实体、资产 | [scene.md](../../scene/scene.md)、[assert.md](../../assert/assert.md) |
| 操作 OrcaLab | [basics.md](../orcalab/basics.md) |
| 属性面板 | [panel.md](../orcalab/panel.md) |
| 碰撞、摩擦、质量 | [geom.md](../../xml/geom/geom.md)、[python-api.md](../../mujoco/python-api.md) 里的两个实验 |
| 关节和执行器 | [joint.md](../../xml/joint/joint.md)、[actuator.md](../../xml/actuator/actuator.md) |
| 仿真环境接口 | [env.md](../../env/env.md)、[orcagym.md](../orcagym/orcagym.md) |
