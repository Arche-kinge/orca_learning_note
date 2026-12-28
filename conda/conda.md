# conda

**conda** 是包管理和环境管理工具，常见发行版有 Anaconda（大而全）和 Miniconda（只带 conda 本体，推荐）。它主要解决两件事：**装包**和**隔离环境**。

## 为什么 Orca 要用 conda

- OrcaGym / OrcaLab 要求 **Python 3.12 或更高版本**。
- 机器人项目依赖很多：`mujoco`、`gymnasium`、`numpy`、`scipy`、`grpcio`、`torch`……版本之间经常互相锁死，装在一起容易冲突。
- 用 conda 给 Orca 单独建一个环境，就不会污染系统 Python 和其他项目。

## 常用命令

| 命令 | 作用 |
|---|---|
| `conda --version` | 查看 conda 版本 |
| `conda env list` | 列出所有环境，带 `*` 的是当前环境 |
| `conda create -n orca python=3.12` | 创建名为 `orca` 的环境，Python 3.12 |
| `conda activate orca` | 进入环境，命令行前面会出现 `(orca)` |
| `conda deactivate` | 退出当前环境 |
| `conda install numpy=2.1` | 安装指定版本的包 |
| `conda list` | 查看当前环境装了哪些包 |
| `conda remove -n orca --all` | 删除整个环境 |
| `conda env export > environment.yml` | 导出环境配置 |
| `conda env create -f environment.yml` | 按配置文件重建环境 |
| `conda update conda` | 更新 conda 自己 |

## 创建 Orca 环境

从 PyPI 安装核心库：

```bash
conda create -n orca python=3.12 -y
conda activate orca
pip install orca-gym
```

从源码安装（开发者方式）：

```bash
git clone https://github.com/openverse-orca/OrcaGym.git
cd OrcaGym
git lfs install
git lfs pull
git submodule update --init --recursive

conda create -n orca python=3.12 -y
conda activate orca
pip install -e ".[all]"      # 全量安装
# 或者按需安装：.[rl] .[imitation] .[devices] .[sensors] .[dev]
```

## conda 和 pip 怎么分工

| | conda | pip |
|---|---|---|
| 能装什么 | Python 包 + 非 Python 的二进制库（CUDA、FFmpeg 等） | 主要是 Python 包，从 PyPI 拉 |
| 典型用途 | 建环境、装 Python 本体、装大型科学计算库 | 装只有 PyPI 才有的包（如 `orca-gym`） |

同一个环境里两者可以混用，但尽量避免同一个包被 conda 和 pip 各装一次。pip 装的东西 `conda list` 里也能看到。

## 常见坑

- **忘了 activate**：`pip install` 装进了 base 环境，跑代码时用的却是另一个环境，报 `ModuleNotFoundError`。先 `conda env list` 看 `*` 在哪。
- **Python 版本不对**：Orca 要 3.12，建环境时就要写 `python=3.12`，事后升级很麻烦。
- **pip 装到 CPU 版 PyTorch**：默认源可能给的是 `+cpu` 版本，`torch.cuda.is_available()` 一直是 `False`。需要指定 CUDA 索引，例如 `pip install torch --index-url https://download.pytorch.org/whl/cu128`。
- **依赖版本互相锁**：例如 `orca-gym 26.6.3` 要求 `gymnasium==1.2.1`、`grpcio==1.66.1`，旧版 Stable-Baselines3 又要求 `gymnasium<1.2.0`，两边冲突。解决办法是按 OrcaGym 的版本要求选配套的库版本，必要时手动降级 `grpcio`、`tensorboard`。

## 为什么不用 Docker

Docker 也能隔离环境，但它和 conda 隔离的层面不同：conda 只隔离 Python 包，Docker 隔离整个操作系统。

| | conda | Docker |
|---|---|---|
| 隔离范围 | Python 解释器和包 | 整个系统：系统库、环境变量等 |
| 可复现性 | 中等，`environment.yml` 锁不住系统库 | 强，镜像在哪台机器上跑都一样 |
| 图形界面 | 直接运行 | 需要配置 X11 或 Wayland 转发，比较麻烦 |
| GPU | 直接使用本机驱动 | 需要安装 NVIDIA Container Toolkit |
| VR、手柄等设备 | 直接访问 | 需要额外做设备透传 |
| 改代码和调试 | 改完就能跑，IDE 可以直接调试 | 要挂载目录或重建镜像，在 Windows 和 macOS 上读写文件较慢 |
| 适合的场景 | 本机开发、桌面应用 | 服务器、集群、批量部署 |

Orca 官方文档给出的安装路径是 conda，主要原因有三个：

1. **OrcaLab 是桌面图形程序**：它要在本机窗口里渲染 3D 画面，放进容器还得额外配置显示和 GPU。
2. **采集数据要接设备**：OrcaManipulation 支持 VR 遥操作采集，设备直接插在本机上，在容器里访问会很麻烦。
3. **开发迭代快**：改一行代码马上能运行，不用重建镜像。

Docker 更适合在服务器上做没有界面的批量训练或分布式训练：把 OrcaGym、MuJoCo 和训练代码打包成镜像，保证每台机器的环境一致。OrcaLab 界面仍然装在本机上。

两者也可以叠加使用：在 Docker 镜像里再用 conda 管理 Python 环境。

## 本机现有的 conda 环境

用 `conda env list` 可以看到本机已经建好的环境。下表的 Python 版本和软件包版本，是在每个环境里实际查询得到的：

| 环境 | Python | 已安装的主要软件包 |
|---|---|---|
| `base` | 3.14 | Miniconda 自带的基础环境 |
| `orca` | 3.12 | `orca-gym` 26.7.1（从源码 `/home/user/OrcaGym` 以可编辑方式安装）、`mujoco` 3.12.0、`gymnasium` 1.2.1 |
| `orcalab` | 3.12 | `orca-lab` 26.11.1、`orca-gym` 26.11.1、`mujoco` 3.15.0、`gymnasium` 1.2.1，可以用 `orcalab` 命令启动 OrcaLab |
| `orca-apr24` | 3.12 | `orca-gym` 26.11.1.5、`mujoco` 3.12.0、`gymnasium` 1.2.1 |
| `orca-camera-viewer` | 3.10 | 没有安装 Orca 和 MuJoCo 的包 |
| `microduck` | 3.12 | `orca-lab` 26.7.3、`orca-gym` 26.7.3、`mujoco` 3.7.0、`gymnasium` 1.2.1 |
| `mujoco` | 3.11 | `mujoco` 4.2.0 |
| `mujoco312` | 3.12 | `mujoco` 4.2.0 |
| `tutorial_for_mujoco` | 3.9 | 没有安装 MuJoCo 的包 |

运行 OrcaPlayground 的课程和本笔记里的 OrcaGym 脚本之前，先执行 `conda activate orca`。

官方文档里写的 `conda activate orcalab`，对应的就是上表里的 `orcalab` 环境。本笔记中关于 OrcaGym 的说明，依据的是 `orca` 环境里 26.7.1 版的源码；`orcalab` 环境里的版本更新，个别接口可能不一样。

## 参考

- [conda 官方文档：Managing environments](https://docs.conda.io/projects/conda/en/latest/user-guide/tasks/manage-environments.html)
- [orca-gym · PyPI](https://pypi.org/project/orca-gym/)
