"""用 Python 生成 MJCF：一排从空中落到桌面上的小方块。

这个例子说明「场景组装」的本质：确定有哪些物体、在哪里、带什么属性，
然后把它们写成 XML，再交给 MuJoCo 编译。

用法：
    python py/build_mjcf.py            # 生成 5 个方块并仿真 2 秒
    python py/build_mjcf.py --boxes 8
"""

import argparse

import mujoco


def build_scene(n_boxes, spacing=0.25):
    """返回一个 MJCF 字符串。"""
    boxes = []
    for i in range(n_boxes):
        x = (i - (n_boxes - 1) / 2) * spacing
        r = round(0.3 + 0.6 * i / max(n_boxes - 1, 1), 2)
        g = 0.4
        b = round(0.9 - 0.6 * i / max(n_boxes - 1, 1), 2)
        boxes.append(
            f'    <body name="box_{i}" pos="{x:.3f} 0 1.0">\n'
            f'      <freejoint/>\n'
            f'      <geom type="box" size="0.05 0.05 0.05" mass="0.2" rgba="{r} {g} {b} 1"/>\n'
            f'    </body>'
        )

    return f"""<mujoco model="generated_boxes">
  <option timestep="0.002"/>
  <worldbody>
    <light pos="0 0 3" dir="0 0 -1"/>
    <geom name="floor" type="plane" size="5 5 0.1"/>
    <body name="table">
      <geom name="table_top" type="box" size="0.8 0.3 0.025" pos="0 0 0.4"/>
    </body>
{chr(10).join(boxes)}
  </worldbody>
</mujoco>"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--boxes", type=int, default=5, help="方块数量")
    parser.add_argument("--seconds", type=float, default=2.0, help="仿真时长（秒）")
    args = parser.parse_args()

    xml = build_scene(args.boxes)
    model = mujoco.MjModel.from_xml_string(xml)
    data = mujoco.MjData(model)

    print(f"生成了 {model.nbody - 2} 个方块（另外 2 个 body 是 world 和 table）")
    print(f"状态维度: nq={model.nq} nv={model.nv}，每个自由关节占 7 个 qpos、6 个 qvel")

    n_steps = int(args.seconds / model.opt.timestep)
    for _ in range(n_steps):
        mujoco.mj_step(model, data)

    print(f"{args.seconds} 秒后各方块的高度（桌面高 0.425 m，加上方块半边长 0.05 m，停稳时应为 0.475 m）：")
    for i in range(args.boxes):
        body_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, f"box_{i}")
        print(f"  box_{i}: z={data.xpos[body_id][2]:.3f} m")


if __name__ == "__main__":
    main()
