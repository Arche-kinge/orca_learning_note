# asset

`<asset>` 是 MJCF 里的**资源区**，用来声明模型要用到的网格、纹理、材质等资源。它只负责定义，不决定东西放在哪里；真正的使用是在 `geom`、`site`、`body` 等元素里通过名称引用。

注意区分：这里的 `<asset>` 是 MJCF 的一个区块；OrcaLab 的「资产库」是另一回事，见 [assert.md](../../assert/assert.md)。

## 能放在 asset 里的元素

| 元素 | 作用 |
|---|---|
| `<mesh>` | 网格 |
| `<hfield>` | 高度场，用来做地形 |
| `<texture>` | 纹理 |
| `<material>` | 材质 |
| `<skin>` | 蒙皮，用于柔性变形 |
| `<model>` | 引入另一个 MJCF 模型（较新） |
| `<plugin>` | 插件资源 |

## mesh

| 属性 | 类型 / 默认值 | 含义 |
|---|---|---|
| `name` | string | 名称 |
| `class` | string | 默认值类 |
| `file` | string | 网格文件，支持 STL、OBJ、MSH |
| `scale` | real(3)，`1 1 1` | 缩放 |
| `inertia` | `convex` `exact` `legacy` `shell` | 计算惯性时使用的形状（较新） |
| `smoothnormal` | `false` / `true`，`false` | 是否平滑法线 |
| `maxhullvert` | int，`-1` | 凸包的最大顶点数，用于碰撞 |
| `vertex`、`face`、`texcoord` | 子元素 | 不读文件，直接在 XML 里写顶点和面 |
| `refpos`、`refquat` | real(3)、real(4) | 参考姿态，会影响惯量的计算 |

网格用于碰撞时，MuJoCo 会取它的**凸包**（能够包住它的最小凸多面体）来计算碰撞。

## texture

| 属性 | 类型 / 默认值 | 含义 |
|---|---|---|
| `name` | string | 名称 |
| `type` | `2d` `cube` `skybox`，默认 `2d` | 纹理类型 |
| `file` | string | 纹理文件，支持 PNG、JPG |
| `colorspace` | `auto` `linear` `sRGB`，默认 `auto` | 颜色空间 |
| `builtin` | `flat` `gradient` `checker` `skybox` | 不读文件，程序生成纹理 |
| `rgb1`、`rgb2` | real(3) | 生成纹理时使用的两种颜色 |
| `width`、`height` | int | 生成纹理的分辨率 |
| `gridsize`、`gridlayout` | — | 纹理图集的网格设置 |

## material

| 属性 | 类型 / 默认值 | 含义 |
|---|---|---|
| `name` | string，必填 | 名称 |
| `class` | string | 默认值类 |
| `texture` | string | 引用的纹理 |
| `texrepeat` | real(2)，`1 1` | 纹理重复次数 |
| `texuniform` | `false` / `true`，`false` | 是否按真实尺寸铺贴 |
| `rgba` | real(4)，`1 1 1 1` | 颜色和不透明度 |
| `emission` | real，`0` | 自发光 |
| `specular` | real，`0.5` | 高光强度 |
| `shininess` | real，`0.5` | 高光锐度 |
| `reflectance` | real，`0` | 反射率 |
| `metallic` | real，`0` | 金属度（较新） |
| `roughness` | real | 粗糙度（较新） |

## hfield

| 属性 | 含义 |
|---|---|
| `name`、`file` | 名称、高度场文件 |
| `size` | 四个值：x 方向半径、y 方向半径、高度、底座厚度 |
| `nrow`、`ncol` | 行数和列数 |

## 例子

```xml
<asset>
  <texture name="grid" type="2d" builtin="checker" rgb1="0.2 0.3 0.4" rgb2="0.1 0.15 0.2"
           width="512" height="512"/>
  <material name="floor_mat" texture="grid" texrepeat="8 8" texuniform="true"/>
  <mesh name="link_mesh" file="link.stl" scale="0.001 0.001 0.001"/>
</asset>

<worldbody>
  <geom name="floor" type="plane" size="5 5 0.1" material="floor_mat"/>
  <body name="link">
    <geom type="mesh" mesh="link_mesh"/>
  </body>
</worldbody>
```

`texture`、`material`、`mesh` 都先在 `<asset>` 里起名字，再在后面的元素里用这个名字引用。

## 和 OrcaLab 面板的对应

OrcaLab 材质面板里的 `Metallic`、`Roughness`、`Basecolor`、`Opacity` 对应 MJCF `material` 里的 `metallic`、`roughness`、`rgba` 等视觉属性，`textureMap` 对应 `texture`。

## 参考

- [MuJoCo XML Reference: asset](https://mujoco.readthedocs.io/en/latest/XMLreference.html)
