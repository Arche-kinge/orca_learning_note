# camera

**相机**（camera）决定从哪里、以什么视角看场景。在 OrcaLab 里有两个用途：一是 3D 视口的观察视角，二是挂在机器人或物体上的**视觉传感器**，为训练和数据采集提供图像。

## MuJoCo 的 camera 元素

```xml
<worldbody>
  <camera name="front" pos="1.5 0 1.0" xyaxes="0 1 0 -0.5 0 1"
          fovy="45" mode="targetbody" target="torso"/>
</worldbody>
```

### 属性

| 属性 | 类型 / 默认值 | 说明 |
|---|---|---|
| `name` | string | 相机名称 |
| `class` | string | 默认值类 |
| `mode` | `[fixed, track, trackcom, targetbody, targetbodycom]`，`fixed` | 跟随方式，见下表 |
| `target` | string | 跟随的目标 body 名称 |
| `projection` | `[perspective, orthographic, fisheye]`，`perspective` | 投影方式：透视 / 正交 / 鱼眼；`fisheye` 较新，MuJoCo 3.12.0 还不支持 |
| `fovy` | real，`45` | 垂直视场角，单位是度 |
| `resolution` | int(2)，`1 1` | 输出图像分辨率，相对于全局分辨率 |
| `output` | `[rgb, depth, distance, normal, segmentation]`，`rgb` | 输出通道：彩色 / 深度 / 距离 / 法线 / 分割 |
| `sensorsize` / `focal` / `focalpixel` / `principal` / `principalpixel` | real(2) | 相机内参，标定真实相机时用 |
| `distortion` | real(n) | 镜头畸变系数；较新，MuJoCo 3.12.0 还不支持 |
| `ipd` | real，`0.068` | 双眼间距，立体相机用 |
| `pos` | real(3)，`0 0 0` | 相机位置，在所属 body 坐标系中 |
| `quat` / `axisangle` / `xyaxes` / `zaxis` / `euler` | — | 相机朝向，五选一 |
| `user` | real(n) | 自定义参数 |

### mode 的五种取值

| 取值 | 位置 | 朝向 |
|---|---|---|
| `fixed` | 固定 | 固定 |
| `track` | 跟随 `target` 的位置 | 固定 |
| `trackcom` | 跟随 `target` 的质心 | 固定 |
| `targetbody` | 固定 | 始终朝向 `target` |
| `targetbodycom` | 固定 | 始终朝向 `target` 的质心 |

### output 的取值

| 取值 | 内容 |
|---|---|
| `rgb` | 彩色图像 |
| `depth` | 深度图 |
| `distance` | 到相机的距离 |
| `normal` | 表面法线 |
| `segmentation` | 物体分割掩码，用于区分不同物体 |

## 在 OrcaLab 里相机的用途

- **视口相机**：你在界面里旋转、缩放看到的那只相机，不参与仿真。
- **传感器相机**：挂在机器人头部、手爪上的相机，输出图像作为观测（observation），是视觉策略和模仿学习的数据来源。
- **数据采集**：录视频、保存 RGB-D 图像时用到的就是相机输出。

## 常见参数怎么调

- 想让机器人「看见」目标：把相机挂在机器人 body 上，`mode="fixed"`，用 `pos` 和 `quat` 摆好位置和朝向。
- 想始终盯着某个物体：`mode="targetbody"`，`target="物体名"`。
- 想拍广角：调大 `fovy`，例如 `fovy="90"`；想拍特写就调小。
- 想要深度信息：把 `output` 设为 `depth` 或 `distance`。

## 参考

- [MuJoCo XML Reference: camera](https://mujoco.readthedocs.io/en/latest/XMLreference.html#body-camera)
