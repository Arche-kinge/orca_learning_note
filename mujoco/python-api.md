# python-api

前面几篇讲的是「模型怎么写」。这一篇讲仿真跑起来之后，怎么用 Python 查看结果、怎么控制物体。对应的脚本在 `py/` 目录下。

## 两个核心对象

| 对象 | 类型 | 存放什么 | 仿真中会不会变 |
|---|---|---|---|
| 模型 | `mujoco.MjModel` | 编译后的模型：质量、惯量、关节、碰撞体的尺寸和参数 | 不变 |
| 数据 | `mujoco.MjData` | 运行时的状态：位置、速度、控制量、接触、传感器读数 | 每一步都在变 |

全局设置存放在 `model.opt` 里，例如时间步长 `model.opt.timestep`、重力 `model.opt.gravity`。

在 OrcaGym 里，`env.model` 和 `env.data` 就是这两个对象。

## 加载和重置

```python
import mujoco

model = mujoco.MjModel.from_xml_path("examples/croissant_on_table.xml")   # 从文件加载
model = mujoco.MjModel.from_xml_string(xml)                              # 从字符串加载
data = mujoco.MjData(model)                                              # 创建数据
mujoco.mj_resetData(model, data)                                         # 恢复到初始状态
```

## 按名字访问

模型和数据都可以用名字直接取到某个元素，不用先查编号：

```python
data.body("croissant").xpos       # 刚体的位置
data.joint("door_hinge").qpos     # 关节的角度
data.site("grasp_point").xpos     # 标记点的位置
data.sensor("door_angle").data     # 传感器的读数
```

需要编号时，用 `mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "croissant")`。

## 读取状态

| 想知道什么 | 怎么读 | 坐标系 |
|---|---|---|
| 刚体的位置 | `data.body("名字").xpos` | 世界坐标 |
| 刚体的朝向 | `data.body("名字").xquat`，四元数 `(w, x, y, z)` | 世界坐标 |
| 关节的角度或位移 | `data.joint("名字").qpos` | 关节自己的坐标 |
| 关节的速度 | `data.joint("名字").qvel` | |
| 标记点的位置 | `data.site("名字").xpos` | 世界坐标 |
| 传感器的读数 | `data.sensor("名字").data` | |
| 全部位置 | `data.qpos` | |
| 全部速度 | `data.qvel` | |
| 当前的控制量 | `data.ctrl` | |

自由关节有 7 个位置值（3 个位置加 4 个四元数）和 6 个速度值（3 个线速度加 3 个角速度）。示例场景里的自由关节没有名字，要先找到它在 `qpos` 里的位置，见 [read_state.py](../py/read_state.py)。

## 柔体

柔体没有关节，每个顶点都有自己的位置。怎么定义柔体见 [visual.md](../xml/visual/visual.md)。

| 想知道什么 | 怎么读 |
|---|---|
| 有没有柔体、有几个 | `model.nflex`，等于 0 就是全是刚体 |
| 第 `i` 个柔体是几维、有多少顶点和单元 | `model.flex_dim[i]`、`model.flex_vertnum[i]`、`model.flex_elemnum[i]` |
| 所有顶点的位置 | `data.flexvert_xpos`，形状是 `(nflexvert, 3)` |
| 柔体的名字 | `mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_FLEX, i)` |

例子见 [flex_demo.py](../py/flex_demo.py)。

## 读取接触

- `data.ncon`：当前有多少对接触。
- `data.contact[i].geom1`、`data.contact[i].geom2`：第 `i` 对接触是哪两个碰撞体。
- `data.contact[i].dist`：两个碰撞体的间距，负数表示已经压入。
- `mujoco.mj_contactForce(model, data, i, result)`：把第 `i` 对接触的力写进 `result`。`result[0]` 是法向力，`result[1]` 和 `result[2]` 是两个方向的摩擦力，单位是牛顿。

## 写入状态

| 想做什么 | 怎么写 | 特点 |
|---|---|---|
| 给刚体加外力 | `data.xfrc_applied[刚体编号] = [fx, fy, fz, tx, ty, tz]` | 前三个是力，后三个是力矩，世界坐标；怎么运动由引擎计算 |
| 给执行器控制量 | `data.ctrl[...] = 值` | 作用在关节上，见 [simulate_mjcf.py](../py/simulate_mjcf.py) |
| 直接改写位置 | `data.qpos[...] = 值` | 相当于瞬移，不受物理规律约束 |

外力和力矩在每一步都保持作用，不需要时要手动改回 0。

## 三个常用函数

| 函数 | 作用 |
|---|---|
| `mujoco.mj_resetData(model, data)` | 恢复到初始状态 |
| `mujoco.mj_forward(model, data)` | 根据当前的状态重新计算位置、速度、接触等，**不推进时间** |
| `mujoco.mj_step(model, data)` | 向前仿真一步，时间增加 `model.opt.timestep` 秒 |

改写了 `data.qpos` 之后要调用 `mj_forward`，读到的位置才会立刻更新。

仿真 `t` 秒需要的步数是 `t / model.opt.timestep`。默认时间步长是 0.002 秒，所以 1 秒是 500 步。

## 查看窗口

```python
import mujoco.viewer

with mujoco.viewer.launch_passive(model, data) as viewer:
    while viewer.is_running():
        mujoco.mj_step(model, data)
        viewer.sync()
```

`launch_passive` 打开一个窗口，同时让你的脚本继续运行；`viewer.sync()` 把最新的状态刷新到窗口里。[simulate_mjcf.py](../py/simulate_mjcf.py) 加上 `--viewer` 参数就是这样运行的。

## 实验：把面板上的参数调一调

属性面板里的摩擦、Solref、Solimp 只是几个数字，不容易看出它们的作用。下面两个脚本通过实验来观察。

### 摩擦系数

把一个方块放在 30° 的斜面上，换不同的滑动摩擦系数，看它 1.5 秒后滑了多远。脚本是 [experiment_friction.py](../py/experiment_friction.py)。

| 摩擦系数 | 理论位移 | 实际位移 |
|---|---|---|
| 0.2 | 3.61 m | 3.60 m |
| 0.4 | 1.70 m | 1.70 m |
| 0.6 | 0（静止） | 0.02 m |
| 0.8 | 0（静止） | 0.01 m |

方块的滑动条件是 `tan(斜面角度) > 摩擦系数`。30° 时 `tan(30°) ≈ 0.577`，所以摩擦系数为 0.6 和 0.8 时方块停在斜面上。

### Solref 和 Solimp

让一个 1 千克的小球从 0.5 米高处落到地面，换不同的 Solref 和 Solimp。脚本是 [experiment_contact.py](../py/experiment_contact.py)。

| Solref | Solimp | 最大压入深度 | 回弹高度 | 静止时压入深度 |
|---|---|---|---|---|
| `0.02 1` | `0.9 0.95 0.001`（都是 MuJoCo 默认值） | 20.73 mm | 0 | 0.367 mm |
| `0.005 1` | `0.95 0.99 0.001`（面板截图里的值） | 5.24 mm | 0.004 m | 0.013 mm |
| `0.1 1` | `0.9 0.95 0.001` | 104.54 mm | 0 | 4.905 mm |
| `0.02 0.3` | `0.9 0.95 0.001` | 11.46 mm | 0.082 m | 0.039 mm |

可以看到：

- Solref 的第一个值（时间常数）越小，或者 Solimp 的前两个值越大，接触就越硬，压入深度越小。
- Solref 的第二个值（阻尼比）为 1 时，碰撞的能量全部被吸收，球不会弹起来；调小之后球会回弹。

这些数字只对应这个实验里的球和下落高度。换一个模型，数值会不同，但规律是一样的。

## 脚本索引

| 脚本 | 作用 |
|---|---|
| [read_state.py](../py/read_state.py) | 读取刚体、关节、标记点、接触、传感器 |
| [apply_force.py](../py/apply_force.py) | 加外力、改写位置，比较两种让物体运动的方法 |
| [experiment_friction.py](../py/experiment_friction.py) | 摩擦系数实验 |
| [experiment_contact.py](../py/experiment_contact.py) | 接触硬度实验 |
| [inspect_mjcf.py](../py/inspect_mjcf.py) | 打印模型的结构 |
| [simulate_mjcf.py](../py/simulate_mjcf.py) | 运行示例场景 |
| [build_mjcf.py](../py/build_mjcf.py) | 用 Python 生成模型 |

## 参考

- [MuJoCo Python API Reference](https://mujoco.readthedocs.io/en/latest/API.html)
- 属性面板里这些字段的含义见 [panel.md](../00-orca/orcalab/panel.md)，字段和 MJCF 属性的对应见 [geom.md](../xml/geom/geom.md)
