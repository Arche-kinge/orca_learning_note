# sensor

`<sensor>` 是 MJCF 里的**传感器**：在仿真过程中读取关节角度、速度、位置、接触力等数据，供控制器或训练算法使用。传感器只读取数据，不影响仿真。

## 共同属性

| 属性 | 含义 |
|---|---|
| `name` | 名称 |
| `class` | 默认值类 |
| `objtype`、`objname` | 读取哪个对象，例如 `joint`、`site`、`body`、`geom` |
| `reftype`、`refname` | 参考对象 |
| `cutoff` | 截断值：绝对值超过它就输出 0 |
| `noise` | 噪声标准差，仿真里会加入高斯噪声 |
| `user` | 自定义参数 |

## 传感器一览

下面是当前官方文档里的全部传感器，按用途分类。

### 关节和执行器

| 传感器 | 读取内容 |
|---|---|
| `jointpos`、`jointvel` | 关节的角度和速度 |
| `jointactuatorfrc` | 关节受到的执行器力矩 |
| `jointlimitpos`、`jointlimitvel`、`jointlimitfrc` | 关节限位的位置、速度、力 |
| `actuatorpos`、`actuatorvel`、`actuatorfrc` | 执行器的位置、速度、力 |
| `ballquat`、`ballangvel` | 球关节的四元数和角速度 |

### 肌腱

| 传感器 | 读取内容 |
|---|---|
| `tendonpos`、`tendonvel` | 肌腱的长度和长度变化速度 |
| `tendonactuatorfrc` | 肌腱受到的执行器力 |
| `tendonlimitpos`、`tendonlimitvel`、`tendonlimitfrc` | 肌腱限位的位置、速度、力 |

### 位置、姿态、速度、加速度

| 传感器 | 读取内容 |
|---|---|
| `framepos`、`framequat` | 某个坐标系的位置、朝向 |
| `framexaxis`、`frameyaxis`、`framezaxis` | 某个坐标系的坐标轴方向 |
| `framelinvel`、`frameangvel` | 线速度、角速度 |
| `framelinacc`、`frameangacc` | 线加速度、角加速度 |
| `accelerometer`、`velocimeter`、`gyro` | 加速度计、速度计、陀螺仪，需要 site |
| `magnetometer` | 磁力计，需要 site |
| `subtreecom`、`subtreelinvel`、`subtreeangmom` | 某个 body 及其所有子 body 的质心、线速度、角动量 |
| `rangefinder` | 到最近物体的距离 |
| `camprojection` | 点在相机图像中的投影位置 |

### 接触

| 传感器 | 读取内容 |
|---|---|
| `touch` | 作用在某个 site 上的接触力 |
| `tactile` | 触觉传感器阵列 |
| `insidesite` | 某些 geom 是否在某个 site 内部 |
| `contact` | 两个 geom 之间的接触信息 |
| `force`、`torque`、`normal`、`fromto`、`distance` | 力、力矩、法线、两点之间的向量、两点之间的距离 |

### 其他

| 传感器 | 读取内容 |
|---|---|
| `clock` | 仿真时间 |
| `plugin` | 插件提供的传感器 |
| `user` | 自定义传感器，需要在代码里注册回调函数 |

## 例子

```xml
<sensor>
  <jointpos name="door_angle" joint="door_hinge"/>
  <jointvel name="door_angular_speed" joint="door_hinge" noise="0.01"/>
  <framepos name="croissant_pos" objtype="body" objname="croissant"/>
  <touch name="grasp_touch" site="grasp_point"/>
</sensor>
```

在代码里读取：

```python
data.sensordata      # 一维数组，按传感器定义的顺序排列
```

## 和强化学习的关系

传感器读数通常是强化学习里**观测**（observation）的一部分。例如机器人策略的输入可以是：关节角度、关节速度、基座姿态、IMU 读数。相机图像则通过渲染器获取，不经过 `<sensor>`。

## 参考

- [MuJoCo XML Reference: sensor](https://mujoco.readthedocs.io/en/latest/XMLreference.html)
