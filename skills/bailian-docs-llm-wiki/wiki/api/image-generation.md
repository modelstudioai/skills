# image generation

百炼平台的图像生成能力涵盖文生图（T2I）、图生图/图像编辑（I2I）、多图融合、组图生成及垂直创意工具，由千问（Qwen-Image）、万相（Wan/WanX）、Z-Image 三个自研系列与可灵、Vidu 两个第三方系列提供。各模型通过 DashScope HTTP API 或 SDK 调用，部分新模型同时支持 OpenAI Images 兼容协议；调用方式分为同步与异步两类，需按模型选择。

## 支持的模型与功能

### 千问 Qwen-Image

新一代统一模型将文生图与图像编辑合并到同一模型 ID，详见 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)：

| 模型 | 说明 |
| --- | --- |
| `qwen-image-3.0-pro` / `qwen-image-3.0` | T2I + I2I，Pro 质量优先，标准版兼顾速度 |
| `qwen-image-2.1-pro` / `qwen-image-2.1-turbo` | I2I 最多传入 10 张参考图；可根据提示词自动输出带透明通道的图像 |

早期版本仍可用，但生成与编辑分属不同文档：[千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md)（`qwen-image-2.0-pro`、`qwen-image-2.0` 及日期快照）与 [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md)。该系列擅长复杂文本渲染、多行段落级图文混排。

> **注意**：`qwen-image-2.0-pro` 在文生图文档中默认分辨率为 2048\*2048，而在图像编辑文档中默认总像素接近 1024\*1024 且宽高比跟随输入图（多图时取最后一张）。同名模型的默认行为随任务类型不同，不要假设一致。另外 `qwen-image-2.0-pro` 当前指向 `2026-04-22` 快照，而推荐列表同时标注了 `2026-06-22`，生产环境建议锁定具体日期版本。

### 万相 Wan / WanX

- **通用生成与编辑**：`wan2.7-image-pro` / `wan2.7-image` 支持文生图、文生组图、图生组图、图像编辑、多图参考生成，Pro 版文生图支持 4K；`wan2.6-image` 侧重图像编辑与图文混排输出。参见 [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)。
- **纯文生图**：`wan2.6-t2i`、`wan2.5-t2i-preview`、`wan2.2-t2i-flash/plus`、`wanx2.1-t2i-turbo/plus`、`wanx2.0-t2i-turbo`，参见 [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md)。V1 版 `wanx-v1` 已不推荐，仅限北京地域。
- **图像编辑**：`wan2.5-i2i-preview` 支持单图编辑与多图融合（[万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md)）；`wanx-image-edit` 系列以 function 区分风格化、指令编辑、局部重绘、去水印、扩图、超分、上色、线稿生图等（[万相-通用图像编辑API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-image-edit-api-reference.md)）。
- **专用能力**：涂鸦作画 `wanx-sketch-to-image-lite`、局部重绘 `wanx-x-painting`。

> **注意**：`wan2.6-image` 文档明确建议纯文生图场景改用 `wan2.6-t2i`，两者虽同属 2.6 但定位不同。分辨率约束也随版本变化：wan2.5/2.6 按总像素面积 + 宽高比 \[1:4, 4:1] 约束（可出现 768\*2700 这类尺寸），wan2.2 及以下则是宽高各自限制在 \[512, 1440]。

### Z-Image

`z-image-turbo` 为轻量文生图模型，出图快、支持中英文字渲染，总像素范围 \[512\*512, 2048\*2048]，固定输出 1 张 PNG。参见 [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md)。

### 可灵 Kling（第三方）

需在控制台模型市场单独开通并授权，仅北京地域。

- `kling/kling-v4-image-generation`：2k/4k/8k，9 种宽高比含 `auto`，单图 `n`=1~9，组图 `series_amount`=2~10 或 `auto`。
- `kling/kling-v3-omni-image-generation`：1k/2k/4k，支持多图输入与分镜组图。
- `kling/kling-v3-image-generation`：1k/2k，仅单图参考。
- `kling/kling-v4-long-image-generation`：电商详情页/网页设计长图，每次返回一张完整长图，耗时约 2~5 分钟。参见 [可灵-长图生成 API 参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-long-image-generation-api-reference.md)。

### Vidu（第三方）

`vidu/vidu-i2.5-fos_reference2image`、`vidu/vidu-image*_reference2image`、`vidu/viduq3-fast_reference2image`、`vidu/viduq2-pro_reference2image` 等，统一支持文生图、参考生图与图片编辑。i2.5 系列可自定义尺寸（最长边 ≤3840）、一次出 1~10 张、支持 PNG/JPEG/WebP 与透明背景；其余多为固定 1 张 PNG。参见 [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md)。

### 创意工具

人像风格重绘（`wanx-style-repaint-v1`）、虚拟模特（`wanx-virtualmodel`、`virtualmodel-v2`）、鞋靴模特（`shoemodel-v1`）、创意海报（`wanx-poster-generation-v1`）、人物实例分割、图像擦除补全，以及基于 LoRA 训练的人物写真 FaceChain。入口见 [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md)。

> **注意**：`wanx-x-painting`、`wanx-virtualmodel`、`virtualmodel-v2`、`shoemodel-v1`、`wanx-poster-generation-v1`、`image-instance-segmentation`、`image-erase-completion` 目前**仅供免费体验**（多数为 500 张额度），额度耗尽后不可调用且不支持付费。官方建议迁移到千问图像编辑或万相 2.1 图像编辑。新项目不要依赖这些模型。

## 关键参数

| 参数 | 说明 |
| --- | --- |
| `model` | 模型 ID，第三方模型带前缀（如 `kling/`、`vidu/`） |
| `input.messages` / `input.prompt` | 新协议用 messages（content 数组混合 text 与 image），旧协议用 prompt + ref_img |
| `parameters.size` | 输出尺寸，格式 `宽*高`；不传时各模型默认策略不同 |
| `parameters.n` | 出图张数，千问 2.0 系列 1~6，可灵 1~9，Z-Image 固定 1 |
| `parameters.series_amount` | 可灵组图张数 |
| `parameters.watermark` | 是否添加水印（部分模型支持） |
| `X-DashScope-Async: enable` | 异步调用必需的请求头，缺失会报 `current user api does not support synchronous calls` |

图像输入普遍支持 HTTP/HTTPS URL 或 Base64。可灵长图对参考图有硬性规格：JPG/JPEG/PNG、≤30 MB、宽高均 ≥300 px、宽高比 2:5~5:2；电商场景必须传 1~3 张商品图，网页场景可选且需用 `image_type` 区分 `style` / `subject`。

## 使用方式

### 接入协议

1. **OpenAI 兼容**：已有 OpenAI Images SDK 的应用只需切换 `base_url` 与 `model`，千问图像生成与编辑支持此方式（仅同步）。
2. **DashScope HTTP**：通用性最好，全部模型支持。
3. **DashScope SDK**：Python / Java，部分创意工具（如人像风格重绘）**仅提供 HTTP，无 SDK**。

### 同步 vs 异步

- **同步**：一次请求返回结果。适用于 `wan2.7-image*`、`wan2.6-image`、`wan2.6-t2i`、`z-image-turbo`、千问图像生成与编辑、FaceChain 人脸检测。端点通常为 `/api/v1/services/aigc/multimodal-generation/generation`。
- **异步**：`创建任务 → 拿 task_id → 轮询查询`。适用于 wan2.5 及以下文生图、全部 V1/创意工具、可灵、Vidu。端点按能力区分，如 `text2image/image-synthesis`、`image2image/image-synthesis`、`image-generation/generation`、`virtualmodel/generation`。

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/text2image/image-synthesis" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-Async: enable" \
  -d '{"model":"wan2.2-t2i-plus","input":{"prompt":"..."},"parameters":{"size":"1024*1024","n":1}}'
```

> **注意**：`wan2.6-t2i` 支持 HTTP 同步调用，而 wan2.5 及以下版本**不支持同步**，只能异步。升级模型时若沿用异步代码可正常工作，反之则需改造。

### 前置准备

1. 获取对应地域的 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。
2. 使用 SDK 时安装 DashScope SDK。
3. 第三方模型（可灵、Vidu）需先在控制台模型市场开通服务。
4. 获取业务空间 ID，替换请求 URL 中的 `{WorkspaceId}`。

## 限制和注意事项

**地域隔离**：模型、Endpoint URL、API Key 必须属于同一地域，跨地域调用直接失败。华北2（北京）、新加坡、美国（弗吉尼亚）各有独立 Key 与地址。多数早期模型与全部创意工具**仅限北京地域**。

**域名迁移**：建议从 `https://dashscope.aliyuncs.com` 迁移至业务空间专属域名 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`（新加坡为 `.ap-southeast-1.maas.aliyuncs.com`），性能与稳定性更好，旧域名仍可用。

> **注意**：[图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md) 的示例仍使用旧域名 `dashscope.aliyuncs.com`，与其他文档不一致，实际接入时请统一使用新域名。

**结果时效**：异步任务返回的图像 URL 有效期 **24 小时**，需及时下载转存，不可作为长期资源链接。

**限流**：以主账号 + RAM 子账号合并计算，模型间独立。创意工具类普遍为下发接口 QPS 2、同时处理中任务数 1；FaceChain 人脸检测 QPS 5（同步无并发限制），形象训练 QPS 2、并发 1。高并发场景需自行做队列与重试。

**耗时预期**：图像编辑通常 1~2 分钟，可灵长图 2~5 分钟，异步任务提交后进入排队队列，轮询间隔不宜过密。

**计费差异**：付费模型按张计费（如涂鸦作画 0.06 元/张、人像风格重绘 0.12 元/张、FaceChain 训练 2.5 元/次）；免费体验模型额度用尽即停用。上线前务必确认目标模型是否支持付费，详见 [FaceChain人物写真生成模型计量计费](../../raw/_short/facechain-billing-eb89b38a921f33a8.md)。

**官网与 API 能力不对齐**：万相官网的功能与 API 支持范围可能存在差异，集成时以 API 文档为准。

## 来源文档

- [千问](../../raw/model-api-reference/image-generation/qwen-image-api-reference.md)
- [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)
- [千问-早期图像模型](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models.md)
- [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md)
- [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md)
- [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md)
- [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md)
- [万相-文生图V1版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md)
- [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md)
- [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)
- [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md)
- [万相-涂鸦作画API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-sketch-to-image-api-reference.md)
- [万相-通用图像编辑API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-image-edit-api-reference.md)
- [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md)
- [Z-Image](../../raw/model-api-reference/image-generation/z-image-generation-api-reference.md)
- [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md)
- [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md)
- [可灵](../../raw/model-api-reference/image-generation/kling-image-api-reference.md)
- [可灵-长图生成 API 参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-long-image-generation-api-reference.md)
- [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md)
- [Vidu](../../raw/model-api-reference/image-generation/vidu-image-models.md)
- [人像风格重绘API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/portrait-style-redraw-api-reference.md)
- [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md)
- [虚拟模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md)
- [创意海报生成API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/creative-poster-generation-api.md)
- [鞋靴模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/shoe-model-api.md)
- [人物实例分割API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-instance-segmentation-api-reference.md)
- [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md)
- [FaceChain人物形象训练快速开始](../../raw/_short/facechain-quick-start-20c922b5dddad051.md)
- [人物写真生成FaceChain](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/facechain-portrait-generation.md)
- [人物图像检测API详情](../../raw/_short/facechain-face-detection-api-3fa0c8f9a08beb3a.md)
- [FaceChain人物写真生成模型计量计费](../../raw/_short/facechain-billing-eb89b38a921f33a8.md)
- [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md)


