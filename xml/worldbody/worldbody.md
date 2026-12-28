# worldbody

`<worldbody>` 是 MJCF 里**世界坐标系下的根节点**，每个模型必须有且只有一个。它本身没有属性，作用是把场景里的所有东西组织成一棵树。

## 能放在 worldbody 里的元素

| 元素 | 说明 | 详见 |
|---|---|---|
| `<body>` | 刚体，可以嵌套，形成运动树 | [body.md](../body/body.md) |
| `<geom>` | 几何体。直接放在 worldbody 里的 geom 是静止的，常用来做地面 | [geom.md](../geom/geom.md) |
| `<site>` | 标记点 | [site.md](../site/site.md) |
| `<camera>` | 相机 | [camera.md](../../camera/camera.md) |
| `<light>` | 光源 | [light.md](../light/light.md) |
| `<frame>` | 坐标系分组，见下文 | 本文件 |
| `<include>` | 引入另一个 XML 文件 | 本文件 |
| `<flexcomp>`、`<replicate>`、`<plugin>` | 柔体、批量复制、插件，属于进阶用法 | 官方文档 |

## 一个最小的 worldbody

```xml
<worldbody>
  <light pos="0 0 3" dir="0 0 -1"/>
  <geom name="floor" type="plane" size="5 5 0.1"/>
  <body name="box" pos="0 0 0.5">
    <freejoint/>
    <geom type="box" size="0.1 0.1 0.1"/>
  </body>
</worldbody>
```

这个例子里：

- `<light>` 照亮场景；
- 名为 `floor` 的平面直接放在 worldbody 下，所以是静止的地面；
- 名为 `box` 的刚体带有 `<freejoint/>`，可以在空间里自由移动和旋转。

## 静止和可以运动的区别

- 直接放在 worldbody 下的 `geom`、`site`、`camera`、`light` 都是静止的。
- 想让一个物体运动，就把它放进 `<body>`，并在 body 里加关节（如 `<freejoint/>`、`<joint type="hinge"/>`）。
- `plane` 和 `hfield` 两种 geom 只能放在 worldbody 或静止的 body 里。

## frame

`<frame>` 是一个纯粹的坐标系容器，自身没有物理含义。它给一组子元素统一指定位置、朝向和缩放，子元素再用相对坐标摆放。

| 属性 | 说明 |
|---|---|
| `name`、`childclass` | 名称、子元素默认使用的默认值类 |
| `pos`、`quat`、`axisangle`、`xyaxes`、`zaxis`、`euler` | 位置和朝向，和 body 的写法一样 |
| `scale`、`scaling` | 缩放 |
| `massscale` | 缩放时是否同时缩放质量 |

```xml
<frame pos="1 0 0" euler="0 0 90">
  <body name="part_a" pos="0 0 0"><geom type="box" size="0.1 0.1 0.1"/></body>
  <body name="part_b" pos="0 0.3 0"><geom type="box" size="0.1 0.1 0.1"/></body>
</frame>
```

移动或旋转这个 `frame`，里面的两个 body 会一起移动或旋转。

## include

`<include file="robot.xml"/>` 把另一个文件的内容原样插入当前位置，适合把机器人、场景、执行器分别写在多个文件里。

被引入的文件内容会被直接合并，所以合并后的结构仍然要满足 MJCF 的规则，例如只能有一个 `<worldbody>`。

## 根元素 mujoco

整个 MJCF 文件的根是 `<mujoco model="名称">`。它可以设置 `model` 属性，也可以给 `compiler` 等设置指定命名空间前缀。各区块的顺序和作用见 [mujoco.md](../../mujoco/mujoco.md)。

## 参考

- [MuJoCo XML Reference: worldbody / frame / include](https://mujoco.readthedocs.io/en/latest/XMLreference.html)
