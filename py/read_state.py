"""读取仿真运行时的状态：物体在哪里、关节角度、接触和接触力、传感器读数。

这是查看仿真结果最常用的方法，对应笔记 mujoco/python-api.md。

用法：
    python py/read_state.py                      # 用自带的示例场景，运行 1 秒后读取
    python py/read_state.py --seconds 2
"""

import argparse
import math
import os

import mujoco
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_XML = os.path.join(HERE, "..", "examples", "croissant_on_table.xml")


def name_of(model, objtype, index):
    return mujoco.mj_id2name(model, objtype, index) or f"#{index}"


def show(vector):
    """把坐标保留 4 位小数，去掉 -1e-10 这样的数值噪声。"""
    return np.round(vector, 4)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--xml", default=DEFAULT_XML, help="MJCF 文件路径")
    parser.add_argument("--seconds", type=float, default=1.0, help="先仿真多少秒再读取")
    args = parser.parse_args()

    model = mujoco.MjModel.from_xml_path(args.xml)
    data = mujoco.MjData(model)
    for _ in range(int(args.seconds / model.opt.timestep)):
        mujoco.mj_step(model, data)
    print(f"仿真时间 t={data.time:.2f} 秒")

    # 1. 刚体：位置和朝向，用的是世界坐标
    body = data.body("croissant")            # 按名字取到这个刚体的数据
    print("\n== 刚体 croissant ==")
    print(f"位置 {show(body.xpos)}，朝向（四元数 w x y z）{show(body.xquat)}")

    # 2. 关节：角度和速度
    print("\n== 关节 ==")
    joint = data.joint("door_hinge")
    print(f"door_hinge：角度 {math.degrees(joint.qpos[0]):.1f}°，角速度 {joint.qvel[0]:.2f} rad/s")

    # 自由关节没有名字，按类型找到它，再用地址去 data.qpos 和 data.qvel 里取
    free_id = next(i for i in range(model.njnt) if model.jnt_type[i] == mujoco.mjtJoint.mjJNT_FREE)
    qadr, vadr = model.jnt_qposadr[free_id], model.jnt_dofadr[free_id]
    print(f"可颂的自由关节：位置 {show(data.qpos[qadr:qadr + 3])}，"
          f"朝向（四元数）{show(data.qpos[qadr + 3:qadr + 7])}")
    print(f"{'':14s}线速度 {show(data.qvel[vadr:vadr + 3])}，角速度 {show(data.qvel[vadr + 3:vadr + 6])}")

    # 3. 标记点：世界坐标
    print("\n== 标记点 ==")
    for i in range(model.nsite):
        print(f"{name_of(model, mujoco.mjtObj.mjOBJ_SITE, i):14s}{show(data.site_xpos[i])}")

    # 4. 接触：谁碰到谁、压进去多深、接触力多大
    print(f"\n== 接触（共 {data.ncon} 对）==")
    force = np.zeros(6)
    for i in range(data.ncon):
        contact = data.contact[i]
        mujoco.mj_contactForce(model, data, i, force)
        geom1 = name_of(model, mujoco.mjtObj.mjOBJ_GEOM, contact.geom1)
        geom2 = name_of(model, mujoco.mjtObj.mjOBJ_GEOM, contact.geom2)
        print(f"{geom1:16s}碰到 {geom2:16s}间距 {contact.dist * 1000:6.3f} mm（负数表示压入）  "
              f"法向力 {force[0]:6.2f} N  摩擦力 {math.hypot(force[1], force[2]):5.2f} N")

    # 5. 传感器：读数保存在 data.sensordata 里，按名字取更方便
    print("\n== 传感器 ==")
    print(f"door_angle     {math.degrees(data.sensor('door_angle').data[0]):.1f}°")
    print(f"grasp_touch    {data.sensor('grasp_touch').data[0]:.2f} N（标记点范围内受到的接触力总和）")
    print(f"croissant_pos  {show(data.sensor('croissant_pos').data)}")


if __name__ == "__main__":
    main()
