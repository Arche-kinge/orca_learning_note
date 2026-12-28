# actuator

`<actuator>` 是 MJCF 里的**执行器**：给关节或肌腱施加力或力矩，让物体动起来。控制器或强化学习策略输出的「动作」，最终就是写进执行器的控制量 `ctrl`。

## 执行器要指明驱动谁

每个执行器都要用下面的属性之一指明驱动的对象：

| 属性 | 驱动对象 |
|---|---|
| `joint` | 关节 |
| `jointinparent` | 关节，但参考父 body 的坐标 |
| `slidejoint` | 滑动关节 |
| `hingejoint` | 铰链关节 |
| `tendon` | 肌腱 |
| `site` | site，用于滑块曲柄机构 |
| `body` | body，用于施加直接的作用力 |

## 公共属性

| 属性 | 含义 |
|---|---|
| `name`、`class` | 名称、默认值类 |
| `group` | 执行器分组 |
| `ctrllimited`、`ctrlrange` | 是否限制控制量，以及控制量的范围 |
| `forcelimited`、`forcerange` | 是否限制输出力，以及输出力的范围 |
| `gear` | 传动比：控制量乘以它，才是作用到关节上的力或力矩 |
| `armature` | 转子惯量，加到被驱动关节的惯量上，让仿真更稳定 |
| `delay` | 延时：控制量经过几个时间步之后才生效（较新） |

## 各种子元素

| 子元素 | 作用 | 特有的关键属性 |
|---|---|---|
| `<general>` | 通用执行器，可以表达下面所有类型 | `dyntype`、`gaintype`、`biastype`、`gainprm`、`biasprm`、`dynprm` |
| `<motor>` | 直接输出力或力矩，控制量就是力的大小 | `gear` |
| `<position>` | 位置伺服：把关节拉到目标角度 | `kp`、`kv` |
| `<velocity>` | 速度伺服：让关节保持目标速度 | `kv` |
| `<intvelocity>` | 带积分环节的速度伺服 | `kv` |
| `<damper>` | 阻尼器：只提供和速度相反的阻力 | `kv` |
| `<cylinder>` | 气缸模型 | `area`、`timeconst` |
| `<muscle>` | 肌肉模型 | `force`、`scale`、`range` |
| `<adhesion>` | 附着执行器 | `gain` |
| `<pid>` | PID 控制器（较新） | `kp`、`ki`、`kd` |
| `<orientation>` | 朝向控制执行器（较新） | 见官方文档 |
| `<dcmotor>` | 直流电机模型（较新） | 见官方文档 |
| `<plugin>` | 插件提供的执行器（较新） | 见官方文档 |

## 三种最常用的执行器

| 执行器 | 输出力的近似公式 | 控制量的含义 |
|---|---|---|
| `motor` | `力 = gear × ctrl` | 力或力矩 |
| `position` | `力 = kp × (ctrl − 关节角度) − kv × 关节速度` | 目标角度 |
| `velocity` | `力 = kv × (ctrl − 关节速度)` | 目标速度 |

## 例子

```xml
<actuator>
  <!-- 力矩控制：控制量乘以 30 就是作用在髋关节上的力矩 -->
  <motor name="hip_torque" joint="left_hip" gear="30"/>
  <!-- 位置控制：把膝关节拉到 ctrl 指定的角度 -->
  <position name="knee_pos" joint="left_knee" kp="200" kv="10" ctrlrange="-1.5 1.5"/>
  <!-- 速度控制：让轮子保持 ctrl 指定的角速度 -->
  <velocity name="wheel_vel" joint="wheel" kv="20"/>
</actuator>
```

在代码里控制执行器：

```python
data.ctrl[1] = 0.8   # 把第二个执行器（knee_pos）的目标角度设为 0.8 弧度
mujoco.mj_step(model, data)
```

控制量在 `data.ctrl` 里的顺序，和执行器在 XML 里的书写顺序一致。

## 在强化学习里

- `motor` 的动作空间是力矩，训练出来的是力矩控制策略。
- `position` 的动作空间是目标角度，训练出来的是位置控制策略，通常更容易学。
- `gear`、`kp`、`kv` 的取值会明显影响策略好不好训练。

## 参考

- [MuJoCo XML Reference: actuator](https://mujoco.readthedocs.io/en/latest/XMLreference.html)
