"""实验：Solref 和 Solimp 决定接触有多「硬」。

让一个小球从 0.5 米高处落到地面上，换不同的 Solref 和 Solimp，观察：
    最大压入深度  小球陷进地面最深多少毫米
    回弹高度      第一次弹起来后，球离开地面最高多少米（0 表示没有弹起来）
    静止时压入    小球停稳之后，还陷在地面里多深

对应 OrcaLab 碰撞体面板里的 Solref x / y 和 Solimp x / y / z：
    Solref x  时间常数（秒），越小接触越硬
    Solref y  阻尼比，1 表示碰撞时能量全部被吸收，越小弹得越高
    Solimp     接触阻抗，数值越大越硬

用法：
    python py/experiment_contact.py
"""

import mujoco

RADIUS = 0.1
DROP_HEIGHT = 0.5      # 球心的起始高度


def build_xml(solref, solimp):
    return f"""
<mujoco>
  <option timestep="0.001"/>
  <worldbody>
    <geom name="floor" type="plane" size="5 5 0.1"/>
    <body name="ball" pos="0 0 {DROP_HEIGHT}">
      <freejoint/>
      <geom type="sphere" size="{RADIUS}" mass="1" priority="1"
            solref="{solref}" solimp="{solimp}"/>
    </body>
  </worldbody>
</mujoco>"""


def run(solref, solimp):
    """返回（最大压入深度、回弹高度、静止时压入深度），单位都是米。"""
    model = mujoco.MjModel.from_xml_string(build_xml(solref, solimp))
    data = mujoco.MjData(model)
    ball = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "ball")
    lowest, bounce = DROP_HEIGHT, RADIUS                  # bounce 先记为 0 高度（球心高度等于半径）
    touching = False
    for _ in range(2000):                                 # 一共 2 秒
        mujoco.mj_step(model, data)
        z = data.xpos[ball][2]
        lowest = min(lowest, z)
        if data.ncon > 0:
            touching = True
        elif touching:                                   # 碰过地面之后，球心离开地面期间记录最高点
            bounce = max(bounce, z)
    return lowest, bounce, data.xpos[ball][2]


def main():
    print(f"小球半径 {RADIUS} 米，从球心高度 {DROP_HEIGHT} 米处落下\n")
    print(f"{'Solref':>10s} {'Solimp':>22s} {'最大压入':>9s} {'回弹高度':>9s} {'静止时压入':>10s}")
    cases = [
        ("0.02 1", "0.9 0.95 0.001", "MuJoCo 默认值"),
        ("0.005 1", "0.95 0.99 0.001", "面板截图里的值"),
        ("0.1 1", "0.9 0.95 0.001", "时间常数放大：接触很软"),
        ("0.02 0.3", "0.9 0.95 0.001", "阻尼比调小：碰撞有弹性"),
    ]
    for solref, solimp, label in cases:
        lowest, bounce, rest = run(solref, solimp)
        print(f"{solref:>10s} {solimp:>22s} {(RADIUS - lowest) * 1000:7.2f} mm "
              f"{bounce - RADIUS:7.3f} m {(RADIUS - rest) * 1000:7.3f} mm   # {label}")
    print("\n回弹高度为 0 表示球碰到地面后没有再弹起来。")


if __name__ == "__main__":
    main()
