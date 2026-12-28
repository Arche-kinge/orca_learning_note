"""打印一个 MJCF 模型的结构：刚体、关节、碰撞体、标记点、执行器、传感器。

用法：
    python py/inspect_mjcf.py                       # 查看自带的示例场景
    python py/inspect_mjcf.py path/to/model.xml     # 查看任意 MJCF 文件
"""

import os
import sys

import mujoco

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_XML = os.path.join(HERE, "..", "examples", "croissant_on_table.xml")


def get_name(model, objtype, index):
    return mujoco.mj_id2name(model, objtype, index) or f"#{index}"


def short_enum(enum_cls, value):
    """把 mjJNT_HINGE 这样的枚举名变成 hinge。"""
    return enum_cls(int(value)).name.split("_")[-1].lower()


def main():
    xml_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_XML
    model = mujoco.MjModel.from_xml_path(xml_path)

    print(f"模型文件: {xml_path}")
    print(f"总质量: {mujoco.mj_getTotalmass(model):.3f} kg")
    print(f"数量: body={model.nbody} joint={model.njnt} geom={model.ngeom} "
          f"site={model.nsite} actuator={model.nu} sensor={model.nsensor}")
    print(f"状态维度: nq={model.nq} (qpos) nv={model.nv} (qvel) nu={model.nu} (ctrl) "
          f"nsensordata={model.nsensordata}")

    print("\n== 刚体 body ==")
    for i in range(model.nbody):
        pos = model.body_pos[i]
        print(f"  {get_name(model, mujoco.mjtObj.mjOBJ_BODY, i):18s} "
              f"mass={model.body_mass[i]:8.3f}  pos={pos}")

    print("\n== 关节 joint ==")
    for i in range(model.njnt):
        body_id = model.jnt_bodyid[i]
        body = get_name(model, mujoco.mjtObj.mjOBJ_BODY, body_id)
        joint = get_name(model, mujoco.mjtObj.mjOBJ_JOINT, i)
        info = f"type={short_enum(mujoco.mjtJoint, model.jnt_type[i]):6s} body={body}"
        if model.jnt_type[i] in (mujoco.mjtJoint.mjJNT_HINGE, mujoco.mjtJoint.mjJNT_SLIDE):
            info += f" axis={model.jnt_axis[i]}"
            if model.jnt_limited[i]:
                info += f" range={model.jnt_range[i]}"
        print(f"  {joint:18s} {info}")

    print("\n== 几何体 geom ==")
    for i in range(model.ngeom):
        body = get_name(model, mujoco.mjtObj.mjOBJ_BODY, model.geom_bodyid[i])
        geom = get_name(model, mujoco.mjtObj.mjOBJ_GEOM, i)
        print(f"  {geom:18s} type={short_enum(mujoco.mjtGeom, model.geom_type[i]):9s} "
              f"size={model.geom_size[i]} body={body}")

    print("\n== 标记点 site ==")
    for i in range(model.nsite):
        body = get_name(model, mujoco.mjtObj.mjOBJ_BODY, model.site_bodyid[i])
        site = get_name(model, mujoco.mjtObj.mjOBJ_SITE, i)
        print(f"  {site:18s} type={short_enum(mujoco.mjtGeom, model.site_type[i]):9s} "
              f"size={model.site_size[i]} body={body}")

    print("\n== 执行器 actuator ==")
    for i in range(model.nu):
        actuator = get_name(model, mujoco.mjtObj.mjOBJ_ACTUATOR, i)
        target = get_name(model, mujoco.mjtObj.mjOBJ_JOINT, model.actuator_trnid[i][0])
        print(f"  {actuator:18s} joint={target} gear={model.actuator_gear[i][0]:.1f} "
              f"ctrlrange={model.actuator_ctrlrange[i]}")

    print("\n== 传感器 sensor ==")
    for i in range(model.nsensor):
        sensor = get_name(model, mujoco.mjtObj.mjOBJ_SENSOR, i)
        objtype = mujoco.mjtObj(int(model.sensor_objtype[i]))
        obj = get_name(model, objtype, model.sensor_objid[i]) if model.sensor_objtype[i] != 0 else "-"
        print(f"  {sensor:20s} type={short_enum(mujoco.mjtSensor, model.sensor_type[i]):16s} "
              f"dim={model.sensor_dim[i]} obj={obj}")

    if model.nkey > 0:
        print("\n== 关键帧 keyframe ==")
        for i in range(model.nkey):
            key = get_name(model, mujoco.mjtObj.mjOBJ_KEY, i)
            print(f"  {key:18s} qpos={model.key_qpos[i]}")


if __name__ == "__main__":
    main()
