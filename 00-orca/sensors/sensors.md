# 传感器

**传感器**是机器人感知世界的入口。官方文档「专项功能与示例 → 传感器」下目前只有两部分内容：**OrcaSensorSDK**（把真实传感器的特性做成仿真模型）和 **RGB 鱼眼相机**（一种广角 RGB 相机的配置和调参）。本笔记整理这两部分。

OrcaLab 里的传感器一共分几类，官方文档在这几个页面里没有给出完整的分类。从页面内容能确认的只有下面两类：

| 类别 | 页面里的依据 | 本文章节 |
|---|---|---|
| 相机 | `CameraModel` 有 `Pinhole`（透视投影）和 `Fisheye`（鱼眼投影）两种；输出通道有 RGB、Depth、Normal、ObjectColor 四种 | RGB 鱼眼相机 |
| 接入 OrcaSensorSDK 的传感器模型 | 型号包根据接触、受力、距离等物理量计算读数；已有接触力网格、测距、触面受力网格、多触面响应四类样板 | OrcaSensorSDK |

官方文档目录里还有 OrcaGym 的「传感器」教程和 API 参考，本笔记没有涉及。MuJoCo 自带的 `sensor` 元素见 [sensor.md](../../xml/sensor/sensor.md)。

## OrcaSensorSDK

OrcaSensorSDK 的目标是「让真实传感器的特性进入仿真」。

### 为什么需要它

机器人的控制算法依据的是传感器实际输出的数据。物理引擎能算出接触位置、作用力和距离，但传感器怎样把这些物理量转换成读数，还和它的结构、材料、测量原理和内部处理方式有关。同一次接触，不同型号传感器的空间分辨率、响应速度和噪声特性可能不同。接入具体型号的传感器模型，可以让机器人算法在虚拟环境中得到更接近真实硬件的输入，帮助缩小 Sim-to-Real Gap。

文档举了一个例子：一个 10 kg 的物体静止放在水平面上，完全由平面支撑，总作用力约为 98.1 N。但这个数字说明不了接触发生在哪些位置、两个相邻的接触点能不能分清，也说明不了力变化后读数多久能跟上、持续测量时读数怎样波动、加载和卸载过程不同时读数是否相同。

### 真实传感器怎样变成仿真模型

| 阶段 | 做什么 | 谁负责 |
|---|---|---|
| 建模、标定、验证 | 用真实传感器在不同受力、接触位置和操作过程中的测量结果建立响应模型，再检查模型能不能合理描述产品的实际表现 | 厂商 |
| 接入仿真并生成读数 | 模型接入 OrcaGym 后，平台根据场景中的接触、受力和距离等状态，在每个物理子步调用型号算法，算出传感器读数 | 平台和型号算法 |

真实数据用于建模、标定与验证；仿真运行时由模型生成数据，不需要持续连接真实传感器。

### 已经提供的能力

| 能力 | 内容 |
|---|---|
| 统一的传感器型号包 | 一个型号包可以包含传感器的外形与物理结构、在仿真场景中的安装基准、算法所需的输入和输出数据的含义、描述传感器响应的算法与配置。厂商把它们作为一个整体交付，集成方通过统一入口接入 |
| 从物理输入到读数的计算流程 | 平台按模型声明的需求，采集接触位置、法向力、切向力、接触力网格、测距及仿真时间等信息，在物理子步中交给算法计算。厂商不需要在算法里直接操作物理引擎 |
| 厂商自主扩展与算法交付 | 空间响应、时间响应、噪声和历史状态由厂商在各自的算法里描述。算法可以以动态库的形式交付，不用公开源码 |
| 多实例运行与开发验证 | 同一型号可以用在不同的手指、触面或安装位置，各实例分别保存参数和算法状态。SDK 提供构建工具、接口校验和原生验收示例 |
| 接入样板与完整机器人演示 | 已包含接触力网格、测距、触面受力网格和多触面响应四类样板。配套的五指灵巧手演示展示多个传感器实例在完整机器人场景中的运行 |

这些样板是产品模型开发的起点，具体型号的响应特性仍然由厂商结合真实数据来建模、标定和验证。

### 对谁有用

- **机器人开发者**：可以围绕目标硬件开展开发与验证，在虚拟环境中检查控制策略能不能适应读数的波动和响应变化，并在相同任务条件下比较不同型号的模型。
- **传感器厂商**：可以为硬件产品提供配套的仿真型号包，让客户在部署硬件之前就在虚拟机器人和任务场景中评估产品是否适用。

官方还计划在支持厂商扩展的基础上，逐步建设内置型号库。更多的细节、接入文档与示例见 GitHub 仓库 <https://github.com/openverse-orca/OrcaSensorSDK>，其中输入能力说明在 `docs/capabilities/index.md`，开发验证示例在 `examples/acceptance/README.md`。

## RGB 鱼眼相机

鱼眼相机（`CameraModel=Fisheye`）通过大视场角（默认 180°）的鱼眼镜头模型渲染 RGB 图像，用于需要广视角覆盖的场景。它只支持 **RGB 通道**。

### 和普通 Pinhole 相机的区别

| 项目 | Pinhole | Fisheye |
|---|---|---|
| 投影模型 | 透视投影 | 四种鱼眼投影 |
| 视场角参数 | `VerticalFieldOfViewDeg` | `FisheyeFieldOfViewDeg` |
| 支持通道 | RGB / Depth / Normal / ObjectColor | 仅 RGB |

配套工具是 `camera_stream_viewer.py`（连接相机端口、触发出帧并显示画面的 Viewer）和 `requirements.txt`（Viewer 运行所需的依赖）。这两个文件不随引擎安装包分发，完整源码收录在「Viewer 与源码参考」页，使用前要手动创建。MuJoCo 相机元素的基础见 [camera.md](../../camera/camera.md)。

### 快速上手

**1. 准备环境。** 新建一个 Conda 环境，并确认用的是新环境里的 Python：

```bash
conda create -n orca-camera-viewer python=3.10 -y
conda activate orca-camera-viewer
which python
python --version
```

新建工作目录 `~/orca-camera-viewer`，在里面创建 `requirements.txt` 和 `camera_stream_viewer.py` 两个文件，内容分别从「Viewer 与源码参考」页的两节里完整复制。然后安装并检查依赖：

```bash
python -m pip install -r requirements.txt
python -m pip check
```

`pip check` 应该打印 `No broken requirements found.`。Viewer 和 OrcaGym 生成代码使用一致的 `grpcio==1.66.1` 和 `protobuf==5.27.2`。如果之前装过 `protobuf` 6 或 7，先执行 `python -m pip install --upgrade "grpcio==1.66.1" "protobuf==5.27.2"`，再重新运行 `pip check`。最后运行 `python -c "import av, cv2, grpc, google.protobuf, websockets; print('Viewer dependencies OK')"`，终端打印 `Viewer dependencies OK` 就说明环境装好了。

**2. 在 OrcaLab 里启动相机。**

1. 加载场景并进入运行模式，确认 MuJoCo 模型已经初始化。
2. 选中相机：点左侧面板的**相机**图标打开**相机**面板，场景中的相机按所属 Actor 分组列出，点相机行尾的**在大纲中定位**图标可以跳转选中。也可以不经过这个面板，直接在视口或左侧**大纲**面板里点选相机 Actor。
3. 在右侧**属性**面板的**相机**组件里，把 `CameraModel` 从默认的 `Pinhole (透视投影)` 改成 `Fisheye (鱼眼投影)`。通道只勾选 `ColorCamera`（RGB），`DepthCamera`、`NormalCamera`、`ObjectColorCamera` 保持关闭。
4. 保持默认的 `Width=640`、`Height=480`，把 `ColorPort` 设置为 `7090`（或其他未占用的端口）。
5. 打开推流开关 `IsRecording`（部分版本的面板里显示为 **Streaming Enabled**），然后启动仿真。

**相机**面板里，相机行右侧的灰字是相机来源：`actor` 表示挂在场景 Actor 上的相机，`level` 表示关卡相机。直接点击相机行只会把视口预览切到这个相机，不会打开它的配置。推流打开后，除了推流开关以外的相机属性都会变成只读。所以要**先配置好 `CameraModel`、分辨率和端口，最后再打开推流开关**；需要修改参数时，先关闭推流开关再修改。

**3. 运行 Viewer 并验证画面。** 在已经激活的 Conda 环境里运行，端口要和相机的实际端口一致：

```bash
python camera_stream_viewer.py --host 127.0.0.1 --port 7090 --trigger-update-env \
  --grpc-address 127.0.0.1:50051 --trigger-fps 30 --expect-width 640 --expect-height 480
```

运行后确认以下几点：

- Viewer 显示 `Connected`，没有反复重连。
- 画面是彩色的，而且不是全黑；`sim` 持续递增，`ts` 不为零。
- 图像方向正确，没有左右镜像或上下颠倒。
- 六面拼接处的网格和物体连续，没有黑线、错面、断裂或闪烁。

鱼眼圆外面的黑色是因为 H.264 不含 Alpha，属于正常显示。测试结束后可以用 `conda deactivate` 退出环境。

**4. 在 OrcaGym 中使用。** OrcaGym 26.11.1 及以上版本可以通过环境层接口配置并启动鱼眼相机，这时不需要单独运行 Viewer。参数名和 gRPC 字段一致，下面是官方示例的 `start_streaming` 部分，参数值是推荐配置的基线值：

```python
camera_name = env.get_camera_names()[0]

# 鱼眼相机仅支持 RGB：不要开启 capture_depth / capture_normal / capture_object_color
env.start_streaming(
    camera_name,
    capture_rgb=True,
    color_port=7090,                       # 或其他未占用端口
    width=640,                             # 初次验证用 640×480，正式使用可切换到 1920×1280
    height=480,
    camera_model=2,                        # 1=Pinhole，2=Fisheye
    fisheye_projection_model=1,            # 1=Equidistant，2=EquisolidAngle，3=Stereographic，4=Orthographic
    fisheye_focal_length_mm=5.0,
    fisheye_sensor_width_mm=36.0,
    fisheye_sensor_height_mm=24.0,
    fisheye_use_image_center_as_principal_point=True,
    fisheye_field_of_view_deg=180.0,
    fisheye_max_field_of_view_deg=180.0,
    fisheye_allow_field_of_view_crop=False,
    fisheye_face_size=512,
    near_clip=0.2,
    far_clip=1024.0,
    gamma=1.0,
    use_nvenc=False,                       # 初次验证先排除硬件编码的影响
)
```

使用时要注意：

- `start_streaming` 没有传入 `camera_model` 时默认是 Pinhole，之前切成鱼眼的相机会被切回。使用鱼眼必须**每次**显式传入 `camera_model=2`。
- 没有传入的 `fisheye_*` 参数保留相机当前的属性。
- 相机属性需要变更时，`start_streaming` 会自动先停止 Streaming、设置属性后再重新开启。
- 配置不合法时引擎会拒绝设置，`start_streaming` 抛出 `RuntimeError`。保存视频时 `camera_type` 固定为 `"color"`。
- 示例的后半部分：`env.show_camera(camera_name, camera_type="color")` 是非阻塞预览，需要在开始渲染前调用；主循环里由 `env.render(simulate_index=step_idx)` 驱动出帧，`simulate_index` 必须递增。

### 推荐配置与参数参考

下表的「推荐值」是官方给出的基线，在四种投影模型下都能通过严格校验。相机的出厂默认值是 `Pinhole`、`640×480`、`FisheyeFocalLengthMm=7.5`，基线里的焦距 `5.0` 和分辨率 `1920×1280` 需要手动修改，其余鱼眼参数和默认值相同。初次验证时可以先用 `640×480`，正式使用再切换到 `1920×1280`。

| 参数 | 推荐值 | 作用和约束 |
|---|---|---|
| `CameraModel` | Fisheye | 切换普通透视和鱼眼投影，可选 Pinhole 或 Fisheye |
| `ColorCamera`、`DepthCamera`、`NormalCamera`、`ObjectColorCamera` | true、false、false、false | 鱼眼只支持 RGB：RGB 通道必须为 true，开启 Depth / Normal / ObjectColor 中的任何一个都会被拒绝 |
| `Width` / `Height` | 1920 / 1280 | 改变最终输出的尺寸，不会自动改变 Face Size |
| `FisheyeProjectionModel` | Equidistant（等距投影） | 改变离轴物体的半径和边缘压缩的程度，可选四种模型 |
| `FisheyeFocalLengthMm` | 5.0 mm | 焦距增大时，离轴内容向外移动，画面放大。界面上范围是 `[0.001,1000]`，服务端要求有限且 `>0` |
| `FisheyeSensorWidthMm` / `HeightMm` | 36.0 / 24.0 mm | 宽度增大时 `fx` 减小，画面水平压缩；高度增大时 `fy` 减小，画面垂直压缩。约束和焦距相同 |
| `FisheyeUseImageCenterAsPrincipalPoint` | true | 为 true 时主点取图像中心（`1920×1280` 时是 `(959.5, 639.5)`），忽略手填的主点 X/Y |
| 主点 X/Y | 1100 / 700 | 整个鱼眼圆向右、向下移动。关闭中心主点开关时必须填写有限值 |
| `FisheyeFieldOfViewDeg` | 180° | 增大后扩大外围的可见范围，不缩放原有的方向。严格在 `(0,360)` 之内，并且不超过 `FisheyeMaxFieldOfViewDeg` |
| `FisheyeMaxFieldOfViewDeg` | 180° | 只起约束作用，在合法的前提下单独修改它不会改变图像。严格在 `(0,360)` 之内；Orthographic 时 `<=180` |
| `FisheyeAllowFieldOfViewCrop` | false | 为 false 时鱼眼圆必须完整地落在图像内；为 true 时允许被边界裁切，不会自动缩放 |
| `FisheyeFaceSize` | 512 px | 提高拼接质量就增大它。它只改变六面采样的质量、显存和耗时，不改变最终的分辨率和几何 FOV。范围严格为 `[1,2048]` |
| `NearClipDistance` / `FarClipDistance` | 0.2 / 1024 m | 改变近处和远处的裁剪范围。都不小于 `0.0001`，Near 小于 Far |
| `Gamma` | 1.0 | 作用官方文档没有说明 |
| `ColorPort` | 7090，或其他未占用的端口 | 相机的推流端口 |
| `UseNvEnc` | false | 先排除硬件编码的影响 |

还有一条规则：裁剪距离上，两种相机对「只修改其中一个」的处理不同。Pinhole 出现 Near 大于 Far 时，另一个会自动调整成相同的值，不会被拒绝；Fisheye 必须满足 Far 大于 Near，否则会被拒绝并返回 `[E:FisheyeConfig:InvalidFarClip]`。

调参时每次只调整一个参数；修改前先关闭 Streaming，修改后重新开启。

### 投影模型与进阶调参

四种鱼眼投影模型的区别：

| 模型 | 中文 | 预期效果 |
|---|---|---|
| `Equidistant` | 等距投影 | 角度与半径线性，边缘变形适中 |
| `EquisolidAngle` | 等立体角投影 | 边缘压缩强于等距 |
| `Stereographic` | 立体投影 | 边缘放大最明显 |
| `Orthographic` | 正交投影 | 边缘压缩最明显，最大 FOV 不超过 180° |

同一焦距下，离轴物体到主点的距离从大到小是 `Stereographic > Equidistant > EquisolidAngle > Orthographic`。所以四种模型的结果主要表现为鱼眼圆的大小不同，这是正常现象，不代表投影模型没有生效。

进阶调参的建议：想放大画面、观察细节，增大 `FisheyeFocalLengthMm`；想覆盖更大的视场，增大 `FisheyeFieldOfViewDeg`，不超过 `FisheyeMaxFieldOfViewDeg`；想提高拼接质量，增大 `FisheyeFaceSize`，注意显存和耗时会增加；想调整鱼眼圆的位置，关闭中心主点开关，手动设置主点 X/Y；想让鱼眼圆完整地显示，保持 `FisheyeAllowFieldOfViewCrop=false`，成像圆超出图像边界时，调小 FOV、增大输出分辨率，或者开启 crop 允许裁切；同时调高分辨率和 FaceSize 后显存不足时，先恢复 `640×480 + FaceSize=512`，再一次只提高一个参数。

不合法的配置会被引擎拒绝：

| 配置 | 结果 |
|---|---|
| `FaceSize=1`、`2048` | 接受 |
| `FaceSize=0`、`2049` | 拒绝，`[E:FisheyeConfig:InvalidFaceSize]` |
| FOV 为 `0` 或 `360` | 拒绝，`[E:FisheyeConfig:InvalidFov]` |
| `FOV>MaxFOV` | 拒绝，`[E:FisheyeConfig:FovExceedsMaximum]` |
| Orthographic 且 `MaxFOV>180` | 拒绝，`[E:FisheyeConfig:FovExceedsProjectionLimit]` |
| RGB 为 false | 拒绝，`[E:FisheyeConfig:ColorRequired]` |
| Depth、Normal、ObjectColor 中任何一个为 true | 拒绝，`[E:FisheyeConfig:UnsupportedChannel]` |
| `crop=false` 且成像圆放不下 | 拒绝，`[E:FisheyeConfig:FovDoesNotFitImage]` |
| 鱼眼的 `FarClipDistance` 不大于 `NearClipDistance` | 拒绝，`[E:FisheyeConfig:InvalidFarClip]` |
| `NearClipDistance` 或 `FarClipDistance` 小于 `0.0001` | 拒绝 |

通过 gRPC 设置属性时：Streaming 开启期间设置属性会整批被拒绝；鱼眼配置的校验在写入之前完成，校验失败时同样一个字段都不写入。例外是因为裁剪距离小于 `0.0001` 而失败时，同一批里排在它前面的字段（传感器开关、编码器、分辨率、`VerticalFieldOfViewDeg`）可能已经写入，这时要再次读取属性，确认实际生效的配置。

### 常见问题排查

| 现象 | 优先检查 |
|---|---|
| Viewer 连接被拒绝 | Streaming 是否开启、`ColorCamera` 是否勾选、实际的 `ColorPort`、端口是否被占用、有没有鱼眼配置的错误码 |
| 已经连接但没有画面 | 是否有客户端在持续调用 `UpdateLocalEnv`（Viewer 用 `--trigger-update-env` 触发） |
| 缺少 `grpcio` | 必须把它安装到运行 Viewer 的同一个 Python 环境里 |
| `protobuf` 版本冲突 | 安装 `grpcio==1.66.1 protobuf==5.27.2`，然后执行 `python -m pip check` |
| 鱼眼圆外面是黑色 | H.264 不含 Alpha，属于正常显示；用 PNG 验证 Alpha |
| 启动失败后面板仍然是只读 | 这是官方说明的既有行为；关闭 `IsRecording`，必要时退出运行模式后恢复 |
| 调高分辨率或 FaceSize 后显存不足 | 恢复 `640×480 + FaceSize=512`，再一次只提高一个参数 |

### Viewer 的命令行参数

| 参数 | 默认值 | 说明 |
|---|---|---|
| `--host` | `127.0.0.1` | Viewer 连接的主机地址 |
| `--port` | `7070` | 相机实际的 `ColorPort` |
| `--url` | 无 | 完整的 WebSocket 地址，传入时覆盖 `--host` 和 `--port` |
| `--trigger-update-env` | 关闭 | 触发 `UpdateLocalEnv` 出帧 |
| `--grpc-address` | `127.0.0.1:50051` | gRPC 服务地址，供 `--trigger-update-env` 使用 |
| `--trigger-fps` | `30` | 触发频率，不作为实际 FPS 的下限 |
| `--expect-width` / `--expect-height` | `0` | 期望输出的宽度和高度，`0` 表示不检查 |

其余参数（触发频率、窗口标题、窗口宽度、是否叠加信息、重连方式、帧数和时长限制等）见官方的「Viewer 与源码参考」页。在窗口内按 `q` 或 `Esc` 可以关闭 Viewer。`--orcagym-root` 参数已经不再需要，传入时会被忽略。

## 参考

- [OrcaSensorSDK 说明](https://docs.orca3d.cn/#/OrcaLab/专项功能与示例/传感器/OrcaSensorSDK说明.md)
- [RGB 鱼眼相机使用手册](https://docs.orca3d.cn/#/OrcaLab/专项功能与示例/传感器/RGB鱼眼相机使用手册.md)
- [快速上手](https://docs.orca3d.cn/#/OrcaLab/专项功能与示例/传感器/RGB鱼眼相机使用手册/快速上手.md)
- [推荐配置与参数参考](https://docs.orca3d.cn/#/OrcaLab/专项功能与示例/传感器/RGB鱼眼相机使用手册/推荐配置与参数参考.md)
- [投影模型与进阶调参](https://docs.orca3d.cn/#/OrcaLab/专项功能与示例/传感器/RGB鱼眼相机使用手册/投影模型与进阶调参.md)
- [常见问题排查](https://docs.orca3d.cn/#/OrcaLab/专项功能与示例/传感器/RGB鱼眼相机使用手册/常见问题排查.md)
- [Viewer 与源码参考](https://docs.orca3d.cn/#/OrcaLab/专项功能与示例/传感器/RGB鱼眼相机使用手册/Viewer与源码参考.md)
- [GitHub：OrcaSensorSDK](https://github.com/openverse-orca/OrcaSensorSDK)
