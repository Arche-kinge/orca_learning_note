# OrcaManipulation

**OrcaManipulation** 是 Orca 生态里的端到端数据流水线项目，面向机械臂操作任务。它把 **数据采集 → 数据增强 → 回放检查 → 训练 → 推理** 串成一条链路，基于 OrcaGym 运行。

- 本机源码：`/home/user/OrcaManipulation`
- 仓库：[openverse-orca/OrcaManipulation](https://github.com/openverse-orca/OrcaManipulation)

## 两种模式

| 模式 | 说明 |
|---|---|
| TELECONTROL | 遥控采集：人戴着 VR 手柄操作机器人，记录下每一步的动作 |
| AUGMENTATION | 数据增强：对采集到的数据做插值和加噪声，生成更多样的数据 |

## 三个脚本

三个脚本都在项目根目录，共用同一套参数：

| 参数 | 含义 | 例子 |
|---|---|---|
| `--level` | 场景或关卡的名字，用来区分数据的子目录 | `tele` |
| `--agent_name` | 机器人的名字 | `openloong` |
| `--task_config` | 任务配置文件，是项目目录下的一个 YAML 文件 | `example.yaml` |

| 脚本 | 做什么 | 数据去向 |
|---|---|---|
| `data_collection_tele.py` | VR 遥控采集 | 写入 `dataset/<agent_name>/<level>/` |
| `data_collection_aug.py` | 读取 `dataset/` 里的数据，做插值和加噪声 | 写入 `aug_dataset/` |
| `data_collection_replay.py` | 回放数据，用来检查效果 | 不写入新数据 |

推荐的顺序：先遥控采集积累 `dataset`，再做数据增强得到 `aug_dataset`，需要时用回放脚本检查数据。

```bash
# 1. 遥控采集
python data_collection_tele.py --level tele --agent_name openloong --task_config example.yaml

# 2. 数据增强
python data_collection_aug.py --level tele --agent_name openloong --task_config example.yaml

# 3. 回放原始数据（--replay_mode 可以是 osc 或 ik）
python data_collection_replay.py --level tele --agent_name openloong --task_config example.yaml --data_root dataset --replay_mode osc

# 4. 回放增强后的数据（默认读取 aug_dataset）
python data_collection_replay.py --level tele --agent_name openloong --task_config example.yaml --replay_mode ik
```

## 遥控采集的流程

```
VR 手柄 → PicoJoystickDevice → OSC 双臂控制 + 夹爪 → 机器人 → 数据存储（HDF5）
```

1. 启动 OrcaGym 与仿真。
2. 运行 `data_collection_tele.py`，传入 `--level`、`--agent_name`、`--task_config`。
3. 戴上 VR，按场景里的界面提示操作。

OrcaLab 官方文档也有一套用 VR 手柄遥控采集数据的流程，操作步骤和采集任务配置文件的写法见 [data-collection.md](../data-collection/data-collection.md)。它和本项目的脚本是不是同一套流程，官方文档没有说明。

## 数据格式

数据用 **HDF5** 格式保存。每个回合（episode）是一个目录，里面是 HDF5 文件。可以用下面的代码查看结构：

```python
import h5py

with h5py.File("某个回合文件.h5", "r") as f:
    print(list(f.keys()))   # 查看顶层组和数据集
```

## 核心组件

| 组件 | 是否必须实现 | 作用 |
|---|---|---|
| 输入设备 | 必须 | 把 VR 手柄、键盘等输入转换成机器人的控制指令，例如 `PicoJoystickDevice` |
| 机器人控制 | 必须 | 把控制指令作用到机器人上，例如 OSC 双臂控制 |
| 数据存储 | 必须 | 保存每一回合的数据，例如 `AbstractDataStorage` 的子类 |
| 数据增强 | 可选 | 对已有数据做变换，例如 `OpenLoongInterpolator` |

## 在生态里的位置

| 项目 | 角色 |
|---|---|
| OrcaLab | 界面：搭场景、摆资产、看效果 |
| OrcaGym | 核心库：环境接口、物理仿真 |
| OrcaPlayground | 入门课程：一步一步学会用 OrcaGym |
| OrcaManipulation | 应用：机械臂操作的数据采集与增强 |

## 学习顺序

1. 先用 OrcaPlayground 的课程跑通场景和仿真，见 [OrcaPlayground.md](../OrcaPlayground/OrcaPlayground.md)。
2. 再读本项目的 `README.md`、`QUICK_START.md` 和 `DEVELOPER_GUIDE.md`。
3. 最后用自己的机器人实现必须实现的组件。

## 说明

本文件只记录了项目 README 里的整体结构。项目还包含训练和推理部分，以及脚本式采集的说明（`SCRIPT-BASED-COLLECTION.md`），这些内容以仓库里的文档为准。
