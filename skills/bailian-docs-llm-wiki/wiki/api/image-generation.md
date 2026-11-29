# image generation

百炼平台提供多种图像生成与编辑模型，覆盖文生图（T2I）、图生图（I2I）、图像编辑、风格迁移、局部重绘、AI试穿等丰富场景。核心能力由千问（Qwen-Image）、万相（WanX）、可灵（Kling）、Vidu、Z-Image 及创意工具系列模型共同支撑，支持同步/异步调用、多地域部署与 OpenAI 兼容协议。所有模型均需严格遵循地域一致性原则（模型、API Key、Endpoint 必须同地域）。

## 支持的模型/功能

- **千问系列**：`qwen-image-3.0-pro`、`qwen-image-3.0` 等支持文生图与图生图二合一，其中 `qwen-image-2.1-pro` 和 `qwen-image-2.1-turbo` 支持最多 10 张参考图输入，并可自动输出带透明通道图像 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)；`qwen-mt-image-2.0` 专注图像翻译，保留原始排版。
- **万相系列**：`wan2.7-image-pro` 支持文生图 4K 输出；`wan2.6-t2i` 和 `wan2.5-t2i-preview` 支持自由尺寸（如 768×2700）；`wan2.5-i2i-preview` 支持单图编辑与多图融合；`wanx-image-edit` 提供全局/局部风格化、指令编辑、去水印、扩图等通用编辑能力 [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md)。
- **可灵与Vidu**：`kling/kling-v3-omni-image-generation` 支持多图参考与分镜组图生成；`vidu/viduq2-pro_reference2image` 擅长复杂逻辑与工业级稳定性，适用于专业设计与漫剧制作 [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md)。
- **轻量与垂直模型**：`z-image-turbo` 为轻量级文生图模型，适合快速生成；`facechain-finetune` 支持基于 2 张照片训练专属人像；`wanx-sketch-to-image-lite` 实现涂鸦转精美绘画。

> **注意**：文档中 `wanx-v1`（[万相-文生图V1版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md)）明确标注“推荐使用全面升级的文生图V2版模型”，且 V1 版仅限北京地域、不支持同步调用，而 V2 版（`wan2.6-t2i` 等）已支持多地域及同步调用，故 V1 应视为过时模型，生产环境应优先选用 V2 或更高版本。

## 关键参数

- **`size` / `parameters.size`**：控制输出分辨率。不同模型约束不同：
  - 千问系列：总像素需在 `512×512` 至 `2048×2048` 之间，未指定时自动推荐；
  - 万相 V2（`wan2.6-t2i`）：宽高均在 `[512, 1440]` 像素间，或总像素在 `[1280×1280, 1440×1440]` 区间；
  - 万相 2.7（`wan2.7-image-pro`）：文生图支持 4K（3840×2160），编辑与组图限 2K；
  - 可灵与 Vidu：明确支持 `1K`（1024×1024）、`2K`（2048×1024 等）、`4K` 分辨率。
- **`n` / `series_amount`**：控制生成张数。`n` 用于单图模式（如 `kling-v3-image-generation`，范围 1–9）；`series_amount` 用于可灵 Omni 的分镜组图（2–9）。
- **`input` 结构**：文生图仅需 `input.prompt`；图生图/编辑需 `input.image_url`（或 base64）+ `input.prompt`；多图输入（如 `qwen-image-2.1-pro`）支持数组形式 `input.images`。
- **异步必需头**：所有异步调用（如万相 V1/V2 编辑、可灵、Vidu、FaceChain 训练）必须携带 `X-DashScope-Async: enable`，否则报错 “current user api does not [support](../guides/support.md) synchronous calls”。

## 使用方式

- **同步调用**：适用于低延迟敏感场景，一次请求即返回结果。支持模型包括：`qwen-image-3.0-pro`（OpenAI 兼容或 DashScope 协议）、`wan2.7-image-pro`、`z-image-turbo`、`wan2.6-image`。Endpoint 示例：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`。
- **异步调用**：适用于耗时较长任务（通常 1–2 分钟），需两步操作：
  1. **提交任务**：`POST /api/v1/services/.../generation`（或 `/fine-tunes` for FaceChain），获取 `task_id`；
  2. **轮询结果**：`GET /api/v1/tasks/{task_id}`，直至 `status == "SUCCEEDED"`，返回图像 URL（有效期 24 小时）。该模式覆盖 `wanx-image-edit`、`kling-v3`、`vidu`、`facechain-finetune`、`image-instance-segmentation` 等。
- **协议兼容**：千问图像模型支持 OpenAI Images 兼容协议，只需切换 `base_url` 与 `model` 参数即可复用现有 OpenAI SDK 代码 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)。
- **地域与域名**：务必确保模型、API Key、Endpoint 同地域。强烈建议迁移至业务空间专属域名（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），以获得更高性能与稳定性，旧域名 `dashscope.aliyuncs.com` 仍可用但非最优。

## 限制和注意事项

- **地域强绑定**：跨地域调用（如北京 API Key 调用新加坡模型）必然失败。华北2（北京）、新加坡、美国（弗吉尼亚）地域拥有独立 API Key 与 Endpoint，不可混用 [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md)。
- **免费额度与限流**：大量创意工具类模型（如 `wanx-x-painting`、`image-erase-completion`、`shoemodel-v1`）仅提供 500 张免费额度，用完即停且不支持付费；FaceChain 训练为 2.5 元/次，检测限时免费。所有模型均对 QPS（通常为 2）与并发任务数（通常为 1）严格限流，以账号（含 RAM 子账号）为单位统计。
- **输入质量要求**：FaceChain 要求训练图为人脸正向、无遮挡、分辨率 256×256 至 4096×4096；人物实例分割要求输入图清晰、目标显著；图像擦除补全需提供精确 mask。低质量输入将导致任务失败或效果不佳。
- **格式与协议差异**：`qwen-mt-image-2.0` 输出 JPG，其余主流模型（千问、万相、可灵、Vidu、Z-Image）输出 PNG；HTTP 异步调用必须设 `X-DashScope-Async: enable`，而 FaceChain 人脸检测（`facechain-facedetect`）是唯一明确标注为**同步接口**的图像相关模型。

## 来源文档

- [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)
- [千问](../../raw/model-api-reference/image-generation/qwen-image-api-reference.md)
- [千问-早期图像模型](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models.md)
- [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md)
- [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md)
- [千问-图像翻译API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-mt-image-api.md)
- [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md)
- [万相-文生图V1版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md)
- [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md)
- [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md)
- [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)
- [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md)
- [万相-通用图像编辑API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-image-edit-api-reference.md)
- [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md)
- [Z-Image](../../raw/model-api-reference/image-generation/z-image-generation-api-reference.md)
- [可灵](../../raw/model-api-reference/image-generation/kling-image-api-reference.md)
- [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md)
- [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md)
- [人物实例分割API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-instance-segmentation-api-reference.md)
- [创意海报生成API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/creative-poster-generation-api.md)
- [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md)
- [虚拟模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md)
- [人像风格重绘API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/portrait-style-redraw-api-reference.md)
- [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md)
- [人物写真生成FaceChain](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/facechain-portrait-generation.md)
- [鞋靴模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/shoe-model-api.md)
- [FaceChain人物形象训练快速开始](../../raw/_short/facechain-quick-start-20c922b5dddad051.md)
- [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md)
- [人物图像检测API详情](../../raw/_short/facechain-face-detection-api-3fa0c8f9a08beb3a.md)
- [FaceChain人物写真生成模型计量计费](../../raw/_short/facechain-billing-eb89b38a921f33a8.md)
- [Vidu](../../raw/model-api-reference/image-generation/vidu-image-models.md)
- [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md)
- [万相-涂鸦作画API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-sketch-to-image-api-reference.md)


