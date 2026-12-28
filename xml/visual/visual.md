# visual

`<visual>`、`<statistic>`、`<deformable>` 是 MJCF 里三个比较独立的区块。前两个只影响「看起来怎么样」，不参与物理计算；第三个用来创建可变形的柔体。

## visual：查看器的显示设置

`<visual>` 是 `<mujoco>` 的直接子元素，设置 MuJoCo 自带查看器的显示效果。它不影响物理仿真，OrcaLab 有自己的渲染，所以这些设置在 OrcaLab 里不起作用。

`<visual>` 通过六个子元素来设置：

| 子元素 | 管什么 | 常用属性 |
|---|---|---|
| `<global>` | 整体显示 | `fovy` 视野角度（默认 `45`）、`offwidth` 和 `offheight` 离屏渲染的分辨率（默认 `640`、`480`）、`azimuth` 和 `elevation` 自由相机的初始方位角和仰角（默认 `90`、`-45`）、`linewidth` 线宽（默认 `1`）、`orthographic` 是否使用正交投影（默认 `false`） |
| `<quality>` | 渲染质量 | `shadowsize` 阴影贴图分辨率（默认 `4096`）、`offsamples` 多重采样数（默认 `4`）、`numslices` 和 `numstacks` 球体的细分数量（默认 `28`、`16`） |
| `<headlight>` | 头灯：跟随相机的光源 | `active` 是否开启（默认 `auto`）、`ambient`、`diffuse`、`specular` 环境光、漫反射、高光的颜色 |
| `<map>` | 把物理量映射成可见的效果 | `znear` 和 `zfar` 近、远裁剪面（默认 `0.01`、`50`）、`haze` 和 `fogstart`、`fogend` 雾效、`force` 和 `torque` 显示力和力矩时的缩放（默认 `0.005`、`0.1`）、`alpha` 透明度（默认 `0.3`） |
| `<scale>` | 各种可视化元素的大小 | `framelength` 和 `framewidth` 坐标系轴的长度和线宽、`jointlength` 和 `jointwidth`、`forcewidth`、`contactwidth`、`com` |
| `<rgba>` | 各种可视化元素的颜色 | `fog`、`force`、`inertia`、`joint`、`camera`、`contactpoint`、`contactforce` 等 |

每个属性的取值都写成 `红 绿 蓝 透明度` 四个 0 到 1 的数。

```xml
<visual>
  <global offwidth="1280" offheight="720"/>
  <headlight ambient="0.3 0.3 0.3" diffuse="0.6 0.6 0.6" specular="0 0 0"/>
  <rgba contactpoint="1 0 0 1" contactforce="0 1 0 1"/>
</visual>
```

## statistic：模型的统计信息

`<statistic>` 也是 `<mujoco>` 的直接子元素。不写的话，编译器会自动计算。查看器用这些信息来决定相机初始的位置和距离。

| 属性 | 类型 | 含义 |
|---|---|---|
| `center` | real(3) | 模型的中心点 |
| `extent` | real | 模型的大致尺寸，相当于包围球半径 |
| `meaninertia` | real | 刚体的平均惯量 |
| `meanmass` | real | 刚体的平均质量 |
| `meansize` | real | 刚体的平均尺寸 |

## deformable：柔体

前面的笔记里，刚体都是坚硬的、不会变形。MuJoCo 也支持会变形的物体，比如布、绳子、软球。这类物体叫**柔体**。

### 刚体和柔体的区别

| | 刚体 | 柔体 |
|---|---|---|
| XML 元素 | `<body>`，下面挂 `<geom>` | `<flexcomp>`、`<flex>`、`<skin>` |
| 形状会不会变 | 永远不变 | 会变形，由许多顶点和单元组成 |
| 质量怎么算 | 由 `<geom>` 的密度自动算，或 `<inertial>` 指定 | 整个柔体一个 `mass` |
| 怎么运动 | 由关节 `<joint>` 决定，没有关节就固定 | 每个顶点都能动，没有关节 |
| 在模型里怎么数 | `model.nbody`、`model.ngeom` | `model.nflex`、`model.nflexvert`、`model.nflexelem` |
| 位置怎么读 | `data.body("名字").xpos` | `data.flexvert_xpos`，所有顶点的坐标 |

判断一个模型里有没有柔体，看 `model.nflex`：等于 0 就全是刚体。

### 四种定义方式

| 元素 | 位置 | 作用 |
|---|---|---|
| `<flexcomp>` | `<worldbody>` 或 `<body>` 里 | 自动生成柔体，最常用 |
| `<flex>` | `<deformable>` 里 | 手动定义柔体：顶点、单元、弹性参数 |
| `<skin>` | `<deformable>` 里 或 `<asset>` 里 | 把一个网格的顶点绑定到刚体上，让网格跟随刚体变形 |
| `<plugin>` | `<deformable>` 里 | 用插件实现其他柔体模型 |

注意 `<skin>` 是**蒙皮**：看起来网格会跟着刚体弯，但物理上还是刚体，碰撞和受力都按刚体算。

### flexcomp 常用属性

| 属性 | 取值，默认值 | 含义 |
|---|---|---|
| `type` | `grid`、`box`、`cylinder`、`ellipsoid`、`disc`、`circle`、`mesh`、`gmsh`、`direct`，默认 `grid` | 生成什么形状 |
| `count` | int(3)，默认 `10 10 10` | 每个方向上的顶点数 |
| `spacing` | real(3)，默认 `0.02 0.02 0.02` | 相邻顶点的间距，单位米 |
| `dim` | 1、2、3，默认 `2` | 柔体的维度：1 是线，2 是面，3 是体 |
| `mass` | real，默认 `1` | 整个柔体的质量 |
| `radius` | real | 柔体碰撞体的半径 |
| `rigid` | `true`、`false`，默认 `false` | 设为 `true` 时按刚体处理，不变形 |

### flexcomp 的子元素

`<flexcomp>` 里还可以写下面这些子元素，`<flex>` 里也能用同样的子元素：

| 子元素 | 作用 | 主要属性 |
|---|---|---|
| `<edge>` | 边的弹性和阻尼 | `stiffness`、`damping`；`stiffness` 只能用于 `dim="1"` |
| `<elasticity>` | 连续材料的弹性 | `young` 杨氏模量、`poisson` 泊松比、`damping`、`thickness`（只对 2D 有效）、`elastic2d`（2D 的弹性贡献：`none`、`bend`、`stretch`、`both`，默认 `none`） |
| `<contact>` | 柔体自身的碰撞设置 | `selfcollide` 是否自碰撞、`activelayers`、`adhesion` 附着力 |
| `<pin>` | 把某些顶点固定住 | `id` 顶点编号、`grid` 网格坐标、`range`、`gridrange` |

### 怎么定义：三个最小例子

```xml
<!-- 1D 绳子：10 个顶点排成线，两端固定，靠 edge 的刚度保持形状 -->
<flexcomp name="rope" type="grid" count="10 1 1" spacing="0.1 0.1 0.1"
          radius="0.01" dim="1" pos="0 0 1.0">
  <edge stiffness="1e3" damping="0.5"/>
  <pin id="0"/>
  <pin id="9"/>
</flexcomp>

<!-- 2D 布：6x6 个顶点，两端固定，中间下垂但保持整块布 -->
<flexcomp name="cloth" type="grid" count="6 6 1" spacing="0.1 0.1 0.1"
          radius="0.01" dim="2" pos="0 0 1.0">
  <elasticity young="1e6" poisson="0.3" thickness="0.002" elastic2d="both"/>
  <pin grid="0 0 0"/>
  <pin grid="5 0 0"/>
</flexcomp>

<!-- 3D 软块：4x4x4 个顶点，落地后会被压扁 -->
<flexcomp name="cube" type="grid" count="4 4 4" spacing="0.05 0.05 0.05"
          radius="0.01" dim="3" pos="0 0 0.5" mass="1">
  <elasticity young="1e4" damping="0.002" poisson="0.3"/>
</flexcomp>
```

### 实测时要注意的地方

下面这些是在本机 MuJoCo 3.12.0 上实际加载得到的结论：

- `flexcomp` 会在模型里生成很多个 body，一个顶点对应一个 body。2D 的 6x6 布有 36 个顶点、50 个三角形单元，`nbody` 比刚体球多出很多。
- `dim="1"` 用 `<edge stiffness="...">`；`dim="2"` 和 `dim="3"` 用 `<edge stiffness>` 会报错，要改用 `<elasticity>`。
- `dim="2"` 一定要设 `elastic2d`。默认 `none` 时布没有任何弹性，会警告 `not rigid and has no equality constraints or passive forces`，两端一挂就塌到地上。
- `dim="3"` 的 `<elasticity>` 要带上 `damping`，不带会报同样的警告。官方示例 `model/flex/floppy.xml` 就同时写了 `young`、`damping`、`poisson`。
- `<pin grid="...">` 不能用在 `dim="1"` 的柔体上（会报错 `Pin grid(range) cannot be used with dim=1`），改用 `<pin id="..."/>`。
- `rigid="true"` 时整个柔体变成一个刚体（`nbody` 只多 1 个），顶点之间不再相对变形。要让它动起来，需要放在带 `<freejoint/>` 或 `<joint>` 的 `<body>` 里，并给这个 body 写 `<inertial>`，否则会报质量或惯性太小。
- 用 `<skin>` 做出来的蒙皮不算柔体，`model.nflex` 仍然是 0，它只是让刚体的网格跟着动。

完整可运行的对比脚本是 [flex_demo.py](../../py/flex_demo.py)：一个刚体球、一根绳子、两块有弹性和没弹性的布、一个软块和一个 `rigid="true"` 的布，打印每种物体的柔体统计和顶点高度变化。

### 在 OrcaLab 和 OrcaGym 里怎么体现

- OrcaLab 里的资产（机器人、桌子、可颂）都是 MJCF 的 `<body>` 树，默认全是刚体。编辑栏里的「刚体」「碰撞体」「关节」几组面板都是围绕 body 设计的，官方文档里没有柔体的创建入口。
- OrcaGym 的教程里有一篇《软体与柔性体》（`physics/soft-bodies.md`），说明 MuJoCo Flex 柔体是**实验性**支持：可以用 `env.model.model_info` 查柔体的数量、顶点数和名字（`nflex`、`nflexvert`、`flex_names`），在 Euler 路径下用等式约束把柔体所属的 body 锚定住。见 [tutorial-map.md](../../00-orca/orcagym/tutorial-map.md)。
- 自己写脚本时，判断一个场景里有没有柔体看 `model.nflex`，读顶点坐标用 `data.flexvert_xpos`，见 [python-api.md](../../mujoco/python-api.md)。

## 参考

- [MuJoCo XML Reference](https://mujoco.readthedocs.io/en/latest/XMLreference.html)
