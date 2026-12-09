# image generation

百炼平台的图像生成能力涵盖文生图（T2I）、图生图/图像编辑（I2I）、多图参考融合、局部重绘及多种垂直创意工具。平台提供千问（Qwen-Image）、万相（Wan）、Z-Image、可灵（Kling）、Vidu 等多个模型系列，支持通过 HTTP API 或 DashScope SDK 调用，覆盖从通用创作到电商设计、人像写真等场景。

## 支持的模型与功能

### 千问系列（Qwen-Image）

千问系列同时支持文生图和图像编辑，擅长复杂文本渲染与细粒度细节刻画。详见 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)。

| 模型名称 | 定位 | 核心能力 |
|---|---|---|
| `qwen-image-3.0-pro` | Pro 旗舰 | T2I + I2I，最高质量 |
| `qwen-image-3.0` | 标准版 | T2I + I2I，兼顾质量与速度 |
| `qwen-image-2.1-pro` | 上代 Pro | I2I 支持最多 10 张参考图，自动输出透明通道图像 |
| `qwen-image-2.1-turbo` | 性价比最优 | 同上，综合表现与成本平衡 |

早期版本（`qwen-image-2.0-pro`、`qwen-image-2.0` 等）仍可用，文生图与图像编辑分别对应独立 API，参见 [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md) 和 [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md)。

此外，`qwen-mt-image-2.0` / `qwen-mt-image` 提供图像内文字翻译能力，支持 55 种语言互译并保留原始排版。

> **注意**：`qwen-image-2.0-pro` 在文生图文档中标注"当前与 qwen-image-2.0-pro-2026-04-22 能力相同"，但模型列表中同时存在 `qwen-image-2.0-pro-2026-06-22` 快照版本。如需锁定特定版本行为，建议使用带日期后缀的模型名。

### 万相系列（Wan）

万相系列按功能拆分为多个子模型：

| 模型名称 | 功能 | 说明 |
|---|---|---|
| `wan2.7-image-pro` / `wan2.7-image` | 文生图、组图、图像编辑、多图参考 | Pro 版支持 4K 输出；标准版更快 |
| `wan2.6-t2i` | 纯文生图 | 总像素 [1280×1280, 1440×1440]，宽高比 [1:4, 4:1] |
| `wan2.6-image` | 图像编辑 + 图文混排 | 纯文生图建议用 `wan2.6-t2i` |
| `wan2.5-t2i-preview` | 文生图 | 支持自由尺寸（如 768×2700） |
| `wan2.5-i2i-preview` | 单图编辑、多图融合 | 默认 1280×1280，保持输入宽高比 |
| `wan2.2-t2i-flash` / `plus` | 文生图 | flash 较 2.1 速度提升 50% |
| `wanx2.1-*` / `wanx2.0-*` | 文生图（旧版） | 宽高均在 [512, 1440] |

专用编辑工具包括：通用图像编辑（`wanx-image-edit-v1`，支持风格化、去水印、扩图、超分、上色等）、涂鸦作画（`wanx-sketch-to-image-lite`）、图像局部重绘（`wanx-x-painting`）。

> **注意**：`wanx-x-painting`（局部重绘）仅提供免费体验额度（500 张），用完后不可付费续用。官方推荐迁移至千问图像编辑或万相 2.1 通用编辑作为替代方案。

### Z-Image

轻量级文生图模型 `z-image-turbo`，主打快速生图，支持中英文字渲染。总像素范围 [512×512, 2048×2048]，固定输出 1 张 PNG。支持 HTTP 同步调用。

### 可灵（Kling）

| 模型名称 | 分辨率 | 特色 |
|---|---|---|
| `kling/kling-v4-image-generation` | 2K / 4K / 8K | 多图输入、关联组图（2～10 张） |
| `kling/kling-v3-omni-image-generation` | 1K / 2K / 4K | 多图输入、分镜组图 |
| `kling/kling-v3-image-generation` | 1K / 2K | 仅单图参考 |
| `kling/kling-v4-long-image-generation` | — | 电商详情页 / 网页设计长图 |

可灵模型需先在控制台开通服务，采用异步调用，通常耗时 1～2 分钟（长图 2～5 分钟）。

### Vidu

Vidu 提供多个模型变体，均支持文生图、参考生图和图片编辑：

- `vidu/vidu-i2.5-fos_reference2image` / `solis`：自定义尺寸（最长边 ≤ 3840px），一次 1～10 张，支持 PNG/JPEG/WebP 及透明背景。
- `vidu/viduq2-pro_reference2image`：擅长复杂逻辑与上下文一致性，适合专业设计。
- `vidu/viduq3-fast_reference2image` / `viduq3.1-fast`：高速低成本。
- 其余变体输出固定 1 张 PNG，分辨率 1K～4K。

### 创意工具

面向垂直场景的专用模型，均为异步 HTTP 调用，仅限北京地域：

| 工具 | 模型名 | 状态 |
|---|---|---|
| 人像风格重绘 | `wanx-style-repaint-v1` | 付费（0.12 元/张） |
| 虚拟模特 | `wanx-virtualmodel` / `virtualmodel-v2` | 仅免费体验 |
| 鞋靴模特 | `shoemodel-v1` | 仅免费体验 |
| 创意海报生成 | `wanx-poster-generation-v1` | 仅免费体验 |
| 人物实例分割 | `image-instance-segmentation` | 仅免费体验 |
| 图像擦除补全 | `image-erase-completion` | 仅免费体验 |
| FaceChain 人物写真 | `facechain-finetune` + `facechain-facedetect` | 训练 2.5 元/次，检测限时免费 |

> **注意**：虚拟模特、鞋靴模特、创意海报、人物实例分割、图像擦除补全等工具免费额度用完后均不支持付费，属于逐步下线状态。新项目应优先使用千问或万相的通用图像编辑能力替代。

## 关键参数

### 通用请求结构

所有模型共享以下请求头：

```
Content-Type: application/json
Authorization: Bearer <API_KEY>
```

异步调用需额外设置 `X-DashScope-Async: enable`。

### 分辨率与尺寸（size）

各模型对输出尺寸的约束不同：

| 模型系列 | 像素范围 | 默认行为 |
|---|---|---|
| 千问 3.0 / 2.1 | 总像素 [512×512, 2048×2048] | 不指定时由模型根据 [prompt](../guides/prompt.md) 自动推荐 |
| 千问 2.0（文生图） | 同上 | 默认 2048×2048 |
| 千问 2.0（编辑） | 同上 | 默认接近 1024×1024，宽高比跟随输入图 |
| 万相 2.6 / 2.5 t2i | 总像素 [1280×1280, 1440×1440] | 宽高比 [1:4, 4:1] |
| 万相 2.2 及以下 | 单边 [512, 1440] | — |
| Z-Image | 总像素 [512×512, 2048×2048] | — |
| 可灵 v4 | 2K / 4K / 8K 档位 | 宽高比可选 auto 及多种预设 |
| Vidu i2.5 | 最长边 ≤ 3840px | 自定义宽高 |

格式统一为 `宽*高`（如 `1024*1024`），通过 `parameters.size` 或请求体顶层 `size` 字段传入（视协议而定）。

### 其他常用参数

- **n**：生成图片数量。千问支持 1～6 张；可灵单图模式 1～9 张；Vidu i2.5 支持 1～10 张；Z-Image 固定 1 张。
- **[prompt](../guides/prompt.md) / messages**：文本提示词。千问新版和万相 2.6+ 使用 `messages` 数组（OpenAI 兼容格式）；旧版使用 `input.prompt`。
- **参考图**：通过 `messages[].content` 中的 `image` 字段传入 URL 或 Base64。千问 2.1 系列最多 10 张；万相 2.5 编辑支持多图融合。
- **series_amount**（可灵）：组图模式下指定关联图片数量（2～10 或 `auto`）。

## 使用方式

### 调用协议

| 协议 | 适用模型 | 说明 |
|---|---|---|
| HTTP 同步 | 千问 3.0/2.1、万相 2.6/2.7、Z-Image、千问图像翻译 | 一次请求直接返回结果 |
| HTTP 异步 | 万相 2.5 及以下、可灵、Vidu、所有创意工具 | 提交任务 → 获取 task_id → 轮询结果 |
| OpenAI 兼容 | 千问 3.0/2.1 | 可使用 OpenAI SDK 对接 |
| DashScope SDK | 千问、万相、Z-Image | Python / Java SDK |

### Endpoint 与地域

各地域拥有独立的 API Key 和请求地址，**不可跨地域混用**。

| 地域 | 推荐域名格式 |
|---|---|
| 华北2（北京） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com` |
| 新加坡 | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com` |
| 美国（弗吉尼亚） | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com` |

`{WorkspaceId}` 为业务空间 ID，在控制台"业务空间详情"页获取。旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但官方建议迁移至专属域名以获得更好的性能和稳定性。

### 异步调用流程

```
1. POST .../image-synthesis (或 /generation)
   Header: X-DashScope-Async: enable
   → 返回 output.task_id

2. GET .../tasks/{task_id}
   → 轮询直到 status 为 SUCCEEDED / FAILED
   → 成功时返回图像 URL（有效期 24 小时）
```

### 快速示例（千问同步调用）

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen-image-3.0",
    "input": {
      "messages": [{"role": "user", "content": [{"text": "一只在雪地里奔跑的柴犬"}]}]
    },
    "parameters": {"size": "1024*1024", "n": 1}
  }'
```

## 限制和注意事项

1. **地域隔离**：模型、Endpoint、API Key 必须属于同一地域，跨地域调用会鉴权失败。部分模型（如万相 V1、创意工具）仅限北京地域。
2. **输出 URL 时效**：异步任务返回的图像 URL 有效期为 24 小时，需及时下载或转存。
3. **限流**：各模型独立限流，以主账号（含 RAM 子账号）为单位。典型限制为任务下发 QPS 2～5，同时处理中任务数 1～2。FaceChain 检测接口 QPS 为 5。
4. **免费体验模型不可续费**：`wanx-x-painting`、`wanx-virtualmodel`、`shoemodel-v1`、`wanx-poster-generation-v1`、`image-instance-segmentation`、`image-erase-completion` 等模型免费额度耗尽后无法付费继续使用，需迁移至通用编辑模型。
5. **第三方模型需开通**：可灵和 Vidu 模型需在控制台模型市场手动开通并完成授权后方可调用。
6. **输入图像规格**：可灵长图要求参考图 ≥ 300px、≤ 30MB、宽高比 2:5～5:2；FaceChain 训练要求人脸正面、面部 > 128×128px、图像 256×256～4096×4096、≤ 5MB。
7. **万相官网与 API 差异**：万相官网展示的功能可能与 API 实际支持的能力不一致，以 API 文档为准。

## 来源文档

- [图像生成](../../raw/model-api-reference/image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation)
- [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-generation-and-editing-api-reference)
- [千问](../../raw/model-api-reference/image-generation/qwen-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api-reference)
- [千问-早期图像模型](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-qwen-image-models)
- [千问-图像翻译API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-mt-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-image-api)
- [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api)
- [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-edit-api)
- [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-v2-api-reference)
- [万相-文生图V1版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-api-reference)
- [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-api-reference)
- [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-api-reference)
- [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-and-editing-api-reference)
- [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-5-image-edit-api-reference)
- [万相-通用图像编辑API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-image-edit-api-reference)
- [万相-涂鸦作画API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-sketch-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-sketch-to-image-api-reference)
- [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vary-region-api-reference)
- [Z-Image](../../raw/model-api-reference/image-generation/z-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-generation-api-reference)
- [可灵](../../raw/model-api-reference/image-generation/kling-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-api-reference)
- [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-api-reference)
- [可灵-长图生成 API 参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-long-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-long-image-generation-api-reference)
- [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-generation-api-reference)
- [人像风格重绘API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/portrait-style-redraw-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-style-redraw-api-reference)
- [虚拟模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md) · [官网](https://help.aliyun.com/zh/model-studio/virtual-model-api-details)
- [鞋靴模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/shoe-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/shoe-model-api)
- [创意海报生成API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/creative-poster-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/creative-poster-generation-api)
- [人物实例分割API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-instance-segmentation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-instance-segmentation-api-reference)
- [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erase-completion-api-reference)
- [人物写真生成FaceChain](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/facechain-portrait-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-portrait-generation)
- [FaceChain人物形象训练快速开始](../../raw/_short/facechain-quick-start-20c922b5dddad051.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-quick-start)
- [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-creative-tools-api-reference)
- [FaceChain人物写真生成模型计量计费](../../raw/_short/facechain-billing-eb89b38a921f33a8.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-billing)
- [Vidu](../../raw/model-api-reference/image-generation/vidu-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-models)
- [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-generation-api-reference)
- [人物图像检测API详情](../../raw/_short/facechain-face-detection-api-3fa0c8f9a08beb3a.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-face-detection-api)
- [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-finetune-api)


