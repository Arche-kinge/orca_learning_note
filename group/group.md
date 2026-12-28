# group

**group** 是 MuJoCo 给元素打的**分组编号**，整数，默认 `0`。它主要用来在可视化器里成组显示或隐藏，也可以当自定义标签用。

## 哪些元素有 group 属性

| 元素 | 说明 |
|---|---|
| `geom` | 几何体分组 |
| `site` | 标记点分组 |
| `joint` / `freejoint` | 关节分组 |
| `tendon` | 肌腱分组 |
| `actuator` | 执行器分组，同一个执行器组可以一起开关 |
| `flex` / `skin` | 可变形体分组（较新） |

`camera`、`light`、`sensor` 没有 `group` 属性。

## 作用

1. **显示 / 隐藏**：MuJoCo 可视化器默认只显示 `group` 为 0、1、2 的元素，其他组的元素默认不可见。把辅助几何体（比如碰撞体、调试用的标记）放到 `group="3"`，就能在不删掉它们的情况下隐藏起来。
2. **编译时推断质量**：`compiler` 的 `inertiagrouprange` 决定哪些组的 geom 参与质量和惯量的自动推断。
3. **自定义标签**：可以按组区分不同用途的物体，在脚本里按组筛选。

```xml
<body name="shelf">
  <geom type="box" size="0.5 0.05 0.02" group="0"/>   <!-- 可见的货架 -->
  <geom type="box" size="0.5 0.05 0.02" group="3" contype="0" conaffinity="0"/>  <!-- 调试用，默认隐藏 -->
</body>
```

## 常见混淆：group 不是碰撞过滤

很多人以为把两个物体放到不同 group 就不会碰撞——**不是**。`group` 只管显示和编译，不影响碰撞。

要控制谁和谁碰撞，用下面这些：

| 方法 | 说明 |
|---|---|
| `contype` / `conaffinity` | 位掩码。两个 geom 能碰撞的条件是 `(contype₁ & conaffinity₂)` 或 `(contype₂ & conaffinity₁)` 至少有一个不为 0；两个都设为 0 就不和任何东西碰撞 |
| `contact/exclude` | 明确排除某一对 body 或 geom 之间的碰撞 |
| `contact/pair` | 明确指定某一对 geom 的接触参数 |

## OrcaLab 里的「分组」有两层含义

- **MuJoCo 的 `group`**：碰撞体面板里的 `group` 字段，就是上面说的分组编号，默认 0。
- **实体层级分组**：OrcaLab 实体树里的 `GroupActor`，表示「把若干实体归到一组」的容器，和 MuJoCo 的 `group` 不是一回事。

## 参考

- [MuJoCo XML Reference: geom group](https://mujoco.readthedocs.io/en/latest/XMLreference.html#body-geom-group)
- [MuJoCo 文档：Contact / Collision](https://mujoco.readthedocs.io/en/latest/XMLreference.html#body-geom-contype)
