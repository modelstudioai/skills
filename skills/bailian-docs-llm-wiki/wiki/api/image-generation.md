# image generation

百炼（Model Studio）图像生成能力覆盖文生图（T2I）、图生图/图像编辑（I2I）、多图参考与组图生成，以及一批面向电商与设计的创意工具。平台同时提供自研模型（千问 Qwen-Image、通义万相 Wan、Z-Image）与第三方模型（可灵 Kling、Vidu），统一通过 DashScope HTTP/SDK 调用，部分模型还支持 OpenAI 兼容协议。调用方式分为同步与异步两类，选型时需同时确认模型能力、输出规格与所属地域。

## 模型体系

入口索引见 [图像生成](../../raw/model-api-reference/image-generation.md)。

| 系列 | 代表模型 | 能力要点 |
| --- | --- | --- |
| 千问 Qwen-Image | `qwen-image-3.0-pro`、`qwen-image-3.0`、`qwen-image-2.1-pro`、`qwen-image-2.1-turbo` | 生成与编辑二合一；2.1 系列 I2I 最多 10 张参考图，可自动输出透明通道图像 |
| 千问（早期） | `qwen-image-2.0-pro`、`qwen-image-2.0` 及快照版 | 文生图与图像编辑分为两套接口，擅长复杂中英文文本渲染 |
| 万相 Wan | `wan2.7-image-pro` / `wan2.7-image`、`wan2.6-image`、`wan2.6-t2i`、`wan2.5-t2i-preview`、`wan2.5-i2i-preview`、`wan2.2-t2i-plus/flash`、`wanx2.1-*`、`wanx-v1` | 2.7 支持文生组图、图生组图、多图参考，Pro 文生图支持 4K；2.6-image 支持图文混排 |
| 万相编辑/工具 | `wanx-image-edit`（通用编辑 2.1）、`wanx-sketch-to-image-lite`（涂鸦）、`wanx-x-painting`（局部重绘） | 风格化、指令编辑、局部重绘、去水印、扩图、超分、上色、线稿生图 |
| Z-Image | `z-image-turbo` | 轻量快速文生图，支持中英文字渲染，固定输出 1 张 |
| 可灵 Kling | `kling/kling-v4-image-generation`、`kling/kling-v3-image-generation`、`kling/kling-v3-omni-image-generation`、`kling/kling-v4-long-image-generation` | 文生图/参考图生图、关联组图与分镜组图；长图模型面向电商详情页与网页设计 |
| Vidu | `vidu/vidu-i2.5-*_reference2image`、`vidu/viduq3.1-fast_reference2image`、`vidu/viduq2-pro_reference2image` 等 | 参考生图、文生图、图片编辑；i2.5 系列支持自定义尺寸、多图输出与透明背景 |
| 创意工具 | `wanx-style-repaint-v1`、`wanx-virtualmodel` / `virtualmodel-v2`、`shoemodel-v1`、`wanx-poster-generation-v1`、`image-instance-segmentation`、`image-erase-completion`、`facechain-*` | 人像风格重绘、虚拟模特/鞋靴试穿、海报排版、实例分割、擦除补全、人物写真训练 |

详细参数以各 API 参考为准，例如 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)、[万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md) 与 [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)。

> **注意**：千问系列存在新旧两套文档。`qwen-image-2.0-*` 的[千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md)与[千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md)已被归入「早期图像模型」，新项目应优先使用 3.0 / 2.1 的生成编辑一体化接口。

## 关键参数

- `model`：模型 ID，第三方模型带前缀（如 `kling/`、`vidu/`）。
- `input.messages` / `input.prompt`：多模态接口用 `messages`（`content` 中混合 `text` 与 `image`），传统异步接口用 `prompt` + `negative_prompt`。
- `parameters.size`：输出尺寸，格式 `宽*高`。各系列约束不同：
  - 千问 3.0/2.1：总像素在 512\*512 ~ 2048\*2048 之间；不传时由模型按提示词推荐。
  - 千问 2.0 文生图默认 2048\*2048；2.0 图像编辑默认总像素接近 1024\*1024，宽高比贴近（最后一张）输入图。
  - 万相 `wan2.6-t2i` / `wan2.5-t2i-preview`：总像素在 1280\*1280 ~ 1440\*1440，宽高比 [1:4, 4:1]，可自由选尺寸（如 768\*2700）。
  - 万相 2.2 及以下：宽高均在 [512, 1440]。
  - `wan2.5-i2i-preview`：不指定时默认总像素 1280\*1280，宽高比跟随（最后一张）输入图。
  - Z-Image：总像素 [512\*512, 2048\*2048]。
- `n` / `series_amount`：出图张数。千问 2.0 支持 1–6 张，Z-Image 固定 1 张；可灵单图 `n` 为 1–9，组图 `series_amount` 为 2–10（v4）或 2–9（omni，v4 可用 `auto`）；Vidu i2.5 支持 1–10 张，其余多为 1 张。
- 参考图：HTTP/HTTPS URL 或 Base64。可灵长图用 `<<<image_1>>>` 在提示词中引用，`skill=ecommerce` 需 1–3 张商品图，`skill=webpage` 最多 1 张风格图 + 1 张主体图并用 `image_type` 区分；输入图要求 JPG/JPEG/PNG、≤30 MB、宽高 ≥300 px、宽高比 2:5~5:2。
- 输出格式：多数模型固定 PNG；Vidu i2.5 支持 PNG/JPEG/WebP。

## 使用方式

### 请求地址

统一使用业务空间专属域名 `https://{WorkspaceId}.<region>.maas.aliyuncs.com`，`{WorkspaceId}` 在控制台「业务空间详情」获取。旧的 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但官方建议迁移。

| 路径 | 适用模型 |
| --- | --- |
| `/api/v1/services/aigc/multimodal-generation/generation` | 千问 3.0/2.1、万相 2.6/2.7、Z-Image |
| `/api/v1/services/aigc/text2image/image-synthesis` | 万相文生图 V1/V2、创意海报生成 |
| `/api/v1/services/aigc/image2image/image-synthesis` | 万相通用编辑 2.1、涂鸦作画、局部重绘、擦除补全、实例分割 |
| `/api/v1/services/aigc/image-generation/generation` | 可灵、Vidu、人像风格重绘 |
| `/api/v1/services/aigc/virtualmodel/generation` | 虚拟模特、鞋靴模特 |
| `/api/v1/services/vision/facedetection/detect`、`/api/v1/fine-tunes` | FaceChain 人物图像检测、人物形象训练 |

### 同步 vs 异步

- **同步**：一次请求返回结果。千问生成编辑一体化接口、`wan2.6`/`wan2.7`、`z-image-turbo` 支持；千问还支持 OpenAI 兼容协议。
- **异步**：请求头带 `X-DashScope-Async: enable`，先创建任务拿 `output.task_id`，再轮询查询。万相 2.5 及以下、V1、全部创意工具、可灵与 Vidu 均为异步。缺少该头会报 `current user api does not support synchronous calls`。
- 耗时参考：可灵图像生成约 1–2 分钟，长图生成约 2–5 分钟。

### 调用准备

1. 获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`；使用 SDK 时安装 DashScope Python/Java SDK。
2. 第三方模型（可灵、Vidu）需先在控制台模型市场「立即开通」并确认授权。
3. 确认模型、Endpoint、API Key 属于同一地域。

```bash
export DASHSCOPE_API_KEY="YOUR_API_KEY"
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"wan2.7-image","input":{"messages":[{"role":"user","content":[{"text":"一只在窗台晒太阳的橘猫"}]}]},"parameters":{"size":"1328*1328"}}'
```

## 限制与注意事项

- **地域隔离**：华北2（北京）、新加坡、美国（弗吉尼亚）等地域的 API Key 与请求地址不可混用，跨地域调用会鉴权失败。万相 V1、通用编辑 2.1、涂鸦、局部重绘及全部创意工具**仅支持北京地域**；万相 2.6 的全球部署范围（法兰克福）仅支持异步调用。
- **结果 URL 有效期 24 小时**，需及时下载转存。
- **限流**：创意工具类普遍为任务下发 QPS 2、同时处理中任务数 1（主账号与 RAM 子账号共用）；`facechain-facedetect` 为同步接口，QPS 5。
- **仅免费体验的模型**：`wanx-x-painting`、`wanx-virtualmodel`、`virtualmodel-v2`、`shoemodel-v1`、`wanx-poster-generation-v1`、`image-instance-segmentation`、`image-erase-completion` 免费额度（多为 500 张）用尽后不可调用且不支持付费，官方建议改用千问图像编辑或万相 2.1 图像编辑替代。
- **FaceChain**：需 1–10 张单人正面照（人脸 >128\*128，图像 256\*256 ~ 4096\*4096、≤5 MB），先训练获得 resource 再生成写真；`facechain-finetune` 2.5 元/次，免费 50 次、有效期 90 天。
- **官网 ≠ API**：万相官网功能与 API 能力可能存在差异，以 API 文档为准。

> **注意**：`wan2.6-image` 主打图像编辑与图文混排，纯文生图场景官方建议改用 `wan2.6-t2i`（见 [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md)）；不要按模型版本号高低直接推断能力覆盖范围。

> **注意**：[图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md)中的示例仍使用旧域名 `https://dashscope.aliyuncs.com`，与其余文档推荐的业务空间专属域名不一致，接入时建议统一改为 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`。

> **注意**：万相文生图 V1（`wanx-v1`）已被标注为推荐迁移至 V2；千问 2.0 系列快照版（如 `qwen-image-2.0-pro-2026-04-22`）与不带日期的别名能力会随版本滚动更新，对输出稳定性有要求的场景应锁定具体快照版本。

## 来源文档

- [图像生成](../../raw/model-api-reference/image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation)
- [千问](../../raw/model-api-reference/image-generation/qwen-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api-reference)
- [千问-早期图像模型](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-qwen-image-models)
- [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-generation-and-editing-api-reference)
- [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-edit-api)
- [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-api-reference)
- [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api)
- [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-v2-api-reference)
- [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-and-editing-api-reference)
- [万相-文生图V1版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-api-reference)
- [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-api-reference)
- [万相-通用图像编辑API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-image-edit-api-reference)
- [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-5-image-edit-api-reference)
- [万相-涂鸦作画API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-sketch-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-sketch-to-image-api-reference)
- [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-api-reference)
- [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vary-region-api-reference)
- [Z-Image](../../raw/model-api-reference/image-generation/z-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-generation-api-reference)
- [可灵-长图生成 API 参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-long-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-long-image-generation-api-reference)
- [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-generation-api-reference)
- [可灵](../../raw/model-api-reference/image-generation/kling-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-api-reference)
- [Vidu](../../raw/model-api-reference/image-generation/vidu-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-models)
- [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-generation-api-reference)
- [人像风格重绘API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/portrait-style-redraw-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-style-redraw-api-reference)
- [虚拟模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md) · [官网](https://help.aliyun.com/zh/model-studio/virtual-model-api-details)
- [鞋靴模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/shoe-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/shoe-model-api)
- [创意海报生成API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/creative-poster-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/creative-poster-generation-api)
- [人物实例分割API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-instance-segmentation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-instance-segmentation-api-reference)
- [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-creative-tools-api-reference)
- [人物写真生成FaceChain](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/facechain-portrait-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-portrait-generation)
- [FaceChain人物形象训练快速开始](../../raw/_short/facechain-quick-start-20c922b5dddad051.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-quick-start)
- [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-finetune-api)
- [FaceChain人物写真生成模型计量计费](../../raw/_short/facechain-billing-eb89b38a921f33a8.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-billing)
- [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erase-completion-api-reference)
- [人物图像检测API详情](../../raw/_short/facechain-face-detection-api-3fa0c8f9a08beb3a.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-face-detection-api)


