"""连接 OrcaLab 的当前场景，让仿真走起来，并打印仿真时间。

这个脚本不改变场景里有哪些实体，但会让物体动起来（例如让物体下落）。
它的做法和 OrcaPlayground 第 13 课「让场景动起来」一样：
在线模式下，OrcaGym 从 OrcaLab 拉取当前场景，再连接仿真环境。

前置条件：
    1. OrcaLab 已经打开，gRPC 地址是 127.0.0.1:50051
    2. 场景里已经有实体
用法：
    conda activate orca
    python py/orcagym_step_env.py
"""

import numpy as np

from orca_gym.environment.euler.orca_gym_euler_env import OrcaGymEulerEnv

ADDR = "127.0.0.1:50051"      # gRPC 地址，只写「主机:端口」，不要加 http://


def main():
    env = OrcaGymEulerEnv(
        frame_skip=4,                # 每调用一次 step() 推进 4 个物理帧
        orcagym_addr=ADDR,
        agent_names=["SceneProbe"],  # 用来查看整个场景的名字，和 OrcaPlayground 的写法一致
        time_step=0.02,              # 物理时间步长：一个物理帧是 0.02 秒
        render_mode="human",         # 把仿真结果同步到 OrcaLab 的视口
    )
    try:
        env.reset()
        model = env.model
        print(f"场景模型: nq={model.nq} nv={model.nv} nu={model.nu}")
        print(f"物理时间步长 {env.dt / env.frame_skip:.3f} 秒；"
              f"每次 step() 推进 {env.frame_skip} 帧，也就是 {env.dt:.3f} 秒")
        print("nq 是位置状态的数量，nv 是速度状态的数量，nu 是执行器的数量。")

        # 没有执行器时，控制量是一个长度为 0 的数组
        ctrl = np.zeros(model.nu, dtype=np.float64)
        for i in range(100):
            env.do_simulation(ctrl, n_frames=1)     # 每次推进 1 个物理帧
            env.render()
            if i % 20 == 0:
                print(f"  第 {i:3d} 步，仿真时间 t={env.data.time:.2f} 秒")
        print(f"结束，仿真时间 t={env.data.time:.2f} 秒")
    finally:
        env.close()


if __name__ == "__main__":
    main()
