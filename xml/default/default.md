# default

`<default>` 是 MJCF 里的**默认值区**：把一组元素共有的属性写一次，后面所有同类元素自动继承，不用每个都重复写。

## 基本用法

```xml
<default>
  <geom friction="0.8 0.01 0.001" solref="0.01 1"/>
  <joint damping="0.5" armature="0.01"/>
  <site rgba="1 0 0 1"/>
</default>

<worldbody>
  <body name="a">
    <!-- 下面这个 geom 自动得到 friction="0.8 0.01 0.001" -->
    <geom type="box" size="0.1 0.1 0.1"/>
  </body>
</worldbody>
```

规则：模型只能有一个最外层的 `<default>`，它不能有 `class` 属性。

## 默认值类

在 `<default>` 里再嵌套 `<default class="类名">`，就定义了一个**默认值类**。元素通过 `class="类名"` 来选用它。

```xml
<default>
  <default class="big">
    <geom type="box" size="0.2 0.2 0.2" rgba="1 0 0 1"/>
  </default>
  <default class="small">
    <geom type="box" size="0.05 0.05 0.05" rgba="0 0 1 1"/>
  </default>
</default>

<worldbody>
  <geom class="big" pos="0 0 0.2"/>
  <geom class="small" pos="0.5 0 0.05"/>
</worldbody>
```

## 类的继承

类可以嵌套，子类会继承父类的全部默认值，再覆盖自己写过的属性：

```xml
<default>
  <geom friction="0.5 0.005 0.0001"/>          <!-- 所有 geom 的默认值 -->
  <default class="metal">
    <geom rgba="0.7 0.7 0.7 1"/>               <!-- metal 类：继承 friction，加上颜色 -->
    <default class="heavy">
      <geom density="8000"/>                   <!-- heavy 类：继承 friction 和颜色，加上密度 -->
    </default>
  </default>
</default>
```

## 取值的优先级

一个元素的某个属性，按下面的顺序确定取值，找到就停止：

1. 元素自己写的属性。
2. 它的 `class` 指定的默认值类，以及这个类的所有上级类。
3. 没写 `class` 时，使用所在 body 的 `childclass` 指定的类。
4. 最外层 `<default>` 里的默认值。
5. MJCF 的内置默认值。

## childclass

`childclass` 写在 `body` 或 `default` 上，表示这个分支下所有没有指定 `class` 的元素都使用这个类：

```xml
<default>
  <default class="visual">
    <geom contype="0" conaffinity="0" group="2"/>
  </default>
</default>

<worldbody>
  <body name="robot" childclass="visual">
    <geom type="box" size="0.1 0.1 0.1"/>   <!-- 自动使用 visual 类：不参与碰撞 -->
  </body>
</worldbody>
```

## 哪些元素可以写在 default 里

几乎所有模型元素都可以，包括 `geom`、`site`、`joint`、`mesh`、`material`、`texture`、`motor`、`position`、`general`、`pair`、`equality` 等。编译器会检查合法性：在 `default` 里写了某个类型的元素，模型里却没有这种元素，会报错。

## 什么时候用

- 机器人模型里几十个关节的 `damping`、`armature` 都一样时。
- 一批物体要共用同一个材质或同一组摩擦参数时。
- 想通过改一处来调整整类物体时。

## 参考

- [MuJoCo XML Reference: default](https://mujoco.readthedocs.io/en/latest/XMLreference.html)
