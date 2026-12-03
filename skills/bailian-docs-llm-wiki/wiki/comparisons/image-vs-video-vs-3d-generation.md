# 图像生成、视频生成与3D生成能力对比

本文档面向百炼平台开发者，旨在系统性对比图像生成（Image Generation）、视频生成（Video Generation）与3D生成（3D Generation）三大AIGC能力模块的核心技术特性、工程约束与适用边界，为技术选型提供客观、可落地的决策依据。随着多模态生成技术从“单帧表达”向“时序演进”和“空间建模”纵深发展，三类能力在输入表达力、输出结构化程度、计算复杂度及业务集成路径上呈现显著差异。本对比基于当前（2024Q3）百炼平台正式发布的API能力与文档规范，不包含内测或灰度功能。

## 关键维度对比表

| 维度 | 图像生成 | 视频生成 | 3D生成 |
|------|----------|----------|--------|
| **核心目标** | 生成静态、高保真二维视觉内容（单帧） | 生成具备时间连续性与运动语义的动态影像（多帧序列） | 生成具有几何结构、拓扑关系与材质属性的三维可交互模型（网格/Gaussian Splat） |
| **主流输入格式** | 文本提示词（`prompt`）、可选负向提示（`negative_prompt`）、局部重绘掩码（仅创意工具） | 文本（`prompt`）、首帧/首尾帧图像URL、参考视频/图像URL数组、数字人语音音频（部分模型） | 文本（`prompt`）、单张/多张图像URL（前/左/后/右视角）、GLB/GLTF等3D模型URL（后处理） |
| **主流输出格式** | Base64 编码图像 或 CDN 可下载 URL（JPEG/PNG），有效期分短期（24h）与长期两类 | MP4 视频直链（H.264编码），含元信息（分辨率、帧率、时长），有效期24小时 | GLB（默认）、OBJ、FBX、STL、Gaussian Splat（`.splat`），支持纹理贴图包（ZIP），有效期24小时 |
| **支持模型（代表）** | Qwen-VL Plus、WanX（万相）、Z-Image、Kling（可灵）、Vidu（子模块）、Creative Tools（轻量编辑） | HappyHorse、WanX（万相2.7/3.0）、PixVerse（爱诗）、Kling（可灵v3/v4）、Vidu、MiniMax、VideoRetalk（口型驱动） | Tripo-H3.1（高精度）、Tripo-P1.0（快速）、Tripo-Segmentation、Tripo-AutoRig、Tripo-Texture |
| **API端点（统一性）** | **统一端点**：<br>`POST https://dashscope.aliyuncs.com/api/v1/services/aigc/image-generation/generation` | **统一主端点**（文/图/参考生视频）：<br>`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`<br>**专用端点**（数字人/口型等）：<br>`/api/v1/services/aigc/image2video/video-synthesis` | **统一端点**：<br>`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation`<br>（注：路径含`video-generation`为历史兼容命名，实际为3D专属） |
| **调用模式** | **同步阻塞式**（响应时间 ≈ 生成耗时，P95 2–8s） | **强制异步式**（创建任务 → 轮询 `task_id` → 获取 `video_url`） | **强制异步式**（创建任务 → 轮询 `task_id` → 获取 `model_url`/`texture_url` 等） |
| **地域约束** | **无强地域绑定**：API Key 与 endpoint 可跨地域使用（推荐北京/新加坡新域名） | **强地域绑定**：模型、Endpoint、API Key 必须同属一地域（华北2北京为最全支持区） | **强地域绑定**：**全部接口仅支持华北2（北京）地域**，跨域调用必然失败 |
| **计费方式** | 按**请求次数 + 分辨率/模型等级**计费（如 Z-Image 1024×1024 单次费用高于 WanX 768×768） | 按**任务成功数 + 时长/分辨率/质量档位**计费（如 Kling v4 30s Pro 档费用 > HappyHorse 5s Std 档） | 按**任务类型 + 几何精度/纹理质量/面数/后处理操作**计费（如 `geometry_quality=ultra` 或 `quad=true` 触发高级计费） |
| **典型延迟（P95）** | 2–8 秒（Z-Image 1024×1024 达 8s；WanX 约 3s） | 任务创建 <100ms；**生成耗时 15–120 秒**（依模型与参数而定，Kling v4 10s 视频约 45s） | 任务创建 <100ms；**生成耗时 60–300 秒**（Tripo-H3.1 文生3D 约 120s；多图生3D 约 180s） |
| **关键控制参数** | `size`（WxH）、`seed`（部分模型）、`negative_prompt`（部分模型）、`n`（生成数量） | `size`（宽高比）、`duration`（秒）、`quality`（std/pro/4k）、`style`（数字人场景） | `geometry_quality`、`texture_quality`、`pbr`（启用PBR材质）、`quad`（四边面）、`face_limit`（目标面数） |
| **输入长度限制** | Prompt ≤ 256–512 字符（依模型而异，WanX 最严） | Prompt ≤ 512 字符；参考视频时长 ≤ 120 秒 | Prompt ≤ 1024 字符；图像 ≤ 20MB；多图必须为 2–4 张；3D模型 ≤ 150MB |
| **内容安全机制** | 全模型统一拦截暴力、色情、政治敏感、版权侵权内容 | 同图像生成，额外对视频动作语义（如危险行为）做时序级审核 | 同图像生成，对3D模型结构（如武器、违禁物形态）做几何特征识别 |

## 各方案适用场景建议

### ✅ 图像生成 —— 适合「确定性表达」与「高频轻量交付」
- **推荐场景**：  
  - 电商商品图批量生成（背景替换、风格迁移）  
  - UI/UX 设计稿辅助出图（图标、Banner、插画）  
  - 社交媒体配图、营销海报、A/B测试素材  
  - 前端实时编辑（裁剪、扩图、涂鸦重绘 via Creative Tools）  
- **慎用场景**：  
  - 需严格保持跨帧一致性（如角色形象、场景布局）→ 应转向视频/3D生成  
  - 对物理真实感、光影连贯性有硬性要求（如影视级概念图）→ 优先试用 Kling/Z-Image + 人工精修  

### ✅ 视频生成 —— 适合「时序叙事」与「动态表现」
- **推荐场景**：  
  - 短视频营销内容自动化（产品演示、活动预告）  
  - 数字人播报/口型驱动（VideoRetalk + PixVerse/Kling）  
  - 影视分镜预演（Vidu 单帧渲染 + HappyHorse 连续运镜）  
  - 教育动画、科普可视化（万相3.0 多模态输入支持图文混合提示）  
- **慎用场景**：  
  - 高精度物理模拟（流体、布料、刚体碰撞）→ 当前模型仍存在运动失真，需结合专业引擎  
  - 超长视频（>30s）或超高帧率（>30fps）需求 → 生成成本指数上升，且平台暂不支持自定义帧率  

### ✅ 3D生成 —— 适合「空间构建」与「可交互资产生产」
- **推荐场景**：  
  - 游戏/AR/VR 内容管线加速（文生基础模型 → Tripo-Texture → Tripo-AutoRig）  
  - 工业设计原型快速验证（单图生成机械部件 → Tripo-Segmentation 分割组件）  
  - 电商3D商品展示（多图生成高精度模型 → Tripo-Quad 输出FBX供Unity/Unreal导入）  
  - AIGC+3D打印工作流（Tripo-H3.1 生成 → Tripo-Remesh 补全拓扑 → STL导出）  
- **慎用场景**：  
  - 实时3D渲染（如WebGL轻量展示）→ Tripo默认GLB体积较大，需额外压缩或简化  
  - 复杂骨骼动画（如全身舞蹈）→ Tripo-AutoRig 支持基础人形/动物绑定，但高自由度动作需外部引擎驱动  

## 技术选型参考指南（致开发者）

| 选型考量点 | 推荐决策路径 |
|------------|--------------|
| **是否需要跨帧一致性？** | 是 → 选**视频生成**（首尾帧/参考生视频）或**3D生成+渲染**（更可控）；否 → **图像生成**成本最低、响应最快 |
| **输出是否需被下游3D引擎（Unity/Unreal/Three.js）直接加载？** | 是 → **必须选3D生成**（Tripo GLB/FBX原生支持）；图像/视频需额外重建3D，不可行 |
| **输入源是否为多视角图像（≥2张）？** | 是 → **3D生成（多图模式）是唯一选择**；单图 → 图像/视频/3D均可，但3D生成几何精度更高 |
| **对生成延迟敏感（如前端实时交互）？** | 是 → 仅**图像生成（Creative Tools）** 满足毫秒级响应；视频/3D必须异步，需设计Loading状态与轮询策略 |
| **是否需精细控制几何结构（面数、拓扑、法线）？** | 是 → **3D生成**提供 `face_limit`、`quad`、`remesh` 等参数；图像/视频完全不可控 |
| **是否涉及数字人驱动或口型同步？** | 是 → **视频生成**中 VideoRetalk / PixVerse / Kling v4 提供成熟方案；3D生成需额外绑定+驱动引擎 |
| **部署地域是否受限？** | 若无法使用华北2（北京）地域 → **排除3D生成 & 部分视频模型**（如PixVerse/Kling/Vidu），图像生成仍可用 |
| **预算是否严格受限？** | 低预算 → 优先图像生成（WanX/Qwen-VL）；中高预算 → 视频生成（HappyHorse性价比优）；3D生成单位任务成本最高，但可大幅降低人工建模成本 |

> **重要提醒**：  
> - 所有生成类API均**禁止生成违法、违规、侵权内容**，请求将被实时拦截并记录审计日志；  
> - 生产环境务必使用**业务空间专属域名**（如 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），旧域名 `dashscope.aliyuncs.com` 已逐步下线；  
> - 异步任务（视频/3D）的 `task_id` **有效期为24小时**，请勿持久化存储，应在业务逻辑中及时消费结果；  
> - 模型版本迭代频繁（如万相2.7替代2.6、Tripo-H3.1替代H2.x），请通过控制台订阅模型更新通知，并定期校验文档版本。

## 被对比主题页

- [image generation](../api/image-generation.md)
- [video generation api](../api/video-generation-api.md)
- [3d generation](../api/3d-generation.md)


