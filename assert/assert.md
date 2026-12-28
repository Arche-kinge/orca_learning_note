# assert（资产 / asset）

> 目录名是 `assert`，本篇讲的是 **asset**（资产）。

**资产**（asset）是 OrcaLab 资产库里可复用的模型、材质和预制体。可颂、货架、双足机器人、餐桌都是资产。场景就是把资产摆出来组成的（见 [scene.md](../scene/scene.md)）。

## 资产在 OrcaLab 里的样子

资产库里每个资产有这些信息：

| 字段 | 例子 | 说明 |
|---|---|---|
| `name` | `small_bipedal_service_robot` | 内部名称 |
| `display_name` | 小型双足服务机器人 | 界面上显示的名字 |
| `package_name` | `Robot Allcollisions Colour` | 所属资产包 |
| `package_display_name` | `robot_allcollisions_colour` | 资产包的显示名 |
| `downloaded` | `true` | 是否已下载到本地 |
| `asset_path` | `assets/3e2def7b0d023a52/default_project/prefabs/robot_allcollisions_usda.spawnable` | 本地路径 |
| `category` | `/robot`、`/other` | 分类：机器人 / 其他道具 |

资产路径的结构大致是：

```
assets/<资产库哈希>/<项目>/prefabs/<资产名>.spawnable
assets/<资产库哈希>/<场景名>/<子目录>/prop/prefabs/<资产名>.spawnable
```

例子：

- `assets/3e2def7b0d023a52/default_project/prefabs/robot_allcollisions_usda.spawnable` — 小型双足服务机器人
- `assets/e071469a36d3c8aa/default_project/prefabs/ar5_5_07l_usda.spawnable` — 工业机械臂
- `assets/e071469a36d3c8aa/robot_project/prefabs/bw10_0402_urdf_v2_usda.spawnable` — 移动协作机器人
- `assets/e071469a36d3c8aa/kitchen_night_2/kitchen_night/prop/prefabs/hanger_01.spawnable` — 银色金属长杆把手

几个词：

| 词 | 含义 |
|---|---|
| `prefabs` | 预制体目录，里面的 `.spawnable` 是可以直接生成到场景里的资产 |
| `.spawnable` | OrcaLab 资产文件扩展名 |
| `default_project` / `robot_project` | 资产所属的项目目录 |
| `prop` | 道具类资产的子目录 |
| `usda` / `urdf` | 资产来源格式的线索：USD 文本格式 / 机器人 URDF 描述 |

## 一个资产在场景里展开成什么

以可颂为例，从实体层级看，一个 `AssetActor` 会展开成三部分：

```
/croissant_1
└── Croissant
    ├── site        标记点（你加的）
    ├── Croissant   渲染网格：1180 个三角面，负责外观
    └── phy         物理部分：6 个碰撞体，负责碰撞
```

| 部分 | 作用 | 对应面板 |
|---|---|---|
| 渲染网格 | 决定看起来长什么样 | 网格、材质 |
| 碰撞体 `phy` | 决定物理上占多大、怎么碰、多重、多滑 | 碰撞体 |
| 标记点 `site` | 标记位置，不参与碰撞 | 标记点 |

所以同一个资产里「网格」「材质」「碰撞体」是分开的：**外观和物理互不影响**。

## 资产里的命名线索

| 名字 | 含义 |
|---|---|
| `ML_shuiguomianbao.006` | `ML_` 一般是 Material Library 前缀，`shuiguomianbao` 是拼音「水果面包」，`.006` 是材质编号 |
| `shuiguomianbao_albedo` | 基础色（反照率）贴图 |
| `shuiguomianbao_packed` | 打包贴图，把金属度、粗糙度等灰度图放进一张图的 RGB 通道 |
| `croissant` | 可颂（牛角包） |
| `SimpleMovement_DiningTable` | 餐桌资产包 |

资产复用很常见：一个资产的网格和材质可能来自别的模型，比如截图里餐桌的材质名是「水果面包」、路径是 `croissant`，不影响使用。

## 资产同步

OrcaLab 启动后会同步订阅的资产库。同步状态可以从引擎信息里看到：

```json
{"syncing": false, "last_sync_state": "completed"}
```

## 通过 MCP 查资产

| 动作 | 作用 |
|---|---|
| `list` | 列出已订阅的资产，可按项目、包、分类、关键词筛选和分页 |
| `info` | 查单个资产的详情（名称、资产包、是否下载、路径） |
| `metadata` | 查资产的 metadata JSON，默认摘要，可请求完整内容；需要同时给资产名，部分资产没有 metadata |

## 相关笔记

- 资产库：怎么搜索、订阅资产，怎么用 AI 生成资产，怎么用「机器人适配工具」把模型变成可仿真的资产，见 [asset-library.md](../00-orca/asset-library/asset-library.md)。
- 资产实例里每个字段的含义，见 [panel.md](../00-orca/orcalab/panel.md)。
- MJCF 里描述资源的 `<asset>` 区块，见 [asset.md](../xml/asset/asset.md)。

## 参考

- [ORCA Lab 官网](https://www.orca3d.cn/)
