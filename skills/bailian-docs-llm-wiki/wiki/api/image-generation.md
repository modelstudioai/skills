# image generation

百炼平台的图像生成能力覆盖文生图（T2I）、图生图/图像编辑（I2I）、多图参考与组图生成，以及局部重绘、擦除补全、人像/商品类创意工具等垂直场景。模型来源包括通义千问（Qwen-Image）、通义万相（Wan/WanX）、Z-Image 自研系列，以及可灵、Vidu 等第三方模型。各系列均通过 DashScope HTTP/SDK 调用，部分新模型同时提供 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)；调用前需确认**模型、Endpoint、API Key 属于同一地域**。

## 模型体系与能力

### 千问 Qwen-Image

统一模型同时支持 T2I 与 I2I，是当前推荐的主力系列，详见 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)。

| 模型 | 说明 |
| --- | --- |
| `qwen-image-3.0-pro` / `qwen-image-3.0` | 3.0 系列，T2I + I2I；标准版兼顾质量与速度 |
| `qwen-image-2.1-pro` / `qwen-image-2.1-turbo` | I2I 最多支持 10 张参考图；可根据提示词自动输出带透明通道的图像 |

- 输出分辨率：T2I/I2I 总像素均需在 `512*512` ~ `2048*2048` 之间；不指定 `size` 时由模型按提示词推荐分辨率。
- 输出格式：PNG。
- 接入方式：OpenAI 兼容（仅同步）、DashScope 协议等，模型能力一致。

早期版本拆分为独立的文生图与图像编辑模型（`qwen-image-2.0-pro`、`qwen-image-2.0` 及其快照版），分别见 [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md) 与 [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md)。该系列擅长复杂文本渲染、多行/段落级图文混排，单次可输出 1–6 张图。

> **注意**：早期千问文档中 `qwen-image-2.0-pro` 标注"当前与 `qwen-image-2.0-pro-2026-04-22` 能力相同"，但同一表格又将 `qwen-image-2.0-pro-2026-06-22` 标为推荐版本，别名指向存在滞后。生产环境建议显式锁定带日期的快照版本，避免别名切换导致效果漂移。

> **注意**：默认分辨率在两类文档中不一致——文生图默认 `2048*2048`，图像编辑默认总像素接近 `1024*1024` 且宽高比跟随（最后一张）输入图；而 3.0/2.1 统一模型文档描述为"由模型自动推荐"。对尺寸敏感的场景请始终显式传 `size`。

### 通义万相 Wan

万相按能力拆分为多条产品线：

| 方向 | 代表模型 | 关键规格 |
| --- | --- | --- |
| 文生图 V2 | `wan2.6-t2i`、`wan2.5-t2i-preview` | 总像素 `[1280*1280, 1440*1440]`，宽高比 `[1:4, 4:1]`，可自由选尺寸 |
| 文生图 V2（旧） | `wan2.2-t2i-flash/plus`、`wanx2.1-t2i-turbo/plus`、`wanx2.0-t2i-turbo` | 宽高均在 `[512, 1440]` 像素 |
| 文生图 V1 | `wanx-v1` | 中英双语、多风格、支持参考图迁移；仅北京地域 |
| 生成与编辑 2.7 | `wan2.7-image-pro`、`wan2.7-image` | 文生图、文生组图、图生组图、图像编辑、多图参考 |
| 生成与编辑 2.6 | `wan2.6-image` | 图像编辑、图文混排输出 |
| 通用图像编辑 2.5 | `wan2.5-i2i-preview` | 单图编辑、多图融合；默认总像素 `1280*1280` |
| 通用图像编辑 2.1 | `wanx-image-edit` 系列 | 风格化、指令编辑、局部重绘、去水印、扩图、超分、上色、线稿生图 |
| 涂鸦作画 / 局部重绘 | `wanx-sketch-to-image-lite`、`wanx-x-painting` | 手绘图 + 文本；原图 + 涂抹 mask + prompt |

尺寸与调用方式细节见 [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md) 和 [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)。

> **注意**：`wan2.7-image-pro` 的 4K 输出**仅限文生图（非组图）**场景，图像编辑与组图生成最高 2K。

> **注意**：`wan2.6-image` 与 `wan2.6-t2i` 定位不同——纯文生图应使用 `wan2.6-t2i`（文生图 V2 接口），`wan2.6-image` 面向编辑与图文混排。两者 Endpoint 与参数结构不同，不可直接互换 model 名。

> **注意**：万相官网（tongyi.aliyun.com/wan）展示的能力与 API 实际支持范围可能不一致，集成时以 API 参考文档为准。

### Z-Image

`z-image-turbo` 为轻量高速文生图模型，支持中英文字渲染，总像素范围 `[512*512, 2048*2048]`，输出 PNG，**固定 1 张**。适合对延迟敏感、批量出图的场景，详见 [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md)。

### 第三方模型：可灵 / Vidu

需先在百炼控制台模型市场**开通对应服务并确认授权**，再使用北京地域 API Key 调用。

- 可灵：`kling/kling-v4-image-generation`（2k/4k/8k，多图输入、关联组图）、`kling/kling-v3-image-generation`（1k/2k，单参考图）、`kling/kling-v3-omni-image-generation`（1k/2k/4k，分镜组图）。宽高比通过枚举值指定（如 `16:9`、`9:16`、`1:1`、`21:9`、`auto`）。参见 [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md)。
- 可灵长图：`kling/kling-v4-long-image-generation`，生成电商详情页或网页设计长图，每次任务返回**一张完整长图**，耗时约 2–5 分钟。参见 [可灵-长图生成 API 参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-long-image-generation-api-reference.md)。
- Vidu：`vidu/vidu-i2.5-*_reference2image`（自定义尺寸，最长边 ≤3840，1–10 张，PNG/JPEG/WebP，支持透明背景）、`vidu/vidu-image*`、`vidu/viduq3*`、`vidu/viduq2*`（1K/2K/4K，固定 1 张 PNG）。参见 [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md)。

### 创意工具类

| 能力 | 模型 | 状态 |
| --- | --- | --- |
| 人像风格重绘 | `wanx-style-repaint-v1` | 0.12 元/张，仅 HTTP，无 SDK |
| 虚拟模特 | `wanx-virtualmodel`、`virtualmodel-v2` | 仅免费体验 |
| 鞋靴模特 | `shoemodel-v1` | 仅免费体验 |
| 创意海报生成 | `wanx-poster-generation-v1` | 仅免费体验 |
| 人物实例分割 | `image-instance-segmentation` | 仅免费体验 |
| 图像擦除补全 | `image-erase-completion` | 仅免费体验 |
| 人物写真 FaceChain | `facechain-facedetect` + `facechain-finetune` | 检测限时免费；训练 2.5 元/次 |

> **注意**：上表中标注"仅免费体验"的模型（含 `wanx-x-painting` 局部重绘）**免费额度用尽后不可调用，也不支持付费**。新项目不要依赖这些接口，官方推荐迁移到千问图像编辑或万相 2.1 图像编辑；海报生成迁移到通用文生图模型。

## 关键参数

不同系列参数结构差异较大，以下为跨模型的通用要点：

- `model`（必填）：模型 ID。第三方模型带厂商前缀，如 `kling/...`、`vidu/...`。
- `input`：输入内容。传统万相/创意工具使用 `input.prompt`、`input.base_image_url`、`input.mask_image_url` 等扁平字段；千问统一模型、万相 2.6/2.7、Z-Image、可灵、Vidu 使用 `input.messages[].content[]` 多模态数组（`text` / `image`）。
- `parameters.size`：输出尺寸，格式 `宽*高`。各模型约束不同（见上文规格表），超出总像素或宽高比范围会报参数错误。
- `parameters.n`：输出张数。千问早期系列 1–6；可灵单图模式 1–9；Vidu i2.5 系列 1–10；Z-Image 固定 1。
- `series_amount`：可灵组图模式的组图张数（v4 支持 2–10 或 `auto`，v3-omni 支持 2–9）。
- 图像输入：支持 HTTP/HTTPS URL 或 Base64。可灵长图要求 JPG/JPEG/PNG、≤30 MB、宽高 ≥300 px、宽高比 2:5–5:2。
- 可灵长图专用：`skill`（`ecommerce` / `webpage`）、`image_type`（`style` / `subject`，仅网页设计且传参考图时必填）；提示词中用 `<<<image_1>>>` 引用参考图，序号对应 `content` 数组中图片出现顺序。

> **注意**：可灵长图**不支持** `input.element_list` 主体列表，传入会返回 `InvalidParameter`；网页设计的主体参考需通过 `content` 中的 `image_type=subject` 表达。电商详情页则必须提供 1–3 张商品图，且不可传 `image_type`。

## 使用方式

### 前置准备

1. 获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。
2. 确认目标模型在所选地域可用（各地域模型列表与价格不同）。
3. 第三方模型（可灵、Vidu）需先在控制台开通服务。
4. 使用 SDK 时安装 DashScope SDK（Python / Java）。
5. 获取业务空间 ID，替换请求 URL 中的 `{WorkspaceId}`。

### 地域与域名

华北2（北京）、新加坡地域推荐使用业务空间专属域名：

- 北京：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
- 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`
- 美国（弗吉尼亚）：`https://{WorkspaceId}.us-east-1.maas.aliyuncs.com`（万相 2.6 支持）

旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但建议迁移。**跨地域混用 API Key 与 Endpoint 会导致鉴权失败或服务报错。**

> **注意**：[图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md) 的请求示例仍写死旧域名 `https://dashscope.aliyuncs.com/...`，与同页"建议迁移至业务空间专属域名"的提示不一致。以专属

## 来源文档

- [千问](../../raw/model-api-reference/image-generation/qwen-image-api-reference.md)
- [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)
- [千问-早期图像模型](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models.md)
- [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md)
- [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md)
- [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md)
- [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md)
- [万相-文生图V1版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md)
- [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md)
- [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)
- [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md)
- [万相-涂鸦作画API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-sketch-to-image-api-reference.md)
- [万相-通用图像编辑API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-image-edit-api-reference.md)
- [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md)
- [Z-Image](../../raw/model-api-reference/image-generation/z-image-generation-api-reference.md)
- [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md)
- [可灵](../../raw/model-api-reference/image-generation/kling-image-api-reference.md)
- [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md)
- [可灵-长图生成 API 参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-long-image-generation-api-reference.md)
- [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md)
- [Vidu](../../raw/model-api-reference/image-generation/vidu-image-models.md)
- [人像风格重绘API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/portrait-style-redraw-api-reference.md)
- [虚拟模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md)
- [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md)
- [鞋靴模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/shoe-model-api.md)
- [创意海报生成API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/creative-poster-generation-api.md)
- [人物实例分割API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-instance-segmentation-api-reference.md)
- [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md)
- [FaceChain人物形象训练快速开始](../../raw/_short/facechain-quick-start-20c922b5dddad051.md)
- [人物写真生成FaceChain](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/facechain-portrait-generation.md)
- [人物图像检测API详情](../../raw/_short/facechain-face-detection-api-3fa0c8f9a08beb3a.md)
- [FaceChain人物写真生成模型计量计费](../../raw/_short/facechain-billing-eb89b38a921f33a8.md)
- [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md)


