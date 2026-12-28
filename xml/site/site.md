# site

`<site>` 是 MJCF 里的**标记点**：挂在 body 上的一个位置或一小块区域。它不参与碰撞，也没有质量。OrcaLab 面板里的「标记点」就是 site。

## 用途

| 用途 | 说明 |
|---|---|
| 标记位置 | 例如机器人指尖、物体的抓取点 |
| 传感器的感应区 | `touch`、`rangefinder` 等传感器以 site 为基准 |
| 执行器和肌腱的挂点 | 肌腱沿 site 路径走线，滑轮传动也用 site |
| 相机挂载点 | 通常和 camera 配合使用 |

## 属性

| 属性 | 类型 / 默认值 | 含义 |
|---|---|---|
| `name` | string | 名称 |
| `class` | string | 默认值类 |
| `type` | `sphere` `capsule` `ellipsoid` `cylinder` `box` `mesh`，默认 `sphere` | 形状 |
| `size` | real(3)，`0.005 0.005 0.005` | 尺寸，单位米，含义随 `type` 变化 |
| `pos` | real(3)，`0 0 0` | 在所属 body 坐标系中的位置 |
| `quat` `axisangle` `xyaxes` `zaxis` `euler` | 五选一 | 朝向 |
| `fromto` | real(6) | 用起点和终点定义形状 |
| `mesh` | string | `type="mesh"` 时引用的网格资源 |
| `rgba` | real(4)，`0.5 0.5 0.5 1` | 颜色和不透明度 |
| `material` | string | 渲染材质 |
| `group` | int，`0` | 分组编号，只影响显示 |
| `user` | real(n) | 自定义参数 |

## type 和 size

site 不支持 `plane`、`hfield`、`sdf`。

| type | Size 用几个值 | 含义 |
|---|---|---|
| `sphere` | 1 | x 是半径 |
| `capsule` | 2 | x 是半径，y 是圆柱部分的半长 |
| `cylinder` | 2 | x 是半径，y 是半长 |
| `ellipsoid` | 3 | x、y、z 是三个方向的半径 |
| `box` | 3 | x、y、z 是三个方向的半边长 |
| `mesh` | 0 | 由网格资源决定 |

## 例子

```xml
<body name="gripper" pos="0 0 0.5">
  <geom type="box" size="0.02 0.02 0.05"/>
  <!-- 指尖：一个小球标记点 -->
  <site name="fingertip" type="sphere" size="0.005" pos="0 0 0.06" rgba="1 0 0 1"/>
  <!-- 感应区：一个长方体区域 -->
  <site name="touch_zone" type="box" size="0.02 0.02 0.01" pos="0 0 0.06"/>
</body>
```

配套的传感器写法：

```xml
<sensor>
  <touch name="finger_touch" site="touch_zone"/>
  <framepos name="tip_pos" objtype="site" objname="fingertip"/>
</sensor>
```

## 和 OrcaLab 面板的对应

| 面板字段 | site 属性 |
|---|---|
| type | `type` |
| Size x / y / z | `size` |
| Pos x / y / z | `pos` |
| Quat x / y / z / w | `quat` |
| name | `name` |

面板里 site 的默认 Size 是 `0.005 0.005 0.005`，和 MuJoCo 的默认值一致。三个半径相等的 `ellipsoid` 实际上就是一个球。

## 参考

- [MuJoCo XML Reference: site](https://mujoco.readthedocs.io/en/latest/XMLreference.html#body-site)
