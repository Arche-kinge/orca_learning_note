"""实验：摩擦系数决定物体在斜面上会不会滑下来。

把一个方块放在 30° 的斜面上，换不同的滑动摩擦系数，
看它 1.5 秒后沿斜面滑了多远。

理论：
    滑动条件  tan(斜面角度) > 摩擦系数
    滑动时的加速度  a = g × (sinθ − μ × cosθ)，位移 ≈ ½ × a × t²
其中 μ 就是滑动摩擦系数，对应 OrcaLab 碰撞体面板里的 Friction x。

用法：
    python py/experiment_friction.py
"""

import math

import mujoco

ANGLE = 30.0          # 斜面角度，单位度
SECONDS = 1.5
HALF = 0.05           # 方块的半边长


def build_xml(friction):
    theta = math.radians(ANGLE)
    normal = (math.sin(theta), 0, math.cos(theta))        # 斜面的法线方向
    center = [n * (HALF + 0.01) for n in normal]          # 方块中心：沿法线离开斜面一点
    return f"""
<mujoco>
  <option timestep="0.002"/>
  <worldbody>
    <geom name="ramp" type="plane" size="10 10 0.1" euler="0 {ANGLE} 0"
          friction="{friction} 0.005 0.0001"/>
    <body name="box" pos="{center[0]:.5f} {center[1]:.5f} {center[2]:.5f}" euler="0 {ANGLE} 0">
      <freejoint/>
      <geom type="box" size="{HALF} {HALF} {HALF}" mass="1"
            friction="{friction} 0.005 0.0001"/>
    </body>
  </worldbody>
</mujoco>"""


def run(friction):
    """返回方块沿斜面向下滑动的距离，单位米。"""
    model = mujoco.MjModel.from_xml_string(build_xml(friction))
    data = mujoco.MjData(model)
    box = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "box")
    mujoco.mj_forward(model, data)
    start = data.xpos[box].copy()
    theta = math.radians(ANGLE)
    downhill = (math.cos(theta), 0, -math.sin(theta))     # 斜面向下的方向
    for _ in range(int(SECONDS / model.opt.timestep)):
        mujoco.mj_step(model, data)
    moved = data.xpos[box] - start
    return float(moved[0] * downhill[0] + moved[2] * downhill[2])


def main():
    theta = math.radians(ANGLE)
    print(f"斜面角度 {ANGLE}°，tan(角度) = {math.tan(theta):.3f}")
    print("摩擦系数小于这个值，方块才会滑动\n")
    print(f"{'摩擦系数':>8s} {'理论':>8s} {'理论位移':>10s} {'实际位移':>10s}")
    for friction in [0.2, 0.4, 0.6, 0.8]:
        theory_slides = math.tan(theta) > friction
        accel = 9.81 * (math.sin(theta) - friction * math.cos(theta))
        theory = 0.5 * accel * SECONDS ** 2 if theory_slides else 0.0
        actual = run(friction)
        print(f"{friction:8.1f} {'滑动' if theory_slides else '静止':>8s} "
              f"{theory:9.2f} m {actual:9.2f} m")
    print("\n结论：摩擦系数越大，滑得越慢；超过 tan(角度) 后方块停在斜面上不动。")


if __name__ == "__main__":
    main()
