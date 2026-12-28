# OrcaGym 核心概念

这篇笔记整理 OrcaGym 文档「核心概念」部分的内容：它分成哪几层、一帧里数据怎样流动、`model` / `data` / `opt` 三个对象各存放什么，以及 `reset` 和 `step` 的输入输出。场景接口和仿真环境接口的参数用法见 [orcagym.md](orcagym.md)。

## 架构总览

### 分层

文档以 `OrcaGymEulerEnv` + `OrcaGymEuler` 这套体系为主线介绍架构，从上到下分成下面几层：

| 层 | 对应的类或项目 | 职责 |
|---|---|---|
| 用户代码 | 你写的环境子类 | 任务定义、奖励函数、观测构造 |
| RL 训练框架 | RSL-RL / SB3 | 策略训练、rollout 调度、obs / action / reward 的流转 |
| 环境层 | `OrcaGymEulerEnv` | 实现 `gym.Env`，向你提供公共 API |
| 仿真核心层 | `OrcaGymEuler` | 仿真核心的门面（Facade），负责选择后端并委托 |
| 物理后端 | MuJoCo、Euler | 做物理计算；两者互不隶属，运行时二选一 |
| 外部渲染器 | OrcaStudio / OrcaLab | 渲染、场景同步、交互 |

用文字画出来大致是这样：

```
用户代码：你的环境子类（任务、奖励、观测）
   │  继承 OrcaGymEulerEnv
   ▼
RL 训练框架（RSL-RL / SB3）
   │  调用 env.reset() / env.step() / env.do_simulation()
   ▼
环境层：OrcaGymEulerEnv            <- 你平时打交道的对象 env
   │  公共 API：.data / .model / .sim_config / .ctrl / .query_*() 等
   │  组合（不是继承），把事情委托给内部的 _gym
   ▼
仿真核心层：OrcaGymEuler
   ├── MuJoCoSimCore     持有 _mjModel / _mjData，执行 mj_step 等纯 MuJoCo 操作
   ├── ModelRegistry     构建 OrcaGymModel，提供模型信息查询
   ├── SimConfig         求解器参数
   ├── OrcaStudioBridge  和外部渲染器（OrcaStudio / OrcaLab）通信
   └── _euler            Euler 后端的占位，当前恒为 None
   │  按所选后端委托
   ▼
物理后端：MuJoCo（当前可用）或 Euler（预留，尚未接入）
   │  sync_to_view()
   ▼
OrcaGymDataView：统一的状态视图，env.data 读到的就是它

外部渲染器（OrcaStudio / OrcaLab）：旁路系统，只读取状态快照，不参与物理步进
```

各层要点：

- **环境层**：`OrcaGymEulerEnv` 直接继承 `gym.Env`，你写的环境类继承它。与引擎无关的公共方法放在 `OrcaGymEnvMixin` 里，包括名称空间解析、动作/观测空间生成和 `reset` 编排。
- **仿真核心层**：`OrcaGymEuler` 把几个子组件组合起来，对外提供统一的仿真接口。其中的 `MuJoCoSimCore` 是唯一持有 `_mjModel` / `_mjData` 的地方。
- **物理后端**：文档写明当前只有 MuJoCo 后端可用。Euler 后端还没有接入，`has_euler()` 恒返回 `False`。
- **外部渲染器**：属于旁路系统，只读取 `qpos` / `sim_time` 快照，不参与物理步进。渲染器缺席时，环境仍能正常 `step`。

### 封装边界

使用时只用公共 API，例如 `env.data`、`env.model`、`env.sim_config`、`env.ctrl`、`env.do_simulation()`、`env.query_*()`、`env.body()`。不要访问 `_mjModel`、`_mjData`、`_sim` 这类带下划线的内部对象：`OrcaGymEuler` 会拦截这类访问并抛出 `AttributeError`。文档给出的原则是，缺少功能时在 `OrcaGymEulerEnv` 里增加公共方法，或者在 `OrcaGymDataView` 里增加字段，而不是绕到内部去读。

## 数据流：一帧里发生了什么

### step() 的流程

文档把一次 `env.step(action)` 拆成下面几步：

```
动作 action（长度 nu）
   │
   ▼
env.step(action)                      <- 在你的子类里实现
   │
   ├─▶ do_simulation(ctrl, n_frames)  <- 核心步进方法
   │      1. 设置控制输入
   │      2. 物理仿真前进 n_frames 步
   │      3. 同步状态，之后 env.data 就是最新的
   │
   ├─▶ _get_obs()                     <- 从 env.data 读状态，组装成观测
   ├─▶ 计算 reward、terminated、truncated
   │
   ▼
返回 (obs, reward, terminated, truncated, info)
```

对照这张图，一帧里各部分的情况如下：

| 部分 | 在哪里 | 这一帧里发生的事 |
|---|---|---|
| 场景与模型 | `env.model`，由 `ModelRegistry` 构建 | 加载模型时确定（`initialize_simulation()` 负责加载），之后不变 |
| 控制量 | `ctrl`，形状 `(nu,)` | 传给 `do_simulation`，一次调用只设置一次 |
| 状态 | `env.data` | 物理步进后更新，`do_simulation` 返回时已同步 |
| 观测 | `_get_obs()` 的返回值 | 步进之后从 `env.data` 读出来组装 |
| 画面 | `env.render()` | 把状态快照交给外部渲染器 |

`do_simulation` 的内部实现是先调用 `_gym.step_with_coupling(ctrl, n_frames, self.dt)`，再调用 `_gym.sync_to_view()` 把状态同步到视图。在当前只有 MuJoCo 后端的情况下，步进等价于设置控制量再步进。

### 两种步进方式

| 方式 | 写法 | 特点 |
|---|---|---|
| 模式 A（推荐） | `env.do_simulation(ctrl, self.frame_skip)` | 返回后 `env.data` 已自动同步，MuJoCo 和 Euler 后端都适用 |
| 模式 B（手动循环） | 循环 `frame_skip` 次，每次 `env.set_ctrl(torques)` 后 `env.mj_step(1)`；循环结束后调用 `env.mj_forward()` | 可以精细控制时序，仅 MuJoCo 后端可用 |

### 状态同步规则

- `do_simulation()` 返回后数据已经自动同步，可以直接读取 `env.data`。
- 手动修改状态之后，要先调用 `mj_forward()` 再读取。涉及的方法有 `set_joint_qpos()`、`set_joint_qvel()` 和 `set_mocap_pos_and_quat()`。
- 原因是 body 位姿、传感器值、接触力等属于「派生量」，要经过 `mj_forward` 才会刷新。只改 `qpos` 而不做 forward，读到的位姿可能是 NaN 或旧值。

文档列出的不同步现象有读到旧状态、位姿为 NaN、传感器值不变和接触力异常。解决办法相同：先同步，再读数据。`do_simulation()` 会自动同步，手动操作后要调用 `mj_forward()`。

### 渲染

`env.render()` 把状态快照交给外部渲染器，由渲染器完成场景同步、渲染和视频帧捕获。文档强调渲染路径和物理步进路径完全解耦，两者互不影响。

## model、data、opt 三个对象

OrcaGym 把仿真信息分成三部分。文档里的 `opt` 指 MuJoCo 模型上的求解器参数（`mjModel.opt`）。在 OrcaGym 里不直接读写它，而是通过 `env.sim_config` 访问。文档把 `model` 比作机器人的说明书，把 `data` 比作机器人的当前状态。

| 对象 | 访问方式 | 类型 | 是否变化 | 存放什么 |
|---|---|---|---|---|
| 模型 | `env.model` | `OrcaGymModel` | 仿真过程中不变 | 维度、名称到 ID 的映射、执行器控制范围、各元素的静态参数 |
| 状态 | `env.data` | `OrcaGymDataView` | 每一步都会变 | `qpos`、`qvel`、`qacc`、`time`、外力、接触、body 和 site 的位姿等 |
| 求解器配置 | `env.sim_config` | `SimConfig` | 修改后立即生效 | `timestep`、`integrator`、`iterations`、`gravity` 等 |

### model：静态模型信息

常用的属性和方法：

```python
model = env.model

model.nq                            # 广义坐标数，即 qpos 的长度
model.nv                            # 自由度数，即 qvel 的长度
model.nu                            # 执行器数，即控制输入的长度
model.get_body_names()              # 所有 body 的名称
model.get_joint_dict()              # 关节的字典
model.body_name2id("base_link")     # 名称到 ID 的映射，关节、执行器有同类方法
model.get_actuator_ctrlrange()      # 执行器控制范围，形状 (nu, 2)
```

模型里保存的信息按类型划分：Body（质量、惯性、父子关系、位姿）、Joint（类型、范围、轴、刚度、阻尼）、Actuator（控制范围、齿轮比、传输类型）、Geom（形状、摩擦、碰撞参数）、Site（标记点位置、尺寸）、Sensor（类型、维度）、Eq（等式约束类型、目标对象）和 Mocap（mocap body 映射）。

### data：动态仿真状态

`env.data` 是只读视图，`do_simulation()` 之后自动更新：

```python
data = env.data

data.qpos                   # (nq,) 广义坐标
data.qvel                   # (nv,) 广义速度
data.qacc                   # (nv,) 广义加速度
data.time                   # 仿真时间
data.body_xpos("torso_link")    # (3,) 世界坐标，按名称查询，不需要知道 ID
data.body_xquat("torso_link")   # (4,) 四元数 [w, x, y, z]
data.body_cvel("torso_link")    # (6,) 速度 [ang(3), lin(3)]
data.site_xpos("imu")          # (3,) site 位置
```

此外还有 `qfrc_bias`、`xfrc_applied`（外力，只读）、`actuator_force`（执行器力）、`contact`（接触列表）和 `cfrc_ext`（外部约束力，形状 `(nbody, 6)`）。

`env.data` 只能读。要修改状态，使用显式方法，例如 `set_joint_qpos()`、`set_joint_qvel()`、`apply_body_force()` 和 `set_mocap_pos_and_quat()`。

关于读取时机，文档有两点说明：

- `qpos`、`qvel` 等基础字段是零拷贝视图；`body_xpos` 这类派生量在读取时才从内部数据计算，所以 `mj_forward()` 之后能读到最新值。
- `env.data.time` 是一份浮点拷贝，只在同步状态时刷新。`mj_forward` 不会改变 `time`。

### opt：求解器配置

`env.sim_config` 提供求解器参数的读写接口。修改会立即写入 `mj_model.opt`，下一次 `mj_step` 就按新值计算：

```python
env.sim_config.timestep = 0.002        # 物理时间步长
env.sim_config.iterations = 100        # 求解器迭代次数
env.sim_config.integrator = 1          # 积分器：0=Euler, 1=RK4, 2=IMPLICIT, 3=IMPLICITFAST
env.sim_config.gravity = np.array([0., 0., -9.81])
env.sim_config.load_from_dict({"integrator": 0, "iterations": 100})   # 批量设置
env.sim_config.to_dict()               # 导出配置
```

### 时间步长

```
time_step  = 0.001 秒    物理引擎每一步的时间
frame_skip = 20          每次 step() 物理引擎走几步
dt         = 0.001 × 20 = 0.02 秒    控制指令每隔多久更新一次（50Hz）
```

`env.dt` 等于 `sim_config.timestep × frame_skip`，它是策略的控制周期，不是 MuJoCo 的 `timestep`。控制频率为 `control_hz = 1.0 / dt`。

维度上，`model.nq` 是广义坐标数，决定 `qpos` 的长度；`model.nv` 是自由度数，决定 `qvel` 的长度；`model.nu` 是执行器数，决定控制输入 `ctrl` 的长度。不同类型的关节在 `qpos` 和 `qvel` 里占用的元素个数不同，所以 `nq` 和 `nv` 可能不相等：

| 关节类型 | qpos 大小 | qvel 大小 | 示例 |
|---|---|---|---|
| FREE | 7（3 个位置 + 4 个四元数分量） | 6（3 个线速度 + 3 个角速度） | 自由飞行体 |
| BALL | 4（四元数） | 3（角速度） | 球关节 |
| HINGE | 1（角度） | 1（角速度） | 旋转关节 |
| SLIDE | 1（位移） | 1（线速度） | 滑动关节 |

## Gymnasium 接口

### 基类和构造参数

`OrcaGymEulerEnv` 是文档推荐的环境基类。写自定义环境时继承它，只需专注任务逻辑：

```python
from orca_gym.environment.euler.orca_gym_euler_env import OrcaGymEulerEnv

class MyTaskEnv(OrcaGymEulerEnv):
    def __init__(self, ...):
        super().__init__(
            frame_skip=20,                   # 每次 step() 对应的物理步数
            orcagym_addr="localhost:50051",  # gRPC 服务地址
            agent_names=["agent0"],          # 智能体名称列表
            time_step=0.001,                 # 物理时间步长（秒）
        )
```

| 参数 | 含义 |
|---|---|
| `frame_skip` | 每次 `step()` 对应的物理步数 |
| `orcagym_addr` | gRPC 服务端地址 |
| `agent_names` | 智能体名称列表 |
| `time_step` | 物理仿真时间步长（秒） |
| `model_xml_path` | 本地模型路径，用于离线模式 |
| `skip_grpc_load` | 设为 `True` 时走离线模式 |
| `render_mode` | `"human"` 或 `"none"` |
| `sync_render` | 是否同步渲染 |

### 子类必须实现的三个方法

| 方法 | 做什么 | 返回 |
|---|---|---|
| `step(action)` | 执行一步仿真 | `(obs, reward, terminated, truncated, info)` |
| `reset_model()` | 把状态重置到初始位姿 | `(obs, info)` |
| `_get_obs()` | 构建观测 | `np.ndarray` 或 `dict` |

### reset 的输入输出

`reset(*, seed=None, options=None)` 返回 `(obs, info)`。输入是可选的随机种子 `seed` 和选项字典 `options`。

它在内部依次执行 `set_seed_value` → `reset_simulation` → `reset_model` → `render`。文档建议子类复写 `reset_model()`，不要直接复写 `reset()`。`reset_model()` 的常见写法是在缓存的初始状态 `init_qpos`、`init_qvel` 上加一点随机量，再用 `set_joint_qpos()`、`set_joint_qvel()` 写回去，然后调用 `mj_forward()`。

### step 的输入输出

`step(action)` 的输入是一个动作，文档示例先把它整理成长度为 `self.model.nu` 的数组。输出共五项：

| 返回值 | 含义 |
|---|---|
| `obs` | 观测，由 `_get_obs()` 给出 |
| `reward` | 奖励 |
| `terminated` | 是否终止 |
| `truncated` | 是否截断 |
| `info` | 附加信息的字典 |

奖励和终止条件需要你自己写。文档特别说明 `compute_reward()` 不是 `OrcaGymEulerEnv` 的公共方法，这部分逻辑写在子类的 `step()` 里。文档示例中 `step()` 的顺序是：调用 `do_simulation(action, self.frame_skip)`，用 `_get_obs()` 得到观测，计算奖励和终止条件，最后返回五项。

### 动作空间与观测空间

- `generate_action_space(bounds)`：传入形状为 `(nu, 2)` 的边界（例如 `self.model.get_actuator_ctrlrange()`），得到 `Box` 动作空间。
- `generate_observation_space(obs)`：传入一个观测样例，得到对应的观测空间。
- 这两个方法只直接支持 `Box` 和 `Dict`。`Discrete` 等其他空间需要在子类里手动构造。

### 关键约定

1. `env.dt` 是策略的控制周期，不是 MuJoCo 的 `timestep`。
2. `frame_skip` 决定一个 `step` 里执行多少次物理步。
3. 观测在 `_get_obs()` 里构建，`do_simulation()` 之后数据已经更新。
4. 多智能体时，body、joint、actuator 的名称会自动加上 agent 前缀，通过 `self.body()` 等方法得到。
5. `do_simulation()` 返回后 `env.data` 已自动同步。
6. 求解器参数通过 `env.sim_config` 访问。

### 文档之间的几处出入

写这篇笔记时发现文档里有三处说法不一致，阅读时请留意：

- `set_joint_qpos` 的参数：`api_reference/environment.md` 写的是全量的 `np.ndarray`，示例也按数组传入；`core_concepts/architecture.md` 的一个示例传入的是字典。本笔记按前者书写。
- agent 前缀的写法：`api_reference/environment.md` 的示例得到 `"robot_1_pelvis"`；`core_concepts/architecture.md` 的注释写的是 `"agent_name/joint1"`。
- 动作空间是否自动生成：`core_concepts/gym-interface.md` 称动作空间由执行器控制范围自动生成，观测空间在首次 `reset` 时自动推断；`api_reference/environment.md` 的示例则在子类的 `__init__` 里自己给 `action_space` 和 `observation_space` 赋值。

### 和本仓库脚本的关系

[orcagym_step_env.py](../../py/orcagym_step_env.py) 直接实例化了 `OrcaGymEulerEnv`，没有写子类。它调用 `env.do_simulation(ctrl, n_frames=1)` 和 `env.render()` 让仿真运行，并打印 `env.model.nq` 和 `env.data.time`。因为它没有实现 `step()`，所以不涉及奖励和终止判断。

## 参考链接

- 架构总览（分层、API 边界、调用流）：`/home/user/OrcaGym/docs/zh/core_concepts/architecture-overview.md`
- 系统架构（组件设计、API 契约、封装隔离、迁移指南）：`/home/user/OrcaGym/docs/zh/core_concepts/architecture.md`
- 数据流（step 流程、状态同步规则）：`/home/user/OrcaGym/docs/zh/core_concepts/data-flow.md`
- Model / Data / Config：`/home/user/OrcaGym/docs/zh/core_concepts/model-data-opt.md`
- Gymnasium 接口：`/home/user/OrcaGym/docs/zh/core_concepts/gym-interface.md`
- 核心概念首页（概念速查表、阅读顺序）：`/home/user/OrcaGym/docs/zh/core_concepts/index.md`
- Environment API（`OrcaGymEulerEnv` 的属性和方法）：`/home/user/OrcaGym/docs/zh/api_reference/environment.md`
