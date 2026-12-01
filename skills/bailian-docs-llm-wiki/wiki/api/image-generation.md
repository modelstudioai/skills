# image generation

百炼平台提供多种图像生成能力，覆盖文生图（T2I）、图生图（I2I）、图像编辑、局部重绘、风格迁移及垂直场景工具（如虚拟模特、海报生成、FaceChain写真等）。核心模型包括千问图像系列、万相（WanX）、可灵（Kling）、Vidu、Z-Image 及创意工具套件，支持同步与异步调用，适配不同性能、质量与成本需求。

## 支持的模型/功能

- **千问图像系列**：`qwen-image-3.0-pro`、`qwen-image-3.0`、`qwen-image-2.1-pro` 等，统一支持文生图与图生图/图像编辑双模态任务，支持最多10张参考图输入，并能根据提示词自动决定是否输出带透明通道图像 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)。  
- **万相（WanX）系列**：涵盖 `wan2.7-image-pro`（4K文生图）、`wan2.6-t2i`（V2文生图）、`wan2.5-i2i-preview`（多图融合编辑）、`wanx-sketch-to-image-lite`（涂鸦作画）及 `wanx-style-repaint-v1`（人像风格重绘）等，功能细分明确，部分模型仅限华北2（北京）地域使用 [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md)。  
- **可灵（Kling）与 Vidu**：`kling/kling-v3-omni-image-generation` 支持多图参考与分镜组图生成；`vidu/viduq3.1-fast_reference2image` 支持按分辨率与画幅比例精确指定输出尺寸，适用于UI/图表像素级还原场景 [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md)。  
- **轻量与垂直模型**：`z-image-turbo` 为轻量级文生图模型，强调速度与中英文字渲染；创意工具类模型（如 `facechain-finetune`、`wanx-virtualmodel`、`shoemodel-v1`）聚焦特定场景，但多数当前仅提供免费体验且不支持付费续用（如 `wanx-x-painting`、`virtualmodel-v2`），建议评估替代方案 [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md)。

> **注意**：文档中 `wan2.6-image` 模型说明指出“如需纯文本生成图片（文生图），建议使用 `wan2.6-t2i`”，而 `wan2.7-image-pro` 文档则明确其“仅文生图场景支持4K分辨率”，表明万相各子模型在能力边界上存在明确分工，不可混用同名但不同后缀的模型。

## 关键参数

- **`size` / `parameters.size`**：控制输出图像分辨率。不同模型约束不同：
  - 千问系列：总像素需在 `512×512` 至 `2048×2048` 之间；未指定时模型自动推荐 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)。
  - 万相V2（`wan2.6-t2i`）：宽高比限制 `[1:4, 4:1]`，总像素在 `[1280×1280, 1440×1440]` 区间。
  - Z-Image：总像素在 `[512×512, 2048×2048]` 之间，推荐值见文档。
- **`n` / `series_amount`**：控制生成图像数量。`n` 用于单图模式（如 `kling-v3-image-generation`，取值 1–9）；`series_amount` 用于分镜组图模式（如 `kling-v3-omni-image-generation`，取值 2–9）。
- **`input` 结构**：图生图类模型（如 `wan2.5-i2i-preview`、`vidu/vidu-image_reference2image`）要求 `input` 包含 `image_url` 或 `base64` 图像数据；FaceChain 训练则需 `training_file_ids` 数组（支持 URL 或 file_id）。
- **异步必需头字段**：所有异步调用必须包含 `X-DashScope-Async: enable`，缺失将报错 `"current user api does not support synchronous calls"`（见可灵、Vidu、万相V1等文档）。

## 使用方式

- **同步调用**：适用于低延迟敏感、结果即时返回的场景。支持模型包括 `qwen-image-3.0-pro`（DashScope/OpenAI协议）、`wan2.7-image-pro`、`z-image-turbo` 及 `facechain-facedetect`（人脸检测为同步接口）。Endpoint 为 `/api/v1/services/aigc/multimodal-generation/generation` 或 `/api/v1/services/vision/facedetection/detect`，请求体直接返回图像 Base64 或 URL。
- **异步调用**：适用于耗时较长（通常 1–2 分钟）的任务，如万相V1、可灵、Vidu、涂鸦作画、虚拟模特等。流程严格分为两步：
  1. **创建任务**：`POST /api/v1/services/.../generation`，返回 `task_id`；
  2. **轮询结果**：`GET /api/v1/tasks/{task_id}`，直至状态为 `SUCCESS`，获取图像 URL（有效期 24 小时）。
- **地域与域名**：所有模型均要求 **API Key、Endpoint、业务空间 ID 三者地域一致**。强烈建议迁移至业务空间专属域名（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），以获得更高性能与稳定性，旧域名（`dashscope.aliyuncs.com`）虽仍可用，但非最优路径。

## 限制和注意事项

- **地域隔离**：华北2（北京）、新加坡、美国（弗吉尼亚）地域的 API Key 与 Endpoint **不可混用**。跨地域调用将导致鉴权失败或服务报错（见万相V2、万相2.7、Vidu 等文档多次强调）。
- **免费模型限制**：`wanx-x-painting`、`wanx-virtualmodel`、`shoemodel-v1`、`image-erase-completion` 等模型当前仅提供 500 张免费额度，**用完即停，不支持付费开通**，文档明确建议迁移到千问或万相2.1等替代方案。
- **输入图像要求**：FaceChain 人脸检测要求单张图像仅含 1 个人脸、分辨率 `256×256` 至 `4096×4096`、无遮挡、无浓妆；虚拟模特 V2 要求输入为人台或真人实拍图；图像擦除补全需用户提供精确 mask。
- **模型弃用风险**：万相V1（`wanx-v1`）文档明确标注“推荐使用全面升级的[文生图V2版模型]”，Z-Image 文档未提及其 V1/V2 版本演进，但千问早期模型（`qwen-image-2.0-pro-2026-03-03` 等）已通过时间戳标识版本迭代，开发者应优先选用带 `-pro` 或最新年份后缀的模型。

## 来源文档

- [千问](../../raw/model-api-reference/image-generation/qwen-image-api-reference.md)
- [千问-早期图像模型](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models.md)
- [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)
- [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md)
- [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md)
- [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md)
- [万相-文生图V1版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md)
- [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md)
- [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)
- [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md)
- [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md)
- [万相-涂鸦作画API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-sketch-to-image-api-reference.md)
- [万相-通用图像编辑API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-image-edit-api-reference.md)
- [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md)
- [可灵](../../raw/model-api-reference/image-generation/kling-image-api-reference.md)
- [Z-Image](../../raw/model-api-reference/image-generation/z-image-generation-api-reference.md)
- [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md)
- [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md)
- [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md)
- [Vidu](../../raw/model-api-reference/image-generation/vidu-image-models.md)
- [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md)
- [人像风格重绘API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/portrait-style-redraw-api-reference.md)
- [虚拟模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md)
- [创意海报生成API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/creative-poster-generation-api.md)
- [鞋靴模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/shoe-model-api.md)
- [人物写真生成FaceChain](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/facechain-portrait-generation.md)
- [FaceChain人物形象训练快速开始](../../raw/_short/facechain-quick-start-20c922b5dddad051.md)
- [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md)
- [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md)
- [人物实例分割API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-instance-segmentation-api-reference.md)
- [FaceChain人物写真生成模型计量计费](../../raw/_short/facechain-billing-eb89b38a921f33a8.md)
- [人物图像检测API详情](../../raw/_short/facechain-face-detection-api-3fa0c8f9a08beb3a.md)


