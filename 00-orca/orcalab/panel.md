# OrcaLab 属性面板详解

右侧的**编辑栏**就是属性面板：在左侧大纲或视口里选中一个实体，这里会显示它的全部参数。本文件把面板里出现过的五组参数（变换、网格、材质、标记点、碰撞体）逐一讲清楚，并给出每组参数对应的 MuJoCo 属性。

## 面板顶部的三个控件

| 控件 | 作用 |
|---|---|
| 搜索框 | 按名称搜索实体 |
| 全部显示（官方指南里叫「递归显示」） | 展开资产内部的所有子实体和属性；关闭时只显示最外层 |
| 所属资产包 | 当前实体来自哪个资产包，例如 `SimpleMovement_DiningTable` |

## 总览

| 分组 | 对应的 MuJoCo 元素 | 能否修改 | 影响什么 |
|---|---|---|---|
| 变换 | `body` 的 `pos`、朝向 | 能 | 位置、朝向、大小，直接影响仿真 |
| 网格 | 无（渲染数据） | 只读 | 外观和渲染开销 |
| 材质 | `material` 的视觉部分 | 能 | 外观 |
| 标记点 | `site` | 能 | 标记位置和传感器感应区，不参与碰撞 |
| 碰撞体 | `geom` | 能 | 碰撞、摩擦、质量，是仿真里最重要的一组 |

一条规则贯穿全篇：**网格和材质只决定「看起来怎样」，碰撞体才决定「碰起来怎样」。**

## 变换

| 字段 | 含义 | 单位 |
|---|---|---|
| Translate x / y / z | 在世界坐标系中的位置 | 米 |
| Rotate x / y / z | 绕三个轴的旋转角（欧拉角） | 度 |
| uniformScale | 整体缩放，三个方向按同一比例缩放 | 倍数，1 表示原尺寸 |

- 仿真里直接生效，决定物体摆在哪里、朝向哪、多大。
- `uniformScale` 是 OrcaLab 资产实例的属性，MuJoCo 的 `body` 没有缩放属性。

## 网格

| 字段 | 含义 | 用途 |
|---|---|---|
| lodCount | 细节层次的数量 | 大于 1 时，远处自动换成低模以节省渲染开销 |
| vertexCount | 顶点数 | 判断模型复杂度 |
| triangleCount | 三角面数 | 判断模型复杂度 |
| subMeshCount | 子网格数量 | 大于 1 时，模型由多个可分开的部分组成 |
| boundingBox Min / Max | 包围盒的两个对角 | 估算物体尺寸和占用的空间 |

- 全部只读，改不了，也不参与物理。
- 包围盒的单位是米，`Max - Min` 就是物体在每个方向上的尺寸。

## 材质

材质决定物体渲染出来的样子，采用 PBR（基于物理的渲染）流程。

| 分组 | 字段 | 含义 |
|---|---|---|
| Material | 材质槽位 | 当前使用哪个材质，例如 `ML_shuiguomianbao.006` |
| Basecolor | factor | 基础色系数 |
| | textureMap | 基础色贴图，例如 `shuiguomianbao_albedo` |
| | Color r / g / b | 基础颜色，每个通道取值 0 到 1 |
| Metallic | factor | 金属度：0 是非金属，1 是纯金属 |
| | textureMap | 金属度贴图 |
| Roughness | factor | 粗糙度：1 是完全哑光，0 是镜面般光滑 |
| | textureMap | 粗糙度贴图 |
| Opacity | mode | 渲染模式，`Opaque` 表示完全不透明 |
| | factor | 不透明程度，0.5 表示半透明 |
| | textureMap | 不透明度贴图，可以为空 |
| | refractionStrength | 折射强度，做玻璃效果时使用 |
| General | doubleSided | 是否双面渲染，勾选后模型的内侧也会被画出来 |

- `factor` 是系数，`textureMap` 是贴图，两者共同决定最终效果。
- 名字里带 `packed` 的贴图把金属度、粗糙度等多张灰度图打包在同一张图的不同颜色通道里，所以金属度和粗糙度可以共用一张贴图。
- textureMap 下面的灰色文字 `-{0000-000000000000}:0` 不是贴图名，只表示这里还没有贴图。
- `Opaque` 模式下，`factor` 的 0.5 不生效，物体仍然完全不透明。
- 材质里的 Roughness 只影响高光，和碰撞体里影响摩擦的 `roughness` 不是一回事。

## 标记点（site）

标记点是挂在物体上的一个位置标记，不参与碰撞。

| 字段 | 含义 |
|---|---|
| name | 名称 |
| type | 形状：`sphere`、`capsule`、`cylinder`、`ellipsoid`、`box`、`mesh` |
| Size x / y / z | 尺寸，单位米，每个形状实际用到的个数不同 |
| Pos x / y / z | 相对父物体的位置 |
| Quat x / y / z / w | 四元数朝向，`0 0 0 1` 表示不旋转 |

| type | Size 用几个值 | 含义 |
|---|---|---|
| sphere | 1 | x 是半径 |
| capsule | 2 | x 是半径，y 是圆柱部分的半长 |
| cylinder | 2 | x 是半径，y 是半长 |
| ellipsoid | 3 | x、y、z 是三个方向的半径 |
| box | 3 | x、y、z 是三个方向的半边长 |
| mesh | 0 | 由网格资源决定 |

标记点有三个用途：标记位置（例如抓取点）、定义传感器的感应区域、作为肌腱或执行器的挂点。详见 [site.md](../../xml/site/site.md)。

## 碰撞体（geom）

碰撞体是仿真里真正参与碰撞的形状。下面是面板里出现的全部字段。

### 形状

| 字段 | 含义 |
|---|---|
| geomType | 形状类型，例如 `Box`。MuJoCo 里可选 `plane`、`hfield`、`sphere`、`capsule`、`ellipsoid`、`cylinder`、`box`、`mesh`、`sdf` |
| Size x / y / z | 尺寸，单位米，填的是**半径或半边长** |
| Pos x / y / z | 相对父物体的位置 |
| Quat x / y / z / w | 四元数朝向 |
| hasFromto | 是否改用「起点 + 终点」两个坐标来定义形状 |
| From x / y / z、To x / y / z | 起点和终点，只在勾选 `hasFromto` 后生效 |
| mesh、meshFile | 形状为网格时，指定网格资源和文件 |
| Meshscale x / y / z | 网格的缩放 |
| sdfOctreeMaxDepth | SDF 形状的八叉树最大深度，普通形状用不到 |

以截图里的 `Box` 为例：Size 是 `0.550 / 0.025 / 0.035`，表示一块 1.10 米长、0.05 米厚、0.07 米宽的板，两个方向相乘都不需要再翻倍。

### 质量

| 字段 | 含义 |
|---|---|
| density | 密度，单位 kg/m³，MuJoCo 用密度乘以体积算质量 |
| mass | 直接指定质量，单位 kg |
| fixedMass | 是否强制使用 `mass` 的数值 |
| physicalMaterial | 物理材质预设，例如 `钢铁`，选择后会带出一组参数 |
| solidity、hardness、roughness | OrcaLab 物理材质的三个参数，字面意思是实心度、硬度、粗糙度 |

- MuJoCo 的规则是：指定了 `mass` 就忽略 `density`。面板里两个都有数值，具体哪个生效要看 `fixedMass` 是否勾选。
- `solidity`、`hardness`、`roughness` 的具体计算方式在公开文档里没有说明，这里的解释只是按字面理解。

### 碰撞规则

| 字段 | 含义 |
|---|---|
| condim | 接触维度，见下表 |
| contype、conaffinity | 碰撞过滤位掩码：两个碰撞体之间，只要有一组「一方的 contype 和另一方的 conaffinity」按位与后不为 0，就会碰撞 |
| group | 分组编号，只影响显示，**不影响碰撞** |
| margin | 提前检测到接触的距离，0 表示真正碰到才算接触 |
| priority | 两个碰撞体接触时，优先级高的一方的摩擦和接触参数生效 |
| Rgba x / y / z / w | 碰撞体在视口里的显示颜色和透明度，w 是透明度 |

| condim | 含义 |
|---|---|
| 1 | 只有法向力，没有摩擦 |
| 3 | 法向力加两个方向的滑动摩擦（常用） |
| 4 | 在 3 的基础上增加扭转摩擦 |
| 6 | 在 4 的基础上增加滚动摩擦 |

### 接触参数

| 字段 | 含义 |
|---|---|
| Friction x / y / z | 摩擦系数：x 是滑动摩擦，y 是扭转摩擦，z 是滚动摩擦。**不是空间三个方向** |
| Solref x / y | 接触的时间常数（秒）和阻尼比。时间常数越小，接触越硬 |
| Solimp x / y / z | 接触阻抗：接触刚开始时的硬度、压得最深时的硬度、两者之间的过渡宽度。数值越大越硬 |

| 参数 | MuJoCo 默认值 | 截图里的值 | 效果 |
|---|---|---|---|
| Friction | 1 / 0.005 / 0.0001 | 0.600 / 0.005 / 0.000 | 滑动摩擦略小于默认值，物体偏滑 |
| Solref | 0.02 / 1 | 0.005 / 1.000 | 时间常数是默认值的四分之一，接触明显更硬 |
| Solimp | 0.9 / 0.95 / 0.001 | 0.950 / 0.990 / 0.001 | 硬度更高，物体更不容易被压进去 |

## 刚体和相机

官方指南说明，编辑栏还可以编辑**刚体**和**相机**，但这次没有这两组面板的截图，下面只列出它们背后的 MuJoCo 概念：

- 刚体：对应 `body` 和 `inertial`，包括质量、惯性、关节阻尼等，见 [body.md](../../xml/body/body.md) 和 [joint.md](../../xml/joint/joint.md)。
- 相机：对应 `camera`，见 [camera.md](../../camera/camera.md)。

## 五组参数如何组合成一个资产

以可颂为例，它在场景里展开成三部分：

```
/croissant_1                 资产实例，变换作用在这一层
└── Croissant
    ├── Croissant            渲染网格：网格、材质两组参数描述它
    ├── phy                  物理部分，下面是碰撞体，碰撞体参数描述它们
    └── site                 标记点
```

所以同一个物体可以同时做到：看起来是可颂（网格和材质），碰起来是几个简单的几何块（碰撞体），并且带着一个标记点（site）。

这些参数是在制作资产时配置的。资产库的「机器人适配工具」用来给机器人模型配置关节、执行器、材质和标记点，见 [asset-library.md](../asset-library/asset-library.md)。

## 常见调参配方

| 想达到的效果 | 调哪个字段 | 怎么调 |
|---|---|---|
| 让物体更滑或更涩 | Friction x | 调小更滑，调大更涩 |
| 让接触更硬、不抖动 | Solref x | 调小时间常数，例如从 0.02 改到 0.005 |
| 让物体更轻或更重 | density 或 mass | 改小或改大 |
| 让物体不参与碰撞 | contype、conaffinity | 两个都设为 0 |
| 让两个物体不互相碰撞 | contype、conaffinity | 让 `(contype₁ & conaffinity₂)` 和 `(contype₂ & conaffinity₁)` 都等于 0 |
| 让接触在碰到之前就发生 | margin | 设一个正数，单位米 |
| 在视口里区分不同的碰撞体 | Rgba | 改颜色 |
| 让碰撞体默认不显示 | group | 设为 3 或更大的数 |

想亲眼看摩擦和接触参数的效果，可以运行 [experiment_friction.py](../../py/experiment_friction.py) 和 [experiment_contact.py](../../py/experiment_contact.py)，实验结果的说明见 [python-api.md](../../mujoco/python-api.md)。

## 易错点

1. **改了材质，物理表现没变**：材质只影响外观。想改摩擦要去碰撞体里改 Friction。
2. **Size 填成了全长**：碰撞体和标记点的 Size 都是半径或半边长。
3. **把 Friction 的 x、y、z 当成三个方向**：它们分别是滑动、扭转、滚动三种摩擦。
4. **以为 group 能禁止碰撞**：禁止碰撞要用 `contype`、`conaffinity`。
5. **margin 和 Solref 混淆**：margin 决定多远开始接触，Solref 决定接触后有多硬。
6. **碰撞体数量多，仿真变慢**：一个资产拆出的碰撞体越多，接触计算量越大。

## 本面板出现的单词

| 单词 | 含义 | 单词 | 含义 |
|---|---|---|---|
| transform | 变换 | translate | 平移 |
| rotate | 旋转 | uniform | 统一的 |
| scale | 缩放 | mesh | 网格 |
| vertex | 顶点 | triangle | 三角形 |
| bounding box | 包围盒 | material | 材质 |
| metallic | 金属度 | roughness | 粗糙度 |
| opaque | 不透明的 | opacity | 不透明度 |
| refraction | 折射 | double sided | 双面 |
| site | 标记点 | capsule | 胶囊体 |
| ellipsoid | 椭球 | cylinder | 圆柱 |
| geom | 几何体（碰撞体） | density | 密度 |
| friction | 摩擦 | margin | 边缘、提前量 |
| priority | 优先级 | solidity | 实心度 |
| hardness | 硬度 | condim | 接触维度 |

更多单词见 [glossary.md](../../glossary/glossary.md)。

## 参考

- [OrcaLab 基础操作指南](https://docs.orca3d.cn/#/操作指南/OrcaLab基础操作指南_v1.0.md)
- [MuJoCo XML Reference](https://mujoco.readthedocs.io/en/latest/XMLreference.html)
