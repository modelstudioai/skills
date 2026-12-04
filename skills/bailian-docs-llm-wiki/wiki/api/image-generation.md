# image generation

百炼平台的图像生成能力涵盖文生图（T2I）、图生图/图像编辑（I2I）、组图生成、长图生成及多种创意工具，由千问（Qwen-Image）、万相（Wan）、Z-Image、可灵（Kling）、Vidu 等多个模型系列提供。所有模型通过 DashScope HTTP API 或 SDK 调用，部分新模型同时支持 OpenAI 兼容协议；调用前需确保模型、Endpoint URL 与 API Key 属于同一地域。完整模型目录见 [图像生成](../../raw/model-api-reference/image-generation.md)。

## 支持的模型与功能

### 千问（Qwen-Image）系列

统一支持文生图与图像编辑的新一代模型，详见 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)：

| 模型 | 特点 |
| --- | --- |
| `qwen-image-3.0-pro` / `qwen-image-3.0` | T2I + I2I 二合一，Pro 版质量更高，标准版兼顾速度 |
| `qwen-image-2.1-pro` / `qwen-image-2.1-turbo` | I2I 最多传入 **10 张参考图**，可根据提示词自动输出带透明通道的图像；turbo 为性价比最优 |

早期版本按任务拆分为独立文档：[千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md)（`qwen-image-2.0-pro`、`qwen-image-2.0` 等，擅长复杂文本渲染与图文混排）和 [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md)（多图输入输出、改字、增删物体、风格迁移）。另有专注图片翻译的 `qwen-mt-image-2.0` / `qwen-mt-image`，见 [千问-图像翻译API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-mt-image-api.md)，支持 55 种语言互译并保留原始排版，输出 JPG。

### 万相（Wan）系列

- **文生图 V2**：`wan2.6-t2i`（推荐）、`wan2.5-t2i-preview`、`wan2.2-t2i-flash/plus`、`wanx2.1-t2i-turbo/plus`、`wanx2.0-t2i-turbo`，见 [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md)。
- **图像生成与编辑 2.7**：`wan2.7-image-pro`（非组图文生图支持 4K）、`wan2.7-image`，支持文生图、文生组图、图生组图、编辑与多图参考，见 [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)。
- **图像生成与编辑 2.6**：`wan2.6-image`，主打图像编辑与图文混排输出；纯文生图官方建议改用 `wan2.6-t2i`。
- **通用图像编辑 2.5**：`wan2.5-i2i-preview`，单图编辑、多图融合，主体一致性保持。
- **通用图像编辑 2.1**（`wanx-image-edit`）：指令编辑、局部重绘、去水印、扩图、超分、上色、线稿生图等，仅北京地域。
- **旧版专用模型**：文生图 V1（`wanx-v1`）、涂鸦作画（`wanx-sketch-to-image-lite`）、局部重绘（`wanx-x-painting`），均仅北京地域且仅异步调用。

### Z-Image

`z-image-turbo`：轻量级文生图模型，快速出图，支持中英文字渲染，固定输出 1 张 PNG。详见 [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md)。

### 可灵（Kling）

第三方模型，需在控制台模型市场单独开通。详见 [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md)：

| 模型 | 能力 | 分辨率 |
| --- | --- | --- |
| `kling/kling-v4-image-generation` | 文生图、多图参考、关联组图（`series_amount` 2~10 或 auto） | 2k / 4k / 8k |
| `kling/kling-v3-image-generation` | 文生图、单图参考 | 1k / 2k |
| `kling/kling-v3-omni-image-generation` | 文生图、多图参考、分镜组图 | 1k / 2k / 4k |
| `kling/kling-v4-long-image-generation` | 电商详情页 / 网页设计长图，每次输出一张完整长图 | — |

长图生成耗时约 2~5 分钟，电商场景必须提供 1~3 张商品图，详见 [可灵-长图生成 API 参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-long-image-generation-api-reference.md)。

### Vidu

第三方模型，需单独开通，仅北京地域。支持文生图、参考生图、图片编辑，代表模型如 `vidu/vidu-i2.5-fos_reference2image`（自定义尺寸、最长边 3840px、一次 1~10 张、PNG/JPEG/WebP、透明背景）、`vidu/viduq3-fast_reference2image`（低成本高速版）等，详见 [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md)。

### 创意工具

面向垂直场景的工具型模型（均仅北京地域、异步调用），目录见 [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md)：人像风格重绘（`wanx-style-repaint-v1`）、虚拟模特（`wanx-virtualmodel` / `virtualmodel-v2`）、鞋靴模特（`shoemodel-v1`）、创意海报（`wanx-poster-generation-v1`）、人物实例分割、图像擦除补全，以及 FaceChain 人物写真（人脸检测 → 形象训练 → 写真生成的多步流程，训练接口为 `POST /api/v1/fine-tunes`）。

## 关键参数

- **`size`（分辨率）**：各系列约束不同——
  - 千问系列：总像素在 512\*512 ~ 2048\*2048 之间，可自由设宽高；不指定时由模型自动推荐（编辑场景默认接近 1024\*1024 并保持输入图宽高比）。
  - 万相 V2：`wan2.6/2.5` 总像素在 1280\*1280 ~ 1440\*1440 之间，宽高比 [1:4, 4:1]，支持极端长宽（如 768\*2700）；`wan2.2` 及以下单边限制 [512, 1440]。
  - Z-Image：总像素 [512\*512, 2048\*2048]。
  - 可灵 / Vidu：以分辨率档位（1k/2k/4k/8k）+ 宽高比枚举指定，而非任意像素值。
- **`n`（张数）**：千问 1~6 张；可灵单图模式 1~9 张，组图用 `series_amount`；Vidu i2.5 系列 1~10 张，其余多为 1 张；Z-Image 固定 1 张。
- **输入图像**：支持 HTTP/HTTPS URL 或 Base64。可灵长图参考图要求 JPG/JPEG/PNG、≤30MB、宽高 ≥300px、宽高比 2:5~5:2，提示词中用 `<<<image_1>>>` 引用。
- **输出格式**：绝大多数模型输出 PNG；千问图像翻译输出 JPG；Vidu i2.5 支持 PNG/JPEG/WebP。
- **异步请求头**：`X-DashScope-Async: enable`（异步接口必填，缺失会报 `current user api does not support synchronous calls`）。

> **注意**：千问文生图与图像编辑的默认分辨率不一致——文生图默认 2048\*2048，编辑默认总像素接近 1024\*1024；而新版统一模型（3.0/2.1）不指定 `size` 时由模型自动推荐。集成时请显式指定 `size` 以避免歧义。

## 使用方式

### 前置准备

1. 获取对应地域的 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。
2. 获取业务空间 ID（WorkspaceId），替换请求 URL 中的 `{WorkspaceId}`。
3. 可灵、Vidu 等第三方模型需先在控制台模型市场开通服务。
4. 使用 SDK 时安装 DashScope SDK（Python / Java）。

### Endpoint 与地域

推荐使用业务空间专属域名（性能与稳定性更优，旧域名仍可用）：

- 北京：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
- 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`
- 弗吉尼亚：`https://{WorkspaceId}.us-east-1.maas.aliyuncs.com`（部分模型支持）

常见路径：

| 路径 | 适用模型 |
| --- | --- |
| `/api/v1/services/aigc/multimodal-generation/generation` | 万相 2.6 / 2.7 图像生成与编辑 |
| `/api/v1/services/aigc/text2image/image-synthesis` | 万相文生图 V1/V2、创意海报 |
| `/api/v1/services/aigc/image-generation/generation` | 可灵、Vidu、人像风格重绘 |
| `/api/v1/services/aigc/image2image/image-synthesis` | 图像擦除补全、人物实例分割、千问图像翻译 |

### 同步 vs 异步

- **同步调用**：一次请求直接返回结果。万相 2.6/2.7、`wan2.6-t2i`、Z-Image、千问图像翻译、FaceChain 人脸检测支持。千问新模型还支持 OpenAI 兼容协议。
- **异步调用**：两步流程——①创建任务获取 `task_id`；②轮询任务状态直至完成，获取图像 URL。**返回的图像 URL 有效期为 24 小时**，需及时下载转存。万相 2.5 及以下、可灵（约 1~2 分钟）、Vidu、全部创意工具仅支持异步。

> **注意**：各地域支持的模型列表不同，且北京与新加坡的 API Key、请求地址完全独立，跨地域混用会导致鉴权失败。调用前请查阅对应地域的模型列表与价格文档。

## 限制和注意事项

- **地域限制**：万相 V1、通用图像编辑 2.1、涂鸦作画、局部重绘、全部创意工具、Vidu、可灵均仅限华北2（北京）地域。
- **免费体验模型不可付费续用**：`wanx-x-painting`、`shoemodel-v1`、`wanx-virtualmodel`、`virtualmodel-v2`、`wanx-poster-generation-v1`、`image-instance-segmentation`、`image-erase-completion` 等仅提供 500 张免费额度，用完即不可调用，官方推荐迁移至千问图像编辑或万相 2.1 编辑作为替代。
- **限流**：多数异步模型任务下发 QPS 为 2、同时处理中任务数为 1（主账号与 RAM 子账号共享）；FaceChain 人脸检测 QPS 为 5（同步无并发限制）。
- **FaceChain 计费**：形象训练 2.5 元/次（免费 50 次，90 天有效），人脸检测限时免费；训练需 1~10 张单人正面照，面部 ≥128\*128px，图像 256\*256 ~ 4096\*4096、≤5MB。
- **旧版模型建议升级**：万相文生图 V1 官方明确推荐迁移至 V2；千问 2.0 系列已归入"早期图像模型"，新项目建议直接使用 3.0 / 2.1 统一模型。

> **注意**：部分旧文档（如图像擦除补全）示例仍使用旧域名 `https://dashscope.aliyuncs.com`，与其他文档推荐的 `{WorkspaceId}` 专属域名不一致。旧域名当前仍可用，但新集成建议统一采用专属域名。

## 来源文档

- [图像生成](../../raw/model-api-reference/image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation)
- [千问](../../raw/model-api-reference/image-generation/qwen-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api-reference)
- [千问-早期图像模型](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-qwen-image-models)
- [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-generation-and-editing-api-reference)
- [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api)
- [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-edit-api)
- [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-api-reference)
- [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-v2-api-reference)
- [万相-文生图V1版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-api-reference)
- [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-and-editing-api-reference)
- [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-api-reference)
- [万相-通用图像编辑API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-image-edit-api-reference)
- [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-5-image-edit-api-reference)
- [万相-涂鸦作画API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-sketch-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-sketch-to-image-api-reference)
- [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vary-region-api-reference)
- [Z-Image](../../raw/model-api-reference/image-generation/z-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-generation-api-reference)
- [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-api-reference)
- [可灵](../../raw/model-api-reference/image-generation/kling-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-api-reference)
- [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-generation-api-reference)
- [可灵-长图生成 API 参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-long-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-long-image-generation-api-reference)
- [Vidu](../../raw/model-api-reference/image-generation/vidu-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-models)
- [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-creative-tools-api-reference)
- [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-generation-api-reference)
- [鞋靴模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/shoe-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/shoe-model-api)
- [人像风格重绘API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/portrait-style-redraw-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-style-redraw-api-reference)
- [虚拟模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md) · [官网](https://help.aliyun.com/zh/model-studio/virtual-model-api-details)
- [创意海报生成API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/creative-poster-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/creative-poster-generation-api)
- [人物实例分割API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-instance-segmentation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-instance-segmentation-api-reference)
- [人物写真生成FaceChain](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/facechain-portrait-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-portrait-generation)
- [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erase-completion-api-reference)
- [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-finetune-api)
- [FaceChain人物写真生成模型计量计费](../../raw/_short/facechain-billing-eb89b38a921f33a8.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-billing)
- [FaceChain人物形象训练快速开始](../../raw/_short/facechain-quick-start-20c922b5dddad051.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-quick-start)
- [人物图像检测API详情](../../raw/_short/facechain-face-detection-api-3fa0c8f9a08beb3a.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-face-detection-api)
- [千问-图像翻译API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-mt-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-image-api)


