# orcagym

**OrcaGym** 是松应科技的云原生机器人仿真核心库，提供和 OpenAI Gym / Gymnasium 接口兼容的仿真环境。它是 OrcaLab、OrcaPlayground、OrcaManipulation 共同的底层。

- 本机源码：`/home/user/OrcaGym`，以可编辑方式安装在 conda 环境 `orca` 里
- 版本：26.7.1（`mujoco 3.12.0`、`gymnasium 1.2.1`、`grpcio 1.66.1`、`numpy 2.2.6`）
- 仓库：[openverse-orca/OrcaGym](https://github.com/openverse-orca/OrcaGym)
- 中文文档：`/home/user/OrcaGym/docs/zh/`

## 主要特性

| 特性 | 说明 |
|---|---|
| Gymnasium 兼容 | 提供和 Gymnasium 一致的 Env 接口，能接 Stable-Baselines3 等强化学习框架 |
| 双物理后端 | **MuJoCo**（CPU，开源标准）和 **Euler**（GPU，自研） |
| 在线和离线 | 在线模式从 OrcaLab 拉取场景；离线模式直接加载本地的 MJCF 文件 |
| 分布式 | 支持跨异构计算节点的分布式训练 |
| 多智能体 | 原生支持异构智能体管理 |

## 和 OrcaLab 的连接

OrcaLab 运行后，会在 `127.0.0.1:50051` 提供一个 gRPC 服务。OrcaGym 通过它和 OrcaLab 通信。地址只写「主机:端口」，不要加 `http://`，写成 `localhost:50051` 或 `127.0.0.1:50051` 都可以：

- **生成场景**：把实体发送到 OrcaLab，OrcaLab 的视口里出现这些实体。
- **拉取场景**：把 OrcaLab 当前场景转换成 MJCF，交给物理引擎仿真。
- **同步画面**：把仿真结果发送回 OrcaLab 显示。

```
OrcaLab（界面，端口 50051）
    ↕  gRPC
OrcaGymScene（生成场景）、OrcaGymEulerEnv（仿真环境）
    ↕
物理引擎：MuJoCo 或 Euler
```

## 场景接口：OrcaGymScene

```python
import numpy as np
from orca_gym.scene.orca_gym_scene import Actor, OrcaGymScene

scene = OrcaGymScene("127.0.0.1:50051")
scene.add_actor(Actor(name="cube", asset_path="assets/.../xxx.spawnable",
                      position=np.array([0, 0, 0.5], dtype=np.float32),
                      rotation=np.array([1, 0, 0, 0], dtype=np.float32), scale=1.0))
scene.publish_scene()    # 发布场景，会替换 OrcaLab 里的当前场景
scene.close()
```

| 方法 | 作用 |
|---|---|
| `add_actor` | 向 OrcaLab 发送添加实体的请求；同名的实体不能重复添加 |
| `publish_scene` | 发布场景，**替换**OrcaLab 里的当前场景 |
| `append_scene` | 发布场景，**追加**到 OrcaLab 当前场景的后面 |
| `set_light_info` | 设置光照 |
| `set_camera_properties` | 设置相机属性 |
| `set_material_info` | 设置材质 |
| `close` | 关闭连接 |

## 仿真环境：OrcaGymEulerEnv

`OrcaGymEulerEnv` 是使用 Euler 引擎的仿真环境，位于 `orca_gym/environment/euler/`。

```python
from orca_gym.environment.euler.orca_gym_euler_env import OrcaGymEulerEnv

env = OrcaGymEulerEnv(
    frame_skip=4,                           # 每调用一次 step() 推进几个物理帧
    orcagym_addr="127.0.0.1:50051",          # OrcaLab 的地址
    agent_names=["SceneProbe"],              # 智能体的名字
    time_step=0.02,                         # 物理时间步长，单位秒
    render_mode="human",                    # 把画面同步到 OrcaLab
)
env.reset()
```

| 参数 | 含义 |
|---|---|
| `frame_skip` | 每调用一次 `step()` 推进几个物理帧 |
| `orcagym_addr` | OrcaLab 的 gRPC 地址 |
| `agent_names` | 智能体的名字列表 |
| `time_step` | 物理时间步长：一个物理帧的时长，单位秒 |
| `model_xml_path` | 本地 MJCF 文件的路径，用于离线模式 |
| `skip_grpc_load` | 设为 true 时不连接 OrcaLab |
| `render_mode` | 渲染模式，`human` 表示显示在视口里 |
| `sync_render` | 是否同步渲染 |
| `device` | 计算设备，默认 `cpu` |

### 常用属性和方法

| 名称 | 含义 |
|---|---|
| `env.model` | 模型：质量、关节、碰撞体等静态信息 |
| `env.data` | 状态：位置、速度、传感器读数等运行时数据 |
| `env.dt` | 调用一次 `step()` 推进的时间，等于 `time_step × frame_skip` |
| `env.reset()` | 重置环境 |
| `env.do_simulation(ctrl, n_frames)` | 设置控制量并推进 `n_frames` 个物理帧 |
| `env.render()` | 把结果显示出来 |
| `env.step(action)` | 标准的 Gymnasium 接口：执行一个动作，返回观测、奖励等信息 |
| `env.close()` | 关闭环境 |

## 最小示例

```python
import numpy as np
from orca_gym.environment.euler.orca_gym_euler_env import OrcaGymEulerEnv

env = OrcaGymEulerEnv(frame_skip=4, orcagym_addr="127.0.0.1:50051",
                      agent_names=["SceneProbe"], time_step=0.02, render_mode="human")
env.reset()
ctrl = np.zeros(env.model.nu)       # nu 是执行器的数量
for _ in range(100):
    env.do_simulation(ctrl, n_frames=1)
    env.render()
env.close()
```

可以直接运行的两个例子见 [orcagym_spawn_scene.py](../../py/orcagym_spawn_scene.py) 和 [orcagym_step_env.py](../../py/orcagym_step_env.py)。这两个脚本需要 OrcaLab 处于运行状态。

## 安装

从 PyPI 安装：

```bash
pip install orca-gym              # 核心包
pip install orca-gym[rl]          # 强化学习训练
pip install orca-gym[imitation]   # 模仿学习
pip install orca-gym[devices]     # 输入设备支持
pip install orca-gym[sensors]     # 相机和传感器
```

从源码安装（本机已经这样安装过）：

```bash
cd /home/user/OrcaGym
conda activate orca
pip install -e ".[all]"
```

安装后运行 `orcagym-loop` 可以启动一个基本的仿真循环，用来验证安装是否成功。

## 参考

- [orca-gym · PyPI](https://pypi.org/project/orca-gym/)
- [openverse-orca/OrcaGym](https://github.com/openverse-orca/OrcaGym)
