# 图像、视频与 3D 内容生成能力对比

为帮助开发者快速理解百炼平台在多模态内容生成领域的技术布局与能力边界，本文系统对比图像（Image）、视频（Video）与 3D 内容生成三大核心能力模块。对比聚焦实际工程落地的关键维度——包括输入/输出规范、模型生态、调用方式、地域约束、计费逻辑及典型适用场景，旨在为技术选型提供清晰、可操作的决策依据。

> **说明**：所有能力均基于百炼平台当前（2024年Q3）正式发布的 API 接口与文档规范，不包含内测或灰度功能。跨地域调用、协议混用、旧版模型误用是生产环境高频失败原因，本对比特别强化相关警示。

## 能力维度对比表

| 维度 | 图像生成（Image Generation） | 视频生成（Video Generation） | 3D 生成（3D Generation） |
|------|------------------------------|------------------------------|---------------------------|
| **核心输入格式** | 文本（`prompt`）、单图/多图 URL 或 base64（`image_url` / `images[]`）、局部 mask；支持涂鸦、草图、人脸照片等轻量输入 | 文本、单图（首帧）、双图（首尾帧）、参考图数组、参考视频 URL、音频 URL（对口型）；**不支持纯文本指令编辑** | 文本（`prompt`）、单图（`image`）、四视角图数组（`images[front,left,back,right]`）、已有 3D 模型 URL（GLB/FBX/OBJ 等）；**不支持视频输入** |
| **核心输出格式** | PNG（主流）、JPG（仅 `qwen-mt-image-2.0`）；支持透明通道（Alpha）；分辨率最高 4K（3840×2160） | MP4（H.264 编码）；分辨率支持 720p / 1080p / 4K；时长 3–30 秒；**无 Alpha 通道，不输出帧序列** | GLB（默认）、FBX、USDZ、SPLAT（`.splat`）；支持 PBR 材质贴图（metallic/roughness/normal）、网格拓扑控制（面数≤200万）、Gaussian Splatting 输出 |
| **主力支持模型** | `qwen-image-3.0-pro`、`wan2.7-image-pro`、`kling-v3-omni-image-generation`、`viduq2-pro_reference2image`、`z-image-turbo`、`facechain-finetune` | `wan2.7-text-to-video`、`happyhorse-text-to-video`、`pixverse-text-to-video`、`kling-v4-omni-reference-video-generation`、`vidu-text-to-video` | `Tripo/Tripo-H3.1`（文/图生3D）、`Tripo/Tripo-P1.0`（多图生3D）、`Tripo/Tripo-ImageToSplat`（图→Splat）、`Tripo/Tripo-AutoRig`（自动绑骨） |
| **API 端点路径** | `POST /api/v1/services/aigc/multimodal-generation/generation`（同步）<br>`POST /api/v1/services/aigc/multimodal-generation/generation`（异步，需头） | `POST /api/v1/services/aigc/video-generation/video-synthesis`（统一新版）<br>`POST /api/v1/services/aigc/image2video/video-synthesis`（万相旧版，已弃用） | `POST /api/v1/services/aigc/video-generation/3d-generation`（注意：路径含 `video-generation`，属历史命名，实际为 3D 专用） |
| **调用模式** | **混合模式**：<br>✅ 同步：`qwen-image-3.0-pro`、`wan2.7-image-pro`、`z-image-turbo`（<500ms 响应）<br>⛔ 异步强制：`kling`、`vidu`、`wanx-image-edit`、`facechain-finetune`（需轮询） | **全异步强制**：<br>⛔ 所有模型必须携带 `X-DashScope-Async: enable`；<br>✅ 创建任务 → 轮询 `GET /api/v1/tasks/{task_id}` → 获取 `output.video_url`（有效期 24h） | **全异步强制**：<br>⛔ 必须携带 `X-DashScope-Async: enable`；<br>✅ 创建任务 → 轮询 `GET /api/v1/tasks/{task_id}` → 获取 `output.model_url`（GLB/SPLAT 等，有效期 24h） |
| **地域支持** | ✅ 华北2（北京）、新加坡、美国（弗吉尼亚）三地全域支持；<br>⚠️ **强绑定**：API Key、模型、Endpoint 必须同地域 | ✅ 华北2（北京）、新加坡、美国（弗吉尼亚）三地全域支持；<br>⚠️ **强绑定**：API Key、模型、Endpoint 必须同地域 | ⛔ **仅支持华北2（北京）**；<br>❌ 新加坡、美国地域不可用；<br>⚠️ 控制台开通、API Key 申请、WorkspaceId 均须在北京地域完成 |
| **计费方式** | • 按调用次数计费（如 `qwen-image-3.0-pro`：0.01 元/次）<br>• 部分创意工具限免额度（如 `wanx-x-painting`：500 张/月，用完即停）<br>• FaceChain 训练按次计费（2.5 元/次） | • 按生成时长计费（如 `wan2.7-text-to-video`：0.15 元/秒，最低计费 3 秒）<br>• 高清增强、对口型等子能力单独计费<br>• 无通用免费额度 | • 按任务计费（如 `Tripo-H3.1`：5 元/次）<br>• 高级参数触发溢价（如 `texture_quality=extreme`、`geometry_quality=ultra`、`quad=true`）<br>• 后处理任务（贴图/重拓扑/动画）按次叠加计费 |
| **典型场景** | • 电商主图/营销海报批量生成<br>• AI 试穿、人像风格化、证件照美化<br>• 漫画分镜草图转精绘<br>• UI 元素生成与局部重绘<br>• 多语言图文排版保留（`qwen-mt-image-2.0`） | • 短视频广告脚本可视化（文→视频）<br>• 产品展示视频（图→视频 + 动作模仿）<br>• 数字人播报（图+音频→口型同步视频）<br>• 影视分镜预演（参考图→动态镜头）<br>• 老视频超清修复与增强 | • 游戏资产快速建模（文/图→可导入 Unity/Unreal 的 GLB）<br>• AR/VR 场景内容生成（支持 USDZ/USD 导出）<br>• 电商 360° 商品展示（图→Splat 实时渲染）<br>• 工业设计原型验证（多视角图→精准网格）<br>• 3D 动画制作管线（自动绑骨 + 动画重定向） |

## 各方案适用场景建议

### ✅ 图像生成 —— 适合「高吞吐、低延迟、强可控」需求
- **推荐场景**：  
  - 需要毫秒级响应的前端交互（如设计工具实时预览、AIGC 插件即时生成）→ 选用 `qwen-image-3.0-pro` 或 `wan2.7-image-pro`（同步调用）；  
  - 需要多图融合、复杂逻辑构图（如漫剧分镜、工业图纸生成）→ 选用 `kling-v3-omni` 或 `viduq2-pro`（异步，稳定性优）；  
  - 成本敏感且质量要求适中 → `z-image-turbo`（轻量、快、便宜）；  
  - 个性化人像应用 → `facechain-finetune`（2图训练专属模型）。  
- **规避风险**：避免在 V1 版万相（`wanx-v1`）上构建新业务；勿跨地域混用 Key 与 Endpoint。

### ✅ 视频生成 —— 适合「中长耗时、高表现力、多模态协同」需求
- **推荐场景**：  
  - 创意短视频批量生产（如社媒运营）→ `pixverse-text-to-video`（强风格化、6类能力全支持）；  
  - 企业级数字人播报（需音色库+口型精准）→ `kling-v4-omni`（官方音色+主体库）；  
  - 物理真实感要求高的工业/教育视频 → `vidu-text-to-video`（长时序一致性最优）；  
  - 快速验证视频脚本可行性 → `happyhorse-text-to-video`（启动快、兼容性好）。  
- **规避风险**：勿调用已标注“推荐优先选用新版”的万相 2.1–2.6 旧接口；首尾帧输入务必确认模型是否明确支持（Vidu/PixVerse 支持，部分 HappyHorse 版本不支持）。

### ✅ 3D 生成 —— 适合「专业管线集成、高精度建模、3D 工作流闭环」需求
- **推荐场景**：  
  - 游戏/AR 开发者需将概念图快速转为可编程 3D 资产 → `Tripo-H3.1`（GLB+PBR）→ `Tripo-AutoRig` → `Tripo-AnimationRetarget`；  
  - 电商商家想为新品生成 360° 展示 → `Tripo-ImageToSplat`（单图→Splat，Web 端零插件渲染）；  
  - 工业设计需从多角度照片重建精确模型 → `Tripo-P1.0`（严格四视角输入）；  
  - 现有低精度模型需优化 → `Tripo-Retopology` + `Tripo-Texture`（重拓扑+8K贴图）。  
- **规避风险**：**必须使用北京地域专属配置**；后处理任务 `original_model_task_id` 严禁跨账号引用；多图生3D务必传满4个视角（缺失用 `{}` 占位）。

## 面向开发者的选型决策树

```mermaid
graph TD
    A[你的需求是什么？] --> B{是否需要实时响应<br>（<1s 返回结果）？}
    B -->|是| C[→ 优先图像生成<br>选同步模型：<br>• qwen-image-3.0-pro<br>• wan2.7-image-pro]
    B -->|否| D{输出是平面还是动态？}
    D -->|平面静态图| C
    D -->|动态视频| E[→ 视频生成<br>选匹配输入的模型：<br>• 文生→wan2.7/pixverse<br>• 首尾帧→vidu/pixverse<br>• 参考视频→kling]
    D -->|三维可交互模型| F[→ 3D 生成<br>但注意：<br>• 仅北京地域可用<br>• 输入必须合规<br>• 需规划多步任务链]
    C --> G[检查输入质量：<br>人脸正向？图清晰？尺寸合规？]
    E --> H[确认首尾帧/参考视频URL公网可访问<br>并添加 X-DashScope-OssResourceResolve]
    F --> I[开通 Tripo 服务<br>获取北京 API Key<br>严格按四视角/单图/文本选择模型]
```

> **最后提醒**：  
> - 所有模块均**不支持跨地域调用**，请在控制台开通服务、创建 Workspace、申请 Key 时**严格锁定同一地域**；  
> - 新项目**务必使用业务空间专属域名**（`https://{WorkspaceId}.{region}.maas.aliyuncs.com`），旧 `dashscope.aliyuncs.com` 域名性能与稳定性已非最优；  
> - 异步任务的 `task_id` 有效期统一为 **24 小时**，请务必及时轮询并下载结果；重复提交相同请求将返回冲突错误。  

如需进一步了解某类能力的详细参数、错误码或 SDK 示例，请查阅对应模块的 API 参考文档。

## 被对比主题页

- [image generation](../api/image-generation.md)
- [video generation api](../api/video-generation-api.md)
- [3d generation](../api/3d-generation.md)


