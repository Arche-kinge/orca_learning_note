# equality

`<equality>` 是 MJCF 里的**等式约束**：强制让某两个东西保持某种关系，例如两个点重合、两个物体焊在一起、两个关节的角度成固定比例。它在仿真中表现为一种「软约束」，可以通过求解参数调节松紧。

## 共同属性

每种约束都有下面这些属性：

| 属性 | 类型 / 默认值 | 含义 |
|---|---|---|
| `name` | string | 名称 |
| `class` | string | 默认值类 |
| `active` | `false` / `true`，默认 `true` | 是否启用 |
| `solref` | real(2)，`0.02 1` | 约束的时间常数和阻尼比，越小越硬 |
| `solimp` | real(3 或 5)，`0.9 0.95 0.001 0.5 2` | 约束的阻抗 |

## 六种子元素

| 子元素 | 作用 |
|---|---|
| `<connect>` | 让一个 body 上的点（或 site）和另一个 body 上的点（或 site）重合 |
| `<weld>` | 把两个 body 焊接在一起，保持固定的相对位置和朝向 |
| `<joint>` | 让两个关节的角度满足多项式关系 |
| `<tendon>` | 让两个肌腱的长度满足多项式关系 |
| `<flex>` | 对柔性体施加约束（进阶） |
| `<flexstrain>` | 对柔性体的应变施加约束（进阶） |

## connect

```xml
<equality>
  <connect body1="upper_arm" body2="forearm" anchor="0 0 -0.3"/>
</equality>
```

| 属性 | 含义 |
|---|---|
| `body1`、`body2` | 两个 body 名称 |
| `anchor` | 锚点，定义在 body1 的坐标系中 |
| `site1`、`site2` | 改用两个 site 来定义连接点 |

如果不写 `site1`、`site2`，约束会把 body2 的原点拉到 body1 坐标系下的 `anchor` 点上。

## weld

```xml
<equality>
  <weld body1="gripper" body2="object" relpose="0 0 0.1 1 0 0 0"/>
</equality>
```

| 属性 | 含义 |
|---|---|
| `body1`、`body2` | 两个 body 名称 |
| `relpose` | 期望的相对位置和朝向，格式是 `x y z qw qx qy qz` |
| `anchor` | 锚点 |
| `site1`、`site2` | 改用两个 site 来定义相对关系 |
| `torquescale` | 旋转约束相对于平移约束的强度比例 |

## joint

```xml
<equality>
  <joint joint1="left_hip" joint2="right_hip" polycoef="0 1 0 0 0"/>
</equality>
```

约束的内容是 `joint1 = polycoef[0] + polycoef[1] × joint2 + polycoef[2] × joint2² + …`。上面的写法表示两个关节的角度始终相等，常用来模拟齿轮或连杆。

## tendon

和 `joint` 类似，只不过约束的是两个肌腱的长度。

## 怎么理解 solref 和 solimp

等式约束不是绝对刚性的。`solref` 的时间常数越小、`solimp` 的数值越大，约束就越硬。太硬的约束会让仿真不稳定，所以需要根据实际情况调整。

## 例子：抓取时把物体焊到手爪上

```xml
<equality>
  <weld name="grasp" body1="hand" body2="cup" active="false"/>
</equality>
```

在代码里把 `active` 设为 true，物体就像被抓住了一样跟着手爪走。这是仿真里模拟抓取的一种简单做法。

## 参考

- [MuJoCo XML Reference: equality](https://mujoco.readthedocs.io/en/latest/XMLreference.html)
