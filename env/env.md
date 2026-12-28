# env

「环境」在 Orca 学习里有两个完全不同的意思，先分清：

| 含义 | 英文 | 例子 | 去哪看 |
|---|---|---|---|
| Python 运行环境 | environment | conda 环境 `orca`、虚拟环境 venv | [conda.md](../conda/conda.md) |
| 强化学习 / 仿真环境 | Env | `env.reset()`、`env.step(action)` | 本文件下半部分 |

## 一、Python 运行环境

就是一个装好了特定 Python 版本和一堆包的「沙箱」。切到哪个环境，`python` 命令用的就是哪个环境里的解释器和包。

常见环境变量：

| 变量 | 作用 | 查看方式 |
|---|---|---|
| `PATH` | 命令搜索路径，决定 `python`、`pip` 用的是哪一个 | `echo $PATH` |
| `CONDA_DEFAULT_ENV` | 当前激活的 conda 环境名 | `echo $CONDA_DEFAULT_ENV` |
| `CUDA_VISIBLE_DEVICES` | 指定可见的 GPU，如 `0` 只用第一块卡 | `echo $CUDA_VISIBLE_DEVICES` |
| `VIRTUAL_ENV` | 当前激活的 venv 路径 | `echo $VIRTUAL_ENV` |

设置环境变量（只对当前终端生效）：

```bash
export CUDA_VISIBLE_DEVICES=0
```

查看所有环境变量：`env` 或 `printenv`。

## 二、强化学习环境（Gymnasium Env）

OrcaGym 提供的是和 **Gymnasium**（OpenAI Gym 的继任者）接口兼容的仿真环境。一个环境就是一个可以交互的仿真世界，遵循固定接口：

```python
obs, info = env.reset()          # 重置环境，拿到初始观测
for _ in range(1000):
    action = policy(obs)         # 根据观测决定动作
    obs, reward, terminated, truncated, info = env.step(action)  # 走一步
    if terminated or truncated:
        obs, info = env.reset()
```

### 关键术语

| 术语 | 中文 | 说明 |
|---|---|---|
| `observation` | 观测 | 环境给智能体的信息：关节角度、速度、相机图像、传感器读数等 |
| `action` | 动作 | 智能体给环境的指令：关节目标角度、力矩、夹爪开合等 |
| `reward` | 奖励 | 这一步做得好不好的分数，训练时最大化它 |
| `terminated` | 终止 | 任务成功或失败，本回合结束 |
| `truncated` | 截断 | 超时等外部原因结束，本回合结束 |
| `info` | 附加信息 | 调试用的额外数据，不参与训练 |
| `episode` | 回合 | 从 `reset` 到 `terminated` / `truncated` 的一次完整过程 |
| `observation_space` | 观测空间 | 观测的形状和范围 |
| `action_space` | 动作空间 | 动作的形状和范围 |

### OrcaGym 的环境特点

| 特点 | 说明 |
|---|---|
| 双物理后端 | MuJoCo（CPU，开源标准）与 Euler（GPU，自研），两条路径互不隶属 |
| 分布式 | 支持跨异构计算节点的分布式训练 |
| 多智能体 | 原生支持异构智能体管理 |
| 可扩展渲染 | 可以接 OrcaLab / OrcaStudio 做高质量渲染；物理仿真本身不依赖外部工具 |
| 快速验证 | 安装 `orca-gym` 后运行 `orcagym-loop` 启动一个基本仿真循环，`Ctrl+C` 停止 |

### 三层关系

```
OrcaLab      界面、场景组装、资产、可视化
   ↕
OrcaGym      环境接口（Gymnasium Env）、分布式、多智能体
   ↕
MuJoCo / Euler   物理引擎（碰撞、接触、动力学）
```

## 参考

- [Gymnasium 官方文档](https://gymnasium.farama.org/)
- [orca-gym · PyPI](https://pypi.org/project/orca-gym/)
