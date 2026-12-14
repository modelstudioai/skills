# image generation

百炼平台提供丰富的图像生成与编辑能力，涵盖千问、万相、Z-Image、可灵及 Vidu 等主流模型系列。开发者可通过 DashScope SDK 或 HTTP API 调用文生图（T2I）、图生图/图像编辑（I2I）以及创意工具等功能，支持多种分辨率、风格迁移及复杂文本渲染场景。

## 支持的模型与功能

### 1. 千问 (Qwen)
千问系列模型兼顾质量与速度，同时支持文生图和图像编辑。
*   **最新推荐**：`qwen-image-3.0-pro` 和 `qwen-image-3.0` 支持 T2I 和 I2I，总像素需在 512\*512 至 2048\*2048 之间 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)。
*   **早期版本**：`qwen-image-2.0-pro` 擅长复杂文本渲染和多行布局；`qwen-image-2.1-turbo` 为性价比最优选择，支持传入最多 10 张参考图进行精确编辑 [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md)。

### 2. 万相 (Wanxiang)
万相系列提供从基础文生图到高级图像编辑的全链路能力。
*   **文生图**：`wan2.6-t2i` 和 `wan2.5-t2i-preview` 支持在总像素面积约束内自由选尺寸，宽高比支持 [1:4, 4:1] [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md)。
*   **图像生成与编辑**：`wan2.7-image-pro` 支持文生图、组图生成及 4K 高清输出；`wan2.6-image` 支持图文混排输出 [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)。
*   **通用编辑**：`wan2.5-i2i-preview` 支持单图编辑和多图融合，保持主体一致性 [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md)。

### 3. Z-Image
轻量级模型 `z-image-turbo`，主打快速生成，支持中英文字渲染，适合对延迟敏感的场景 [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md)。

### 4. 第三方模型 (可灵 & Vidu)
*   **可灵 (Kling)**：`kling/kling-v4-image-generation` 支持高分辨率（最高 8K）及长图生成（电商详情页/网页设计），需异步调用 [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md)。
*   **Vidu**：支持参考生图、图片编辑及透明背景输出，部分模型如 `vidu/vidu-i2.5-fos_reference2image` 允许自定义最长边不超过 3840 像素 [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md)。

### 5. 创意工具
针对特定垂直场景的工具集，包括人像风格重绘、虚拟模特替换、鞋靴试穿、人物写真 FaceChain 等。注意部分旧版工具（如 `wanx-x-painting` 局部重绘、`wanx-virtualmodel`）仅提供免费体验额度，建议迁移至千问或万相的新版编辑接口 [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md)。

## 关键参数说明

| 参数 | 说明 | 典型取值/限制 |
| :--- | :--- | :--- |
| `model` | 模型名称 | 如 `qwen-image-3.0`, `wan2.6-t2i`, `kling/kling-v4-image-generation` |
| `prompt` / `text` | 提示词 | 描述图像内容、风格、构图。千问系列支持复杂文本渲染指令。 |
| `size` / `resolution` | 输出分辨率 | 通常以“宽*高”指定。千问/万相多数模型总像素限制在 512\*512 至 2048\*2048 或更高（如 Wan2.7 支持 4K）。 |
| `n` / `count` | 生成张数 | 单次请求生成的图像数量，通常为 1-6 张（部分模型如 Kling V4 支持更多）。 |
| `reference_image` | 参考图 | I2I 任务必需。支持 URL 或 Base64。千问 2.1+ 支持多图输入（最多 10 张）。 |
| `style` | 风格预设 | 部分模型支持特定艺术风格选项（如摄影、油画、动漫等）。 |

## 使用方式

### 接入协议
所有模型均支持通过 **DashScope SDK** (Python/Java) 或 **HTTP API** 调用。千问系列还支持 OpenAI 兼容协议 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)。

### 调用模式
1.  **同步调用**：适用于耗时较短的模型（如 Z-Image, Wan2.6/2.7 部分场景）。一次请求直接返回结果。
2.  **异步调用**：适用于耗时较长或高负载模型（如 Kling, Vidu, 早期万相模型）。流程为：
    *   **创建任务**：POST 请求提交参数，获取 `task_id`。
    *   **查询结果**：GET 请求轮询 `task_id` 状态，成功后返回图像 URL（有效期通常为 24 小时）。

> **注意**：不同模型的 Endpoint URL 可能不同。例如，万相 2.7 和千问新版推荐使用业务空间专属域名 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com` 以获得更高稳定性，而部分旧版文档仍指向 `dashscope.aliyuncs.com`。请确保模型、Endpoint URL 和 API Key 属于同一地域 [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)。

## 限制与注意事项

1.  **地域一致性**：务必保证模型、Endpoint URL 和 API Key 属于同一地域（如华北2北京或新加坡）。跨地域调用将导致鉴权失败 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)。
2.  **免费额度与付费**：
    *   部分创意工具（如虚拟模特 V1/V2、局部重绘、海报生成）目前仅提供有限免费额度，用完即止且不支持付费，建议优先使用千问或万相的主线编辑模型替代。
    *   主流模型（千问、万相、Z-Image）按量计费，具体价格请参考控制台。
3.  **图像格式**：绝大多数模型输出格式为 PNG。Vidu 部分模型支持 JPEG/WebP 及透明通道。
4.  **URL 有效期**：异步任务返回的图像 URL 通常有 24 小时有效期，请及时下载或转存至自有存储。
5.  **域名迁移**：阿里云百炼正在推广业务空间专属域名（MaaS 域名），相比传统 DashScope 域名性能更优。现有域名仍可正常使用，但建议新项目直接使用新域名格式 [万相-文生图V1版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md)。

## 来源文档

- [图像生成](../../raw/model-api-reference/image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation)
- [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-generation-and-editing-api-reference)
- [千问](../../raw/model-api-reference/image-generation/qwen-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api-reference)
- [千问-早期图像模型](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-qwen-image-models)
- [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api)
- [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-edit-api)
- [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-v2-api-reference)
- [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-api-reference)
- [万相-文生图V1版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-api-reference)
- [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-and-editing-api-reference)
- [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-api-reference)
- [万相-通用图像编辑API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-image-edit-api-reference)
- [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-5-image-edit-api-reference)
- [万相-涂鸦作画API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-sketch-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-sketch-to-image-api-reference)
- [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vary-region-api-reference)
- [Z-Image](../../raw/model-api-reference/image-generation/z-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-generation-api-reference)
- [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-api-reference)
- [可灵-长图生成 API 参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-long-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-long-image-generation-api-reference)
- [可灵](../../raw/model-api-reference/image-generation/kling-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-api-reference)
- [Vidu](../../raw/model-api-reference/image-generation/vidu-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-models)
- [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-creative-tools-api-reference)
- [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-generation-api-reference)
- [虚拟模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md) · [官网](https://help.aliyun.com/zh/model-studio/virtual-model-api-details)
- [鞋靴模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/shoe-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/shoe-model-api)
- [人像风格重绘API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/portrait-style-redraw-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-style-redraw-api-reference)
- [人物实例分割API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-instance-segmentation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-instance-segmentation-api-reference)
- [创意海报生成API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/creative-poster-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/creative-poster-generation-api)
- [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erase-completion-api-reference)
- [人物写真生成FaceChain](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/facechain-portrait-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-portrait-generation)
- [FaceChain人物形象训练快速开始](../../raw/_short/facechain-quick-start-20c922b5dddad051.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-quick-start)
- [人物图像检测API详情](../../raw/_short/facechain-face-detection-api-3fa0c8f9a08beb3a.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-face-detection-api)
- [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-finetune-api)
- [FaceChain人物写真生成模型计量计费](../../raw/_short/facechain-billing-eb89b38a921f33a8.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-billing)
- [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-generation-api-reference)


