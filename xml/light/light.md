# light

`<light>` 是 MJCF 里的**光源**，决定场景的照明和阴影。它只影响渲染，不影响物理。

## 属性

| 属性 | 类型 / 默认值 | 含义 |
|---|---|---|
| `name` | string | 名称 |
| `class` | string | 默认值类 |
| `mode` | `fixed` `track` `trackcom` `targetbody` `targetbodycom`，默认 `fixed` | 跟随方式 |
| `target` | string | 跟随的目标 body |
| `type` | `spot` `directional` `point` `image` | 光源类型（较新） |
| `pos` | real(3)，`0 0 0` | 位置 |
| `dir` | real(3)，`0 0 -1` | 照射方向 |
| `diffuse` | real(3)，`0.7 0.7 0.7` | 漫反射颜色 |
| `ambient` | real(3)，`0 0 0` | 环境光颜色 |
| `specular` | real(3)，`0.3 0.3 0.3` | 高光颜色 |
| `intensity` | real，`0` | 光照强度（较新） |
| `castshadow` | `false` / `true`，`true` | 是否投射阴影 |
| `active` | `false` / `true`，`true` | 是否启用 |
| `attenuation` | real(3)，`1 0 0` | 衰减系数：常数、线性、二次 |
| `cutoff` | real，`45` | 聚光角的半角，单位是度 |
| `exponent` | real，`10` | 聚光的集中程度 |
| `bulbradius`、`range`、`softness` | real | 灯泡半径、照射范围、阴影柔和度（较新） |
| `user` | real(n) | 自定义参数 |

## mode 的取值

| 取值 | 位置 | 朝向 |
|---|---|---|
| `fixed` | 固定 | 固定 |
| `track` | 跟随 `target` 的位置 | 固定 |
| `trackcom` | 跟随 `target` 的质心 | 固定 |
| `targetbody` | 固定 | 始终照向 `target` |
| `targetbodycom` | 固定 | 始终照向 `target` 的质心 |

## 例子

```xml
<worldbody>
  <!-- 从上方照亮整个场景的主光 -->
  <light name="top" pos="0 0 4" dir="0 0 -1" diffuse="1 1 1" castshadow="true"/>
  <!-- 跟随机器人、始终照着它的补光 -->
  <light name="follow" mode="targetbody" target="robot" pos="1 1 2"
         diffuse="0.4 0.4 0.4" castshadow="false"/>
</worldbody>
```

## 和 OrcaLab 的关系

OrcaLab 用自己的渲染器显示场景，视口里的明暗和阴影由场景中的光源决定。OrcaGym 提供了设置光照信息的方法，例如 `OrcaGymScene.set_light_info`。

## 参考

- [MuJoCo XML Reference: light](https://mujoco.readthedocs.io/en/latest/XMLreference.html#body-light)
