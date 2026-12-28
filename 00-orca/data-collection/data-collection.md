# 数据采集

**数据采集**指戴上 VR 头显、用手柄遥控仿真里的机器人完成任务，同时把操作过程记录下来。官方文档对它的定位是「通过沉浸式体验高效生成高质量的机器人示教数据」。采到的数据后续可以用于数据增广 / 清洗、数据回放，以及模型训练与真机迁移。

官方文档全程用同一个例子讲解：`青龙机器人` + `超市场景`，对应的机器人资产是 `openloong`，场景是 `ShopScene_Scaning`，任务是用手柄控制机械臂把目标物体抓进篮子。

## 整体流程

一次采集同时用到三样东西：

| 部分 | 作用 |
|---|---|
| OrcaLab 客户端 | 显示场景，并作为后端仿真器运行仿真 |
| Pico VR 设备 | 把手柄的动作传给电脑；VR 端要运行 OrcaGymCtrl 程序 |
| 数采脚本 | OrcaManipulation 仓库里的 `data_collection_tele.py`，在终端里单独运行。它连接 OrcaLab 仿真环境，接收手柄数据，控制机器人并记录数据 |

手柄的动作到机器人之间的传递过程：

```
VR 手柄（Pico 端运行着 OrcaGymCtrl）
  → adb reverse tcp:8001 tcp:8001 建立的端口映射
  → 电脑端的数采脚本 data_collection_tele.py
  → 把手柄输入转换成机器人控制指令，发给 OrcaLab 仿真环境
```

流程分四步，后面对应四个章节：

1. **环境准备**：获取代码，接入 VR 设备，订阅场景和机器人资产。
2. **VR 遥操作采集**：在 OrcaLab 里打开场景，启动仿真，在终端运行数采脚本，用手柄操作并保存数据。
3. **配置采集任务**：想换场景或任务时，修改任务配置文件。
4. **更多功能**：数据增广、数据回放等后续处理。

## 环境准备

### 代码获取

数采脚本在 OrcaManipulation 开源仓库里，需要把它下载下来并安装依赖：

```bash
git clone https://github.com/openverse-orca/OrcaManipulation.git
cd OrcaManipulation

# 激活 OrcaLab 的 conda 环境（环境名称按自己的实际情况调整）
conda activate orcalab

# 安装项目依赖（安装源和 orca-gym 的版本已经写在 requirements.txt 里）
pip install -r requirements.txt

# 查看 OrcaGym 版本
pip show orca-gym
```

OrcaLab 的版本需要和 OrcaGym 的版本保持一致。

### 设备接入

采集时通过手柄控制机械臂。以 Pico Ultra 4 为例，接入分五步：

| 步骤 | 操作 | 要点 |
|---|---|---|
| 1. 安装 `PicoController.apk` | 到 <https://www.orca3d.cn/download/> 的配套工具里下载 **Pico 配套工具**；用 USB 线把 Pico 连上电脑并开机；把 `PicoController.apk` 复制到 PICO 设备目录 | 戴上 VR 设备，在文件管理器里找到安装包，用右手手柄点 **A 键**确认安装 |
| 2. 打开开发者模式 | 依次进入 **设置 → 关于本机 → 软件版本号**，用确认键 **A 键**对着软件版本号连按 **6–7 次** | 调出开发者模式后，打开调试开关（FAQ 里称为「USB 调试」） |
| 3. 启动 VR 端的 OrcaGymCtrl | 在 VR 底部的「资源库」里找到 OrcaGymCtrl 并启动 | 启动时会提示设置安全边界，可以选「重设边界」或「保持原有边界」。之后进入 3D 程序界面：左侧是三维红蓝绿坐标轴，中间有红色文字。**遥操作全程要保持这个界面处于激活状态** |
| 4. 安装 adb | Windows 需要下载 adb 工具并设置环境变量；Ubuntu 用下面的命令 | adb 是 Android 调试工具，电脑通过它和 Pico 通信 |
| 5. 建立 PICO 与 PC 的连接 | 用 USB 数据线连接 Pico 和电脑，执行下面的端口反向映射 | 成功时会提示 "start successful"；如果之前执行过，再次执行可能没有任何输出，属于正常现象 |

```bash
# 第 4 步（Ubuntu）：安装 Android 调试工具
sudo apt install android-tools-adb android-tools-fastboot
# 第 5 步：反向映射端口
adb reverse tcp:8001 tcp:8001
```

每次重启电脑或断开 PICO 的 USB 连接之后，都要重新执行 `adb reverse tcp:8001 tcp:8001`。

FAQ 补充了两点：安装包 `PicoController.apk` 通常位于 `OrcaManipulation/src/examples/超市场景青龙机器人数采案例/pico安装包/` 目录下；对电脑的要求是 NVIDIA RTX 40/50 系列显卡、高性能多核处理器、16GB 或以上内存、SSD 硬盘，操作系统为 Ubuntu 22.04 LTS 或 24.04 LTS，VR 头显推荐 Pico Ultra 4。

### 场景资产准备

一个数据采集场景任务需要准备机器人资产和场景资产。在[资产库](https://simassets.orca3d.cn/)的「资产中心」里订阅：

| 顺序 | 资产类型 | 是否必需 | 资产名称 |
|---|---|---|---|
| 1 | 场景资产 | 必选 | `run_light_night` |
| 2 | 场景资产 | 根据场景需求选择 | `ShopScene_Scaning` |
| 3 | 机器人资产 | 根据场景需求选择 | `openloong` |

订阅之后要在 OrcaLab 里同步资产，同步方法见下面的「打开场景」。

## VR 遥操作采集流程

开始前确认两件事：

- **Pico 连接正常**：启动 OrcaGymCtrl 后进入 3D 程序界面，左侧显示三维红蓝绿坐标轴；adb 端口连接成功。
- **资产包订阅成功**：资产库个人中心里有已订阅的 `ShopScene_Scaning`、`openloong` 资产包。

### 打开场景

1. 在终端启动 OrcaLab：

```bash
conda activate orcalab
orcalab
```

2. 启动后会自动进入默认场景 `orcalab_day`，并在后台同步已订阅的资产包，右下角显示同步进度。如果 OrcaLab 已经打开，可以直接点【资产 - 同步资产】按钮同步资产包。
3. 资产下载完成后，点上方导航栏的【文件 - 切换场景】，切换到 `ShopScene_Scaning` 场景，选择默认布局。
4. 在菜单栏选择**打开布局**，加载布局文件 `openloong_shop.json`。布局文件定义了机器人的初始位置和姿态，路径是：

```
~/OrcaManipulation/src/examples/超市场景青龙机器人数采案例/openloong_shop.json
```

5. 这个示例场景的任务配置文件已经配好，文件名是 `example.yaml`，位于 `~/OrcaManipulation/src/examples/dataCollection`。

### 启动仿真及数采脚本

先启动仿真，再运行脚本：

1. 点界面右上角的**绿色启动按钮**，选择**无仿真程序（手动启动）**。选它是因为数采脚本要在终端里单独运行，自己去连接 OrcaLab 环境。这种模式的说明见 [simulation.md](../orcalab/simulation.md)。
2. 在终端激活环境，进入数采脚本目录，运行脚本：

```bash
conda activate orcalab
cd ~/OrcaManipulation/src/examples/dataCollection
python data_collection_tele.py --level shop_scaning --agent_name openloong --task_config example.yaml
```

| 参数 | 含义 |
|---|---|
| `--level` | 场景名称 |
| `--agent_name` | 机器人名称 |
| `--task_config` | 任务文件，运行前要确保里面的资产配置正确 |

### 遥操开始数据采集

采集时要把 Pico 头显挂在脖子上，用来定位手柄的空间位置。系统以 Pico 为定位基准，建立 VR 空间和 OrcaLab 仿真环境之间的坐标映射：手柄的位置对应仿真中机械臂的末端，移动手柄，仿真里的机器人手臂会实时跟着移动。

**第一步：复位机械臂，进入抓取模式。** 依次按压**左摇杆**、**右摇杆**。之后仿真环境里的机械臂可以移动，机器人进入抓取操作模式。

**第二步：用手柄操作。** 按键和功能的对应关系如下：

| 手柄 | 按键 | 功能 |
|---|---|---|
| 左手手柄 | **Y 键长按** | 左手抓取 |
| 左手手柄 | **X 键** | 左手放开 |
| 右手手柄 | **B 键长按** | 右手抓取 |
| 右手手柄 | **A 键长按** | 右手放开 |

FAQ 对抓取和放开的解释是：抓取通常用于闭合机械臂夹爪，放开通常用于打开夹爪。

**第三步：采集和保存。**

1. 留意数采脚本的输出信息，出现 `updata_scence` 时，**按一次左手柄扳机**，进入数据采集状态。
2. 根据任务提示，抓取目标物体，放进篮子里。
3. 抓取完成后，**再按一次左手柄扳机**，脚本保存采集的数据，并提示保存的目录。如果这次数据失败，就进入下一个任务。

## 采集任务配置文件

任务配置文件是 YAML 格式，OrcaManipulation 项目里的示例是 `example.yaml`。YAML 是一种用缩进表示层级的配置格式。这个文件定义了一个采集任务的场景、动态物体、灯光和任务目标。

文件里有五个顶层模块：

| 模块 | 分类 | 核心作用 |
|---|---|---|
| `level_name` | 基础信息 | 场景名称标识 |
| `type` | 基础信息 | 任务类型 |
| `actor` | 动态物体 | 任务中随机生成的物体，例如药品、瓶子、盒子 |
| `light` | 场景灯光 | 控制灯光的数量、位置和随机策略，增强数据多样性 |
| `task` | 任务逻辑 | 任务的目标物体或区域，以及放置位点 |

### 字段说明

| 模块 | 字段 | 作用 |
|---|---|---|
| 顶层 | `level_name` | 场景名称，用于日志记录、区分数据集和任务回放。字符串，需要唯一标识场景，建议用有业务含义的名字，如 `pharmacy_pick` |
| 顶层 | `type` | 任务类型，只支持 `pick_and_place`（抓取放置）和 `scan_qr`（二维码扫描）。它决定了 `task` 模块的配置结构 |
| `actor` | `names` | 动态物体的名字，数组，和 `spawnable` 一一对应 |
| `actor` | `spawnable` | 物体在资产库中的 prefab 路径，和 `names` 一一对应。路径写错，物体就无法生成 |
| `actor` | `joints` | 物体的根关节或可控关节，用来控制物体的位姿 |
| `actor` | `joints_dof` | 关节的自由度：`1` 是单自由度，`3` 是球形关节，`6` 是刚体关节。数量必须和 `joints` 一致 |
| `actor` | `random.qpos` | 是否随机化关节位置：`true` 随机，`false` 固定 |
| `actor` | `random.nums` | 每次生成的物体数量范围，数组，例如 `[1, 5]` 表示生成 1 到 5 个 |
| `actor` | `random.six_dof.center` | 随机生成的中心点，世界坐标系 |
| `actor` | `random.six_dof.bound_position` | 在 X、Y、Z 三个方向上的偏移范围。某个方向的最小值等于最大值时，这个方向固定不动 |
| `actor` | `random.six_dof.bound_rotation` | 绕 X、Y、Z 轴的旋转范围，单位是弧度 |
| `light` | `names` | 灯光实例的名称，数组 |
| `light` | `spawnable` | 灯光的 prefab 路径 |
| `light` | `random.position` | 是否随机灯光的位置 |
| `light` | `random.rotation` | 是否随机灯光的旋转 |
| `light` | `random.center` | 灯光随机的中心点 |
| `light` | `random.bound_position` | 灯光的位置偏移范围，规则同 `actor` 的 `six_dof` |
| `light` | `random.bound_rotation` | 灯光的旋转范围，弧度，规则同 `actor` 的 `six_dof` |
| `light` | `random.nums` | 每次生成的灯光数量，例如 `[1, 1]` |
| `light` | `random.cycle` | 每隔多少个任务更新一次灯光配置，例如 `20` 表示每 20 个任务更新一次 |
| `task` | `type` | 任务类型，必须和顶层的 `type` 一致 |
| `task` | `goal.name` | 目标物体或区域的名称 |
| `task` | `goal.site` | 场景中定义的放置位点。这个位点不存在时，任务会失败 |

配置文件里如果还有别的字段，官方文档没有说明。另外，FAQ 页的示例把 `goal` 直接写在顶层，和配置文件说明页的写法（`goal` 在 `task` 下面）不一致，本笔记以配置文件说明页为准。

### 新场景配置步骤

| 阶段 | 步骤 | 要点 |
|---|---|---|
| 前期准备 | 明确任务类型 | 在 `pick_and_place` 和 `scan_qr` 里选一个，它决定后面的配置结构 |
| 前期准备 | 验证资产路径 | 确认所有 `spawnable` 路径有效。路径错误会导致物体或灯光无法生成 |
| 核心配置 | 配置 `actor` 参数 | 填写 `names`、`spawnable`、`joints`、`joints_dof`，其中 `joints_dof` 的数量要和 `joints` 一致 |
| 核心配置 | 设置 `actor` 的随机规则 | 配置 `random` 下的 `qpos`、`nums`、`six_dof`。随机范围太大会导致物体穿模或掉落 |
| 核心配置 | 配置 `light` 参数 | 填写 `names`、`spawnable` 和随机规则。`cycle` 参数可以提升数据多样性 |
| 核心配置 | 配置 `task` 目标 | 填写 `type`、`goal.name`、`goal.site`，确认 `site` 在场景中真实存在 |
| 验证测试 | 小规模验证 | 先把 `nums` 设为 `[1,1]` 测试配置，验证通过后再扩大随机范围 |

### 常见配置错误

| 现象 | 原因 | 排查方法 |
|---|---|---|
| 资产加载失败 | `spawnable` 路径错误 | 核对资产库里的 prefab 路径，确保没有拼写错误 |
| 加载失败 | `joints` 和 `joints_dof` 的数量不一致 | 检查两个数组的长度，保持一一对应 |
| 物体状态异常 | 随机范围过大 | 缩小 `six_dof` 的 `bound_position`、`bound_rotation` 范围 |
| 任务失败 | `site` 名称不存在 | 确认场景中存在这个 site 名称，或者修正 `goal.site` |

## 更多功能

数据增广、数据回放、实时显示相机画面等功能，官方文档放在 OrcaManipulation 仓库的 `README.md` 里介绍，仓库地址是 <https://github.com/openverse-orca/OrcaManipulation>。这个 `README.md` 同时是二次开发的指导。

本仓库对这些脚本的整理见 [OrcaManipulation.md](../OrcaManipulation/OrcaManipulation.md)。相机的基础概念见 [camera.md](../../camera/camera.md)。

## 常见问题

以下内容整理自官方 FAQ 的「数据采集」页。FAQ 的不少说法带着「通常」「可能」，属于一般性的建议，不一定对应数采脚本的实际行为。

### ADB 连接失败

| 现象 | 排查方向 |
|---|---|
| 终端提示 `adb: command not found` | 没有安装 adb，执行 `sudo apt install android-tools-adb android-tools-fastboot` |
| `adb devices` 列不出 Pico，或 `adb reverse` 报错 | 确认 Pico 已开机并用 USB 线连到电脑；开发者模式和 USB 调试已打开；首次连接时在 VR 里点「允许 USB 调试」；Pico 上已启动 OrcaGymCtrl |
| `adb devices` 输出为空或显示 `unauthorized` | 换一根能传数据的 USB 线，不要用只能充电的线；换一个 USB 端口，尤其是 USB 3.0 或以上的端口；重启 Pico 和电脑 |
| ADB 命令执行异常 | 重启 ADB 服务：`adb kill-server`、`adb start-server`，再用 `adb devices` 查看状态。显示 `unauthorized` 表示要在 Pico 上授权 USB 调试，显示 `offline` 表示要检查 USB 连接和 Pico 的状态 |
| 提示端口被占用或权限不足 | 端口冲突时可以换端口，但要在 OrcaGymCtrl 和数采脚本里同步修改；某些 Linux 发行版上，非 root 用户要加入 `plugdev` 用户组：`sudo usermod -aG plugdev $USER`，重新登录或重启后生效 |
| 重启电脑或重插 Pico 之后又连不上 | 重新执行 `adb reverse tcp:8001 tcp:8001` |

在 VR 里找不到 OrcaGymCtrl 时，先确认 `PicoController.apk` 已经成功安装，再到资源库的「所有应用」或「未知来源」等分类里找。

### 遥操作延迟高

FAQ 建议按这个顺序排查：

1. 电脑性能：关闭不必要的后台程序，电源设置为高性能模式；用 `nvidia-smi` 查看 GPU 占用，用 `htop` 查看 CPU 和内存。
2. Pico 和电脑的连接：用高质量的 USB 数据线，直连电脑上的 USB 端口，不经过 USB 集线器；用 `adb devices` 确认状态是 `device`。
3. 仿真设置：降低场景复杂度、渲染质量和光源数量。
4. VR 设备：Pico 固件保持最新，关闭无关的后台应用，确认 OrcaGymCtrl 处于激活状态。
5. 显卡驱动和系统：避免安装其他版本的显卡驱动，保持 Ubuntu 系统和软件包为最新且稳定的版本。

FAQ 提到 VR 系统有固有的延迟，目标是把它降低到可以接受的水平，通常低于 20ms。

### 机械臂控制不精确

FAQ 把可能的原因分成五个环节：

| 环节 | 排查内容 |
|---|---|
| 机械臂模型 | 模型文件里的几何尺寸、关节轴向、惯性参数；关节的位置、速度、力矩限制；碰撞体的设置 |
| 物理引擎 | 仿真的时间步长和求解器的迭代次数；夹爪和物体之间的摩擦系数 |
| 控制器 | 机械臂末端能不能到达目标点，运动轨迹是否平滑 |
| VR 输入 | 先解决延迟高的问题；可以在数据采集脚本里对手柄输入做滤波 |
| 脚本逻辑 | 打印关键变量，核对不同坐标系之间的转换 |

FAQ 推荐分步调试：先让机械臂在没有物理交互的空环境里精确运动，再逐步增加环境复杂度和物理交互。

### 数据采集失败

| 检查项 | 要点 |
|---|---|
| Pico 和电脑的连接 | Pico 已开机并运行 OrcaGymCtrl；`adb devices` 能看到设备；已经执行 `adb reverse tcp:8001 tcp:8001` |
| OrcaLab 客户端 | 以「无仿真程序（手动启动）」模式运行，加载了正确的场景和机器人；查看客户端「终端栏」有没有错误或警告；状态异常时重启 OrcaLab |
| 脚本和配置 | 已经执行 `conda activate orcalab`；依赖已经用 `pip install -r requirements.txt` 安装；`example.yaml` 的路径正确，其中的资产路径、站点名称和资产版本与实际订阅的一致 |
| 写入权限和磁盘空间 | 用 `ls -l` 查看输出目录的权限，必要时执行 `chmod u+w`；用 `df -h` 查看磁盘剩余空间 |
| 资产和场景 | 需要的资产包都已订阅；订阅后重启 OrcaLab，让资产同步到本地 |

FAQ 的建议是先从终端的报错信息入手，做复杂的采集之前先运行最简单的示例。

### 其他问题

- **想改手柄按键映射**：FAQ 的说法是 OrcaLab 客户端可能不提供修改按键映射的图形界面，需要修改 OrcaManipulation 里处理 VR 输入的 Python 脚本，例如 `data_collection_tele.py` 或相关的控制模块。
- **数据保存在哪里**：采集保存时脚本会提示保存目录。FAQ 泛泛地列举了 HDF5、NumPy、JSON、图像等常见的数据格式，但没有说明数采脚本实际使用哪一种，也没有给出保存目录的固定规则。仓库 README 对数据目录和格式的说法见 [OrcaManipulation.md](../OrcaManipulation/OrcaManipulation.md)。

## 参考

- [数采软硬件环境准备](https://docs.orca3d.cn/#/OrcaLab/数据采集与合成/数采软硬件环境准备.md)
- [代码获取](https://docs.orca3d.cn/#/OrcaLab/数据采集与合成/数采软硬件环境准备/代码获取.md)
- [设备接入](https://docs.orca3d.cn/#/OrcaLab/数据采集与合成/数采软硬件环境准备/设备接入.md)
- [场景资产准备](https://docs.orca3d.cn/#/OrcaLab/数据采集与合成/数采软硬件环境准备/场景资产准备.md)
- [VR 遥操作采集流程](https://docs.orca3d.cn/#/OrcaLab/数据采集与合成/VR遥操作采集流程.md)
- [打开场景](https://docs.orca3d.cn/#/OrcaLab/数据采集与合成/VR遥操作采集流程/打开场景.md)
- [启动仿真及数采脚本](https://docs.orca3d.cn/#/OrcaLab/数据采集与合成/VR遥操作采集流程/启动仿真及数采脚本.md)
- [遥操开始数据采集](https://docs.orca3d.cn/#/OrcaLab/数据采集与合成/VR遥操作采集流程/遥操开始数据采集.md)
- [采集任务配置文件](https://docs.orca3d.cn/#/OrcaLab/数据采集与合成/采集任务配置文件.md)
- [配置文件说明](https://docs.orca3d.cn/#/OrcaLab/数据采集与合成/采集任务配置/配置文件说明.md)
- [新场景配置步骤](https://docs.orca3d.cn/#/OrcaLab/数据采集与合成/采集任务配置/新场景配置步骤.md)
- [更多功能](https://docs.orca3d.cn/#/OrcaLab/数据采集与合成/更多功能与技术支持.md)
- [常见问题：数据采集](https://docs.orca3d.cn/#/FAQ/OrcaLab常见问题/04-数据采集.md)
- [OrcaManipulation 仓库](https://github.com/openverse-orca/OrcaManipulation)
