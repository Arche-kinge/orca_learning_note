# geom

`<geom>` 是 MJCF 里的**几何体**，决定物体在物理上占多大空间、碰到别的物体时怎么表现。OrcaLab 面板里的「碰撞体」就是 geom。

geom 有两种角色，经常同时存在：

- **碰撞体**：参与碰撞、决定质量，影响物理仿真。
- **可见外形**：设置 `rgba` 或 `material` 后，它会显示出来，当作物体的外观。

## 属性

| 属性 | 类型 / 默认值 | 含义 |
|---|---|---|
| `name` | string | 名称 |
| `class` | string | 默认值类 |
| `type` | `plane` `hfield` `sphere` `capsule` `ellipsoid` `cylinder` `box` `mesh` `sdf`，默认 `sphere` | 形状类型 |
| `size` | real(3)，`0 0 0` | 尺寸，含义随 `type` 变化，见下表 |
| `pos` | real(3)，`0 0 0` | 在所属 body 坐标系中的位置 |
| `quat` `axisangle` `xyaxes` `zaxis` `euler` | 五选一 | 朝向 |
| `fromto` | real(6) | 用起点和终点两个坐标定义形状，设置了就忽略 `pos` 和朝向 |
| `mesh` | string | `type="mesh"` 时引用的网格资源 |
| `hfield` | string | `type="hfield"` 时引用的高度场资源 |
| `friction` | real(3 或 5)，`1 0.005 0.0001` | 摩擦系数：滑动、扭转、滚动 |
| `condim` | int，`3` | 接触维度：1、3、4 或 6 |
| `contype` | int，`1` | 碰撞过滤位掩码 |
| `conaffinity` | int，`1` | 碰撞过滤位掩码 |
| `margin` | real，`0` | 距离小于它就开始检测到接触 |
| `gap` | real，`0` | 距离小于它，接触才交给求解器处理 |
| `solref` | real(2)，`0.02 1` | 接触的时间常数和阻尼比 |
| `solimp` | real(3 或 5)，`0.9 0.95 0.001` | 接触阻抗 |
| `priority` | int，`0` | 接触参数的优先级 |
| `solmix` | real，`1` | 混合求解参数时各 geom 的权重 |
| `mass` | real | 质量，单位 kg，指定后忽略 `density` |
| `density` | real，`1000` | 密度，单位 kg/m³ |
| `shellinertia` | `false` / `true`，`false` | 是否按薄壳计算惯性（较新） |
| `group` | int，`0` | 分组编号，只影响显示 |
| `rgba` | real(4)，`0.5 0.5 0.5 1` | 颜色和不透明度 |
| `material` | string | 渲染材质 |
| `castshadow` | `false` / `true`，`true` | 是否投射阴影 |
| `surfacevel` | real(6)，全 0 | 表面速度，用来模拟传送带 |
| `adhesion` | real，`0` | 附着力 |
| `fluidshape`、`fluidcoef` | `none` / `ellipsoid` | 流体阻力模型（较新） |
| `fitscale` | real，`1` | 网格的缩放系数 |
| `user` | real(n) | 自定义参数 |
| `plugin` | string | 绑定的插件 |

## size 的含义

size 填的都是**半径或半边长**，不是直径或全长。

| type | 用到几个值 | 含义 |
|---|---|---|
| `sphere` | 1 | x 是半径 |
| `capsule` | 2 | x 是半径，y 是圆柱部分的半长，沿 z 轴方向 |
| `cylinder` | 2 | x 是半径，y 是半长，沿 z 轴方向 |
| `ellipsoid` | 3 | x、y、z 是三个方向的半径 |
| `box` | 3 | x、y、z 是三个方向的半边长 |
| `mesh` | 0 | 由网格资源决定 |
| `plane` | 3 | x、y 是半宽和半长，填 0 表示无限大；z 是渲染时的网格间距 |
| `hfield` | 0 | 由高度场资源决定 |

胶囊 `size="0.01 0.05"` 的总长是 `2 × 0.05 + 2 × 0.01 = 0.12` 米。

## fromto

`capsule`、`cylinder`、`ellipsoid`、`box` 可以用 `fromto="x1 y1 z1 x2 y2 z2"` 指定起点和终点，形状沿两点连线放置，长度等于两点距离。这比先算位置再算朝向方便。

```xml
<geom type="capsule" fromto="0 0 0  0 0 0.5" size="0.02"/>
```

## 质量从哪来

- 只填 `density`：质量等于密度乘以体积。
- 填了 `mass`：直接使用这个质量，`density` 被忽略。
- 一个 body 有多个 geom 时，body 的质量是所有 geom 质量之和，惯性也由它们共同决定。
- 也可以在 body 里用 `<inertial>` 直接指定质量和惯性。

## 碰撞规则

- 同一个 body 内的 geom 永远不会互相碰撞。
- 父 body 和子 body 的 geom 默认不碰撞。
- 其余情况由位掩码决定：geom A 的 `contype` 和 geom B 的 `conaffinity` 按位与，或者 geom B 的 `contype` 和 geom A 的 `conaffinity` 按位与，只要有一个结果不为 0，两者就会碰撞。
- 想让一个 geom 不和任何东西碰撞，把 `contype` 和 `conaffinity` 都设为 0。
- 想明确排除或指定某一对的碰撞，用 `<contact>` 里的 `exclude` 和 `pair`，见 [contact.md](../contact/contact.md)。

## 例子

```xml
<worldbody>
  <!-- 地面：静止，可见，带材质 -->
  <geom name="floor" type="plane" size="5 5 0.1" material="grid"/>

  <body name="can" pos="0 0 0.1">
    <freejoint/>
    <!-- 碰撞体：圆柱，半径 0.03 米，半长 0.05 米，质量 0.2 千克 -->
    <geom name="can_col" type="cylinder" size="0.03 0.05" mass="0.2"
          friction="0.6 0.005 0.0001" rgba="0.8 0.4 0.2 1"/>
    <!-- 可见外形：稍大一点的壳，不参与碰撞，只负责显示 -->
    <geom name="can_vis" type="cylinder" size="0.032 0.052" contype="0" conaffinity="0"
          group="1" material="metal"/>
  </body>
</worldbody>
```

这个例子把碰撞体和外观分开：`can_col` 负责物理，`can_vis` 负责好看。

## 和 OrcaLab 面板的对应

| 面板字段 | geom 属性 |
|---|---|
| geomType | `type` |
| Size / Pos / Quat | `size` / `pos` / `quat` |
| hasFromto、From、To | `fromto` |
| density / mass | `density` / `mass` |
| condim / contype / conaffinity / margin / priority | 同名属性 |
| Friction x / y / z | `friction` |
| Solref / Solimp | `solref` / `solimp` |
| group | `group` |
| Rgba | `rgba` |
| material / mesh / meshFile | `material` / `mesh` |

面板里还有 `physicalMaterial`、`solidity`、`hardness`、`roughness`、`fixedMass` 等字段，它们是 OrcaLab 自己的扩展，不属于 MuJoCo 原生的 geom 属性。

## 参考

- [MuJoCo XML Reference: geom](https://mujoco.readthedocs.io/en/latest/XMLreference.html#body-geom)
