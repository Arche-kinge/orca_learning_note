# tendon

`<tendon>` 是 MJCF 里的**肌腱**：把多个关节或空间点组合成一个长度，可以对它施加弹簧、阻尼，也可以用执行器驱动它。名字来自生物里的肌腱。

## 两种肌腱

| 子元素 | 含义 |
|---|---|
| `<fixed>` | 固定肌腱：长度是几个关节角度的加权和 |
| `<spatial>` | 空间肌腱：长度是一段沿空间路径的线段的长度之和 |

## 共同属性

| 属性 | 类型 / 默认值 | 含义 |
|---|---|---|
| `name` | string | 名称 |
| `class` | string | 默认值类 |
| `limited` | `false` / `true` | 是否限制长度范围 |
| `range` | real(2) | 长度的范围 |
| `solreflimit`、`solimplimit` | real(2)、real(3 或 5)，默认 `0.02 1`、`0.9 0.95 0.001` | 限位约束的求解参数：时间常数和阻尼比、接触阻抗 |
| `solreffriction`、`solimpfriction` | real(2)、real(3 或 5) | 摩擦损失的求解参数 |
| `damping` | real，`0` | 阻尼系数 |
| `stiffness` | real，`0` | 弹簧刚度 |
| `springlength` | real 或 real(2) | 弹簧的原长 |
| `width` | real | 显示时的线宽 |
| `rgba` | real(4) | 显示颜色 |
| `group` | int | 分组编号 |
| `user` | real(n) | 自定义参数 |

## fixed

```xml
<tendon>
  <fixed name="sync">
    <joint joint="left_hip" coef="1"/>
    <joint joint="right_hip" coef="1"/>
  </fixed>
</tendon>
```

长度等于 `Σ coef × 关节角度`。上面的例子把两个髋关节的角度加在一起。

## spatial

空间肌腱的路径由一串 site 和 geom 交替组成，肌腱像一根线依次经过它们：

```xml
<tendon>
  <spatial name="finger_flex" width="0.001" rgba="1 0 0 1" stiffness="0.2">
    <site site="finger_base"/>
    <site site="finger_mid"/>
    <site site="finger_tip"/>
  </spatial>
</tendon>
```

| 子元素 | 含义 |
|---|---|
| `<site site="名称"/>` | 路径经过的一个点 |
| `<geom geom="名称"/>` | 路径绕过一个 geom，像绕过滑轮一样 |

- 路径里两个相邻的 site 之间是直线段。
- 经过 `geom` 时会沿着它的表面绕行，可以用来模拟肌腱绕过关节或滑轮。
- 空间肌腱的长度会随着 body 的运动而变化，所以可以用来模拟肌肉或绳索。

## 用执行器驱动肌腱

```xml
<actuator>
  <motor tendon="finger_flex" gear="1"/>
</actuator>
```

执行器的 `tendon` 属性指向一个肌腱，就可以直接控制它的拉力。

## 和 OrcaLab 的关系

这次查看的 OrcaLab 面板里没有出现肌腱相关的面板，肌腱目前需要直接在 MJCF 里编写。

## 参考

- [MuJoCo XML Reference: tendon](https://mujoco.readthedocs.io/en/latest/XMLreference.html)
