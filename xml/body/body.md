# body

`<body>` 通过嵌套来构建运动树（kinematic tree）。`<worldbody>` 是顶层节点，对应世界坐标系原点，名字固定为 `world`，不能有任何属性，也不能包含 `inertial` 和 `joint`；其余所有刚体都用 `<body>` 定义。

body 内不写 `joint`，它就和父刚体焊死。

内容依据 MuJoCo 官方文档 XML Reference 的 body 一节，标注「较新」的属性在旧版本中可能不存在。

## 属性

| 属性           | 类型 / 默认值                           | 说明                                                                                    |
| ------------ | ---------------------------------- | ------------------------------------------------------------------------------------- |
| `name`       | string                            | 刚体名称                                                                                  |
| `childclass` | string                             | 为所有后代元素设置默认类；后代自带 `class`，或中间的 body / frame 设置了 `childclass` 时，以更近的为准                 |
| `pos`        | real(3)，`0 0 0`                    | 刚体坐标系相对父坐标系的位置                                                                        |
| `quat`       | real(4)，`1 0 0 0`                  | 四元数表示的朝向，顺序为 (w x y z)                                                                |
| `axisangle`  | real(4)                            | `x y z a`：绕轴 (x y z) 旋转 a 度                                                           |
| `xyaxes`     | real(6)                            | 前 3 个是新坐标系的 x 轴，后 3 个是 y 轴；编译器正交化后算出 z = x × y                                        |
| `zaxis`      | real(3)                            | 新坐标系的 z 轴方向，另外两轴由编译器自动确定                                                              |
| `euler`      | real(3)                            | 三个欧拉角，旋转轴顺序由 `compiler eulerseq` 决定（默认 `xyz`）                                         |
| `mocap`      | `[false true]`，`false`             | 动捕刚体：只能是 worldbody 的直接子节点，且没有关节；运行时通过 `mjData.mocap_pos` / `mjData.mocap_quat` 直接设置位姿 |
| `gravcomp`   | real，`0`                           | 重力补偿，按刚体重量的比例施加向上的力；`1` 刚好抵消重力，大于 `1` 相当于有浮力                                          |
| `sleep`      | `[auto never allowed init]`，`auto` | 这棵子树的休眠策略；`init` 表示初始就处于休眠状态（较新）                                                      |
| `simple`     | `[false auto]`，`auto`              | 是否允许对该刚体做 simple body 优化（较新）                                                          |
| `fuse`       | `[false auto]`，`auto`              | 开启 `compiler fusestatic` 时，是否允许把这个静态刚体并入父刚体；`false` 表示保留（较新，MuJoCo 3.12.0 还不支持）                          |
| `user`       | real(n)                            | 自定义参数，长度由 `size` 的 `nuser_body` 决定                                                    |

说明：

- 朝向属性 `quat` `axisangle` `xyaxes` `zaxis` `euler` 五选一，不能同时写。
- 角度单位由 `compiler angle` 决定，默认是度。
- `eulerseq` 中小写字母表示绕自身坐标系旋转（intrinsic），大写表示绕固定坐标系旋转（extrinsic）。

## 子元素

| 子元素         | 数量     | 说明                             |
| ----------- | ------ | ------------------------------ |
| `inertial`  | 最多 1 个 | 质量和惯性，不写则由该 body 上的 geom 推算    |
| `joint`     | 任意     | 关节；同一 body 内多个 joint 按书写顺序依次生效 |
| `freejoint` | 任意     | `<joint type="free" .../>` 的简写 |
| `geom`      | 任意     | 几何体，同时决定碰撞                     |
| `site`      | 任意     | 无质量的标记点                        |
| `camera`    | 任意     | 相机                             |
| `light`     | 任意     | 光源                             |
| `body`      | 任意     | 子刚体                            |
| `frame`     | 任意     | 纯坐标变换的分组元素，编译后消失               |
| `replicate` | 任意     | 按平移和旋转偏移批量复制内部元素               |
| `attach`    | 任意     | 把另一个模型的 body 或 frame 附加到这里（较新） |
| `flexcomp`  | 任意     | 程序化生成柔性体                       |
| `plugin`    | 任意     | 插件实例                           |
| `include`   | 任意     | 引入另一个 XML 文件的内容                |

## inertial

`<inertial>` 指定刚体的质量和惯性。只要写了这个元素，geom 自动推算就不再生效，`pos` 和 `mass` 必须填写。惯性坐标系的原点在质心，坐标轴与主惯性轴对齐，所以惯量矩阵在这个坐标系下是对角阵。

| 属性                                                  | 类型 / 默认值   | 说明                                                      |
| --------------------------------------------------- | ---------- | ------------------------------------------------------- |
| `pos`                                               | real(3)，必填 | 惯性坐标系原点（质心）的位置                                          |
| `quat` / `axisangle` / `xyaxes` / `zaxis` / `euler` | 同 body     | 惯性坐标系的朝向，五选一                                            |
| `mass`                                              | real，必填    | 质量，不能为负                                                 |
| `diaginertia`                                       | real(3)    | 对角惯量 `Ix Iy Iz`，与 `fullinertia` 二选一                     |
| `fullinertia`                                       | real(6)    | 完整惯量矩阵，顺序为 `M11 M22 M33 M12 M13 M23`；编译器做特征分解，得到朝向和对角惯量 |

## 示例

```xml
<worldbody>
  <body name="torso" pos="0 0 1">
    <freejoint/>
    <inertial pos="0 0 0" mass="2" diaginertia="0.01 0.01 0.02"/>
    <geom type="box" size="0.1 0.1 0.1"/>

    <body name="thigh" pos="0 0.1 -0.1">
      <joint name="hip" type="hinge" axis="0 1 0" range="-90 90"/>
      <geom type="capsule" fromto="0 0 0 0 0 -0.3" size="0.05"/>
    </body>
  </body>
</worldbody>
```

## 参考

- [MuJoCo XML Reference: body](https://mujoco.readthedocs.io/en/latest/XMLreference.html#body)
