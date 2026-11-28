# 多模态生成 API 对比：图像、视频与 3D 生成

本对比旨在为开发者提供清晰、可落地的技术选型参考，帮助在实际业务场景中快速判断应选用图像生成、视频生成还是 3D 生成能力，并明确各方案在输入输出、模型能力、调用方式、计费策略及地域约束等关键维度的差异。随着多模态内容需求从静态视觉向动态表达与空间交互演进，百炼平台已构建覆盖「2D → 3D → 4D（时序+空间）」的全栈生成能力体系。本文基于当前（2025年Q2）正式发布的 API 文档与生产实践规范整理，所有信息均以官方最新文档为准。

## 关键维度对比表

| 维度 | 图像生成（Image Generation） | 视频生成（Video Generation） | 3D 生成（3D Generation） |
|------|------------------------------|------------------------------|---------------------------|
| **核心能力定位** | 静态高保真视觉内容生成与编辑（文生图、图生图、局部重绘、风格迁移、AI试穿等） | 动态时序内容生成与操控（文/图/参考生视频、动作模仿、口型驱动、视频编辑） | 空间结构建模与几何语义理解（文/图/多图生3D网格、Gaussian Splatting、网格分割、贴图生成、自动绑骨、动画重定向） |
| **主流支持模型** | `qwen-image-3.0-pro`、`wan2.7-image-pro`、`kling/kling-v3-omni-image-generation`、`vidu/viduq2-pro_reference2image`、`z-image-turbo`、`facechain-finetune` | `wan3-video-generation`、`kling/kling-v4-omni-reference-video-generation`、`pixverse/video-speech-sync`、`happyhorse/image-to-video-v2` | `Tripo/Tripo-H3.1`（文/图/多图生3D）、`Tripo/Tripo-ImageToSplat`、`Tripo/Tripo-Retopology`、`Tripo/Tripo-AutoRig`、`Tripo/Tripo-AnimationRetarget` |
| **输入格式** | • 文本 [prompt](../guides/prompt.md)（必填或可选）<br>• 参考图 URL 数组（`image_url`）<br>• 掩码图 URL（`mask_image_url`，局部重绘）<br>• 多图输入（如分镜、涂鸦+草图） | • 文本 [prompt](../guides/prompt.md)（文生视频）<br>• 首帧/首尾帧图像 URL（图生视频）<br>• 参考视频/图像序列 URL（参考生视频）<br>• 音频 URL（口型同步）<br>• 动作参考视频（动作模仿） | • 文本 [prompt](../guides/prompt.md)（文生3D）<br>• 单张图像 URL（图生3D）<br>• 四视角图像数组（前/左/后/右，多图生3D）<br>• 已生成模型 task_id 或公网可访问模型文件 URL（后处理） |
| **输出格式** | • PNG（默认），部分模型输出 JPG（如 `qwen-mt-image-2.0`）<br>• 输出为图像 URL（有效期 24 小时）<br>• 支持批量生成（`n=1–9`） | • MP4（H.264 编码，30fps）<br>• 输出为视频 URL（有效期 24 小时）<br>• 支持最长 30 秒生成（`wan3-video-generation`） | • GLB/GLTF（带 PBR 贴图）、FBX、OBJ、STL、USDZ、3MF、`.splat` 等<br>• 输出为多个 URL（如 `pbr_model_url`、`splat_url`、`converted_model_url`）<br>• 后处理结果强依赖输入模型版本与格式 |
| **调用模式** | • **混合模式**：<br> ✓ 同步调用：千问 `qwen-image-3.0-pro`、万相 `wan2.7-image`、Z-Image 等（响应延迟 <3s）<br> ✗ 异步调用：可灵、VIDU、FaceChain、创意工具类（需轮询 `task_id`） | • **强制异步**：<br> 所有模型均不支持同步调用；必须 `POST /video-generation/video-synthesis` 创建任务 + `GET /tasks/{task_id}` 轮询<br> 任务有效期 24 小时，状态含 `QUEUED`/`RUNNING`/`SUCCESS`/`FAILED` | • **强制异步**：<br> 统一使用 `/api/v1/services/aigc/video-generation/3d-generation` 创建任务<br> 轮询通用任务接口（状态为 `SUCCEEDED` 后返回多类型模型 URL）<br> 任务有效期 24 小时 |
| **API Endpoint 域名** | `https://{WorkspaceId}.{region}.maas.aliyuncs.com`<br>• region = `cn-beijing` 或 `ap-southeast-1`<br>• 模型、API Key、Endpoint 必须同地域 | `https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`<br>• region = `cn-beijing` 或 `ap-southeast-1`<br>• 同地域强绑定，跨域调用必失败 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation`<br>• **仅支持 `cn-beijing`（华北2）**<br>• 控制台开通、API Key、Endpoint、任务查询均严格限定北京地域 |
| **计费方式** | • 免费额度模型：`wanx-x-painting`、`image-erase-completion` 等（额度用尽即停用，不可续费）<br>• 付费模型：按次计费（如 `wan2.7-image-pro`、`facechain-finetune`）<br>• QPS/并发受账号级限制（如 FaceChain 训练 QPS=2，并发=1） | • 全量按量付费，无免费额度<br>• 按任务成功计费（失败不扣费）<br>• 并发数普遍受限（多数模型单用户并发=1，如 `videoretalk`）<br>• 长视频（>15s）或高分辨率（4K）任务费用显著上升 | • 全量按量付费，无免费额度<br>• 按任务成功计费（失败不扣费）<br>• 后处理任务（如贴图、重拓扑）独立计费，与生成任务解耦<br>• `geometry_quality=ultra` 或 `texture_quality=extreme` 显著增加耗时与费用 |
| **典型应用场景** | • 电商主图 & SKU 图批量生成<br>• UI 设计稿像素级还原（VIDU）<br>• 社媒海报/营销图自动化制作（万相海报生成）<br>• 个性化头像/虚拟人形象定制（FaceChain）<br>• AI 试穿（鞋靴/服饰）与图像擦除补全 | • 短视频广告脚本可视化（文→视频）<br>• 产品演示动画（图→视频 + 动作模仿）<br>• 虚拟主播口型同步（音频+人像→说话视频）<br>• 教育课件动态化（PPT截图→讲解视频）<br>• 游戏素材快速预演（参考图→运镜视频） | • 游戏/AR/VR 资源快速建模（文/图→3D资产）<br>• 电商 3D 商品展示（单图→GLB + 自动绑骨 + 动画）<br>• 工业设计原型验证（多视角图→精准网格 + 重拓扑）<br>• AIGC 内容资产库建设（批量生成可动画化 3D 模型）<br>• 数字人驱动管线（3D模型→自动骨骼→动作重定向） |

## 各方案适用场景建议

### ✅ 优先选择图像生成（Image Generation）当：
- 需求聚焦于**高质量静态画面输出**，如商品主图、Banner 设计、海报、头像、UI 原型图；
- 对**实时性要求高**（如设计工具内嵌实时预览），且任务复杂度适中（≤2048×2048 分辨率）；
- 需要**细粒度控制**（如局部重绘、文字题写、风格强度调节）；
- 成本敏感且可接受免费额度模型（注意：`wanx-x-painting` 等已明确不推荐新项目接入，建议迁移到千问或万相 2.1+）；
- 输入资源为文本或单张图像，无需时间维度或空间结构建模。

### ✅ 优先选择视频生成（Video Generation）当：
- 核心目标是**表达动态过程、行为或情绪**，如广告片、教学演示、虚拟人播报；
- 已有首帧图像或参考视频，需生成连贯运动序列（非简单 GIF 动画）；
- 需要**多模态对齐能力**，如语音驱动口型、动作参考视频驱动角色运动；
- 接受 10–60 秒级任务等待（异步轮询），且能合理管理并发队列；
- 不涉及三维空间结构理解，纯二维平面时序内容即可满足需求。

### ✅ 优先选择 3D 生成（3D Generation）当：
- 业务本质依赖**三维空间表达与交互**，如游戏开发、AR 商品展示、工业仿真、数字孪生；
- 输入具备几何线索（单图含透视/阴影、四视角图、或多图一致结构）；
- 需要后续管线集成：如导入 Unity/Unreal、绑定骨骼、添加物理模拟、生成 PBR 材质贴图；
- 可接受**严格的地域限制（仅北京）与较长生成周期**（3D 生成通常耗时 2–10 分钟，后处理另计）；
- 对模型拓扑质量、面数控制、格式兼容性（FBX/GLTF/USDZ）有明确工程要求。

## 技术选型参考指南（面向开发者）

| 选型考量点 | 推荐行动 |
|------------|----------|
| **首次接入多模态 API？** | 从图像生成起步：使用 `qwen-image-3.0-pro`（同步调用、OpenAI 兼容、文档最完善）快速验证流程；避免直接切入视频/3D 的异步复杂度。 |
| **需同时生成图+视频？** | 采用分层架构：先用图像生成产出高质量首帧（`wan2.7-image-pro` 或 `qwen-image-3.0-pro`），再将该图 URL 作为 `image_url` 输入至 `wan3-video-generation`；避免跨模型提示词不一致导致语义偏移。 |
| **需构建 3D 内容工作流？** | 严格遵循 Tripo 版本链：`Tripo-H3.1`（生成）→ `Tripo-Retopology`（v2.0）→ `Tripo-Texture`（v3.0）→ `Tripo-AutoRig` → `Tripo-AnimationRetarget`；所有 `parameters.model_version` 必须与上游输出版本匹配，否则返回 `InvalidParameter`。 |
| **关注成本与限流？** | • 图像：慎用 `wan2.7-image-pro`（4K）替代 `z-image-turbo`（快速轻量）；<br>• 视频：优先 `wan3-video-generation`（统一接口、功能全覆盖），避免混用旧版万相2.x；<br>• 3D：生成阶段用 `geometry_quality=standard`，后处理按需升级（如仅需贴图则跳过重拓扑）。 |
| **部署地域如何决策？** | • 若业务已部署在北京地域：可无缝接入全部三类 API；<br>• 若业务主站位于新加坡：**仅可使用图像+视频生成**，3D 生成不可用（无新加坡 Endpoint）；<br>• 跨地域调用一律失败，务必在控制台确认 WorkspaceId 所属地域，并生成对应地域 API Key。 |
| **调试与排错重点** | • 共性：检查 `X-DashScope-Async: enable` 是否缺失（视频/3D 必须）、`Authorization` 头是否正确、URL 是否公网可访问；<br>• 图像：验证 `size` 是否在模型允许范围内（如千问总像素 ≤4194304）；<br>• 视频：确认 `input` 结构与模型文档严格一致（如 `kling` 需 `reference_images` 数组，`happyhorse` 需 `first_frame_url`）；<br>• 3D：检查 `prompt`/`image`/`images` 是否三选一互斥；后处理任务确保 `original_model

## 被对比主题页

- [image generation](../api/image-generation.md)
- [video generation api](../api/video-generation-api.md)
- [3d generation](../api/3d-generation.md)


