# OrcaGym 教程地图

这篇笔记把 OrcaGym 中文文档 `tutorial/` 目录下的教程整理成一张表，说明每篇教什么、用到哪些关键的函数或类，方便按需查找。内容的依据是本机文档，没有补充文档之外的内容。

相关的笔记：[orcagym.md](orcagym.md) 介绍场景接口和仿真环境接口的参数与用法，[core-concepts.md](core-concepts.md) 介绍架构、数据流和三个核心对象。

## 教程一览表

下表的路径都相对于 `/home/user/OrcaGym/docs/zh/tutorial/`。「关键函数或类」只列出文档里出现的名称，含义可以对照「这篇教什么」一栏和文末的重点介绍。

| 分类 | 教程名 | 本机文档路径 | 这篇教什么 | 关键函数或类 |
|---|---|---|---|---|
| 新手入门 | Hello World — 跑通第一个仿真 | `beginners/hello-world.md` | 用离线模式写一个最简环境：继承 `OrcaGymEulerEnv`，实现三个抽象方法，再用随机动作跑 200 步。文中还比较了离线模式和在线模式。 | `OrcaGymEulerEnv`、`do_simulation`、`step`、`reset_model`、`_get_obs`、`skip_grpc_load`、`model_xml_path`、`spaces.Box` |
| 新手入门 | 场景搭建 — 往场景里放东西 | `beginners/scene-setup.md` | 用 `OrcaGymScene` 搭建场景：添加 Actor、设置灯光和材质，再发布到仿真服务器。文中说明了 `publish_scene` 会清空已有实体，`append_scene` 只做追加，以及怎样获取资产。 | `OrcaGymScene`、`Actor`、`LightInfo`、`MaterialInfo`、`publish_scene`、`append_scene`、`set_light_info`、`set_material_info` |
| 新手入门 | MuJoCo 后端 | `beginners/mujoco-backend.md` | 介绍 MuJoCo 后端的日常用法：模型在环境初始化时自动加载（分离线、在线两种模式），怎样步进仿真，怎样通过 `env.sim_config` 配置求解器，以及物理步长、`frame_skip` 和控制频率的关系。 | `do_simulation`、`set_ctrl`、`mj_step`、`mj_forward`、`sim_config`、`load_from_dict`、`to_dict`、`init_qpos`、`init_qvel`、`query_contact_simple` |
| 新手入门 | 第一个环境 — 写自己的环境类 | `beginners/your-first-env.md` | 以单铰链倒立摆为例，带你写一个完整的自定义环境类：读懂场景 XML，实现 `__init__`、`step`、`reset_model`、`_get_obs`，并了解环境从创建到关闭的生命周期和常见错误。 | `OrcaGymEulerEnv`、`do_simulation`、`reset_model`、`init_qpos`、`init_qvel`、`np_random`、`initialize_simulation`、`set_joint_qpos`、`mj_forward` |
| 新手入门 | 状态管理 | `beginners/state-management.md` | 讲解 `qpos`、`qvel`、`qacc` 的数据布局，怎样读取全局状态和指定关节的状态，怎样全量写入状态，以及修改状态后的同步规则。 | `query_joint_qpos`、`query_joint_qvel`、`query_joint_qacc`、`jnt_qposadr`、`jnt_dofadr`、`set_joint_qpos`、`set_joint_qvel`、`mj_forward`、`_sync_view`、`get_body_xpos_xmat_xquat`、`query_sensor_data` |
| 新手入门 | 读取状态 — 关节、body、传感器 | `beginners/state-queries.md` | 介绍按名称查询状态的 API，不需要记 id：查关节的位置和速度、body 和 site 的位姿与速度、传感器数据、执行器力矩。文中还说明查询前要先 `mj_forward()` 或先步进。 | `query_joint_qpos`、`query_joint_qvel`、`get_body_xpos_xmat_xquat`、`query_site_pos_and_mat`、`query_site_xvalp_xvalr`、`query_sensor_data`、`query_actuator_torques`、`jnt_qposadr`、`jnt_dofadr`、`get_joint_byname` |
| 新手入门 | 让机器人动起来 — 控制单个关节 | `beginners/move-a-joint.md` | 以单铰链摆为例讲解 `qpos`、`qvel` 和四种关节类型的数据布局，演示三种操作：用力矩驱动关节（经过物理）、按名称设置关节位置（不经过物理，适合重置）、按名称查询 body 和 site 的位姿。 | `do_simulation`、`get_actuator_ctrlrange`、`actuator_name2id`、`jnt_qposadr`、`set_joint_qpos`、`mj_forward`、`query_joint_qpos`、`query_joint_qvel`、`get_body_xpos_xmat_xquat`、`query_site_pos_and_mat` |
| 新手入门 | 相机与视觉 — 获取 RGB-D 图像 | `beginners/camera-and-vision.md` | 讲解在线模式下怎样获取相机画面：枚举相机、启动 RGB 或深度串流、在循环里驱动渲染、把一段区间保存为 MP4、实时预览，以及怎样把图像加入环境的观测。 | `get_camera_names`、`start_streaming`、`render`、`save_streaming`、`show_camera`、`get_recorder_manager`、`get_last_decoded_frame`、`set_render_fps` |
| 新手入门 | 简单控制器 — PD 控制 | `beginners/simple-controller.md` | 从公式讲起，带你从零实现一个多关节 PD 控制器，再以 G1 人形机器人的行走控制为例，介绍每个关节独立的增益、力矩限位和「每个物理步重算力矩」的闭环写法，最后给出参数调优的方法。 | `SimplePDController`、`compute`、`compute_tau`、`do_simulation`、`_pd_controller`、`joint_id2name`、`get_joint_byname`、`spaces.Box`、`spaces.Dict` |
| 新手入门 | 观测与动作 — 设计观测空间和动作空间 | `beginners/observation-action.md` | 讲解怎样为环境设计观测和动作：观测的设计原则和三种由简到繁的写法，力矩控制、位置控制、增量控制三种动作设计的对比，最后给出一个机械臂到达任务的完整环境。 | `_get_obs`、`query_site_pos_and_mat`、`query_site_xvalp_xvalr`、`query_site_pos_and_quat_B`、`get_actuator_ctrlrange`、`spaces.Dict`、`spaces.Box`、`do_simulation` |
| 新手入门 | 搭建一个任务 — 组合所有知识 | `beginners/build-a-task.md` | 新手教程的收官篇：不使用 RL，用手写的控制逻辑搭建「机械臂末端到达随机目标点」的完整任务。文中把按名称查询状态、PD 控制器、奖励函数、用 `gym.register` 注册环境组合在一个环境类里。 | `OrcaGymEulerEnv`、`ReachTargetTask`、`PDController`、`query_joint_qpos`、`query_joint_qvel`、`query_site_pos_and_mat`、`do_simulation`、`gym.register`、`gym.make` |
| 新手入门 | PPO 训练 — 用强化学习训练倒立摆 | `beginners/ppo-training.md` | 用 Stable Baselines3 的 PPO 训练一个单铰链倒立摆保持直立：先写一个离线模式的训练环境，再给出训练脚本、训练日志的解读、观测编码等技巧和常见问题。 | `OrcaGymEulerEnv`、`SimpleEulerEnv`、`do_simulation`、`reset_model`、`skip_grpc_load`、`PPO`、`Monitor`、`model.learn`、`PPO.load`、`model.predict` |
| 新手入门 | 完整任务 — 从零构建一个 RL 任务 | `beginners/complete-task.md` | 同样是「机械臂末端到达随机目标点」任务，但面向强化学习：讲解任务描述和「密集奖励 + 成功奖励 + 动作惩罚」的奖励设计，给出注册为 `ReachTarget-v0` 的环境、交互测试、与 Stable-Baselines3 集成训练的代码和奖励调优方法。 | `OrcaGymEulerEnv`、`ReachTargetEnv`、`PDController`、`query_site_pos_and_mat`、`do_simulation`、`gym.register`、`PPO`、`MultiInputPolicy`、`EvalCallback` |
| 物理仿真 | 接触与力 | `physics/contacts-forces.md` | 以 G1 站立为例，讲解接触和力的查询与设置：查接触对和接触力、读 body 的外部约束力、给 body 施加和清除外力、设置摩擦系数、判断两个 body 是否碰撞，以及把接触力写进奖励函数。 | `query_contact_simple`、`query_contact_force`、`get_cfrc_ext`、`apply_body_force`、`clear_body_force`、`clear_all_forces`、`set_geom_friction`、`get_geom_body_id` |
| 物理仿真 | 外力应用、状态写入与 IK — 控制仿真状态 | `physics/force-apply.md` | 用一个 G1 的完整示例讲解四件事：对 body 施加外力并清除、用 mocap 加 WELD 等式约束拖拽物体、按「复制、修改、写入、forward」的规则写入状态、用雅可比矩阵做阻尼最小二乘逆运动学。 | `apply_body_force`、`clear_body_force`、`set_mocap_pos_and_quat`、`equality_update`、`set_joint_qpos`、`mj_forward`、`mj_jacBody`、`mj_jacSite`、`jnt_dofadr`、`jnt_qposadr` |
| 物理仿真 | 等式约束 | `physics/equality-constraints.md` | 讲解用 mocap body 加等式约束实现「抓取、移动、释放」物体：先用 `equality_find_slot_by_body` 找到约束槽位并保存原始约束，再用 `equality_update` 写入 WELD 约束，移动 mocap 带动物体，最后恢复原始约束。文末还说明怎样查看、修改和停用约束。 | `equality_find_slot_by_body`、`equality_constraint`、`equality_update`、`set_mocap_pos_and_quat`、`get_body_xpos_xmat_xquat`、`get_eq_list`、`mjEQ_WELD`、`mjEQ_CONNECT`、`mjEQ_JOINT` |
| 物理仿真 | 软体与柔性体 | `physics/soft-bodies.md` | 介绍 MuJoCo Flex 柔性体的支持：通过 `env.model.model_info` 查询柔性体的数量、顶点和名称，在 Euler 路径下用等式约束原语锚定柔性体所属的 body。文中说明该功能目前是实验性的。 | `model_info`、`nflex`、`nflexvert`、`flex_names`、`equality_find_slot_by_body`、`equality_update`、`set_mocap_pos_and_quat`、`mjEQ_WELD` |
| 机器人控制 | 状态查询 API — 读取关节、Body、传感器 | `robot_control/state-queries-api.md` | 系统罗列 `OrcaGymEulerEnv` 的公共查询方法，它们全部按名称访问，不需要记 id。用一个离线可运行的示例依次演示关节、body 位姿、传感器、执行器力矩、接触、质量、基座坐标系变换和 site 的查询。 | `query_joint_qpos`、`query_joint_qvel`、`query_joint_qacc`、`jnt_qposadr`、`jnt_dofadr`、`get_body_xpos_xmat_xquat`、`get_body_xpos_xmat_xquat_xvel`、`query_site_pos_and_mat`、`query_site_xvalp_xvalr`、`query_sensor_data`、`query_actuator_torques`、`query_contact_simple`、`query_contact_force`、`body_subtree_mass`、`query_position_body_B` |
| 机器人控制 | 动作空间 | `robot_control/action-space.md` | 讲解动作空间：怎样从执行器控制范围生成动作空间或手动定义，位置、速度、力矩、增量四种动作类型的适用场景，怎样查看每个执行器的信息，以及把 `[-1, 1]` 的动作缩放到执行器实际范围。 | `generate_action_space`、`get_actuator_ctrlrange`、`get_actuator_dict`、`spaces.Box`、`do_simulation`、`scale_action` |
| 机器人控制 | 观测空间 | `robot_control/observation-space.md` | 讲解怎样在 `_get_obs` 里构建观测：由关节状态扩展到传感器和末端位姿，再到多模态的字典观测；怎样推断观测空间、做观测归一化，以及构建观测的几条最佳实践。 | `_get_obs`、`query_sensor_data`、`get_body_xpos_xmat_xquat`、`generate_observation_space`、`spaces.Box`、`spaces.Dict`、`start_streaming`、`get_recorder_manager` |
| 机器人控制 | 关节控制 | `robot_control/joint-control.md` | 介绍最底层的关节控制：`set_ctrl` 加 `mj_step` 的手动写法、推荐的 `do_simulation` 写法、按全量数组设置关节位置和速度、用 `JointController` 做逐关节的 PD 控制，以及低通滤波和关节限位检查。 | `set_ctrl`、`mj_step`、`do_simulation`、`set_joint_qpos`、`set_joint_qvel`、`jnt_qposadr`、`jnt_dofadr`、`actuator_name2id`、`JointController`、`compute_torque`、`LowPassFilter`、`get_joint_byname` |
| 机器人控制 | 逆运动学（IK） | `robot_control/inverse-kinematics.md` | 解释逆运动学要解决的问题（冗余、奇点、关节限位），并以「让 G1 左脚抬高约 10 厘米」为例，给出阻尼最小二乘 IK 的完整函数，包括预设微蹲姿态的两阶段策略和每次迭代后按关节限位截断。 | `damped_least_squares_ik`、`mj_jacBody`、`jnt_dofadr`、`jnt_qposadr`、`get_joint_dict`、`set_joint_qpos`、`mj_forward`、`get_body_xpos_xmat_xquat` |
| 机器人控制 | Mocap 控制 | `robot_control/mocap-control.md` | 介绍 mocap body：可以直接设置位姿、不受动力学影响的特殊 body。讲解怎样读写它的位姿，怎样配合等式约束原语完成锚定、移动、释放物体，以及让锚点跟随一条轨迹。 | `set_mocap_pos_and_quat`、`mocap_pos`、`mocap_quat`、`mj_forward`、`equality_find_slot_by_body`、`equality_constraint`、`equality_update`、`get_body_xpos_xmat_xquat`、`body_name2id`、`mjEQ_WELD` |
| 场景 | 场景加载 | `scene/scene-loading.md` | 说明从 XML 创建 MuJoCo 模型的五步流程，以及模型引用的 mesh 和 hfield 文件怎样通过 gRPC 下载并缓存到 `~/.orcagym/tmp/`。还介绍了 `OrcaGymScene` 的两个小工具（获取运行数据、显示 UI 文本）和封装运行时操作的 `OrcaGymSceneRuntime`。 | `OrcaGymScene`、`get_rundata`、`set_ui_text`、`close`、`OrcaGymSceneRuntime` |
| 场景 | 物体操作 | `scene/actor-manipulation.md` | 说明操作场景物体的「mocap 锚点加等式约束」机制：用代码操作时要用等式约束原语编排；在 OrcaStudio UI 中拖拽物体时，怎样通过 `env.studio_bridge()` 查询拖拽状态；以及查询 geom 的包围盒。 | `set_mocap_pos_and_quat`、`equality_find_slot_by_body`、`equality_constraint`、`equality_update`、`studio_bridge`、`get_body_manipulation_anchored`、`get_body_manipulation_movement`、`get_goal_bounding_box` |
| 场景 | 地形生成 | `scene/terrain-generation.md` | 简要介绍地形生成工具：导入方式，平面、斜坡、阶梯、崎岖、障碍物五种地形类型，以及生成的地形以 height field（hfield）形式嵌入 MuJoCo 场景的四个步骤。 | `terrain_generater`（模块）、`height_map_generater`（模块） |
| 感知 | 传感器系统 | `sensing/sensors.md` | 介绍 MuJoCo 传感器的查询：用 `env.model.gen_sensor_dict()` 查看所有传感器的类型、维度和地址，用 `env.query_sensor_data` 按名称读取数据，并说明 `sensordata` 数组的布局、IMU 和力/扭矩等常用传感器的读法、数据更新时机和噪声设置。 | `gen_sensor_dict`、`query_sensor_data`、`do_simulation`、`mj_step`、`mj_forward`、`_sync_view` |
| 感知 | 接触感知 | `sensing/contact-sensing.md` | 把接触力当作机器人的「触觉」：先获取所有活跃接触，按 body 筛选出关心的接触，再查询接触力。文中给出抓取检测、简单的力控、接触信息汇总和站立检测四个示例函数。 | `query_contact_simple`、`query_contact_force`、`body_name2id`、`get_geom_body_id`、`is_grasped`、`force_control`、`contact_summary`、`is_standing` |
| 工具 | 地形工具 | `tools/terrain-tools.md` | 介绍两个地形工具：`terrain_generater` 生成由 geom 体素组成的随机地形并输出 MuJoCo XML，文中给出 `generate_geom_terrain` 的参数和命令行用法；`height_map_generater` 通过物理碰撞检测生成当前场景的高程图。 | `terrain_generater`、`generate_geom_terrain`、`height_map_generater`、`HeightMapGenerater` |
| 工具 | 输入设备 | `tools/input-devices.md` | 简要介绍遥操作可用的输入设备（Xbox 手柄、Pico VR 手柄、键盘、手势追踪）及其安装方式，并用一行流程图说明输入设备怎样变成 `ctrl` 值传给 `env.step()`。 | `xbox_joystick`（模块）、`pico_joytsick`（模块）、`keyboard`（模块）、`hand_joytstick`（模块）、`override_ctrls` |
| 工具 | RLlib 适配器 | `tools/rllib-adapter.md` | 简要说明怎样把 OrcaGym 环境接入 RLlib 做分布式强化学习训练：相关模块的导入方式，以及在 RLlib 配置里通过 `env` 和 `env_config` 指定环境及其参数。 | `appo_catalog`、`metrics_callback`、`env_config` |
| 工具 | Robomimic 适配器 | `tools/robomimic-adapter.md` | 简要说明怎样接入 Robomimic 做模仿学习：继承 `RobomimicEnv` 创建兼容的环境，用 `dataset_util` 处理 HDF5 数据集，以及自定义任务类。 | `RobomimicEnv`、`robomimic_env`、`dataset_util` |
| 工具 | Robosuite 适配器 | `tools/robosuite-adapter.md` | 介绍 Robosuite 适配器的目录结构（控制器、输入设备和工具函数）和导入方式，并说明 Robosuite、Robomimic 与 OrcaGym 三者的分工。 | `macros`（模块）、`control_utils`（模块）、`robot_utils`（模块） |

各分类另有一篇目录页，列出该分类下的教程链接：`beginners/index.md`、`physics/index.md`、`robot_control/index.md`、`scene/index.md`、`sensing/index.md`、`tools/index.md`。

## 三篇重点教程的 API 用法

### 读取状态

对应 `beginners/state-queries.md`。这篇教程里的查询方法都是 `env` 上的方法，按名称访问，不需要记 id。调用时传入名称列表，返回以名称为 key 的字典：

| 查询对象 | 方法 | 返回 |
|---|---|---|
| 关节位置 | `query_joint_qpos(names)` | `dict[str, array]` |
| 关节速度 | `query_joint_qvel(names)` | `dict[str, array]` |
| Body 位姿 | `get_body_xpos_xmat_xquat(names)` | `dict[str, dict]` |
| Body 位置（单个） | `env.data.body_xpos(name)` | `(3,)` |
| Site 位姿 | `query_site_pos_and_mat(names)` | `dict[str, dict]` |
| Site 速度 | `query_site_xvalp_xvalr(names)` | `tuple[dict, dict]` |
| 传感器 | `query_sensor_data(names)` | `dict[str, array]` |
| 执行器力矩 | `query_actuator_torques(names)` | `dict[str, array]` |

文档给出的返回值示例：

```python
qpos = env.query_joint_qpos(["robot_0_joint1", "robot_0_joint2"])
# → {"robot_0_joint1": array([0.52]), "robot_0_joint2": array([-0.31])}

body_dict = env.get_body_xpos_xmat_xquat(["base_link", "ee_link"])
# 每个 body 对应一个字典，包含 xpos、xmat、xquat 三个键

lin_vel, ang_vel = env.query_site_xvalp_xvalr(["robot_0_end_effector"])
# 返回两个字典，分别是线速度和角速度
```

配套的辅助 API 有三个：`env.model.get_joint_byname(joint_name)` 返回关节的类型、是否有限位和范围；`env.jnt_qposadr(joint_name)` 返回该关节在 `qpos` 中的索引；`env.jnt_dofadr(joint_name)` 返回它在 `qvel` 中的索引。传感器列表可以用 `env.model.gen_sensor_dict()` 取到。

读取时机上，文档要求查询之前先调用 `mj_forward()` 或 `do_simulation()`。修改状态后不做 forward 就查询，读到的可能是旧数据。

### 接触与力

对应 `physics/contacts-forces.md`。接触和力的用法可以分成三组：

- **查询接触**：`env.query_contact_simple()` 不需要参数，返回 `list[dict]`，每个字典描述一个活跃接触对，包含 `geom1`、`geom2` 两个 geom ID（key 是小写）。再用 `env.query_contact_force(contact_ids)` 传入接触索引列表，返回形如 `{0: array([normal, shear1, shear2, torque1, torque2, torque3])}` 的字典。这 6 个分量在接触坐标系下表示：`[0]` 是法向力，`[1:3]` 是切向力，`[3:6]` 是力矩。
- **施加和清除外力**：`env.apply_body_force(name, force=..., torque=...)` 对指定 body 施加世界坐标系下的力和力矩，力作用在 body 的质心。施加后可以用 `env.data.xfrc_applied[body_id, :3]` 读回，这是一个只读视图，其中 `body_id` 来自 `env.model.body_name2id(name)`。清除时用 `env.clear_body_force(name)` 清除单个 body 的力，或用 `env.clear_all_forces()` 清除全部外力。
- **约束力与摩擦**：`env.get_cfrc_ext()` 返回所有 body 的外部约束力，形状为 `(nbody, 6)`，每行是 `[mx, my, mz, fx, fy, fz]`，力矩在前、力在后。`env.set_geom_friction({name: arr})` 设置摩擦系数，数组依次是滑动摩擦、扭转摩擦和滚动摩擦。

文档还说明：在线模式下 `env.render()` 会自动构建接触快照并交给 OrcaStudio 绘制接触力向量，离线模式下没有绘制。

### 状态管理

对应 `beginners/state-management.md`。状态由三个数组组成：`qpos`（广义坐标，长度 `model.nq`）、`qvel` 和 `qacc`（长度都是 `model.nv`）。

读取状态有三种方式：

- 直接读 `env.data`：`env.data.qpos`、`env.data.qvel`、`env.data.qacc`、`env.data.qfrc_bias` 和 `env.data.time`。`env.data` 是 `OrcaGymDataView`，属于零拷贝的只读视图，会随仿真步进自动更新。要保存历史值，需要调用 `.copy()`。
- 按名称查询：`env.query_joint_qpos(joint_names)`、`env.query_joint_qvel(joint_names)` 和 `env.query_joint_qacc(joint_names)`，返回以关节名为 key 的字典。
- 按地址切片：`env.jnt_qposadr(name)` 返回关节在 `qpos` 中的起始索引，`env.jnt_dofadr(name)` 返回关节在 `qvel` 和 `qacc` 中的起始索引。`env.data.qpos` 是全局数组，在多 body 场景中不能用 `data.qpos[7:]` 直接取某个机器人的关节，要按地址逐个拼接。

写入状态用 `env.set_joint_qpos(qpos)` 和 `env.set_joint_qvel(qvel)`。两个方法都接收完整的数组，长度分别等于 `model.nq` 和 `model.nv`。文档的写法是先复制，再按地址修改，最后写入：

```python
qpos = env.data.qpos.copy()
qpos[env.jnt_qposadr("g1_left_knee_joint")] = 0.6
env.set_joint_qpos(qpos)
env.mj_forward()
```

重置时，在 `reset_model` 里以 `init_qpos`、`init_qvel` 为基础设置状态。

文档把同步规则称为「状态同步黄金法则」：修改状态，然后调用 `mj_forward()`，再调用 `_sync_view()`，最后才读数据。`do_simulation(ctrl, n_frames)` 内部自动完成 `set_ctrl`、`mj_step` 和 `_sync_view`，所以调用之后可以直接读 `env.data`。`_sync_view()` 是私有方法，`robot_control/joint-control.md` 里的说明是它仅限在子类内部使用。
