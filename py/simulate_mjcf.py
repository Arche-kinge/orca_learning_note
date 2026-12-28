"""让示例场景运行起来：可颂落到桌面上，门在执行器的驱动下转动。

用法：
    python py/simulate_mjcf.py                 # 运行 3 秒
    python py/simulate_mjcf.py --seconds 5     # 运行 5 秒
    python py/simulate_mjcf.py --viewer        # 打开 MuJoCo 自带的查看窗口
"""

import argparse
import math
import os

import mujoco

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_XML = os.path.join(HERE, "..", "examples", "croissant_on_table.xml")


def make_data(xml_path):
    model = mujoco.MjModel.from_xml_path(xml_path)
    data = mujoco.MjData(model)
    if model.nkey > 0:
        # 回到第一个关键帧，保证每次运行都从同一个状态开始
        mujoco.mj_resetDataKeyframe(model, data, 0)
    return model, data


def sensor_slice(model, name):
    sensor_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_SENSOR, name)
    start = model.sensor_adr[sensor_id]
    return slice(start, start + model.sensor_dim[sensor_id])


def print_status(model, data):
    croissant_z = data.qpos[2]
    door_angle = data.sensordata[sensor_slice(model, "door_angle")][0]
    touch = data.sensordata[sensor_slice(model, "grasp_touch")][0]
    print(f"t={data.time:5.2f}s  可颂高度 z={croissant_z:6.3f} m  "
          f"门角度={math.degrees(door_angle):7.1f}°  可颂受到的接触力={touch:5.2f} N")


def run(model, data, seconds, viewer):
    n_steps = int(seconds / model.opt.timestep)
    print_interval = int(0.5 / model.opt.timestep)
    ctrl = data.ctrl

    for step in range(n_steps):
        if data.time < 1.0:
            ctrl[0] = 0.0                 # 前 1 秒：门保持关闭
        else:
            ctrl[0] = -math.pi / 2       # 之后：门的目标角度是 -90°

        mujoco.mj_step(model, data)
        if viewer is not None:
            viewer.sync()
        if step % print_interval == 0:
            print_status(model, data)
    print_status(model, data)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--xml", default=DEFAULT_XML, help="MJCF 文件路径")
    parser.add_argument("--seconds", type=float, default=3.0, help="仿真时长（秒）")
    parser.add_argument("--viewer", action="store_true", help="打开 MuJoCo 查看窗口")
    args = parser.parse_args()

    model, data = make_data(args.xml)
    print(f"运行 {args.seconds} 秒，时间步长 {model.opt.timestep} 秒，共 "
          f"{int(args.seconds / model.opt.timestep)} 步")

    if args.viewer:
        import mujoco.viewer
        with mujoco.viewer.launch_passive(model, data) as viewer:
            run(model, data, args.seconds, viewer)
    else:
        run(model, data, args.seconds, None)


if __name__ == "__main__":
    main()
