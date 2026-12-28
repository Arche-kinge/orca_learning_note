# glossary（术语表）

学习 Orca 和 MuJoCo 时会遇到的英文单词，按主题分类。音标采用美式读音。

## 平台与生态

| 单词 | 音标 | 含义 |
|---|---|---|
| Orca Lab | — | 松应科技的物理 AI 仿真平台，负责场景组装和可视化 |
| OrcaGym | — | 仿真核心库，提供和 Gymnasium 兼容的环境接口 |
| OrcaStudio | — | 松应科技的另一款产品，侧重高质量渲染 |
| Euler | /ˈɔɪlər/ | Orca 自研的 GPU 物理引擎 |
| MuJoCo | /muːˈdʒoʊkoʊ/ | 开源物理引擎，名字来自 Multi-Joint dynamics with Contact |
| MJCF | — | MuJoCo 的模型描述格式，MuJoCo Modeling Format |
| simulation | /ˌsɪmjuˈleɪʃn/ | 仿真 |
| physics | /ˈfɪzɪks/ | 物理 |
| AI | — | 人工智能，Artificial Intelligence |
| cloud-native | — | 云原生 |
| distributed | /dɪˈstrɪbjuːtɪd/ | 分布式的 |

## 场景与资产

| 单词 | 音标 | 含义 |
|---|---|---|
| scene | /siːn/ | 场景：一个完整的仿真世界 |
| entity | /ˈentəti/ | 实体：场景里的一个对象 |
| actor | /ˈæktər/ | 角色、执行者；OrcaGym 里指放进场景的一个实体 |
| asset | /ˈæset/ | 资产：可复用的模型、材质等资源 |
| asset library | — | 资产库 |
| prefab | /ˈpriːfæb/ | 预制体：预先做好、可以重复使用的模型 |
| spawnable | /ˈspɔːnəbl/ | 可生成的资产文件，扩展名是 `.spawnable` |
| spawn | /spɔːn/ | 生成：把资产放进场景 |
| prop | /prɑːp/ | 道具 |
| outline | /ˈaʊtlaɪn/ | 大纲：OrcaLab 左侧的实体树 |
| viewport | /ˈvjuːpɔːrt/ | 视口：显示 3D 画面的区域 |
| inspector | /ɪnˈspektər/ | 检查器：显示选中对象属性的 panel，也叫编辑栏 |
| recipe | /ˈresəpi/ | 配方：OrcaPlayground 里描述「场景里放什么」的数据 |
| publish | /ˈpʌblɪʃ/ | 发布：把场景发送到 OrcaLab |
| level | /ˈlevl/ | 关卡：OrcaManipulation 里用来区分数据的场景名 |

## 界面与变换

| 单词 | 音标 | 含义 |
|---|---|---|
| transform | /trænsˈfɔːrm/ | 变换：位置、旋转、缩放的总称 |
| translate | /trænsˈleɪt/ | 平移 |
| rotate | /ˈroʊteɪt/ | 旋转 |
| scale | /skeɪl/ | 缩放 |
| uniform | /ˈjuːnɪfɔːrm/ | 统一的：几个方向按同一比例变化 |
| position | /pəˈzɪʃn/ | 位置 |
| rotation | /ˈroʊteɪʃn/ | 旋转、朝向 |
| quaternion | /kwəˈtɜːrniən/ | 四元数：用四个数表示一个旋转 |
| euler angle | /ˈɔɪlər/ | 欧拉角：用三个角度表示一个旋转 |
| recursive | /rɪˈkɜːrsɪv/ | 递归的：OrcaLab 的「递归显示」会展开资产内部的所有层级 |
| gizmo | /ˈɡɪzmoʊ/ | 操作手柄：视口里移动物体用的箭头 |
| terminal | /ˈtɜːrmɪnl/ | 终端：命令行窗口 |

## 网格与材质

| 单词 | 音标 | 含义 |
|---|---|---|
| mesh | /meʃ/ | 网格：由顶点和三角面组成的 3D 表面 |
| vertex | /ˈvɜːrteks/，复数 vertices | 顶点 |
| triangle | /ˈtraɪæŋɡl/ | 三角形 |
| LOD | — | Level of Detail，细节层次：远处自动换成简化的模型 |
| sub-mesh | — | 子网格 |
| bounding box | /ˈbaʊndɪŋ bɑːks/ | 包围盒：能包住整个模型的最小长方体 |
| material | /məˈtɪriəl/ | 材质 |
| texture | /ˈtekstʃər/ | 纹理、贴图 |
| PBR | — | 基于物理的渲染，Physically Based Rendering |
| albedo | /ælˈbiːdoʊ/ | 反照率：材质的基础颜色贴图 |
| base color | — | 基础色 |
| metallic | /məˈtælɪk/ | 金属度 |
| roughness | /ˈrʌfnəs/ | 粗糙度 |
| factor | /ˈfæktər/ | 系数 |
| slot | /slɑːt/ | 槽位 |
| opaque | /oʊˈpeɪk/ | 不透明的 |
| opacity | /oʊˈpæsəti/ | 不透明度 |
| transparent | /trænsˈperənt/ | 透明的 |
| refraction | /rɪˈfrækʃn/ | 折射 |
| double sided | — | 双面的：正面和背面都渲染 |
| RGBA | — | 红、绿、蓝、透明度四个通道 |

## MJCF 与物理

| 单词 | 音标 | 含义 |
|---|---|---|
| world | /wɜːrld/ | 世界坐标系，MJCF 的根节点 |
| body | /ˈbɑːdi/ | 刚体 |
| joint | /dʒɔɪnt/ | 关节 |
| hinge | /hɪndʒ/ | 铰链：只能绕一个轴转动的关节 |
| slide | /slaɪd/ | 滑动：只能沿一个轴移动的关节 |
| ball | /bɔːl/ | 球关节：可以朝任意方向转动 |
| free | /friː/ | 自由关节：可以自由移动和转动 |
| dof | — | degree of freedom，自由度 |
| geom | /ˈdʒiːɑːm/ | 几何体：MJCF 里参与碰撞的形状 |
| site | /saɪt/ | 标记点 |
| sphere | /sfɪr/ | 球体 |
| capsule | /ˈkæpsl/ | 胶囊体 |
| cylinder | /ˈsɪlɪndər/ | 圆柱 |
| ellipsoid | /ɪˈlɪpsɔɪd/ | 椭球 |
| box | /bɑːks/ | 长方体 |
| plane | /pleɪn/ | 平面 |
| collision | /kəˈlɪʒn/ | 碰撞 |
| contact | /ˈkɑːntækt/ | 接触 |
| friction | /ˈfrɪkʃn/ | 摩擦 |
| stiffness | /ˈstɪfnəs/ | 刚度 |
| damping | /ˈdæmpɪŋ/ | 阻尼 |
| inertia | /ɪˈnɜːrʃə/ | 惯性 |
| mass | /mæs/ | 质量 |
| density | /ˈdensəti/ | 密度 |
| margin | /ˈmɑːrdʒɪn/ | 边缘；在 geom 里指提前检测到接触的距离 |
| priority | /praɪˈɔːrəti/ | 优先级 |
| constraint | /kənˈstreɪnt/ | 约束 |
| equality | /iˈkwɑːləti/ | 等式：MJCF 里的等式约束 |
| tendon | /ˈtendən/ | 肌腱 |
| actuator | /ˈæktʃueɪtər/ | 执行器 |
| sensor | /ˈsensər/ | 传感器 |
| gravity | /ˈɡrævəti/ | 重力 |
| timestep | — | 时间步长 |
| integrator | /ˈɪntɪɡreɪtər/ | 积分器 |
| solver | /ˈsɑːlvər/ | 求解器 |
| keyframe | /ˈkiːfreɪm/ | 关键帧 |
| default | /dɪˈfɔːlt/ | 默认值 |
| compiler | /kəmˈpaɪlər/ | 编译器：把 XML 转换成模型 |

## 强化学习与数据

| 单词 | 音标 | 含义 |
|---|---|---|
| environment | /ɪnˈvaɪrənmənt/ | 环境：在强化学习里指可以交互的仿真世界 |
| agent | /ˈeɪdʒənt/ | 智能体：在环境里做决策的一方 |
| observation | /ˌɑːbzərˈveɪʃn/ | 观测：智能体看到的信息 |
| action | /ˈækʃn/ | 动作：智能体做出的决定 |
| reward | /rɪˈwɔːrd/ | 奖励 |
| episode | /ˈepisoʊd/ | 回合：从开始到结束的一次完整过程 |
| reset | /ˌriːˈset/ | 重置 |
| step | /step/ | 走一步 |
| policy | /ˈpɑːləsi/ | 策略：从观测到动作的映射 |
| training | /ˈtreɪnɪŋ/ | 训练 |
| inference | /ˈɪnfərəns/ | 推理：用训练好的模型做预测 |
| imitation learning | — | 模仿学习 |
| RL | — | 强化学习，Reinforcement Learning |
| manipulation | /məˌnɪpjuˈleɪʃn/ | 操作：机械臂的抓取、移动等动作 |
| teleoperation | /ˌteliɑːpəˈreɪʃn/ | 遥操作：人远程控制机器人 |
| augmentation | /ˌɔːɡmenˈteɪʃn/ | 增强：对数据做变换，生成新的样本 |
| randomization | /ˌrændəməˈzeɪʃn/ | 随机化 |
| interpolation | /ɪnˌtɜːrpəˈleɪʃn/ | 插值 |
| pipeline | /ˈpaɪplaɪn/ | 流水线 |
| replay | /ˈriːpleɪ/ | 回放 |
| HDF5 | — | 一种存储大量数据的文件格式 |
| YAML | /ˈjæməl/ | 一种配置文件格式 |

## 环境管理

| 单词 | 音标 | 含义 |
|---|---|---|
| conda | /ˈkɑːndə/ | 包管理和环境管理工具 |
| environment | /ɪnˈvaɪrənmənt/ | 环境：Python 的运行环境 |
| activate | /ˈæktɪveɪt/ | 激活、启用 |
| package | /ˈpækɪdʒ/ | 包 |
| dependency | /dɪˈpendənsi/ | 依赖 |
| install | /ɪnˈstɔːl/ | 安装 |
| editable | /ˈedɪtəbl/ | 可编辑的：`pip install -e` 会直接使用源码目录 |
| Docker | /ˈdɑːkər/ | 容器工具 |
| container | /kənˈteɪnər/ | 容器 |
| image | /ˈɪmɪdʒ/ | 镜像 |
| gRPC | — | 一种远程过程调用框架，OrcaLab 用它和 OrcaGym 通信 |
| port | /pɔːrt/ | 端口 |
| MCP | — | Model Context Protocol，AI 助手调用外部工具的一种协议 |
