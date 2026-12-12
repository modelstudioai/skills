# image generation

百炼平台的图像生成能力覆盖文生图（T2I）、图生图/图像编辑（I2I）、多图参考与组图生成，以及一批面向电商、人像、海报场景的创意工具 API。模型来源包括通义千问（Qwen-Image）、通义万相（Wan）、Z-Image，以及第三方模型可灵（Kling）和 Vidu。各模型在接入协议（同步/异步）、地域可用性、分辨率约束和计费方式上差异较大，调用前需按模型文档确认。

## 模型体系与能力

入口索引见 [图像生成](../../raw/model-api-reference/image-generation.md)，下分千问、万相、Z-Image、可灵、Vidu、创意工具六类。

### 千问 Qwen-Image

主力接口为 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)，同一模型同时支持 T2I 与 I2I，可通过 OpenAI 兼容协议或 DashScope 协议调用。

| 模型 | 说明 |
| --- | --- |
| `qwen-image-3.0-pro` / `qwen-image-3.0` | 3.0 系列，T2I + I2I；标准版兼顾质量与速度 |
| `qwen-image-2.1-pro` / `qwen-image-2.1-turbo` | I2I 最多支持 10 张参考图；可根据提示词自动输出带透明通道的图像；turbo 为性价比首选 |
| `qwen-image-2.0-pro` / `qwen-image-2.0`（含日期快照版） | 早期模型，文字渲染与真实质感强，见 [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md) 与 [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md) |

- 分辨率：T2I/I2I 总像素均需在 `512*512` ~ `2048*2048` 之间；输出格式 PNG。
- 3.0 系列不指定 `size` 时由模型按提示词自动推荐分辨率；2.0 系列 T2I 默认 `2048*2048`，编辑默认总像素接近 `1024*1024` 且宽高比贴近（最后一张）输入图。
- 2.0 系列单次可输出 1–6 张。

> **注意**：`qwen-image-2.0-pro` 同时出现在"早期图像模型"目录和推荐模型列表中，且文档标注"当前与 `qwen-image-2.0-pro-2026-04-22` 能力相同"，但列表中另有更新的 `2026-06-22` 快照。新项目建议直接使用 3.0 / 2.1 系列，避免依赖别名指向的不确定快照。

### 万相 Wan

按能力拆分为多个独立接口，索引见 [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md)。

| 模型 | 能力 | 分辨率约束 |
| --- | --- | --- |
| `wan2.7-image-pro` / `wan2.7-image` | 文生图、文生组图、图生组图、图像编辑、多图参考；pro 的文生图（非组图）支持 4K | 见文档 `size` 参数 |
| `wan2.6-image` | 图像编辑、图文混排输出 | 见文档 `size` 参数 |
| `wan2.6-t2i` / `wan2.5-t2i-preview` | 纯文生图，尺寸自由 | 总像素 [1280×1280, 1440×1440]，宽高比 [1:4, 4:1] |
| `wan2.2-t2i-flash/plus`、`wanx2.1-t2i-turbo/plus`、`wanx2.0-t2i-turbo` | 文生图 | 宽高均在 [512, 1440] |
| `wan2.5-i2i-preview` | 单图编辑、多图融合 | 默认总像素 1280×1280，宽高比跟随（最后一张）输入图 |
| `wanx-v1` | 文生图 V1，仅北京，官方建议迁移 V2 | — |
| 万相通用图像编辑 2.1 | 风格化、指令编辑、局部重绘、去水印、扩图、超分、上色、线稿生图 | — |
| `wanx-sketch-to-image-lite` | 涂鸦作画 | — |
| `wanx-x-painting` | 图像局部重绘（仅免费体验） | — |

> **注意**：纯文生图场景不要用 `wan2.6-image`，官方在 [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md) 中明确建议使用 `wan2.6-t2i`。另外 2.5 及以上支持长条形尺寸（如 768×2700），2.2 及以下单边上限约 1400/1440，迁移时需重新校验尺寸。

### Z-Image

`z-image-turbo`：轻量文生图模型，出图快，支持中英文字渲染。总像素 [512×512, 2048×2048]，PNG，**固定输出 1 张**。详见 [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md)。

### 可灵 Kling（第三方，需单独开通）

- `kling/kling-v4-image-generation`：文生图 + 多图参考/官方多图主体，支持关联组图；分辨率 2k/4k/8k，宽高比 auto、1:1、2:3、3:4、4:3、3:2、16:9、9:16、21:9；单图 `n`=1–9，组图 `series_amount`=2–10 或 `auto`。
- `kling/kling-v3-omni-image-generation`：多图输入、分镜组图，1k/2k/4k。
- `kling/kling-v3-image-generation`：仅单图参考，1k/2k，宽高比 16:9、9:16、1:1。
- `kling/kling-v4-long-image-generation`：电商详情页/网页长图，一次任务返回**一张完整长图**，耗时约 2–5 分钟。提示词中用 `<<<image_1>>>`、`<<<image_2>>>` 引用参考图；`skill=ecommerce` 需 1–3 张商品图，`skill=webpage` 参考图可选但须用 `image_type` 区分风格/主体。参考图 JPG/JPEG/PNG、≤30 MB、宽高≥300 px、宽高比 2:5–5:2。

详见 [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md) 与 [可灵-长图生成 API 参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-long-image-generation-api-reference.md)。

### Vidu（第三方，需单独开通，仅北京）

统一为 `*_reference2image` 系列，支持文生图、参考生图、图片编辑：

- `vidu/vidu-i2.5-fos_reference2image`、`vidu/vidu-i2.5-solis_reference2image`：自定义尺寸（最长边 ≤3840），一次 1–10 张，支持 PNG/JPEG/WebP 与透明背景。
- `vidu/vidu-image / image-pro / image-lite`、`viduq3-fast`、`viduq3.1-fast`、`viduq2-pro`：1K/2K/4K，固定 1 张 PNG，擅长中英文字渲染与海报/信息图。
- `vidu/viduq2-fast_reference2image`：仅 1K。

详见 [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md)。

### 创意工具

垂直场景 API，均仅支持北京地域、异步调用（FaceChain 检测除外）：人像风格重绘（`wanx-style-repaint-v1`）、虚拟模特（`wanx-virtualmodel` / `virtualmodel-v2`）、鞋靴模特（`shoemodel-v1`）、创意海报（`wanx-poster-generation-v1`）、人物实例分割（`image-instance-segmentation`）、图像擦除补全（`image-erase-completion`）、人物写真 FaceChain（`facechain-facedetect` / `facechain-finetune`）。索引见 [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md)。

## 关键参数

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `model` | body | 模型 ID，第三方模型带前缀（`kling/`、`vidu/`） |
| `input.messages[].content` | body | 多模态接口输入，含 `text` 提示词与 `image` 参考图（URL 或 Base64） |
| `parameters.size` | body | 输出尺寸，格式 `宽*高`；受各模型总像素/宽高比约束 |
| `n` | body/parameters | 出图张数（千问 1–6；可灵 1–9；Vidu i2.5 1–10；Z-Image 固定 1） |
| `series_amount` | body | 可灵组图张数（2–10 或 `auto`） |
| `image_type` | content | 可灵网页长图参考图类型（`style` / 主体） |
| `skill` | body | 可灵长图场景：`ecommerce` / `webpage` |
| `X-DashScope-Async` | header | 异步接口必须为 `enable`，缺失会报 `current user api does not support synchronous calls` |
| `Authorization` | header | `Bearer <API Key>` |

## 使用方式

### 接入协议选择

- **HTTP 同步**：一次请求返回结果。适用于 `wan2.7-image*`、`wan2.6-image`、`wan2.6-t2i`、`z-image-turbo`、千问图像生成与编辑。端点：`/api/v1/services/aigc/multimodal-generation/generation`。
- **HTTP 异步**：创建任务拿 `output.task_id`，再轮询查询。端点按任务类型区分：
  - 文生图类：`/api/v1/services/aigc/text2image/image-synthesis`
  - 图生图/编辑类：`/api/v1/services/aigc/image2image/image-synthesis`
  - 千问以外的新一代生成（可灵、Vidu、人像风格重绘）：`/api/v1/services/aigc/image-generation/generation`
  - 模特类：`/api/v1/services/aigc/virtualmodel/generation`
- **DashScope SDK**：Python / Java，能力与 HTTP 一致。
- **OpenAI 兼容**：千问图像生成与编辑支持。

> **注意**：`wan2.5-t2i-preview` 及更低版本**不支持 HTTP 同步调用**，只能异步；`wan2.6-t2i` 起才支持同步。人像风格重绘仅提供 HTTP API，无 SDK。

### 请求示例（异步创建任务）

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/text2image/image-synthesis" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-Async: enable" \
  -d '{
    "model": "wan2.5-t2i-preview",
    "input": {"prompt": "冬日街景，中式商铺，暖光灯笼"},
    "parameters": {"size": "1280*1280", "n": 1}
  }'
```

随后用返回的 `task_id` 轮询任务接口获取图像 URL。

### 地域与域名

- 模型、Endpoint、API Key 必须属于**同一地域**，跨地域调用会鉴权失败。北京、新加坡、美国（弗吉尼亚）等地域的 Key 与地址相互独立。
- 推荐使用业务空间专属域名：
  - 北京：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
  - 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`
  - 弗吉尼亚：`https://{WorkspaceId}.us-east-1.maas.aliyuncs.com`
- `{WorkspaceId}` 在控制台"业务空间详情"获取；旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用。

> **注意**：[图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md) 的示例仍使用旧域名 `https://dashscope.aliyuncs.com`，与其他文档不一致，建议统一改用业务空间专属域名。

## 限制与注意事项

**输出与时效**
- 绝大多数模型输出 PNG；仅 Vidu i2.5 系列支持 JPEG/WebP 与透明背景，千问 2.1 系列可自动输出透明通道图像。
- 异步任务返回的图像 URL **有效期 24 小时**，需及时转存。
- 生成耗时：可灵图像约 1–2 分钟，长图约 2–5 分钟；同步接口需注意客户端超时设置。

**地域覆盖**
- 万相 V1、万相通用图像编辑 2.1、涂鸦作画、局部重绘、全部创意工具、Vidu、可灵：仅华北2（北京）。
- 万相 2.6/2.7、千问、Z-Image：北京 + 新加坡（部分支持弗吉尼亚）；全球部署范围（法兰克福）仅支持异步调用。

**限流与计费**
- 传统万相创意类模型普遍限制：任务下发 QPS = 2，同时处理中任务数 = 1（主账号与 RAM 子账号共享）。
- FaceChain：`facechain-facedetect` QPS 5（同步接口，限时免费）；`facechain-finetune` QPS 2、并发 1，2.5 元/次，免费 50 次（90 天有效）。
- 涂鸦作画 0.06 元/张、人像风格重绘 0.12 元/张，各含 500 张免费额度。

**仅免费体验、不可付费的模型**
`wanx-x-painting`、`wanx-poster-generation-v1`、`shoemodel-v1`、`image-instance-segmentation`、`image-erase-completion`、`wanx-virtualmodel`、`virtualmodel-v2` 免费额度用尽后即不可调用。官方建议改用千问图像编辑或万相 2.1 图像编辑；海报场景改用通用文生图。新项目不要依赖这些接口。

**第三方模型**
可灵、Vidu 需先在百炼控制台模型市场搜索并"立即开通"、确认授权后才能调用。

**FaceChain 训练数据**
- 检测建议：单张正面人脸、面部 >128×128、无遮挡浓妆；图像分辨率 256×256 ~ 4096×4096、≤5 MB。
- 训练可通过 OSS 授权 URL 或百炼文件管理上传 zip 获取 `file_id`，再调 `POST /api/v1/fine-tunes`（`model=facechain-finetune`）。

> **注意**：[人物写真生成FaceChain](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/facechain-portrait-generation.md) 概述称"仅需 2 张照片"，而 [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md) 要求准备 1~10 张图片，实际以训练接口的数据要求为准。

## 来源文档

- [图像生成](../../raw/model-api-reference/image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation)
- [千问](../../raw/model-api-reference/image-generation/qwen-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api-reference)
- [千问-早期图像模型](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-qwen-image-models)
- [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api)
- [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-generation-and-editing-api-reference)
- [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-api-reference)
- [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-edit-api)
- [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-v2-api-reference)
- [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-and-editing-api-reference)
- [万相-文生图V1版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-api-reference)
- [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-5-image-edit-api-reference)
- [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-api-reference)
- [万相-通用图像编辑API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-image-edit-api-reference)
- [万相-涂鸦作画API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-sketch-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-sketch-to-image-api-reference)
- [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vary-region-api-reference)
- [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-api-reference)
- [Z-Image](../../raw/model-api-reference/image-generation/z-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-generation-api-reference)
- [可灵](../../raw/model-api-reference/image-generation/kling-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-api-reference)
- [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-generation-api-reference)
- [Vidu](../../raw/model-api-reference/image-generation/vidu-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-models)
- [可灵-长图生成 API 参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-long-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-long-image-generation-api-reference)
- [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-generation-api-reference)
- [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-creative-tools-api-reference)
- [人像风格重绘API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/portrait-style-redraw-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-style-redraw-api-reference)
- [创意海报生成API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/creative-poster-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/creative-poster-generation-api)
- [鞋靴模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/shoe-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/shoe-model-api)
- [人物实例分割API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-instance-segmentation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-instance-segmentation-api-reference)
- [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erase-completion-api-reference)
- [人物写真生成FaceChain](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/facechain-portrait-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-portrait-generation)
- [FaceChain人物形象训练快速开始](../../raw/_short/facechain-quick-start-20c922b5dddad051.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-quick-start)
- [人物图像检测API详情](../../raw/_short/facechain-face-detection-api-3fa0c8f9a08beb3a.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-face-detection-api)
- [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-finetune-api)
- [FaceChain人物写真生成模型计量计费](../../raw/_short/facechain-billing-eb89b38a921f33a8.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-billing)
- [虚拟模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md) · [官网](https://help.aliyun.com/zh/model-studio/virtual-model-api-details)


