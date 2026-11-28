# image generation

百炼平台提供多种图像生成能力，涵盖文生图（T2I）、图生图（I2I）、图像编辑、局部重绘、风格迁移、AI试穿等全栈式视觉生成服务。核心模型包括千问（Qwen-Image）、万相（WanX）、可灵（Kling）、Vidu、Z-Image 及 FaceChain 等，支持同步/异步调用、OpenAI 兼容协议及 DashScope SDK 集成。所有服务均需严格遵循地域隔离原则，模型、API Key 与 Endpoint 必须同属一个地域。

## 支持的模型/功能

- **千问系列**：`qwen-image-3.0-pro`、`qwen-image-3.0` 等支持文生图与图生图二合一；`qwen-mt-image-2.0` 专注图像翻译，精准保留排版 [千问-图像翻译API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-mt-image-api.md)；`qwen-image-edit-3.0-pro` 支持多图输入、文字题写与主体动作修改。
- **万相系列**：覆盖全场景需求，包括 `wan2.7-image-pro`（4K 文生图）、`wan2.5-i2i-preview`（多图融合编辑）、`wanx-sketch-to-image-lite`（涂鸦作画）、`wanx-x-painting`（局部重绘）及 `wanx-style-repaint-v1`（人像风格重绘）等 [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md)。
- **其他专业模型**：`kling/kling-v3-omni-image-generation` 支持分镜组图生成；`vidu/viduq2-pro_reference2image` 擅长 UI/图表像素级还原；`z-image-turbo` 为轻量级快速生图模型；`facechain-finetune` 支持基于 2 张照片定制人物形象 [FaceChain人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md)。
- **创意工具类**：`shoemodel-v1`（鞋靴AI试穿）、`virtualmodel-v2`（虚拟模特）、`image-erase-completion`（擦除补全）、`image-instance-segmentation`（人物实例分割）等，均面向垂直场景优化。

> **注意**：`wanx-x-painting`、`image-erase-completion`、`wanx-poster-generation-v1` 等模型当前仅提供免费体验，额度用尽后不可调用且不支持付费，官方明确建议迁移到 [图像编辑-千问](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md) 或万相 2.1+ 替代方案。

## 关键参数

- **`model`**：必填字符串，指定模型名称（如 `qwen-image-3.0-pro`、`wan2.7-image-pro`），不同模型能力差异显著，需按任务类型精确选择。
- **`size`**：控制输出分辨率，格式为 `宽*高`（像素），常见约束如下：
  - 千问系列：总像素需在 `512*512` 至 `2048*2048` 之间，未指定时自动推荐；
  - 万相 V2/V2.5+：支持 `1280*1280` 至 `1440*1440`，部分版本支持 `768*2700` 等非标比例；
  - 可灵/VIDU：固定支持 `1K`（1024×1024）、`2K`（2048×2048）、`4K`（4096×4096）三档；
  - Z-Image：总像素范围 `512*512` 至 `2048*2048`，推荐值见文档 [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md)。
- **`n` / `series_amount`**：控制生成张数，`n` 用于单图模式（1–9 张），`series_amount` 用于可灵分镜组图（2–9 张）。
- **`input`**：结构体，包含 `prompt`（文本提示词）、`image_url`（参考图 URL 数组）、`mask_image_url`（局部重绘掩码图）等，具体字段依模型而异。
- **`parameters`**：扩展配置，如 `style`（风格化强度）、`strength`（图生图编辑力度）、`seed`（随机种子）等，详见各模型文档。

## 使用方式

- **调用协议**：千问图像生成与编辑模型支持 OpenAI 兼容协议和 DashScope 原生协议；其余模型（万相、可灵、VIDU 等）统一使用 DashScope HTTP API。
- **接入方式**：
  - **同步调用**：适用于低延迟场景（如实时预览），支持千问 `qwen-image-3.0-pro`、万相 `wan2.7-image`、Z-Image 等，一次请求返回结果。
  - **异步调用**：适用于耗时较长任务（通常 >30s），如可灵、VIDU、万相早期版本、创意工具类模型，流程为：① `POST /generation` 创建任务获取 `task_id`；② 轮询 `GET /tasks/{task_id}` 查询状态，成功后返回图像 URL（有效期 24 小时）。
- **Endpoint 与认证**：
  - 必须使用业务空间专属域名：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`（北京）或 `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`（新加坡），旧域名 `dashscope.aliyuncs.com` 已不推荐 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)；
  - 请求头需携带 `Authorization: Bearer <API-Key>` 和 `Content-Type: application/json`；
  - 异步调用必须设置 `X-DashScope-Async: enable`，否则报错。

## 限制和注意事项

- **地域强绑定**：模型、API Key、Endpoint URL 必须属于同一地域（如华北2），跨地域调用必然失败，且不同地域的 API Key 不可混用。
- **输入规范**：
  - 图像 URL 必须可公开访问，且文件大小、分辨率符合模型要求（如 FaceChain 要求人脸 ≥128×128 像素，图像分辨率 256×256 至 4096×4096）；
  - 提示词需清晰具体，避免歧义；千问对复杂文本渲染（如多行书法）有专项优化。
- **输出限制**：
  - 所有模型默认输出 PNG 格式（`qwen-mt-image-2.0` 例外，输出 JPG）；
  - 图像 URL 有效期统一为 24 小时，需及时下载或转存。
- **计费与限流**：
  - 免费额度模型（如 `wanx-x-painting`、`image-instance-segmentation`）额度用尽后立即停用；
  - 付费模型（如 `wanx-style-repaint-v1`、`facechain-finetune`）按次计费，QPS 与并发数受账号级限制（如 FaceChain 训练 QPS=2，并发=1）；
  - 万相、可灵、VIDU 等主流模型均支持按量付费，无免费额度，需关注[模型定价页](../../../model-user-guide/test-1/model-pricing.md)。

## 来源文档

- [千问](../../raw/model-api-reference/image-generation/qwen-image-api-reference.md)
- [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)
- [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md)
- [千问-早期图像模型](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models.md)
- [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md)
- [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md)
- [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md)
- [千问-图像翻译API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-mt-image-api.md)
- [万相-文生图V1版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md)
- [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md)
- [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)
- [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md)
- [万相-涂鸦作画API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-sketch-to-image-api-reference.md)
- [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md)
- [Z-Image](../../raw/model-api-reference/image-generation/z-image-generation-api-reference.md)
- [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md)
- [可灵](../../raw/model-api-reference/image-generation/kling-image-api-reference.md)
- [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md)
- [人物实例分割API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-instance-segmentation-api-reference.md)
- [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md)
- [创意海报生成API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/creative-poster-generation-api.md)
- [鞋靴模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/shoe-model-api.md)
- [人像风格重绘API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/portrait-style-redraw-api-reference.md)
- [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md)
- [人物写真生成FaceChain](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/facechain-portrait-generation.md)
- [FaceChain人物形象训练快速开始](../../raw/_short/facechain-quick-start-20c922b5dddad051.md)
- [人物图像检测API详情](../../raw/_short/facechain-face-detection-api-3fa0c8f9a08beb3a.md)
- [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md)
- [万相-通用图像编辑API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-image-edit-api-reference.md)
- [Vidu](../../raw/model-api-reference/image-generation/vidu-image-models.md)
- [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md)
- [FaceChain人物写真生成模型计量计费](../../raw/_short/facechain-billing-eb89b38a921f33a8.md)
- [虚拟模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md)


