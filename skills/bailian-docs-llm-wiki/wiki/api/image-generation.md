# image generation

百炼平台提供丰富的图像生成与编辑能力，涵盖千问、万相、Z-Image 及第三方模型（如可灵、Vidu）。开发者可通过 DashScope SDK 或 HTTP API 调用文生图、图生图、图像编辑及创意工具等功能，支持同步与异步两种调用模式。本文档汇总了各系列模型的核心参数、接入方式及关键限制，帮助开发者快速集成图像生成服务。

## 支持的模型与功能

### 1. 千问 (Qwen) 系列
千问图像模型兼顾质量与速度，支持复杂的文本渲染和图文混合布局。
*   **最新推荐**：`qwen-image-3.0-pro` / `qwen-image-3.0`，同时支持文生图 (T2I) 和图生图/编辑 (I2I)。详见 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)。
*   **早期版本**：`qwen-image-2.0-pro` 等模型在文字渲染和真实质感上表现优异，适合海报、信息图生成。参见 [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md)。
*   **图像编辑**：支持多图输入输出，可精确修改图内文字、增删物体或迁移风格。参见 [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md)。

### 2. 万相 (Wanxiang) 系列
万相模型迭代迅速，不同版本侧重不同场景：
*   **文生图 V2**：`wan2.6-t2i` 和 `wan2.5-t2i-preview` 支持自由选尺寸（总像素约束内），兼容多种宽高比。参见 [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md)。
*   **图像生成与编辑 2.7**：`wan2.7-image-pro` 支持文生图、组图生成及 4K 高清输出。参见 [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)。
*   **通用图像编辑**：`wan2.5-i2i-preview` 支持基于文本指令的单图编辑和多图融合。参见 [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md)。
*   **其他功能**：包括涂鸦作画 (`wanx-sketch-to-image-lite`)、局部重绘 (`wanx-x-painting`) 等。

### 3. Z-Image 系列
轻量级模型 `z-image-turbo`，主打快速生成，支持中英文字渲染，适合对延迟敏感的场景。参见 [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md)。

### 4. 第三方模型
*   **可灵 (Kling)**：支持高分辨率（最高 8k）文生图及长图生成（电商详情页）。参见 [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md)。
*   **Vidu**：擅长复杂逻辑处理及工业级稳定性，支持参考生图和图片编辑。参见 [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md)。

### 5. 创意工具
针对特定垂直场景的专用模型，包括人像风格重绘、虚拟模特、鞋靴试穿、创意海报生成、人物实例分割及 FaceChain 写真生成。部分旧版创意工具（如虚拟模特 V1/V2、鞋靴模特）目前仅提供免费体验，额度用完后不可付费调用，建议迁移至通用的图像编辑模型。

## 关键参数说明

| 参数 | 说明 | 典型取值/格式 |
| :--- | :--- | :--- |
| `model` | 模型名称 | 如 `qwen-image-3.0`, `wan2.6-t2i`, `kling/kling-v4-image-generation` |
| `prompt` | 提示词 | 描述图像内容、风格、细节。部分模型支持负向提示词。 |
| `size` / `resolution` | 分辨率 | 千问/万相通常要求总像素在 512*512 至 2048*2048 之间；可灵支持 1k/2k/4k/8k。 |
| `n` | 生成张数 | 通常为 1-6 张（千问/万相），可灵单图模式支持 1-9 张。 |
| `image_url` / `ref_image` | 参考图 | 用于 I2I 任务，支持 URL 或 Base64。千问 2.1+ 支持最多 10 张参考图。 |
| `style` | 风格预设 | 部分模型（如万相 V1、创意工具）支持指定艺术风格。 |

> **注意**：不同模型系列的参数命名可能略有差异（例如 `parameters.size` vs `input.size`），请以具体模型的 API 文档为准。

## 使用方式

### 地域与 Endpoint 配置
为确保调用成功，**模型、Endpoint URL 和 API Key 必须属于同一地域**。跨地域调用将失败。
*   **华北2（北京）**：推荐使用业务空间专属域名 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`。
*   **新加坡**：推荐使用 `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`。
*   **美国（弗吉尼亚）**：部分模型（如万相 2.6）支持该地域。

> **注意**：阿里云百炼已推出业务空间专属域名以提升稳定性和性能，建议从旧的公共域名（如 `dashscope.aliyuncs.com`）迁移至新域名。现有公共域名仍可正常使用，但长期来看专属域名是推荐方案。

### 调用模式
1.  **HTTP 同步调用**：
    *   适用于耗时较短的任务（如 Z-Image, 部分万相/千问新版模型）。
    *   一次请求直接返回结果，流程简单。
2.  **HTTP/DashScope SDK 异步调用**：
    *   适用于耗时较长或高并发的任务（如万相 V1, 可灵, Vidu, 创意工具）。
    *   **步骤 1**：提交任务，获取 `task_id`。需设置 Header `X-DashScope-Async: enable`。
    *   **步骤 2**：轮询查询接口，根据 `task_id` 获取状态和结果。
    *   **结果有效期**：生成的图像 URL 通常有效期为 24 小时，请及时下载或转存。

### SDK 支持
DashScope SDK 支持 Python 和 Java。对于仅支持 HTTP 的模型（如部分创意工具），需自行实现 HTTP 请求逻辑。

## 限制与注意事项

1.  **免费额度与计费**：
    *   多数模型提供免费试用额度（如 500 张），超出后按量计费。
    *   **重要变更**：部分旧版创意工具（虚拟模特、鞋靴模特、创意海报、局部重绘等）目前**仅供免费体验**，额度用完后**不支持付费**且无法继续调用。官方建议迁移至“图像编辑-千问”或“万相 2.1+”等通用模型作为替代方案。
2.  **并发与限流**：
    *   不同模型有独立的 QPS 限制和最大并发任务数（通常为 1-2 个并发任务）。
    *   主账号与 RAM 子账号共享限额。
3.  **图像规格**：
    *   输出格式主要为 PNG。
    *   分辨率限制因模型而异，请严格遵循各模型文档中的像素范围要求，否则可能导致报错或自动缩放。
4.  **内容安全**：
    *   所有生成内容均经过安全过滤，涉及违规、敏感内容的请求将被拦截。

## 来源文档

- [图像生成](../../raw/model-api-reference/image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation)
- [千问](../../raw/model-api-reference/image-generation/qwen-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api-reference)
- [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-generation-and-editing-api-reference)
- [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api)
- [千问-早期图像模型](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-qwen-image-models)
- [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-api-reference)
- [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-edit-api)
- [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-v2-api-reference)
- [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-and-editing-api-reference)
- [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-5-image-edit-api-reference)
- [万相-文生图V1版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-api-reference)
- [万相-涂鸦作画API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-sketch-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-sketch-to-image-api-reference)
- [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-api-reference)
- [Z-Image](../../raw/model-api-reference/image-generation/z-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-generation-api-reference)
- [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-api-reference)
- [可灵](../../raw/model-api-reference/image-generation/kling-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-api-reference)
- [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-generation-api-reference)
- [可灵-长图生成 API 参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-long-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-long-image-generation-api-reference)
- [Vidu](../../raw/model-api-reference/image-generation/vidu-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-models)
- [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-generation-api-reference)
- [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-creative-tools-api-reference)
- [人像风格重绘API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/portrait-style-redraw-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-style-redraw-api-reference)
- [虚拟模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md) · [官网](https://help.aliyun.com/zh/model-studio/virtual-model-api-details)
- [鞋靴模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/shoe-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/shoe-model-api)
- [创意海报生成API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/creative-poster-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/creative-poster-generation-api)
- [人物实例分割API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-instance-segmentation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-instance-segmentation-api-reference)
- [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erase-completion-api-reference)
- [人物写真生成FaceChain](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/facechain-portrait-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-portrait-generation)
- [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vary-region-api-reference)
- [FaceChain人物形象训练快速开始](../../raw/_short/facechain-quick-start-20c922b5dddad051.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-quick-start)
- [人物图像检测API详情](../../raw/_short/facechain-face-detection-api-3fa0c8f9a08beb3a.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-face-detection-api)
- [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-finetune-api)
- [FaceChain人物写真生成模型计量计费](../../raw/_short/facechain-billing-eb89b38a921f33a8.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-billing)
- [万相-通用图像编辑API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-image-edit-api-reference)


