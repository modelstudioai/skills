# image generation

百炼平台提供多种图像生成能力，覆盖文生图（T2I）、图生图（I2I）、图像编辑、风格迁移、局部重绘、创意工具等全场景需求。核心模型包括千问图像系列、万相（WanX）、Vidu、可灵（Kling）、Z-Image 及 FaceChain 等，支持同步/异步调用、多地域部署与 OpenAI 兼容协议。所有服务均需严格匹配模型、API Key 与 Endpoint 的地域一致性。

## 支持的模型/功能

- **千问图像系列**：`qwen-image-3.0-pro`、`qwen-image-3.0` 等支持文生图与图生图二合一；`qwen-image-2.1-turbo` 支持最多 10 张参考图输入，并可自动输出带透明通道图像 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)。
- **万相（WanX）**：提供多代模型，如 `wan2.7-image-pro`（支持 4K 文生图）、`wan2.5-i2i-preview`（单/多图编辑）、`wanx-sketch-to-image-lite`（涂鸦作画），以及 `wanx-style-repaint-v1`（人像风格重绘）等 [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md)。
- **Vidu 与可灵**：`vidu/viduq3.1-fast_reference2image` 支持分辨率与画幅比例自由指定；`kling/kling-v3-omni-image-generation` 支持多图输入及分镜组图生成 [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md)。
- **轻量与专用模型**：`z-image-turbo` 为快速文生图轻量模型；FaceChain 系列（`facechain-finetune`）支持基于 2 张照片训练专属人物形象，用于批量写真生成。
- **创意工具类**：涵盖虚拟模特（`virtualmodel-v2`）、鞋靴试穿（`shoemodel-v1`）、创意海报（`wanx-poster-generation-v1`）、图像擦除补全（`image-erase-completion`）等，但多数当前仅限免费体验且不支持付费续用 [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md)。

> **注意**：文档中 `wanx-x-painting`（图像局部重绘）、`wanx-virtualmodel`、`shoemodel-v1`、`image-erase-completion` 等模型均明确标注“当前仅提供免费体验，免费额度用完后不可调用且不支持付费”，而同期千问与万相主流版本（如 `qwen-image-3.0`、`wan2.7-image`）已全面商业化并支持按量计费，存在明显功能生命周期差异。

## 关键参数

- **`size`**：控制输出图像分辨率。不同模型约束不同：
  - 千问系列：总像素需在 `512×512` 至 `2048×2048` 之间；未指定时模型自动推荐 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)。
  - 万相 V2+：`wan2.6-t2i` 要求总像素在 `[1280×1280, 1440×1440]` 区间；`wan2.7-image-pro` 文生图支持 4K，但编辑/组图限 2K。
  - Vidu/可灵：明确支持 `1K/2K/4K` 分辨率，宽高比限定为 `16:9`、`9:16` 或 `1:1`。
- **`n` / `series_amount`**：控制生成图像张数。`n` 适用于单图模式（如 `kling-v3-image-generation`，取值 1–9）；`series_amount` 用于可灵分镜组图（2–9）。
- **`input` 结构**：图生图类模型需传入 `image_url` 或 Base64 编码图像；多图输入（如 `qwen-image-2.1-pro`）支持数组形式；FaceChain 训练则需上传 ZIP 文件或 OSS URL 列表。
- **`X-DashScope-Async`**：HTTP 调用必需头字段。设为 `enable` 表示异步；同步调用（如部分万相 2.6+/2.7、Z-Image）则**不得设置该头**，否则报错。

## 使用方式

- **同步调用**：适用于低延迟场景，一次请求返回结果。支持模型包括 `qwen-image-3.0-pro`、`wan2.6-image`、`wan2.7-image`、`z-image-turbo`，Endpoint 为 `/api/v1/services/aigc/multimodal-generation/generation`。
- **异步调用**：适用于耗时较长任务（通常 >30s），需两步操作：
  1. `POST /generation` 创建任务，获取 `task_id`；
  2. 轮询 `GET /tasks/{task_id}` 查询状态，成功后返回 PNG 图像 URL（有效期 24 小时）。  
  该模式覆盖 `wan2.5-i2i-preview`、`vidu/vidu-image_reference2image`、`kling-v3-omni-image-generation`、全部创意工具类模型（如 `wanx-poster-generation-v1`、`shoemodel-v1`）及 FaceChain 训练任务。
- **SDK 与协议兼容性**：千问图像系列同时支持 DashScope SDK 和 OpenAI 兼容协议（仅需切换 `base_url` 和 `model`）；万相、Vidu、可灵等主要依赖 DashScope SDK 或原生 HTTP；FaceChain 需调用独立的 `/fine-tunes` 定制接口。

## 限制和注意事项

- **地域强绑定**：模型、API Key 与 Endpoint 必须同地域（如华北2北京、新加坡、弗吉尼亚），跨地域调用必然失败。业务空间专属域名（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`）为强制推荐路径，旧域名（`dashscope.aliyuncs.com`）虽仍可用但性能与稳定性较低 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)。
- **输入图像要求**：FaceChain 人脸检测要求单张正面人脸、尺寸 ≥128×128 像素、无遮挡；Vidu/可灵对中英文文字渲染有高精度要求，提示词需明确字体、位置、大小等细节；万相局部重绘需提供精确涂抹掩码图。
- **免费额度与限流**：创意工具类模型（如 `wanx-style-repaint-v1`、`image-instance-segmentation`）普遍设 QPS=2、并发=1、免费额度=500 张；FaceChain 训练为 2.5 元/次，QPS=2 并发=1；千问/万相主力模型无公开限流说明，以控制台配额为准。
- **格式与输出**：所有模型输出均为 PNG 格式；图像张数默认为 1，部分模型（如千问、万相文生图）支持 1–6 张；Vidu/可灵支持 `n` 参数显式控制数量。

## 来源文档

- [千问](../../raw/model-api-reference/image-generation/qwen-image-api-reference.md)
- [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)
- [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md)
- [千问-早期图像模型](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models.md)
- [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md)
- [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md)
- [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md)
- [万相-文生图V1版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md)
- [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md)
- [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md)
- [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)
- [万相-通用图像编辑API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-image-edit-api-reference.md)
- [万相-涂鸦作画API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-sketch-to-image-api-reference.md)
- [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md)
- [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md)
- [Z-Image](../../raw/model-api-reference/image-generation/z-image-generation-api-reference.md)
- [可灵](../../raw/model-api-reference/image-generation/kling-image-api-reference.md)
- [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md)
- [Vidu](../../raw/model-api-reference/image-generation/vidu-image-models.md)
- [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md)
- [人像风格重绘API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/portrait-style-redraw-api-reference.md)
- [虚拟模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md)
- [创意海报生成API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/creative-poster-generation-api.md)
- [鞋靴模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/shoe-model-api.md)
- [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md)
- [人物写真生成FaceChain](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/facechain-portrait-generation.md)
- [人物实例分割API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-instance-segmentation-api-reference.md)
- [FaceChain人物形象训练快速开始](../../raw/_short/facechain-quick-start-20c922b5dddad051.md)
- [人物图像检测API详情](../../raw/_short/facechain-face-detection-api-3fa0c8f9a08beb3a.md)
- [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md)
- [FaceChain人物写真生成模型计量计费](../../raw/_short/facechain-billing-eb89b38a921f33a8.md)
- [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md)


