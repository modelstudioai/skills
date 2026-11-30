# 图像生成、视频生成与3D生成能力对比

为帮助开发者快速理解百炼平台在多模态内容生成领域的技术布局与能力边界，本文系统对比图像生成（Image Generation）、视频生成（Video Generation）与3D生成（3D Generation）三大核心能力模块。对比聚焦于**工程落地关键维度**，涵盖输入/输出规范、模型生态、调用方式、计费策略及典型适用场景，旨在为技术选型提供客观、可操作的决策依据。

> **说明**：所有能力均需严格遵循“模型开通地域、API Key 所属地域、Endpoint 地域”三者一致原则；跨地域调用将直接失败。生产环境强烈推荐使用业务空间专属域名（如 `https://{WorkspaceId}.{region}.maas.aliyuncs.com`），旧版通用域名（`dashscope.aliyuncs.com`）已不推荐用于新项目。

## 能力维度对比表

| 维度 | 图像生成 | 视频生成 | 3D生成 |
|------|----------|----------|--------|
| **核心输入格式** | • 文本提示词（`prompt`）<br>• 单图/多图 URL 或 Base64（图生图、局部重绘）<br>• ZIP/OSS URL（FaceChain 训练）<br>• 涂鸦掩码图（万相局部重绘） | • 文本提示词（`prompt`）<br>• 首帧/首尾帧图片 URL（图生视频）<br>• 参考视频/图片 URL 数组（参考生视频）<br>• 音频 URL（对口型、动作模仿） | • 文本提示词（`input.prompt`）<br>• 单图 URL（`input.image`）<br>• 四视角图数组（`input.images`：前/左/后/右）<br>• 已生成模型 URL（后处理任务） |
| **核心输出格式** | PNG（全部模型），支持透明通道（部分千问模型） | MP4（H.264 编码），含音频轨道（Kling v4 等有声视频模型） | • 网格：GLB/GLTF/FBX/OBJ/STL<br>• Gaussian Splat：`.splat`<br>• 贴图：PNG/JPEG（含 PBR 材质贴图集）<br>• 动画：FBX（带骨骼与动画序列） |
| **主流支持模型** | • 千问图像系列（`qwen-image-3.0-pro`, `qwen-image-2.1-turbo`）<br>• 万相（`wan2.7-image-pro`, `wan2.5-i2i-preview`, `wanx-sketch-to-image-lite`）<br>• Vidu / 可灵（`viduq3.1-fast_reference2image`, `kling-v3-omni-image-generation`）<br>• FaceChain（`facechain-finetune`）<br>• Z-Image、VirtualModel、ShoeModel 等创意工具 | • 万相（`wan3.0`, `wan2.7`, `wan2.2-s2v`）<br>• HappyHorse（`happyhorse-text-to-video`）<br>• 爱诗（PixVerse）<br>• 可灵（`kling-v4-omni-reference-video-generation`）<br>• Vidu（`vidu-video-generation`） | • Tripo 基础生成：<br> – `Tripo/Tripo-H3.1`（高精度网格）<br> – `Tripo/Tripo-P1.0`（快速专业）<br> – `Tripo/Tripo-ImageToSplat`（Gaussian Splat）<br>• Tripo 后处理：<br> – `Tripo/Tripo-Texture`, `Tripo/Tripo-Retopology`, `Tripo/Tripo-Segmentation` 等<br>• Tripo 动画：<br> – `Tripo/Tripo-AutoRig`, `Tripo/Tripo-AnimationRetarget` |
| **API 端点（统一路径）** | `/api/v1/services/aigc/multimodal-generation/generation`（同步）<br>`/api/v1/services/aigc/multimodal-generation/generation`（异步）<br>※ 同步/异步由 `X-DashScope-Async` 头控制 | `/api/v1/services/aigc/video-generation/video-synthesis`（全异步） | `/api/v1/services/aigc/video-generation/3d-generation`（全异步）<br>※ 注：虽路径含 `video-generation`，实为 3D 专用端点，仅限华北2（北京）地域 |
| **调用模式** | • **混合模式**：<br> – 同步：`qwen-image-3.0-pro`, `wan2.6/2.7-image`, `z-image-turbo`（低延迟，<3s）<br> – 异步：`wan2.5-i2i`, `vidu`, `kling`, `FaceChain`, 创意工具类（轮询 `GET /tasks/{id}`） | • **强制异步**：<br> – 全部模型均需两步调用：<br>  ① `POST /video-synthesis` 创建任务 → 获取 `task_id`<br>  ② `GET /tasks/{task_id}` 轮询状态（建议 ≥5s 间隔） | • **强制异步**：<br> – 全部模型均需两步调用：<br>  ① `POST /3d-generation` 创建任务 → 获取 `task_id`<br>  ② `GET /3d-generation?task_id=xxx` 轮询状态<br> – `task_id` 有效期 24 小时 |
| **计费方式** | • **主力模型（千问/万相 Pro）**：按量计费（元/张），无免费额度限制<br>• **创意工具类（WanX 局部重绘、Poster、ShoeModel 等）**：仅限免费体验，额度用尽即停用，**不支持付费续用**<br>• FaceChain 训练：2.5 元/次（固定） | • **全量模型按量计费**（元/秒或元/次），含免费额度（如 VideoRetalk 1800 秒/月）<br>• 高分辨率（4K）、长时长（>15s）任务单价显著提升<br>• 无“仅限免费”模型，全部支持商用付费 | • **全量模型按量计费**（元/次），按生成质量/复杂度分级定价<br>• `Tripo-H3.1`（ultra） > `Tripo-H3.1`（standard） > `Tripo-P1.0`<br>• 后处理与动画任务单独计费（如贴图、重拓扑、绑骨各计 1 次）<br>• **无免费额度**，首次调用即计费 |
| **典型场景** | • 电商主图/详情页批量生成<br>• 社媒海报、营销素材创作<br>• 人像写真风格化（FaceChain）<br>• UI 设计稿辅助出图<br>• 图像擦除补全、局部重绘（免费体验） | • 短视频广告自动成片（文生/图生）<br>• 数字人口播视频（对口型+动作模仿）<br>• 产品演示视频（参考生视频）<br>• 教育/培训微课（图生视频+超分）<br>• 影视分镜预演（可灵分镜组图+视频生成） | • 游戏/AR/VR 资源快速建模（文/图生基础网格）<br>• 电商 3D 商品展示（GLB 模型+高清贴图）<br>• 工业设计原型验证（多视角图重建）<br>• 实时渲染应用（Gaussian Splat 导出）<br>• 3D 动画制作流水线（自动绑骨+重定向） |

## 各方案适用场景建议

### ✅ 图像生成 —— 推荐用于「高频、轻量、强可控」内容生产
- **首选场景**：需要快速产出高质量静态视觉资产，且对生成耗时敏感（如实时设计辅助、A/B 测试图生成）。
- **优势匹配**：
  - 同步调用支持毫秒级响应（`qwen-image-3.0-pro`, `z-image-turbo`）；
  - 多模型覆盖精细控制需求（透明通道、4K 分辨率、多图参考、精确掩码编辑）；
  - FaceChain 支持个性化人物形象批量生成，适合 IP 运营。
- **慎用场景**：需长期稳定调用的创意工具类（如 `wanx-style-repaint-v1`），因无付费通道，不适合生产环境依赖。

### ✅ 视频生成 —— 推荐用于「动态表达、叙事驱动、多模态融合」内容生产
- **首选场景**：以视频为最终交付物的业务，如营销短视频、数字人播报、教育微课、产品演示。
- **优势匹配**：
  - 全模型强制异步，天然适配长耗时任务（5–30 秒视频生成）；
  - 万相 `wan3.0` 和可灵 `kling-v4` 支持“首/中/尾帧组合”、“有声视频”、“官方主体库”，满足专业级编排需求；
  - 爱诗（PixVerse）在创意特效（动作模仿、超清六类）上表现突出。
- **慎用场景**：对首帧一致性要求极高的工业仿真类视频（当前模型物理精度仍弱于专业引擎），建议结合后期合成。

### ✅ 3D生成 —— 推荐用于「三维资产构建、实时交互、专业管线集成」内容生产
- **首选场景**：游戏开发、元宇宙应用、电商 3D 展示、工业设计原型、AR/VR 内容生产。
- **优势匹配**：
  - **端到端闭环**：从文/图输入 → 网格/GS 生成 → 贴图/分割/重拓扑 → 绑骨/动画，全链路 API 化；
  - **专业级输出**：支持 200 万面高精网格、8K PBR 贴图、四边面重拓扑、Mixamo 兼容 FBX 动画；
  - **灵活输入**：四视角图重建大幅提升几何准确性，优于单图生成。
- **慎用场景**：需要全球多地域部署的 3D 服务（当前**仅支持华北2北京地域**）；或对实时性要求极高（如 Web 端即时生成）的场景（因全异步 + 轮询机制，端到端耗时通常 ≥30s）。

## 技术选型参考（面向开发者）

| 选型目标 | 推荐方案 | 关键理由 | 注意事项 |
|----------|----------|----------|----------|
| **追求最低延迟 & 高并发吞吐** | 图像生成（同步模式）<br>→ `qwen-image-3.0-pro` 或 `z-image-turbo` | 同步响应，无轮询开销；QPS 无公开限流，适合高并发 API 网关集成 | 必须禁用 `X-DashScope-Async` 头；注意地域绑定 |
| **需生成带语音/动作的数字人视频** | 视频生成<br>→ `kling/kling-v4-omni-reference-video-generation`（有声）<br>或 `pixverse/pixverse-lipsync`（对口型） | Kling v4 原生支持音频驱动；PixVerse 对口型精度高、唇形自然 | 需预处理音频（WAV/MP3，人声清晰），并校验合规性 |
| **从产品照片快速生成可商用 3D 模型** | 3D生成<br>→ `Tripo/Tripo-H3.1`（四视角图输入） + `Tripo/Tripo-Texture`（detailed） | 四视角重建几何准确；`detailed` 贴图满足电商主图级质感；输出 GLB 可直连 Three.js / Babylon.js | 输入图必须严格按 `[front,left,back,right]` 顺序；单图效果显著弱于四视角 |
| **构建个性化虚拟形象并批量生成写真** | 图像生成 + 视频生成组合<br>→ FaceChain 训练 → `qwen-image-3.0-pro`（写真生成） → `wan3.0`（写真转短视频） | FaceChain 提供专属 ID，千问图像保证风格一致性，万相视频实现动态延展 | FaceChain 训练为独立计费项（2.5 元/次），非免费 |
| **需要轻量级、低成本试错入口** | 图像生成（创意工具类）<br>→ `wanx-poster-generation-v1`, `wanx-style-repaint-v1` | 提供 500 张免费

## 被对比主题页

- [image generation](../api/image-generation.md)
- [video generation api](../api/video-generation-api.md)
- [3d generation](../api/3d-generation.md)


