# 图像、视频与3D内容生成能力对比

本文档面向百炼平台开发者，系统对比图像（Image）、视频（Video）与3D内容生成三大模态的API能力，旨在帮助技术团队基于**输入约束、输出规格、模型选型、调用范式、计费逻辑及落地场景**等维度，快速完成技术选型决策。随着AIGC多模态能力持续演进，三类生成任务在底层架构、计算范式与工程集成方式上存在本质差异：图像生成强调高分辨率静态表达与细粒度编辑；视频生成聚焦时序一致性与运动建模；3D生成则需兼顾几何拓扑、材质表现与可驱动性。本对比基于百炼平台当前（2024年Q3）稳定上线的生产级API能力整理，所有信息均源自官方文档与实测接口行为。

## 关键能力维度对比

| 维度 | 图像生成（Image Generation） | 视频生成（Video Generation） | 3D生成（3D Generation） |
|------|------------------------------|------------------------------|--------------------------|
| **核心输入格式** | 文本（prompt）、单图/多图（URL/base64）、人脸训练文件（file_id）、涂鸦草图、mask区域 | 文本、单图（首帧）、双图（首尾帧）、多图/视频参考、音频（数字人对口型）、动作参考视频 | 文本、单图、四视图（front/left/back/right）、GLB/GLTF/FBX/OBJ/STL模型、前序任务`task_id` |
| **核心输出格式** | PNG/JPEG（含透明通道支持）、Base64或直链URL（24h有效期） | MP4（H.264编码）、直链URL（24h有效期）；部分模型支持帧序列ZIP | GLB（默认）、FBX、OBJ、STL、PLY、Gaussian Splat（`.splat`）、PBR贴图包（ZIP）、动画BVH/JSON |
| **主流支持模型** | `qwen-image-3.0-pro`, `wan2.7-image-pro`, `kling/kling-v3-omni-image-generation`, `vidu/viduq3.1-fast_reference2image`, `z-image-turbo`, `facechain-finetune` | `happyhorse/happyhorse-t2v`, `wan3/wan3-video-generation`, `pixverse/pixverse-text2video`, `kling/kling-v4-omni-reference-video-generation`, `vidu/vidu-video-generation` | `Tripo/Tripo-H3.1`, `Tripo/Tripo-P1.0`, `Tripo/Tripo-ImageToSplat`, `Tripo/Tripo-Texture`, `Tripo/Tripo-AutoRig`, `Tripo/Tripo-AnimationRetarget` |
| **API端点（统一路径）** | `/api/v1/services/aigc/multimodal-generation/generation`（同步/异步共用）<br>部分专用接口如 `/vision/facedetection/detect` | `/api/v1/services/aigc/video-generation/video-synthesis`（全异步）<br>特例：`/aigc/image2video/face-detect`（数字人前置检测） | `/api/v1/services/aigc/video-generation/3d-generation`（全异步，仅北京地域） |
| **调用模式** | **混合模式**：<br>• 同步：`qwen-image-3.0-pro`, `wan2.7-image-pro`, `z-image-turbo`（秒级返回）<br>• 异步：`kling`, `vidu`, `wan2.5-i2i-preview`, 虚拟模特等（1–2分钟） | **强制异步**：<br>全部模型必须 `X-DashScope-Async: enable`，两步流程（创建任务 → 轮询）<br>典型耗时：1–5分钟（复杂任务达10分钟） | **强制异步**：<br>全部模型必须 `X-DashScope-Async: enable`，严格两步流程<br>典型耗时：2–8分钟（重拓扑/动画重定向可达15分钟） |
| **地域支持** | 全地域支持（华北2/北京、新加坡、美国弗吉尼亚等），但**模型、Key、Endpoint三者必须同地域** | 全地域支持，**模型、Key、Endpoint强地域绑定**，跨域调用必失败 | **仅华北2（北京）地域**，不支持其他地域；API Key、WorkspaceId、Endpoint必须均为北京地域 |
| **计费方式** | • 按**生成张数**（`n`参数）计费（如千问、万相V2）<br>• 按**分辨率档位**（如 `4K`/`HD`）计费（如 `wan2.7-image-pro`）<br>• 部分轻量模型按**[Token](../concepts/token.md)消耗**（如 `z-image-turbo`）<br>• 垂直工具（FaceChain/VirtualModel）为**固定额度制（500张/月）且不可付费扩容** | • 按**生成视频时长（秒）× 分辨率系数**计费（如 `10s × 1.5（4K）`）<br>• 数字人/超清/动作模仿等高级能力有**独立计费因子**<br>• 免费额度按模型独立发放（如 VideoRetalk 1800秒/月） | • 按**任务类型+参数组合**计费：<br>  - 基础生成：`geometry_quality`（ultra加价）、`pbr=true`、`quad=true` 触发溢价<br>  - 后处理：`texture_quality=extreme`（8K）、`face_limit`非默认值加价<br>  - 动画：`rig_type=quadruped`、`animations`数量 > 3 加价<br>• 所有任务**无免费额度**，按实际调用计费 |
| **典型应用场景** | • 营销海报/电商主图批量生成<br>• UI设计稿像素级还原（Vidu）<br>• 虚拟模特换装/写真生成（FaceChain）<br>• 局部图像编辑与风格迁移 | • 短视频创意脚本可视化（文生视频）<br>• 产品演示动画（图生视频+动作模仿）<br>• 数字人直播/课程录制（s2v+对口型）<br>• 影视分镜预演（首尾帧生成） | • 游戏/AR资产快速原型（文/图生3D）<br>• 电商商品3D展示（Gaussian Splat实时渲染）<br>• 工业零件逆向建模（多视图重建）<br>• 3D角色动画管线（自动绑骨+重定向） |

## 各方案适用场景建议

### ✅ 图像生成 —— 适合「高精度、低延迟、强可控」的静态内容需求  
- **首选场景**：  
  - 需要**毫秒级响应**的交互式应用（如设计工具实时预览）→ 选用 `qwen-image-3.0-pro` 或 `z-image-turbo` 同步接口；  
  - 追求**4K商业级输出**与多图融合 → 选用 `wan2.7-image-pro` 或 `kling/kling-v3-omni-image-generation`；  
  - 要求**UI/图表像素级还原** → `vidu/viduq3.1-fast_reference2image` 支持精确宽高比与尺寸控制；  
  - 垂直场景（人脸/模特/鞋类）→ 优先评估 `facechain-finetune`（需训练）或 `wanx-virtualmodel`（注意：仅500张免费额度，建议生产环境迁移到 `qwen-image-3.0-pro` + 自定义LoRA）。  
- **规避风险**：避免混用万相同名不同后缀模型（如 `wan2.6-image` ≠ `wan2.6-t2i`），务必查阅各模型文档明确能力边界。

### ✅ 视频生成 —— 适合「时序连贯、运动自然、多模态驱动」的动态内容需求  
- **首选场景**：  
  - 快速验证创意脚本 → `happyhorse/happyhorse-t2v`（物理真实感强，首帧生成稳定）；  
  - 复杂动作控制（如舞蹈、手势）→ `pixverse/pixverse-motioncontrol`（支持关键点引导）；  
  - 数字人播报/教育视频 → `wan3/wan3-video-generation`（All-in-One，支持首尾帧+音频驱动）；  
  - 高保真长视频（≥15秒）→ `kling/kling-v4-omni-reference-video-generation`（支持多关键帧+主体库复用）。  
- **规避风险**：所有视频任务必须使用异步轮询；数字人流程需**前置调用 `face-detect` 接口校验**；输入图片分辨率建议严格控制在 512×512–1024×1024，过高易触发超时。

### ✅ 3D生成 —— 适合「几何可用、可编辑、可驱动」的专业级三维资产生产需求  
- **首选场景**：  
  - 从零构建游戏/AR基础模型 → `Tripo/Tripo-H3.1`（支持 `geometry_quality=ultra`，面数≤200万）；  
  - 实时渲染轻量化交付 → `Tripo/Tripo-ImageToSplat`（直接输出 `.splat` 文件，免烘焙）；  
  - 工业/电商多视角重建 → 严格按 `[front, left, back, right]` 顺序传入4张图，调用 `Tripo/Tripo-H3.1`；  
  - 将扫描/手绘模型投入生产管线 → 使用 `Tripo/Tripo-Retopology`（重拓扑）→ `Tripo/Tripo-AutoRig`（Tripo规范绑骨）→ `Tripo/Tripo-AnimationRetarget`（重定向）完整链路。  
- **规避风险**：**仅北京地域可用**，切勿尝试其他地域Endpoint；后处理任务必须依赖前序`task_id`，不可直接传原始模型URL（除非文档明确允许）；`Tripo-P1.0` 不支持`geometry_quality`等高级参数，需升级至`H3.1`。

## 开发者技术选型参考指南

| 选型目标 | 推荐方案 | 关键依据 |
|----------|----------|----------|
| **最低延迟上线（MVP验证）** | 图像生成（`qwen-image-3.0-pro` 同步接口） | 秒级返回、全地域支持、无需轮询、文档成熟度最高 |
| **最高商业输出质量** | 视频生成（`kling/kling-v4-omni-reference-video-generation`） + 3D生成（`Tripo/Tripo-H3.1` + `Tripo/Tripo-Texture`） | Kling v4支持多关键帧与主体库保障叙事连贯性；Tripo H3.1+PBR贴图满足影视/游戏级材质要求 |
| **成本敏感型批量生产** | 图像生成（`z-image-turbo`） + 视频生成（`happyhorse/happyhorse-t2v` 标准档） | `z-image-turbo` [Token](../concepts/token.md)计费成本最低；HappyHorse在同等时长下推理效率优于万相3.0，单位秒成本更优 |
| **需要深度定制与管线集成** | 3D生成（Tripo全链路） | 唯一提供从生成→分割→重拓扑→绑骨→重定向完整API的方案，所有环节支持`task_id`依赖，便于构建自动化3D工厂 |
| **规避弃用与兼容风险** | 优先选用带 `-pro` / `-v3` / `-H3.1` 后缀的模型；回避 `wan2.1`、`wanx-v1`、`legacy-*` 等标注“推荐替代”的旧版接口 | 官方文档明确将旧模型标记为“兼容保留”，新项目接入存在功能缺失与服务终止风险 |

> **重要提醒**：所有模态均要求 **API Key、Endpoint域名、业务空间ID三者地域严格一致**。强烈建议新项目立即迁移至**业务空间专属域名**（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），旧通用域名（`dashscope.aliyuncs.com`）虽可用，但性能与稳定性无保障，且未来可能逐步下线。

## 被对比主题页

- [image generation](../api/image-generation.md)
- [video generation api](../api/video-generation-api.md)
- [3d generation](../api/3d-generation.md)


