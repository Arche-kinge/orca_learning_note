"""对比刚体和柔体：刚体球、1D 绳子、2D 布、3D 软块、rigid 的柔体。

运行：
    /home/user/miniconda3/envs/orca/bin/python py/flex_demo.py

只在本机加载 MJCF 并步进，不连接 OrcaLab。
"""

import mujoco

# 公共的场景外壳：一块地面，物体放在 {body} 处
SCENE = """<mujoco>
  <option timestep="0.001" gravity="0 0 -9.81"/>
  <worldbody>
    <geom name="floor" type="plane" size="2 2 0.1"/>
    {body}
  </worldbody>
</mujoco>"""


def run(label, body, steps=(1, 100, 500, 2000)):
    """加载一个模型并步进，打印柔体统计和顶点高度范围。"""
    try:
        model = mujoco.MjModel.from_xml_string(SCENE.format(body=body))
    except Exception as exc:
        print(f"\n== {label} ==\n  加载失败：{str(exc).splitlines()[0]}")
        return
    data = mujoco.MjData(model)
    print(f"\n== {label} ==")
    print(f"  nflex={model.nflex}  nflexvert={model.nflexvert}  "
          f"nflexelem={model.nflexelem}  nbody={model.nbody}")
    for i in range(model.nflex):
        name = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_FLEX, i)
        print(f"  柔体 {i}：名字={name}  dim={model.flex_dim[i]}  "
              f"顶点数={model.flex_vertnum[i]}  单元数={model.flex_elemnum[i]}")
    prev = 0
    for step in steps:
        mujoco.mj_step(model, data, nstep=step - prev)
        prev = step
        if model.nflexvert:
            z = data.flexvert_xpos[:, 2]
            print(f"  第 {step:4d} 步：顶点 z 范围 {z.min():.4f} ~ {z.max():.4f}，接触数 {data.ncon}")
        else:
            z = data.body("ball").xpos[2]
            print(f"  第 {step:4d} 步：球心 z={z:.4f}，接触数 {data.ncon}")


# 1. 刚体球：一个 body、一个 geom，没有柔体
run("刚体球", """
  <body name="ball" pos="0 0 0.5">
    <freejoint/>
    <geom type="sphere" size="0.05" rgba="0.9 0.9 0.3 1"/>
  </body>
""")

# 2. 一维绳子：10 个顶点排成一条线，两端固定，靠 edge 的刚度保持形状
run("1D 绳子 dim=1（edge 弹簧）", """
  <flexcomp name="rope" type="grid" count="10 1 1" spacing="0.1 0.1 0.1"
            radius="0.01" dim="1" pos="0 0 1.0" rgba="0.3 0.9 0.3 1">
    <edge stiffness="1e3" damping="0.5"/>
    <pin id="0"/>
    <pin id="9"/>
  </flexcomp>
""")

# 3. 二维布：有弹性时两端一挂，中间下垂但保持整块布
run("2D 布 dim=2（elasticity，elastic2d=both）", """
  <flexcomp name="cloth" type="grid" count="6 6 1" spacing="0.1 0.1 0.1"
            radius="0.01" dim="2" pos="0 0 1.0" rgba="0.9 0.3 0.3 1">
    <elasticity young="1e6" poisson="0.3" thickness="0.002" elastic2d="both"/>
    <pin grid="0 0 0"/>
    <pin grid="5 0 0"/>
  </flexcomp>
""")

# 4. 同样的布，但去掉 elasticity：没有弹性，像湿面条一样塌到地上
run("2D 布 dim=2（无弹性）", """
  <flexcomp name="cloth" type="grid" count="6 6 1" spacing="0.1 0.1 0.1"
            radius="0.01" dim="2" pos="0 0 1.0" rgba="0.9 0.3 0.3 1">
    <pin grid="0 0 0"/>
    <pin grid="5 0 0"/>
  </flexcomp>
""")

# 5. 三维软块：4x4x4 个顶点，自由落下，落地后被压扁
run("3D 软块 dim=3（elasticity + damping）", """
  <flexcomp name="cube" type="grid" count="4 4 4" spacing="0.05 0.05 0.05"
            radius="0.01" dim="3" pos="0 0 0.5" mass="1" rgba="0.3 0.3 0.9 1">
    <elasticity young="1e4" damping="0.002" poisson="0.3"/>
  </flexcomp>
""")

# 6. rigid=true：同样的布，但按刚体处理，顶点之间不会相对变形
run("2D 布 dim=2（rigid=true，按刚体处理）", """
  <body name="cloth_body" pos="0 0 1.0">
    <freejoint/>
    <inertial pos="0 0 0" mass="1" diaginertia="0.01 0.01 0.01"/>
    <flexcomp name="cloth" type="grid" count="6 6 1" spacing="0.1 0.1 0.1"
              radius="0.01" dim="2" pos="0 0 0" rigid="true" rgba="0.9 0.3 0.3 1"/>
  </body>
""")
