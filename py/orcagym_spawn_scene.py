"""用 OrcaGym 往 OrcaLab 里生成一个场景。

注意：publish_scene() 会替换 OrcaLab 里的当前场景，场景里原有的实体会被清除。
     想保留当前场景，把下面的 publish_scene() 换成 append_scene()。

前置条件：OrcaLab 已经打开，gRPC 地址是 127.0.0.1:50051。
用法：
    conda activate orca
    python py/orcagym_spawn_scene.py
"""

import numpy as np

from orca_gym.scene.orca_gym_scene import Actor, OrcaGymScene

ADDR = "127.0.0.1:50051"      # gRPC 地址，只写「主机:端口」，不要加 http://

# 资产路径来自 OrcaLab 的资产库，可以在 OrcaLab 的资产栏里查看，也可以用 MCP 的 assets 工具查询。
# 不同机器上的资产库可能不同，运行前请确认这个路径在你的资产库里存在。
ROBOT_ASSET = "assets/3e2def7b0d023a52/default_project/prefabs/robot_allcollisions_usda.spawnable"


def main():
    scene = OrcaGymScene(ADDR)
    try:
        scene.add_actor(Actor(
            name="biped_robot",
            asset_path=ROBOT_ASSET,
            position=np.array([0.0, 0.0, 0.0], dtype=np.float32),
            rotation=np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32),   # 四元数 (w, x, y, z)，表示不旋转
            scale=1.0,
        ))
        scene.publish_scene()
        print("场景已发布。回到 OrcaLab 里应该能看到新生成的实体。")
    finally:
        scene.close()


if __name__ == "__main__":
    main()
