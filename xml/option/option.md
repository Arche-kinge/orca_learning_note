# option

`<option>` 是 MJCF 里的**全局物理选项**：时间步长、积分器、重力、求解器设置等。同一个模型只有一个 `<option>`。相关的还有 `<compiler>`（编译选项）和 `<size>`（内存大小），一并放在这里讲。

## option 的常用属性

| 属性 | 类型 / 默认值 | 含义 |
|---|---|---|
| `timestep` | real，`0.002` | 仿真时间步长，单位秒 |
| `integrator` | `Euler` `RK4` `implicit` `implicitfast` `discrete`，默认 `Euler` | 积分方法 |
| `gravity` | real(3)，`0 0 -9.81` | 重力加速度，单位 m/s² |
| `wind` | real(3)，`0 0 0` | 风速 |
| `magnetic` | real(3)，`0 -0.5 0` | 磁场向量，供磁力计使用 |
| `density` | real，`0` | 介质密度，用于流体阻力 |
| `viscosity` | real，`0` | 介质黏度 |
| `impratio` | real，`1` | 约束力阻抗与法向力的比例 |
| `cone` | `pyramidal` `elliptic`，默认 `pyramidal` | 摩擦锥的形状 |
| `jacobian` | `dense` `sparse` `auto`，默认 `auto` | 雅可比矩阵的存储方式 |
| `solver` | `PGS` `CG` `Newton`，默认 `Newton` | 约束求解器 |
| `iterations` | int，`100` | 求解器的最大迭代次数 |
| `tolerance` | real，`1e-8` | 求解器的收敛误差 |
| `ls_iterations` | int，`50` | 线搜索的最大迭代次数 |
| `ccd_iterations` | int，`50` | 连续碰撞检测的迭代次数（较新） |
| `actuatorgroupdisable` | int(n) | 禁用哪些执行器组 |

## 积分器怎么选

| 积分器 | 特点 | 适用 |
|---|---|---|
| `Euler` | 半隐式欧拉，最快 | 大多数场景的默认选择 |
| `RK4` | 四阶龙格库塔，精度高但更慢 | 精度要求高、没有接触的场景 |
| `implicit` | 隐式积分，对高刚度关节阻尼更稳定 | 关节阻尼很大的模型 |
| `implicitfast` | `implicit` 的快速版本，推荐替代 `implicit` | 同上 |
| `discrete` | 离散时间动力学（较新） | 特殊用途 |

## flag

`<option>` 里的 `<flag>` 子元素用来开关各项物理功能，每个属性都是 `enable` 或 `disable`：

```xml
<option>
  <flag contact="disable" gravity="disable" sensor="disable"/>
</option>
```

常用的开关：

| flag | 作用 |
|---|---|
| `contact` | 碰撞检测 |
| `equality` | 等式约束 |
| `frictionloss` | 关节的摩擦损失 |
| `limit` | 关节限位 |
| `spring` | 关节和肌腱的弹簧 |
| `damper` | 关节和肌腱的阻尼 |
| `gravity` | 重力 |
| `clampctrl` | 是否把控制量限制在范围内 |
| `warmstart` | 是否用上一帧的求解结果作为初始值 |
| `filterparent` | 是否过滤父子 body 之间的接触 |
| `actuation` | 执行器 |
| `sensor` | 传感器 |
| `midphase` | 碰撞检测的中间阶段加速 |
| `eulerdamp` | 是否在积分时隐式处理关节阻尼 |
| `island` | 是否按连通分量分解仿真（较新） |

## compiler 的常用属性

`<compiler>` 控制 XML 怎样被编译成模型：

| 属性 | 类型 / 默认值 |含义 |
|---|---|---|
| `angle` | `degree` `radian`，默认 `degree` | XML 里角度的单位 |
| `autolimits` | `false` / `true`，默认 `true` | 没写 `limited` 时，是否根据 `range` 自动判断 |
| `coordinate` | `local` `global` | 关节坐标的定义方式，旧模型常用 `global` |
| `eulerseq` | string，`xyz` | 欧拉角的旋转顺序 |
| `meshdir`、`texturedir` | string | 网格和纹理的搜索目录 |
| `discardvisual` | `false` / `true`，默认 `false` | 是否丢弃只用于显示的 geom |
| `inertiafromgeom` | `auto` `true` `false`，默认 `auto` | 是否根据 geom 推断惯性 |
| `inertiagrouprange` | int(2)，`0 5` | 哪些 group 的 geom 参与推断惯性 |
| `boundmass`、`boundinertia` | real，`0` | 质量和惯量的下限 |
| `settotalmass` | real，`-1` | 把模型总质量缩放到指定值 |
| `balanceinertia` | `false` / `true` | 是否修正不合法的惯性 |
| `strippath` | `false` / `true` | 是否去掉文件路径中的目录部分 |

## size

`<size>` 用来调整内存分配，通常不需要改：

| 属性 | 含义 |
|---|---|
| `memory` | 主缓冲区大小，单位字节 |
| `nuserdata` | 每个模型的用户自定义实数个数 |
| `nkey` | 关键帧的数量上限 |
| `nuser_body` 等 | 各类元素的额外用户参数个数 |

## 例子

```xml
<option timestep="0.002" integrator="implicitfast" gravity="0 0 -9.81">
  <flag warmstart="enable"/>
</option>
<compiler angle="degree" autolimits="true"/>
```

## 参考

- [MuJoCo XML Reference: option / compiler / size](https://mujoco.readthedocs.io/en/latest/XMLreference.html)
