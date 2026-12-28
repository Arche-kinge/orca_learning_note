"""让物体动起来的三种方法：加外力、给执行器控制量、直接改写状态。

    1. data.xfrc_applied  给刚体加一个外力和外力矩，怎么运动由物理引擎计算
    2. data.ctrl          给执行器控制量，见 py/simulate_mjcf.py
    3. data.qpos          直接改写位置，相当于「瞬移」，不受物理规律约束

用法：
    python py/apply_force.py
"""

import os

import mujoco
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_XML = os.path.join(HERE, "..", "examples", "croissant_on_table.xml")

model = mujoco.MjModel.from_xml_path(DEFAULT_XML)
data = mujoco.MjData(model)
croissant = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "croissant")
steps_per_second = int(1 / model.opt.timestep)


def position():
    return np.round(data.xpos[croissant], 3)


# 先让可颂落到桌面上
for _ in range(steps_per_second):
    mujoco.mj_step(model, data)
start = data.xpos[croissant].copy()
print(f"开始：可颂位置 {position()}")

# 方法 1：沿 y 方向持续推 0.2 秒，力的大小是 2 牛顿
print("\n== 方法 1：施加外力 ==")
data.xfrc_applied[croissant] = [0, 2, 0, 0, 0, 0]       # [力 x y z, 力矩 x y z]，世界坐标
for _ in range(steps_per_second // 5):
    mujoco.mj_step(model, data)
print(f"推了 0.2 秒：位置 {position()}，速度 {np.round(data.qvel[0:3], 2)}")
data.xfrc_applied[croissant] = [0, 0, 0, 0, 0, 0]       # 撤掉外力
for _ in range(steps_per_second // 2):
    mujoco.mj_step(model, data)
print(f"撤力 0.5 秒后（靠摩擦停下）：位置 {position()}")
print(f"一共移动了 {data.xpos[croissant][1] - start[1]:.3f} 米")

# 方法 3：直接改写位置
print("\n== 方法 3：直接改写状态 ==")
qadr = model.jnt_qposadr[model.body_jntadr[croissant]]     # 可颂的自由关节在 qpos 里的起始位置
vadr = model.jnt_dofadr[model.body_jntadr[croissant]]       # 它在 qvel 里的起始位置
data.qpos[qadr:qadr + 3] = [0.3, 0.2, 0.9]                 # 新位置
data.qpos[qadr + 3:qadr + 7] = [1, 0, 0, 0]                # 新朝向：不旋转
data.qvel[vadr:vadr + 6] = 0                              # 把速度清零，否则它会带着原来的速度继续运动
mujoco.mj_forward(model, data)                             # 立即重新计算，位置马上更新
print(f"瞬移后：位置 {position()}")

for _ in range(steps_per_second):
    mujoco.mj_step(model, data)
print(f"松手 1 秒后（重力让它落到桌面上）：位置 {position()}")
