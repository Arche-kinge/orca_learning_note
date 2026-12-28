# joint

`<joint>` 定义它所在的 body 相对父 body 的运动自由度。关节不能定义在 `worldbody` 里。同一个 body 内写多个 joint 时，变换按书写顺序依次生效。

运行时，关节位置保存在 `mjData.qpos`，速度保存在 `mjData.qvel`。`free` 和 `ball` 关节用单位四元数表示旋转，所以这两个向量的长度不相等。

内容依据 MuJoCo 官方文档 XML Reference 的 body/joint 一节，标注「较新」的属性在旧版本中可能不存在。

## type 的四种取值

| 类型 | 自由度 | 说明 |
|---|---|---|
| `hinge` | 1 | 绕轴转动，最常见，默认值 |
| `slide` | 1 | 沿轴平移，仿真只用到轴的方向，`pos` 只影响渲染 |
| `ball` | 3 | 绕 `pos` 点的球关节，旋转用四元数表示；同一个 body 内不能再有 `ball` 或 `hinge`，但可以搭配 `slide` |
| `free` | 6 | 3 个平移加 3 个转动；只能用在 worldbody 的直接子 body 上，该 body 不能再有其他关节，也不能有限位 |

## 属性

### 基本属性

| 属性 | 类型 / 默认值 | 说明 |
|---|---|---|
| `name` | string | 关节名称 |
| `class` | string | 用来继承默认值的类 |
| `type` | `[free ball slide hinge]`，`hinge` | 关节类型 |
| `group` | int，`0` | 分组编号，可视化器可以按组显示和隐藏 |
| `pos` | real(3)，`0 0 0` | 关节位置，定义在所属 body 的坐标系中；`free` 关节忽略 |
| `axis` | real(3)，`0 0 1` | `hinge` 的转轴、`slide` 的平移方向；`free` 和 `ball` 忽略；编译器自动归一化 |
| `user` | real(n) | 自定义参数，长度由 `size` 的 `nuser_jnt` 决定 |

### 弹簧、阻尼和摩擦

| 属性 | 类型 / 默认值 | 说明 |
|---|---|---|
| `stiffness` | real(3)，`0 0 0` | 弹簧系数 `a b c`，弹簧力 f = -(a·x + b·x² + c·x³)，x 是相对 `springref` 的位移；后两个系数较新 |
| `damping` | real(3)，`0 0 0` | 阻尼系数 `a b c`，阻尼力 f = -(a·v + b·v·\|v\| + c·v³)；后两个系数较新 |
| `springref` | real，`0` | 弹簧的平衡位置，保存在 `mjModel.qpos_spring` |
| `springdamper` | real(2) | 两个值都为正时，编译器按给定的时间常数（第 1 个值）和阻尼比（第 2 个值）自动算出刚度和阻尼，并覆盖手动填写的 `stiffness` 和 `damping` |
| `frictionloss` | real，`0` | 干摩擦大小，对该关节的所有自由度相同 |
| `armature` | real，`0` | 附加在关节上的惯量，常用来表示电机转子经减速器折算到关节的惯量；也能提高仿真稳定性 |
| `solreffriction` | real(2)，`0.02 1` | 求解器参数，用于干摩擦 |
| `solimpfriction` | real(5)，`0.9 0.95 0.001 0.5 2` | 求解器参数，用于干摩擦 |

### 限位

| 属性 | 类型 / 默认值 | 说明 |
|---|---|---|
| `range` | real(2) | 限位范围；`hinge` 和 `ball` 的单位由 `compiler angle` 决定，默认是度；`ball` 只用第 2 个值，即最大转角；`free` 不能限位 |
| `limited` | `[false true auto]`，`auto` | 是否启用限位；`auto` 表示写了 `range` 就启用 |
| `margin` | real，`0` | 距离限位小于这个值时，限位就开始起作用；配合求解器参数可以做软限位 |
| `solreflimit` | real(2)，`0.02 1` | 求解器参数，用于限位 |
| `solimplimit` | real(5)，`0.9 0.95 0.001 0.5 2` | 求解器参数，用于限位 |

### 执行器力限制

| 属性 | 类型 / 默认值 | 说明 |
|---|---|---|
| `actuatorfrcrange` | real(2) | 作用在该关节上的执行器力总和的截断范围；只对 `hinge` 和 `slide` 有效 |
| `actuatorfrclimited` | `[false true auto]`，`auto` | 是否启用上面的截断；`auto` 表示写了 `actuatorfrcrange` 就启用 |
| `actuatorgravcomp` | `[false true]`，`false` | 开启后，重力补偿的力计入执行器力，因此也会被上面的截断限制（较新） |

### 其他

| 属性 | 类型 / 默认值 | 说明 |
|---|---|---|
| `ref` | real，`0` | 参考位置，表示建模姿态对应的关节值，保存在 `mjModel.qpos0`；只对 `slide` 和 `hinge` 有效。关节实际产生的位移等于 `qpos - ref`，所以 `mj_resetData` 之后 `qpos` 等于 `ref` |
| `springyield` | real，`0` | 弹簧的屈服阈值，弹簧形变超过它之后，平衡位置会永久偏移，相当于弹塑性；`0` 表示纯弹性（较新） |

## freejoint

`<freejoint>` 等价于 `<joint type="free" stiffness="0" damping="0" frictionloss="0" armature="0"/>`，区别是它不继承 `default` 里设置的关节属性。

| 属性 | 类型 / 默认值 | 说明 |
|---|---|---|
| `name` | string | 关节名称 |
| `group` | int，`0` | 分组编号 |
| `align` | `[false true auto]`，`auto` | 是否把 body 坐标系对齐到惯性坐标系，只对没有子 body 的自由刚体生效（较新） |

## 示例

```xml
<body name="upper_arm" pos="0 0 0.5">
  <joint name="shoulder_pan" type="hinge" axis="0 0 1" range="-180 180"
         damping="0.5" armature="0.01"/>
  <joint name="shoulder_lift" type="hinge" axis="0 1 0" range="-90 90"/>
  <geom type="capsule" fromto="0 0 0 0 0 -0.3" size="0.04"/>

  <body name="gripper" pos="0 0 -0.3">
    <joint name="gripper_slide" type="slide" axis="0 0 1" range="0 0.1"
           stiffness="10" springref="0.1"/>
    <geom type="box" size="0.03 0.03 0.03"/>
  </body>
</body>
```

## 参考

- [MuJoCo XML Reference: body/joint](https://mujoco.readthedocs.io/en/latest/XMLreference.html#body-joint)
