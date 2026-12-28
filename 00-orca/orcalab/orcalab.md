# orcalab

**ORCA Lab** 是松应科技自研的物理 AI 仿真平台，也是 OrcaGym 的前端界面：负责场景组装、资产管理和可视化。你可以在图形界面里把机器人、道具摆进场景并运行仿真。

- 官网：[orca3d.cn](https://www.orca3d.cn/)
- 官方文档：[docs.orca3d.cn](https://docs.orca3d.cn/)
- 本机安装：`/home/user/Orca/OrcaLab`
- PyPI 包：`orca-lab`，安装后可以用 `orcalab` 命令启动

## 界面的五个部分

| 部分 | 位置 | 作用 |
|---|---|---|
| 菜单栏 | 顶部 | 文件、编辑、资产、仿真等菜单 |
| 大纲栏 | 左侧 | 场景里的实体树，可以选中、展开、拖动实体 |
| 视图栏 | 中间 | 3D 视口，显示场景；选中物体后会出现红、绿、蓝三个轴的移动手柄 |
| 编辑栏 | 右侧 | 属性面板，显示和修改选中实体的参数 |
| 资产栏 | 左下角 | 资产库，可以把资产拖进场景；可以在「资产」和「终端」之间切换 |

## 属性面板

编辑栏可以编辑选中实体的：

| 分组 | 内容 |
|---|---|
| 变换（Transform） | 位置、旋转、统一缩放 |
| 网格 | 顶点数、三角面数、包围盒等 |
| 材质 | 基础色、金属度、粗糙度、不透明度等 |
| 标记点 | 名称、形状、尺寸、位置、朝向 |
| 碰撞体 | 形状、质量、摩擦、接触参数等 |
| 刚体、相机 | 质量惯性、关节阻尼、相机参数等 |

每个字段的详细解释见 [panel.md](panel.md)。

面板上的「全部显示」开关，在官方指南里叫【递归显示】：打开后会展开资产内部的所有子实体和属性。

## 实体模型

OrcaLab 把场景里的东西都叫**实体**（Entity），用层级树组织：

| 实体类型 | 说明 |
|---|---|
| `GroupActor` | 分组容器，场景的根节点是 root |
| `AssetActor` | 从资产库拖进来的资产实例 |

一个资产实例展开后通常包含：渲染网格、物理碰撞体（`phy`）、标记点（`site`）。

## 资产

- 使用前需要在官网注册资产库账号，然后在 OrcaLab 里同步资产：顶部菜单「资产」→「同步资产」。
- 资产的详细信息见 [assert.md](../../assert/assert.md)。

## 和 OrcaGym 的连接

OrcaLab 运行后，会在 `127.0.0.1:50051` 提供 gRPC 服务，OrcaGym 的脚本通过它操作场景、连接仿真。详见 [orcagym.md](../orcagym/orcagym.md)。

## 相关笔记

| 笔记 | 内容 |
|---|---|
| [basics.md](basics.md) | 基本操作：启动、视图操作、快捷键、大纲、编辑栏、菜单栏、资产与终端面板 |
| [panel.md](panel.md) | 属性面板里每个字段的含义 |
| [simulation.md](simulation.md) | 仿真程序：配置、启动与停止、运行状态 |
| [mcp-cli.md](mcp-cli.md) | 用 MCP 和 CLI 自动操作 OrcaLab |
| [../data-collection/data-collection.md](../data-collection/data-collection.md) | 用 VR 手柄遥控采集数据 |
| [../sensors/sensors.md](../sensors/sensors.md) | 传感器：OrcaSensorSDK、鱼眼相机 |

## MCP 接口

OrcaLab 提供 MCP 工具接口，脚本或 AI 助手可以通过它远程操作。下面是工具的概览，详细的配置和用法见 [mcp-cli.md](mcp-cli.md)：

| 工具 | 能力 |
|---|---|
| `engine_info` | 查询引擎版本、应用版本、资产同步状态、快捷键列表 |
| `assets` | 查询已订阅的资产：列表、单个资产详情、metadata |
| `scene` | 按名称搜索场景、切换当前场景 |
| `viewport` | 查询相机位姿、操作视口 |
| `selection` | 读取或设置当前选中的实体 |
| `layout` | 保存或加载界面布局 |
| `history` | 查询撤销重做状态、撤销、重做 |
| `simulation` | 查询仿真状态、启动和停止仿真 |
| `actors` | 实体管理：列表、添加、删除、复制、重命名、移动父级、包围盒、层级、清空 |
| `actor_transform` | 读取或写入实体的位置、旋转、缩放 |
| `actor_properties` | 读取或写入实体的属性，例如 `translate`、`rotate`、`uniformScale` |

## 配置与启动

| 项 | 说明 |
|---|---|
| 启动命令 | `orcalab` |
| 应急启动 | `python orcalab/main.py`，需要在项目根目录下执行 |
| 配置文件 | `orca.config.user.toml`，例如 `[orcalab] python_project_path = "..."` |
| UI 组件包 | `orcalab-pyside`，首次运行时自动下载安装 |
| Python 版本 | 3.12 或更高 |

## 参考

- [OrcaLab 基础操作指南](https://docs.orca3d.cn/#/操作指南/OrcaLab基础操作指南_v1.0.md)
- [orca-lab · PyPI](https://pypi.org/project/orca-lab/)
