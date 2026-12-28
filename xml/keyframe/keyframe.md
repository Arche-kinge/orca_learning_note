# keyframe

`<keyframe>` 是 MJCF 里的**关键帧**：保存一组完整的仿真状态，以后可以一键回到这个状态。它本身不参与仿真，只是一个状态存档。相关的 `<custom>` 和 `<extension>` 也放在这里讲。

## 用途

- 把机器人摆成一个特定的初始姿势，每次实验都从这里开始。
- 保存一个有意思的中间状态，方便反复查看。
- 在调试时快速跳到某个状态。

## key 的属性

`<keyframe>` 下面可以有一个或多个 `<key>`，每个 `<key>` 是一个存档点：

| 属性 | 含义 |
|---|---|
| `name` | 名称 |
| `time` | 存档时的时间 |
| `qpos` | 所有关节的位置 |
| `qvel` | 所有关节的速度 |
| `act` | 执行器内部激活状态 |
| `mpos` | 可动 body 的位置 |
| `ctrl` | 所有执行器的控制量 |

## 例子

```xml
<keyframe>
  <key name="home" qpos="0 0 0 0 0 0 0 0.5 -0.5 0.3" ctrl="0 0 0"/>
</keyframe>
```

在代码里使用关键帧：

```python
mujoco.mj_resetDataKeyframe(model, data, key_id=0)   # 回到第一个关键帧
```

也可以在 MuJoCo 的可视化器里切换关键帧。

## custom

`<custom>` 保存用户自己的数据，供代码读取，MuJoCo 本身不使用：

```xml
<custom>
  <numeric name="gain" data="1.5 2.0"/>
  <text name="note" data="example"/>
  <tuple name="pair" spec="1 : 2"/>
</custom>
```

| 子元素 | 含义 |
|---|---|
| `<numeric>` | 一组实数 |
| `<text>` | 一段文字 |
| `<tuple>` | 一组命名值 |

## extension

`<extension>` 用来说明模型使用了哪些插件，例如柔性体、执行器或传感器的插件。插件的具体用法见官方文档。

## 参考

- [MuJoCo XML Reference: keyframe / custom / extension](https://mujoco.readthedocs.io/en/latest/XMLreference.html)
