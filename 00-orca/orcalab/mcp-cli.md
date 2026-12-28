# OrcaLab 的 MCP 与 CLI

手动操作 OrcaLab 用图形界面就够了；如果想让**脚本**或 **AI 助手**来操作 OrcaLab，官方提供两种调用方式：**MCP** 和 **CLI**。两者能做的事完全一样，区别只在怎么调用。OrcaLab 的界面和实体的基本概念见 [orcalab.md](orcalab.md)。

## MCP 和 CLI 分别解决什么问题

| | MCP | CLI |
|---|---|---|
| 是什么 | Python SDK，通过 `fastmcp` 库异步调用 | 命令行工具，通过 `orcalab-cli` 直接执行 |
| 适合做什么 | 编写自动化脚本；接入 Cursor、Trae、Claude Code 后，用对话直接控制 OrcaLab | 快速调试和手动操作 |
| 调用写法 | `client.call_tool("<工具名>", {...})` | `orcalab-cli <工具名> --json '{...}'` |
| 前提 | OrcaLab 已经启动 | 同左 |

- 两者功能完全一致：CLI 是对 MCP 的封装，所以能调用的函数、报错和排查方式都相同。
- MCP 工具分两代：**v2** 是默认，**v1** 是回退。官方示例都按 v2 的工具名编写，本文也一样。
- MCP 这个缩写的全称和协议细节，官方文档没有说明。从用法看，它是 OrcaLab 对外提供的一组工具，AI 助手和 Python 脚本都能调用。

## MCP

### 环境准备

MCP 服务要等 OrcaLab 启动之后才能连接，分两步：

1. **启动 OrcaLab**：在桌面环境中运行 OrcaLab 应用程序。
2. **在开发工具里接入 MCP 服务**，服务地址是 `http://localhost:12345/mcp`。

Cursor 和 Trae 的配置：

```json
{
  "mcpServers": {
    "orcalab_mcp": {
      "url": "http://localhost:12345/mcp"
    }
  }
}
```

Claude Code 用命令添加：

```bash
claude mcp add --transport http orcalab_mcp http://localhost:12345/mcp
```

- `orcalab_mcp` 是这个服务在开发工具里登记的名字，`url` 是服务地址。
- 上面这段 JSON 保存到哪个文件，官方文档没有说明。

### 端口和工具代际：`orca.config.toml`

```toml
# orca.config.toml
[mcp]
port = 12345
version = "v2"   # 改为 "v1" 可回退到平铺工具集
```

| 字段 | 作用 |
|---|---|
| `port` | MCP 服务使用的端口，默认 12345 |
| `version` | 工具代际。`"v2"`（默认）是 11 个分组工具，由 `action` 参数选择具体功能；`"v1"` 是 37 个平铺工具，供习惯旧工具名的调用方回退使用 |

- 端口被占用时，OrcaLab 会自动向后寻找空闲端口，并在界面弹窗提醒，这时 MCP 客户端要改连实际的端口。
- v2 的功能完整覆盖 v1；每个工具的说明按 `action` 结构化，更省 LLM 的上下文。
- `orca.config.toml` 文件放在哪里，官方文档没有说明。

### 怎么用：两种方式

**方式一：通过通用 Agent 访问。** MCP 接入 Cursor、Trae 或 Claude Code 后，直接用对话提要求，例如「帮我复制这个机器人」。

**方式二：通过代码接口访问。** 用 `fastmcp` 的 `Client` 连接服务，再用 `call_tool` 调用工具。

基础调用，不需要额外参数，查询仿真状态：

```python
import asyncio
from fastmcp import Client

client = Client("http://localhost:12345/mcp")

async def call_tool():
    async with client:
        # 列出所有工具接口（含签名与说明）
        all_tools = await client.list_tools()

        # 函数调用（v2 分组工具 + action 分发）
        result = await client.call_tool("simulation", {"action": "status"})
        print(result.data)

asyncio.run(call_tool())
```

带参数调用，复制 Actor：

```python
import asyncio
from fastmcp import Client

async def duplicate_actor():
    async with Client("http://localhost:12345/mcp") as client:
        result = await client.call_tool("actors", {
            "action": "duplicate",
            "actor_paths": ["/bipedal_humanoid_robot_1"]
        })
        print(result.data)

asyncio.run(duplicate_actor())
```

官方页面用 `python test_single.py` 运行脚本，复制 Actor 的例子输出：

```json
{"success": true, "message": "成功复制 1 个Actor", "new_paths": ["/humanoid_industrial_robot_2"]}
```

| 函数或字段 | 作用 |
|---|---|
| `Client("http://localhost:12345/mcp")` | 创建连接 MCP 服务的客户端 |
| `async with client:` | 以异步方式打开连接，后面的调用都写在这个代码块里 |
| `client.list_tools()` | 列出所有工具接口，含签名与说明 |
| `client.call_tool("simulation", {"action": "status"})` | 调用工具：第一个参数是工具名，第二个是参数字典 |
| `result.data` | 取出返回的数据 |

`fastmcp` 库怎么安装，官方文档没有说明。

### v2 工具一览（默认）

v2 把工具按功能分成 11 组，每组是一个工具，由 `action` 参数选择具体功能。`action` 在 MCP schema 里生成为枚举，LLM 不容易传错。

| 工具 | `action` | 作用 |
|---|---|---|
| `actors` | `list` | 列出场景里的 Actor；支持 `fields`、`summary`，以及 `offset` + `limit` 分页 |
| | `add` | 添加 Actor；`asset_path` 可以是资产路径，也可以是 `prefabs/cube` 这类内置基础体 |
| | `delete` | 删除 Actor；可以传单个 `actor_path`，也可以传一批 `actor_paths` |
| | `duplicate` | 复制 Actor，返回值里有 `new_paths` |
| | `rename` | 重命名；需要 `actor_path` 和 `new_name` |
| | `reparent` | 把 Actor 移到新的父级下；父级不存在时会自动创建一个组 |
| | `bounds` | 查询 AABB 包围盒，返回 `min`、`max`、`center` |
| | `hierarchy` | 查询 Entity 的层级树 |
| | `clear_all` | 清空场景根级的全部 Actor；整批操作只对应一步撤销 |
| `assets` | `list` | 列出已订阅的资产；可以用 `search`、`package_name` 过滤，结果会自动分页截断 |
| | `info` | 查看单个资产的详情，参数是 `asset_path` |
| | `metadata` | 获取资产的 metadata JSON，参数是 `asset_name`；传 `full=true` 取完整内容 |
| `viewport` | `get` | 查询相机位姿；可以用 `camera_name` 指定命名相机 |
| | `capture` | 截图：可以用命名相机、在指定位姿临时放置相机，或者直接截当前视口 |
| | `set_camera` | 切换视口相机，参数是 `camera_index` |
| | `cameras` | 列出场景里的相机，以及当前激活的相机索引 |
| `engine_info` | — | 返回引擎和应用版本、资产同步状态；传 `include_shortcuts` 会附带快捷键 |
| `actor_transform` | `get` / `set` | 查询或设置 Actor 的变换；`set` 支持用 `actor_paths` 批量设置 |
| `actor_properties` | `get` / `set` | 查询属性组，或设置属性；支持「顶层Actor/Entity名」这种路径写法 |
| `selection` | `get` / `set` | 获取当前选择（返回 `selected` 和 `active`），或设置选择；传空列表表示清空选择 |
| `layout` | `save` / `load` | 保存或加载布局文件 |
| `scene` | `search` / `switch` | 按名称搜索场景，或切换场景；`layout_mode` 可取 `default` 或 `blank` |
| `history` | `status` / `undo` / `redo` | 查询撤销重做状态、撤销、重做 |
| `simulation` | `status` / `start` / `stop` | 查询仿真状态；启动仿真，参数 `program_name` 默认是 `external`；停止仿真 |

`actor_transform` 和 `actor_properties` 读写的是实体的变换和属性，对应属性面板上的字段，各字段的含义见 [panel.md](panel.md)。

## CLI

### 环境准备

CLI 随 OrcaLab 一起安装，在 conda 环境里使用。使用前先激活 `orcalab` 环境，再用 `orcalab-cli list` 列出全部工具，确认能连上服务。如果写在脚本里，可以先用 `orcalab-cli wait_for_mcp_ready` 等待 MCP 服务就绪，它就绪时返回 0。

调用工具的通用写法是 `orcalab-cli <工具名> --json '{...}'`。常用参数：

| 参数 | 说明 |
|---|---|
| `tool` | 工具名；`list` 列出全部工具 |
| `--json '{"...": ...}'` | 工具参数，是一个 JSON 对象；传 `-` 表示从 stdin 读取 |
| `-w, --workspace` | 工作目录，用于读取配置中的 `mcp.port`（默认当前目录） |
| `--url URL` | 直接覆盖 MCP 地址，例如 `http://127.0.0.1:8000/mcp` |

- CLI 会自动读取状态文件里记录的实际端口，所以端口被占用、自动漂移之后仍然能连上，通常不需要手动指定 `--url`。
- 和 MCP 一样，CLI 也要求 OrcaLab 处于开启状态。
- `orcalab` 这个 conda 环境怎么创建，官方文档没有说明。

### 常用命令

| 命令 | 作用 |
|---|---|
| `conda activate orcalab` | 激活 OrcaLab 所在的 conda 环境 |
| `orcalab-cli list` | 列出全部工具，含函数签名与说明 |
| `orcalab-cli wait_for_mcp_ready` | 等待 MCP 服务就绪，适合在脚本里轮询，就绪时返回 0 |
| `orcalab-cli simulation --json '{"action":"status"}'` | 查询仿真状态 |
| `orcalab-cli actors --json '{"action":"duplicate","actor_paths":["/bipedal_humanoid_robot_1"]}'` | 复制 Actor |
| `orcalab-cli assets --json '{"action":"list","search":"robot"}'` | 列出已订阅资产，用关键词 `robot` 按名称过滤 |
| `orcalab-cli viewport --json '{"action":"capture","index":0}'` | 从当前视口截图 |
| `orcalab-cli layout --json '{"action":"save","layout_path":"my_layout"}'` | 保存布局，名称存到 `~/.orcalab/mcp_layout/`；也可以传绝对路径 |

对照 MCP 的例子：`--json` 里的内容就是传给 `call_tool` 的参数字典，工具名、`action` 和参数名完全相同。

截图示例里 `index` 参数的含义，官方文档没有说明。

## 常用函数速查

MCP 和 CLI 用的是同一套函数，速查表里的任意工具都可以用两种方式调用。以复制 Actor 为例：

- MCP：`client.call_tool("actors", {"action": "duplicate", "actor_paths": ["/bipedal_humanoid_robot_1"]})`
- CLI：`orcalab-cli actors --json '{"action":"duplicate","actor_paths":["/bipedal_humanoid_robot_1"]}'`

### v1 回退模式的 37 个工具

把 `orca.config.toml` 里的 `[mcp] version` 改为 `"v1"` 后，MCP 注册的是下面 37 个平铺工具；v2 默认模式下它们不可用。

| 函数 | 作用 | 函数 | 作用 |
|---|---|---|---|---|
| `get_asset_map` | 已订阅资产的元数据（场景类资产已滤除） | `get_asset_info` | 指定资产的详情 |
| `get_asset_json_by_name` | 按名称取资产的 metadata JSON | `get_all_actors` | 列出场景中所有 Actor |
| `get_actor_transform` | 读取指定 Actor 的位置、旋转、缩放 | `set_actor_transform` | 修改指定 Actor 的变换 |
| `add_actor` | 向场景中添加新 Actor | `delete_actor` | 删除指定 Actor |
| `delete_actors` | 同时删除多个 Actor | `set_actors_transform` | 同时修改多个 Actor 的变换 |
| `duplicate_actors` | 复制一个或多个 Actor | `rename_actor` | 重命名指定 Actor |
| `reparent_actor` | 移到新父级（父级不存在时自动创建组） | `get_selection` | 获取当前选中的 Actor |
| `set_selection_and_active_actor` | 设置当前选中的 Actor | `clear_selection` | 清空当前选择 |
| `get_actor_properties` | 获取属性组列表 | `set_actor_properties` | 设置指定属性 |
| `get_entity_hierarchy` | 查询 Entity 层级树 | `get_actor_asset_aabb` | 查询 AABB 包围盒 |
| `undo` | 撤销上一步 | `redo` | 重做下一步 |
| `can_undo` | 是否有可撤销的操作 | `can_redo` | 是否有可重做的操作 |
| `start_simulation` | 开始物理仿真（`program_name` 默认 `external`） | `stop_simulation` | 停止物理仿真 |
| `get_simulation_state` | 查询当前仿真运行状态 | `get_viewport_camera_info` | 获取相机参数（含多通道截图文件路径） |
| `get_viewport_png` | 捕获视口图像 | `get_viewport_transform` | 当前视口相机的位姿 |
| `set_viewport_camera` | 切换视口相机 | `get_png_from_transform` | 在指定位姿临时放一台相机拍摄 |
| `get_engine_info` | 查询引擎版本、资产同步状态等 | `save_layout` | 保存当前场景布局 |
| `load_layout` | 加载已保存的场景布局 | `search_scenes` | 按名称或路径的子串搜索场景 |
| `switch_scene` | 切换到指定场景 | | |

### 大列表会自动分页

`actors` 的 `list` 和 `assets` 的 `list` 返回的结果超过 200 项时，会自动切换成 `{total, offset, returned, ...}` 这样的分页包装并截断，避免结果过长。如果显式传入很大的 `limit`，会按请求的数量返回，官方提醒慎用。

## OrcaGym API 开发文档的要点

这一页介绍的是 **OrcaGym**：一个开源、云原生的机器人仿真平台，提供与 OpenAI Gym / Gymnasium 接口完全兼容的仿真环境，和 OrcaStudio、OrcaLab 是联合开发的关系。官方的一句话概括是：OrcaGym = Gymnasium API + 双物理后端（MuJoCo / Euler）+ 分布式通信。

这一页归在「自动化与二次开发」分类下，但 OrcaGym API 和 MCP、CLI 之间是什么关系、怎样配合，官方文档没有说明。OrcaGym 的入门笔记见 [orcagym.md](../orcagym/orcagym.md)。

### 主要功能

| 方面 | 内容 |
|---|---|
| 仿真与物理 | 兼容 Gym / Gymnasium API，可以直接对接 Stable-Baselines3、RLlib、CleanRL 等主流 RL 库。双物理后端：MuJoCo（开源标准、CPU、高精度刚体动力学）和 Euler（Orca 团队自研、GPU 加速），两条路径互不隶属，用 `SimConfig.backend` 选择。部署方式：本地模式在进程内直接运行，适合开发调试；远程模式用 gRPC 连接远程服务器做物理计算和渲染，适合大规模训练。原生支持多个智能体，智能体之间可以独立行动，也可以协作 |
| 场景与感知 | `OrcaGymScene` 负责场景加载、Actor 的生成和操控、灯光、材质。传感器包括 IMU（加速度计、陀螺仪）、力/扭矩传感器、RGB-D 相机、接触力传感器；第三方传感器通过 SensorProvider SDK 接入 |
| 控制与工具 | 关节控制（`JointController`）、逆运动学（`InverseKinematicsController`）、Mocap 控制、等式约束抓取、动作空间抽象。RLlib、Robomimic、Robosuite 适配层。键盘、Xbox 手柄、Pico 手柄等输入设备。可以接入 OrcaStudio / OrcaLab 做光线追踪等高质量渲染，支持相机流媒体与视频录制。地形生成与编辑、资源处理、HDF5 数据查看等工具 |

### 核心 API 概览

| 模块 | 关键类 / 入口 | 说明 |
|---|---|---|
| `orca_gym.environment` | `OrcaGymEulerEnv`、`OrcaGymLocalEnv`、`OrcaGymRemoteEnv`、`OrcaGymWarpEnv` | Gymnasium 环境基类，以及本地、远程环境 |
| `orca_gym.core` | `OrcaGymModel`、`OrcaGymData` | 访问模型和状态数据 |
| `orca_gym.core.euler` | `OrcaGymEuler`、`MuJoCoSimCore`、`SimConfig`、`OrcaGymDataView`、`OrcaStudioBridge`、`ModelRegistry` | Euler 体系的仿真核心 |
| `orca_gym.scene` | `OrcaGymScene` | 管理场景、Actor、灯光、材质 |
| `orca_gym.sensor` | `SensorHost`、`SampledSensorRuntime`、`rgbd_camera` | 获取相机和传感器数据 |
| `orca_gym.utils` | `InverseKinematicsController`、`JointController`、`rotations` | IK、关节控制、旋转与姿态转换 |
| `orca_gym.adapters` | `rllib` / `robomimic` / `robosuite` | 适配第三方 RL 框架 |
| `orca_gym.devices` | `keyboard`、`xbox_joystick`、`pico_joytsick` 等 | 输入设备 |
| `orca_gym.recorder` | `start_streaming` / `save_streaming` | 相机流媒体与视频录制 |

### 典型用法

```python
import gymnasium as gym

env = gym.make("YourEnv-v0", frame_skip=5, orcagym_addr="localhost:50051")
obs, info = env.reset()
obs, reward, terminated, truncated, info = env.step(env.action_space.sample())
```

这段代码用 `gym.make` 创建环境，用 `env.reset()` 重置环境，再用 `env.step` 执行一步，动作来自 `env.action_space.sample()`。

### API 使用规范（强制）

- 必须通过公共 API 访问仿真状态和配置，例如 `env.data.qpos`、`env.sim_config.timestep`、`env.query_*()`、`env.apply_body_force()`、`env.do_simulation()`。
- 禁止访问以 `_` 开头的内部属性，例如 `env._gym._sim._mjData`。公共 API 和内部实现之间由封装层隔开。
- 公共 API 不能满足需求时，在环境层或数据视图层扩展公共方法，不要绕过封装直接操作内部数据。

### 配套项目

- [OrcaPlayground](https://github.com/openverse-orca/OrcaPlayground)：初学者示例与环境模板，例如足式机器人 RL、机械臂操作、人形机器人等场景。仓库里的笔记见 [OrcaPlayground.md](../OrcaPlayground/OrcaPlayground.md)。
- [OrcaManipulation](https://github.com/openverse-orca/OrcaManipulation)：从数据采集、数据合成、训练到推理的端到端数据流水线。仓库里的笔记见 [OrcaManipulation.md](../OrcaManipulation/OrcaManipulation.md)。

## 常见问题

| 问题 | 报错信息 | 解决办法 |
|---|---|---|
| Actor 路径不存在 | `复制Actor失败: 校验不通过（不能复制根节点/编辑中）` | 先用 `actors` 的 `list` action 确认路径。报错文字还列出了另外两种情况：复制的是根节点、对象正在编辑中 |
| 工具名错误 / Unknown tool | `Unknown tool: 'set_selection'` | v2 模式下，选择操作是 `selection` 工具加 `action: "set"`。确实需要旧函数名时，把 `orca.config.toml` 的 `[mcp] version` 改为 `"v1"` |
| 布局加载失败 | `布局文件不存在: /home/orcatest/OrcaSim/my_layout` | 布局文件的路径不对，改用布局文件的绝对路径加载 |
| MCP 连接失败（端口漂移） | `orcalab-cli: 请确认 OrcaLab 已启动且 MCP 已监听（检查配置 mcp.port 或 --url）。` | 配置的端口被占用时，OrcaLab 会自动改用后面的空闲端口，并在界面弹窗提醒。CLI 会自动读取实际端口；MCP 客户端（Cursor、Trae 等）要把 URL 里的端口改成实际端口，或者释放被占用的 12345 端口后重启 OrcaLab |
| 仿真启动失败 | `启动仿真失败: 程序 'xxx' 配置不存在或进程启动失败，详见终端日志` | `simulation` 的 `start` 需要传 `orca.config.toml` 中 `[external_programs]` 配置的程序名；只启动仿真、不运行程序时，用默认的 `external` |

MCP 和 CLI 的报错与排查方式一致，上表对两者都适用。

## 参考

- [MCP 使用指南](https://docs.orca3d.cn/#/OrcaLab/自动化与二次开发/MCP使用指南.md)
- [MCP 使用指南：环境准备](https://docs.orca3d.cn/#/OrcaLab/自动化与二次开发/MCP使用指南/环境准备.md)
- [MCP 使用指南：MCP 使用](https://docs.orca3d.cn/#/OrcaLab/自动化与二次开发/MCP使用指南/MCP使用.md)
- [CLI 使用指南](https://docs.orca3d.cn/#/OrcaLab/自动化与二次开发/CLI使用指南.md)
- [CLI 使用指南：环境准备](https://docs.orca3d.cn/#/OrcaLab/自动化与二次开发/CLI使用指南/环境准备.md)
- [CLI 使用指南：CLI 使用](https://docs.orca3d.cn/#/OrcaLab/自动化与二次开发/CLI使用指南/CLI使用.md)
- [MCP&CLI 常用函数速查](https://docs.orca3d.cn/#/OrcaLab/自动化与二次开发/常用函数速查.md)
- [OrcaGym API 开发文档](https://docs.orca3d.cn/#/OrcaLab/自动化与二次开发/OrcaGymAPI开发文档.md)
- [常见问题：MCP 与 CLI](https://docs.orca3d.cn/#/FAQ/OrcaLab常见问题/05-MCP与CLI.md)
