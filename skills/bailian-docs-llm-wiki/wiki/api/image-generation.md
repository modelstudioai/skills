# image generation

百炼平台的图像生成能力覆盖文生图（T2I）、图生图/图像编辑（I2I）、多图参考与组图生成、图像翻译，以及一批面向电商与设计场景的创意工具。模型来源包括自研的千问（Qwen-Image）、万相（Wan/WanX）、Z-Image，以及第三方托管的可灵（Kling）与 Vidu。调用方式分为 HTTP 同步、HTTP 异步（创建任务 + 轮询）与 DashScope SDK，部分千问模型还支持 OpenAI 兼容协议。

## 支持的模型与功能

### 千问 Qwen-Image

新一代模型将文生图与图像编辑合并为同一接口，见 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)：

| 模型 | 说明 | 输出规格 |
| --- | --- | --- |
| `qwen-image-3.0-pro` / `qwen-image-3.0` | T2I + I2I，3.0 标准版兼顾质量与速度 | 总像素 512\*512 ~ 2048\*2048，PNG |
| `qwen-image-2.1-pro` / `qwen-image-2.1-turbo` | I2I 最多 10 张参考图；可按提示词自动输出带透明通道的图像 | 同上 |

不指定 `size` 时，3.0 系列由模型根据提示词自动推荐分辨率。

早期模型仍可用，分为独立的文生图与编辑接口：[千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md)（`qwen-image-2.0-pro`、`qwen-image-2.0` 及日期快照版本，擅长复杂文本渲染、多行/段落级排版，单次出图 1–6 张）与 [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md)（多图输入输出，改字、增删移动物体、风格迁移）。

图像翻译单独成模型：`qwen-mt-image-2.0`（55 语种互译，支持术语干预、敏感词过滤、商品主体检测，北京 + 新加坡）与 `qwen-mt-image`（仅中/英与其他语种互译，不支持非中英语种直译，仅北京），输出 JPG，同步调用。

### 万相 Wan

| 模型 | 能力 | 输出规格 |
| --- | --- | --- |
| `wan2.7-image-pro` / `wan2.7-image` | 文生图、文生组图、图生组图、图像编辑、多图参考；pro 的非组图文生图支持 4K | PNG，尺寸见 `size` |
| `wan2.6-image` | 图像编辑、图文混排输出 | PNG |
| `wan2.6-t2i` / `wan2.5-t2i-preview` | 纯文生图，可在像素面积与宽高比约束内自由选尺寸 | 总像素 [1280\*1280, 1440\*1440]，宽高比 [1:4, 4:1] |
| `wan2.2-t2i-flash/plus`、`wanx2.1-t2i-turbo/plus`、`wanx2.0-t2i-turbo` | 文生图 | 宽高均在 [512, 1440] |
| `wan2.5-i2i-preview` | 单图编辑、多图融合，主体一致 | PNG，默认总像素 1280\*1280，宽高比跟随（最后一张）输入图 |
| `wanx-image-edit`（2.1） | 风格化、指令编辑、局部重绘、去文字水印、扩图、超分、上色、线稿生图 | 仅北京 |
| `wanx-sketch-to-image-lite` | 涂鸦作画 | 0.06 元/张，仅北京 |
| `wanx-x-painting` | 图像局部重绘（原图 + 涂抹图 + [prompt](../guides/prompt.md)） | 仅免费体验 |
| `wanx-v1` | 文生图 V1，中英文双语、多风格、参考图迁移 | 仅北京，已推荐迁移 V2 |

纯文生图场景应优先选 `wan2.6-t2i` 而非 `wan2.6-image`，详见 [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md) 与 [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)。

### Z-Image

`z-image-turbo`：轻量文生图模型，出图快，支持中英文字渲染；总像素 [512\*512, 2048\*2048]，PNG，固定输出 1 张。参见 [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md)。

### 第三方模型（需先在模型市场开通）

- **可灵**：`kling/kling-v4-image-generation`（2k/4k/8k，9 种宽高比，单图 `n`=1–9，组图 `series_amount`=2–10 或 `auto`）、`kling/kling-v3-image-generation`（1k/2k，仅单图参考）、`kling/kling-v3-omni-image-generation`（1k/2k/4k，多图参考、分镜组图）。另有 `kling/kling-v4-long-image-generation` 生成电商详情页/网页长图，每次任务返回一张完整长图，耗时约 2–5 分钟。见 [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md)。
- **Vidu**：`vidu/vidu-i2.5-fos_reference2image`、`vidu/vidu-i2.5-solis_reference2image` 支持自定义尺寸（最长边 ≤3840）、1–10 张、PNG/JPEG/WebP 与透明背景；`vidu-image*`、`viduq3*`、`viduq2*` 系列为 1K/2K/4K、固定 1 张 PNG。均为北京地域，异步调用。见 [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md)。

### 创意工具（均限华北2·北京）

人像风格重绘 `wanx-style-repaint-v1`（0.12 元/张）、虚拟模特 `wanx-virtualmodel` / `virtualmodel-v2`、鞋靴模特 `shoemodel-v1`、创意海报 `wanx-poster-generation-v1`、人物实例分割 `image-instance-segmentation`、图像擦除补全 `image-erase-completion`、人物写真 FaceChain（`facechain-facedetect` + `facechain-finetune`）。入口见 [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md)。

FaceChain 流程：图像检测（可选前置校验，同步接口）→ 打包上传文件获取 `file_id` → 调用 `/api/v1/fine-tunes` 训练形象（异步，2.5 元/次）→ 基于 resource 生成写真。训练需 1–10 张单人正面照，人脸 >128\*128，图像分辨率 256\*256 ~ 4096\*4096、≤5MB。参见 [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md)。

## 关键参数

- `model`：模型 ID，第三方模型带厂商前缀（如 `kling/...`、`vidu/...`）。
- `size`：输出分辨率，格式 `宽*高`。各模型约束不同（总像素区间 / 单边区间 / 宽高比区间），不传时按模型默认策略推断。
- `n`：出图张数。千问早期模型 1–6；可灵单图模式 1–9；Vidu i2.5 系列 1–10，其余固定 1；Z-Image 固定 1。
- `series_amount`：可灵组图张数（v4 为 2–10 或 `auto`，v3-omni 为 2–9）。
- 参考图：通过 URL 或 Base64 传入。千问 2.1 系列最多 10 张；可灵长图用 `<<<image_1>>>` 在提示词中引用，`skill=ecommerce` 需 1–3 张商品图，`skill=webpage` 最多 1 张风格图 + 1 张主体图（用 `image_type` 区分），图片 ≤30MB、宽高 ≥300px、宽高比 2:5~5:2。
- 请求头：`Content-Type: application/json`、`Authorization: Bearer <API Key>`；异步接口必须带 `X-DashScope-Async: enable`，缺失会报 `current user api does not support synchronous calls`。

## 使用方式

### 地域与域名

模型、Endpoint、API Key 必须属于同一地域，跨地域调用会鉴权失败。北京、新加坡、弗吉尼亚各有独立 Key 与地址。推荐使用业务空间专属域名：

- 北京：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
- 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`
- 弗吉尼亚：`https://{WorkspaceId}.us-east-1.maas.aliyuncs.com`

`{WorkspaceId}` 在控制台「业务空间详情」查看，旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用。

### 常见 Endpoint 路径

| 路径 | 适用模型 |
| --- | --- |
| `/api/v1/services/aigc/multimodal-generation/generation` | wan2.6-image、wan2.7-image 系列 |
| `/api/v1/services/aigc/text2image/image-synthesis` | wanx-v1、创意海报 |
| `/api/v1/services/aigc/image2image/image-synthesis` | qwen-mt-image、人物实例分割、图像擦除补全 |
| `/api/v1/services/aigc/image-generation/generation` | 可灵、Vidu、人像风格重绘 |
| `/api/v1/services/aigc/virtualmodel/generation` | 虚拟模特、鞋靴模特 |
| `/api/v1/fine-tunes` | facechain-finetune |

### 同步 vs 异步

- **同步**：一次请求返回结果。wan2.6/wan2.7 image、z-image-turbo、qwen-mt-image、facechain-facedetect 支持。
- **异步**：`创建任务 → 拿 task_id → 轮询查询`。wan2.5 及以下文生图、全部创意工具、可灵与 Vidu 只支持异步。可灵普通生图约 1–2 分钟，长图 2–5 分钟。
- **SDK**：DashScope Python / Java SDK 覆盖多数模型；人像风格重绘仅提供 HTTP API，无 SDK。千问图像生成与编辑额外支持 OpenAI 兼容协议。

## 限制与注意事项

- **结果 URL 有效期 24 小时**，需及时转存到自有存储。
- **免费体验模型不可付费续用**：`wanx-x-painting`、`image-instance-segmentation`、`image-erase-completion`、`shoemodel-v1`、`wanx-virtualmodel`/`virtualmodel-v2`、`wanx-poster-generation-v1` 免费额度（多为 500 张）用尽后即不可调用，应迁移到千问图像编辑或万相 2.1 图像编辑。
- **限流**：多数创意工具任务下发 QPS=2、同时处理中任务数=1（主账号与 RAM 子账号共用）；`facechain-facedetect` QPS=5（同步无并发限制），`facechain-finetune` QPS=2、并发 1。
- **第三方模型需开通**：可灵、Vidu 必须在百炼模型市场点击「立即开通」并授权后才能调用。

> **注意**：默认分辨率在不同千问文档中不一致——[千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md) 中 `qwen-image-2.0-pro` 默认 2048\*2048，而 [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md) 中同名模型默认总像素接近 1024\*1024 且跟随输入图宽高比；3.0 系列则改为由模型自动推荐。生产环境建议显式传 `size`，不要依赖默认值。

> **注意**：万相文生图 V2 文档中，模型表格标注 wan2.2 及以下"宽高均在 [512, 1440]"，但同页说明文字写"2.2 及以下版本单边上限 1400"。以实际接口校验为准，建议按 1400 保守取值。

> **注意**：`qwen-image-2.0-pro` 别名在文档中标注"当前与 qwen-image-2.0-pro-2026-04-22 能力相同"，但同时推荐更新的 `qwen-image-2.0-pro-2026-06-22`。别名指向可能滞后于最新快照，对效果敏感的业务应锁定带日期的版本号。

> **注意**：部分旧文档（如 [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md)）示例仍使用 `https://dashscope.aliyuncs.com`，未同步为业务空间专属域名。旧域名可用，但新接入建议统一使用 `{WorkspaceId}` 域名以获得更好的稳定性。

> **注意**：万相官网（tongyi.aliyun.com/wan）的功能与 API 能力存在差异，集成时以 API 文档为准；同时各地域支持的模型列表不同，调用前先核对地域模型清单与价格。

## 来源文档

- [图像生成](../../raw/model-api-reference/image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation)
- [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-generation-and-editing-api-reference)
- [千问](../../raw/model-api-reference/image-generation/qwen-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api-reference)
- [千问-早期图像模型](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-qwen-image-models)
- [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-edit-api)
- [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api)
- [千问-图像翻译API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-mt-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-image-api)
- [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-api-reference)
- [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-v2-api-reference)
- [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-api-reference)
- [万相-文生图V1版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-api-reference)
- [万相-通用图像编辑API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-image-edit-api-reference)
- [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-and-editing-api-reference)
- [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vary-region-api-reference)
- [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-5-image-edit-api-reference)
- [万相-涂鸦作画API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-sketch-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-sketch-to-image-api-reference)
- [Z-Image](../../raw/model-api-reference/image-generation/z-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-generation-api-reference)
- [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-api-reference)
- [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-generation-api-reference)
- [可灵-长图生成 API 参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-long-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-long-image-generation-api-reference)
- [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-creative-tools-api-reference)
- [人物实例分割API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-instance-segmentation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-instance-segmentation-api-reference)
- [创意海报生成API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/creative-poster-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/creative-poster-generation-api)
- [鞋靴模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/shoe-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/shoe-model-api)
- [虚拟模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md) · [官网](https://help.aliyun.com/zh/model-studio/virtual-model-api-details)
- [人像风格重绘API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/portrait-style-redraw-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-style-redraw-api-reference)
- [人物写真生成FaceChain](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/facechain-portrait-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-portrait-generation)
- [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erase-completion-api-reference)
- [FaceChain人物形象训练快速开始](../../raw/_short/facechain-quick-start-20c922b5dddad051.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-quick-start)
- [人物图像检测API详情](../../raw/_short/facechain-face-detection-api-3fa0c8f9a08beb3a.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-face-detection-api)
- [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-finetune-api)
- [FaceChain人物写真生成模型计量计费](../../raw/_short/facechain-billing-eb89b38a921f33a8.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-billing)
- [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-generation-api-reference)
- [Vidu](../../raw/model-api-reference/image-generation/vidu-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-models)
- [可灵](../../raw/model-api-reference/image-generation/kling-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-api-reference)


