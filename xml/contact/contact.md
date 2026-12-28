# contact

`<contact>` 用来**手动控制碰撞**：排除某两个物体之间的碰撞，或者为某一对 geom 单独指定接触参数。大多数模型不需要这个区块，因为自动碰撞检测已经够用。

## 两种子元素

| 子元素 | 作用 |
|---|---|
| `<exclude>` | 排除两个 body 之间的所有碰撞 |
| `<pair>` | 为一对 geom 单独设置接触参数 |

## exclude

```xml
<contact>
  <exclude body1="left_arm" body2="torso"/>
</contact>
```

| 属性 | 含义 |
|---|---|
| `body1`、`body2` | 要排除碰撞的两个 body 名称 |

## pair

```xml
<contact>
  <pair geom1="left_foot" geom2="floor" condim="4" friction="1.2 1.2 0.01 0.001 0.001"/>
</contact>
```

| 属性 | 类型 / 默认值 | 含义 |
|---|---|---|
| `name` | string | 名称 |
| `class` | string | 默认值类 |
| `geom1`、`geom2` | string，必填 | 要配对的两个 geom。也可以填 body 名称，表示该 body 下的所有 geom |
| `condim` | int，`3` | 接触维度 |
| `friction` | real(5)，`1 1 0.005 0.0001 0.0001` | 接触参数：滑动摩擦（两个值）、扭转摩擦、滚动摩擦 |
| `solref` | real(2) | 接触的时间常数和阻尼比 |
| `solimp` | real(3 或 5) | 接触阻抗 |
| `solreffriction` | real(2) | 摩擦力的时间常数和阻尼比 |
| `margin` | real | 接触检测距离 |
| `gap` | real | 交给求解器处理的距离 |
| `adhesion` | real | 附着力（较新） |

## 碰撞过滤的判断顺序

两个 geom 是否碰撞，按下面的顺序判断：

1. **同一个 body 内，或者父 body 和子 body 之间**：默认不碰撞。
2. **两个都是静止的**：不碰撞。
3. **在 `exclude` 里被排除**：不碰撞。
4. **位掩码不匹配**：不碰撞，见 [geom.md](../geom/geom.md) 里的「碰撞规则」。
5. **在 `pair` 里明确指定**：这一对会被强制检测，并使用 `pair` 里写的参数。

## 什么时候需要 contact

- 两个物体在结构上相邻，但确实需要检测它们之间的碰撞。
- 两个物体虽然位掩码匹配，但你不希望它们碰撞：用 `exclude`，或者改 `contype`、`conaffinity`。
- 某一对接触需要和别处不同的摩擦或软硬程度：用 `pair`。

## 参考

- [MuJoCo XML Reference: contact](https://mujoco.readthedocs.io/en/latest/XMLreference.html)
