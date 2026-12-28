# mujoco

MuJoCo（Multi-Joint dynamics with Contact）是 DeepMind 维护的开源物理引擎，机器人、强化学习、接触仿真里最常用的引擎之一。模型用 XML 描述，这套 XML 叫 **MJCF**（MuJoCo Modeling Format）。OrcaLab 面板里的碰撞体、标记点、质量、摩擦、接触求解参数，底层都来自 MuJoCo 的属性。

## 核心概念

| 概念 | 英文 | 说明 |
|---|---|---|
| 模型 | model / `mjModel` | 编译后的静态模型：质量、惯量、关节、geom、参数等，运行时不改 |
| 数据 | data / `mjData` | 运行时的动态状态：位置、速度、加速度、接触力、传感器读数等 |
| 广义坐标 | `qpos` | 关节位置，顺序按运动树遍历顺序 |
| 广义速度 | `qvel` | 关节速度；`free` / `ball` 关节用四元数表示旋转，所以 `qpos` 和 `qvel` 长度不同 |
| 控制量 | `ctrl` | 执行器的输入 |
| 时间步 | timestep | `option timestep`，默认 0.002 秒 |
| 积分器 | integrator | `Euler`（默认）、`RK4`、`implicit`、`implicitfast`，以及较新的 `discrete` |
| 重力 | gravity | `option gravity`，默认 `0 0 -9.81` |

一次仿真的基本流程：加载 XML → 编译成 `mjModel` → 创建 `mjData` → 循环执行 `mj_step`（或带控制的 `mj_step`），每一步根据 `ctrl` 更新 `qpos`、`qvel` 和接触力。用 Python 读取和控制仿真的方法见 [python-api.md](python-api.md)。

## MJCF 顶层结构

```xml
<mujoco model="example">
  <compiler angle="degree" autolimits="true"/>
  <option timestep="0.002" integrator="implicitfast"/>
  <visual/>
  <statistic/>
  <default/>
  <asset/>
  <deformable/>
  <worldbody>
    <body/>
  </worldbody>
  <contact/>
  <equality/>
  <tendon/>
  <actuator/>
  <sensor/>
  <keyframe/>
  <custom/>
  <extension/>
</mujoco>
```

| 区块 | 作用 |
|---|---|
| `compiler` | 编译选项：角度单位、`autolimits`、`eulerseq`、`meshdir` 等 |
| `option` | 物理参数：时间步、积分器、重力、求解器迭代次数等 |
| `visual` | 查看器的显示设置，不影响物理 |
| `statistic` | 模型的统计信息，例如中心和尺寸 |
| `default` | 默认值类，减少重复属性 |
| `asset` | 资源：`mesh`、`texture`、`material`、`hfield`、`skin` |
| `deformable` | 柔体：`flex`、`skin`、`plugin` |
| `worldbody` | 世界根节点，下面挂 `body`、`geom`、`site`、`camera`、`light` |
| `contact` | 碰撞对 `pair`、排除 `exclude` |
| `equality` | 等式约束：`connect`、`weld`、`joint`、`tendon`、`flex`、`flexstrain` |
| `tendon` | 肌腱：`fixed`、`spatial` |
| `actuator` | 执行器：`motor`、`position`、`velocity`、`general` 等 |
| `sensor` | 传感器：`jointpos`、`touch`、`framepos`、`rangefinder` 等 |
| `keyframe` | 关键帧，保存一组初始 `qpos`、`qvel`、`ctrl` |
| `custom`、`extension` | 自定义数据、插件扩展 |

`visual`、`statistic`、`deformable` 的说明见 [visual.md](../xml/visual/visual.md)，`custom`、`extension` 的说明见 [keyframe.md](../xml/keyframe/keyframe.md)。

## OrcaLab 面板字段 ↔ MuJoCo 对照

OrcaLab 属性面板不是另起一套，大部分字段能直接对应到 MuJoCo 元素或属性。下面是速查表，每个字段的详细解释见 [panel.md](../00-orca/orcalab/panel.md)。

| OrcaLab 面板 | 字段 | MuJoCo 对应 |
|---|---|---|
| 变换 | Translate / Rotate | `body` 的 `pos` / `quat`（或 `euler`、`axisangle`） |
| 变换 | uniformScale | OrcaLab 资产实例的整体缩放，MJCF 的 `body` 没有 scale 属性 |
| 网格 | lodCount / vertexCount / triangleCount / subMeshCount / boundingBox | 渲染网格的统计信息，只读，不参与物理 |
| 材质 | Material / Basecolor / Metallic / Roughness / Opacity / doubleSided | 渲染用 PBR 材质，对应 `asset/material` 一类的视觉属性，不影响物理 |
| 标记点 | name / type / Size / Rgba / Pos / Quat | `site` 的 `name` / `type` / `size` / `rgba` / `pos` / `quat` |
| 碰撞体 | geomType | `geom` 的 `type`：`box`、`sphere`、`capsule`、`cylinder`、`ellipsoid`、`mesh` 等 |
| 碰撞体 | Size / Pos / Quat / From / To | `geom` 的 `size` / `pos` / `quat` / `fromto` |
| 碰撞体 | density / mass | `geom` 的 `density` / `mass` |
| 碰撞体 | condim / contype / conaffinity / margin / priority | 同名 `geom` 属性 |
| 碰撞体 | Friction x/y/z | `geom` 的 `friction` 三元组 |
| 碰撞体 | Solref / Solimp | `geom` 的 `solref` / `solimp` |
| 碰撞体 | group | `geom` 的 `group` |
| 碰撞体 | Rgba | `geom` 的 `rgba` |

## 碰撞体字段速查

| 字段 | 含义 | 备注 |
|---|---|---|
| `condim` | 接触维度 | 1 = 无摩擦，3 = 法向 + 2 个切向（默认），4 = 加扭转，6 = 再加滚动 |
| `contype` / `conaffinity` | 接触过滤位掩码 | 两个 geom 能碰撞的条件：`(contype₁ & conaffinity₂)` 或 `(contype₂ & conaffinity₁)` 至少一个不为 0；默认都是 1 |
| `margin` | 接触提前量 | 表面距离小于 `margin` 就开始产生接触力，0 表示真正接触才算 |
| `friction` | 摩擦三元组 | 顺序是**滑动、扭转、滚动**，不是空间三轴；默认 `1 0.005 0.0001` |
| `solref` | 接触刚度参考 | 两个值：时间常数（秒）、阻尼比；默认 `0.02 1`，时间常数越小越硬 |
| `solimp` | 接触阻抗 | 五个值：`dmin dmax width midpoint power`，默认 `0.9 0.95 0.001 0.5 2`；`dmin`、`dmax` 越大越硬 |
| `priority` | 接触参数优先级 | 两个 geom 碰撞时，优先级高的一方的摩擦、`solref`、`solimp`、`condim` 生效 |
| `density` / `mass` | 密度 / 质量 | 指定 `mass` 时忽略 `density`；默认密度 1000（水的密度） |
| `group` | 分组 | 影响显示与编译时质量推断，**不影响碰撞** |
| `size` | 尺寸 | 所有形状填的都是半径或半边长，例如 `box` 的 `size` 是半边长 |

## 和 OrcaLab / OrcaGym 的关系

- OrcaGym 有两个物理后端：**MuJoCo（CPU）** 和 **Euler（GPU，自研）**，两条路径互不隶属。
- OrcaLab 是场景组装和仿真界面，资产（`.spawnable`）里的碰撞体、标记点等最终对应到 MuJoCo 的 `geom`、`site` 等元素。
- OrcaLab 面板里改碰撞体参数，本质上是在改 MuJoCo 的接触参数；改材质只改渲染，不改物理。
- 每个 MJCF 元素的详细笔记：[worldbody.md](../xml/worldbody/worldbody.md) 起的 `xml/` 目录。

## 参考

- [MuJoCo XML Reference](https://mujoco.readthedocs.io/en/latest/XMLreference.html)
- [MuJoCo 官方文档](https://mujoco.readthedocs.io/en/latest/)
- 属性面板详解：[panel.md](../00-orca/orcalab/panel.md)
