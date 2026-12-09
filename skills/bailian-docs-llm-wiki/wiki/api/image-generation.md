# image generation

百炼平台的图像生成能力涵盖文生图（T2I）、图生图/图像编辑（I2I）、图像翻译及多种创意工具，由千问、万相、Z-Image、可灵、Vidu 等多个模型系列提供支持。开发者可通过 DashScope HTTP API 或 SDK 调用这些模型，实现从简单文本生图到复杂多图编辑的全链路图像处理需求。

---

## 支持的模型与功能

### 千问系列（Qwen-Image）

千问图像模型同时支持文生图和图像编辑，擅长复杂文本渲染与精细语义遵循。当前主力模型包括：

| 模型名称 | 定位 | 核心能力 |
|---|---|---|
| `qwen-image-3.0-pro` | Pro 旗舰 | T2I + I2I，最高质量 |
| `qwen-image-3.0` | 标准版 | T2I + I2I，兼顾质量与速度 |
| `qwen-image-2.1-pro` | 上一代 Pro | I2I 支持最多 10 张参考图，自动判断是否输出透明通道 |
| `qwen-image-2.1-turbo` | 性价比优选 | 同 2.1-pro 能力，综合表现与性价比最优 |

早期版本 `qwen-image-2.0-pro` / `qwen-image-2.0` 仍可用，将文生图与图像编辑拆分为独立 API 入口。详见 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md) 和 [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md)。

此外，**千问-图像翻译**（`qwen-mt-image-2.0` / `qwen-mt-image`）可将图片中的文字精准翻译并保留原始排版，支持 55 种语言互译，适用于电商本地化等场景。

### 万相系列（Wan-Image）

万相系列覆盖面最广，从纯文生图到专业图像编辑均有对应模型：

- **文生图 V2**：推荐 `wan2.6-t2i`，支持自由尺寸选择；`wan2.5-t2i-preview` 支持极端宽高比（如 768×2700）；`wan2.2-t2i-flash` 速度较 2.1 提升 50%。
- **图像生成与编辑 2.7**：`wan2.7-image-pro` 支持文生图、文生组图、图生组图、多图参考生成，Pro 版支持 4K 输出。
- **图像生成与编辑 2.6**：`wan2.6-image` 支持图像编辑和图文混排输出。
- **通用图像编辑 2.5**：`wan2.5-i2i-preview` 支持单图编辑和多图融合。
- **通用图像编辑 2.1**：支持风格化、指令编辑、局部重绘、去水印、扩图、超分、上色、线稿生图等丰富功能。
- **涂鸦作画** / **图像局部重绘**：轻量级专用工具。

详见 [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md) 和 [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)。

> **注意**：万相文生图 V1（`wanx-v1`）仅适用于华北2（北京）地域，官方推荐使用全面升级的 V2 版模型。V1 文档中未提及同步调用支持，仅支持异步模式。

### Z-Image

`z-image-turbo` 是轻量级文生图模型，主打快速生图，支持中英文字渲染，总像素范围 512×512 至 2048×2048，固定输出 1 张 PNG 图像。适合对延迟敏感的场景。

### 可灵（Kling）

第三方模型，需在控制台单独开通。支持文生图和参考图生图：

- `kling/kling-v4-image-generation`：支持多图输入、关联组图，分辨率可达 8K。
- `kling/kling-v3-omni-image-generation`：支持多图输入和分镜组图，最高 4K。
- `kling/kling-v4-long-image-generation`：专用于电商详情页或网页设计长图生成，单次输出一张完整长图。

所有可灵模型均采用异步调用，通常耗时 1–5 分钟。

### Vidu

第三方模型，同样需单独开通。提供多个子型号（`vidu-i2.5-fos`、`viduq3-fast`、`viduq2-pro` 等），支持文生图、参考生图和图片编辑，部分型号支持自定义输出尺寸（最长边 3840px）、多张输出（最多 10 张）及 PNG/JPEG/WebP 多格式。采用异步调用。

### 创意工具

平台还提供一组专用创意工具 API，均仅限华北2（北京）地域：

| 工具 | 模型名 | 说明 |
|---|---|---|
| 人像风格重绘 | `wanx-style-repaint-v1` | 将人物照片转换为预设或自定义艺术风格 |
| 虚拟模特 | `virtualmodel-v2` | 替换商品展示图中的模特和背景 |
| 鞋靴模特 | `shoemodel-v1` | 多视角鞋靴 AI 试穿 |
| 创意海报生成 | `wanx-poster-generation-v1` | 自动生成海报背景与文字排版 |
| 人物实例分割 | `image-instance-segmentation` | 像素级人物边界掩码提取 |
| 图像擦除补全 | `image-erase-completion` | 按 mask 移除指定元素并补全背景 |
| FaceChain 人物写真 | `facechain-finetune` | 基于少量照片训练专属形象，批量生成写真 |

> **注意**：虚拟模特、鞋靴模特、创意海报、人物实例分割、图像擦除补全、图像局部重绘（`wanx-x-painting`）等模型当前仅提供免费体验额度（通常 500 张），额度用完后不可调用且不支持付费。官方推荐使用千问图像编辑或万相 2.1 通用编辑作为替代方案。

---

## 关键参数

各模型系列的参数命名略有差异，但核心参数逻辑一致：

| 参数 | 说明 | 典型取值 |
|---|---|---|
| `model` | 模型标识 | 如 `qwen-image-3.0-pro`、`wan2.7-image-pro` |
| `input.prompt` / `input.messages` | 文本提示词 | 描述目标图像内容、风格、布局 |
| `input.image` / `input.ref_image` | 参考图 URL 或 Base64 | I2I / 编辑场景必传 |
| `parameters.size` | 输出分辨率，格式 `宽*高` | 如 `1024*1024`、`1920*1080` |
| `parameters.n` | 输出图像张数 | 千问 1–6，可灵 1–9，Z-Image 固定 1 |
| `parameters.style` | 预设风格（部分模型） | 如 `<anime>`、`<photography>` |
| `parameters.seed` | 随机种子，用于复现 | 整数 |
| `parameters.negative_prompt` | 反向提示词（万相系列） | 排除不希望出现的元素 |

**分辨率约束因模型而异**：
- 千问 3.0 / 2.1 系列：总像素 512×512 ~ 2048×2048
- 万相 2.6-t2i / 2.5-t2i：总像素 1280×1280 ~ 1440×1440，宽高比 1:4 ~ 4:1
- 万相 2.2 及以下：宽高均在 512 ~ 1440 像素
- 可灵 v4：支持 2K / 4K / 8K 档位
- Vidu i2.5 系列：最长边不超过 3840 像素

> **注意**：千问早期文生图模型（`qwen-image-2.0-pro`）默认分辨率为 2048×2048，而千问图像编辑模型默认总像素接近 1024×1024 且宽高比跟随输入图。新版千问 3.0 系列不指定 `size` 时由模型根据提示词自动推荐分辨率。迁移时需注意默认行为的变化。

---

## 使用方式

### 接入协议

- **DashScope HTTP API**：所有模型均支持，是最通用的接入方式。
- **DashScope SDK**：Python 和 Java SDK 覆盖大部分模型（人像风格重绘等少数工具仅提供 HTTP API）。
- **OpenAI 兼容协议**：千问图像生成与编辑 3.0 / 2.1 系列支持通过 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)调用。

### 同步 vs 异步调用

| 调用模式 | 适用模型 | 流程 |
|---|---|---|
| **同步** | 千问 3.0/2.1 系列、万相 2.7/2.6、wan2.6-t2i、Z-Image、千问图像翻译 | 单次请求直接返回结果 |
| **异步** | 万相 V1/V2（2.5 及以下）、可灵、Vidu、所有创意工具 | 创建任务 → 获取 `task_id` → 轮询查询结果 |

异步调用时，需在请求头中设置 `X-DashScope-Async: enable`。生成的图像 URL 有效期为 **24 小时**，请及时下载保存。

### 请求地址与地域

各地域拥有独立的 API Key 和请求地址，**不可跨地域混用**。推荐使用业务空间专属域名以获得更好的性能和稳定性：

```
# 华北2（北京）
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/...

# 新加坡
https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/aigc/...

# 美国（弗吉尼亚）—— 部分模型支持
https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/api/v1/services/aigc/...
```

其中 `{WorkspaceId}` 为业务空间 ID，可在百炼控制台查看。旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可使用，但建议迁移。

### 典型调用示例（异步文生图）

```bash
# 步骤 1：创建任务
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/text2image/image-synthesis" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-Async: enable" \
  -d '{
    "model": "wan2.6-t2i",
    "input": { "prompt": "一只在雪地里奔跑的白色萨摩耶犬" },
    "parameters": { "size": "1024*1024", "n": 1 }
  }'

# 步骤 2：轮询结果（使用返回的 task_id）
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

---

## 限制与注意事项

1. **地域隔离**：模型、Endpoint URL、API Key 必须属于同一地域，跨地域调用将鉴权失败。第三方模型（可灵、Vidu）需先在控制台开通服务。

2. **限流**：各模型独立限流，以主账号（含 RAM 子账号）为单位。典型限制为任务下发 QPS 2、同时处理中任务数 1。FaceChain 人物图像检测为同步接口，QPS 限制为 5。

3. **免费体验模型的可持续性**：多个创意工具模型（虚拟模特、鞋靴模特、海报生成、图像擦除补全、局部重绘等）仅提供免费额度，用完即止且无法付费续用。生产环境应优先选择千问或万相主力模型。

4. **输出格式**：绝大多数模型输出 PNG 格式；千问图像翻译输出 JPG；Vidu i2.5 系列额外支持 JPEG 和 WebP。

5. **图像 URL 时效**：异步任务返回的图像 URL 有效期 24 小时，超时后无法访问，需在业务侧及时持久化存储。

6. **万相官网与 API 能力差异**：万相官网的功能与 API 支持的能力可能存在差异，开发时应以 API 文档为准。

> **注意**：万相文生图 V1（`wanx-v1`）和多个早期创意工具仅支持华北2（北京）地域。如需多地域部署，应选择万相 V2（2.6-t2i 支持北京/新加坡/弗吉尼亚）、千问 3.0 系列（北京/新加坡）或 Z-Image（北京/新加坡）等较新模型。

## 来源文档

- [图像生成](../../raw/model-api-reference/image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation)
- [千问](../../raw/model-api-reference/image-generation/qwen-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api-reference)
- [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-generation-and-editing-api-reference)
- [千问-早期图像模型](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-qwen-image-models)
- [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api)
- [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-edit-api)
- [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-api-reference)
- [千问-图像翻译API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-mt-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-image-api)
- [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-v2-api-reference)
- [万相-文生图V1版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-api-reference)
- [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-and-editing-api-reference)
- [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-api-reference)
- [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-5-image-edit-api-reference)
- [万相-涂鸦作画API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-sketch-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-sketch-to-image-api-reference)
- [万相-通用图像编辑API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-image-edit-api-reference)
- [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vary-region-api-reference)
- [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-api-reference)
- [Z-Image](../../raw/model-api-reference/image-generation/z-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-generation-api-reference)
- [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-generation-api-reference)
- [可灵-长图生成 API 参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-long-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-long-image-generation-api-reference)
- [人物实例分割API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-instance-segmentation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-instance-segmentation-api-reference)
- [创意海报生成API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/creative-poster-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/creative-poster-generation-api)
- [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-creative-tools-api-reference)
- [可灵](../../raw/model-api-reference/image-generation/kling-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-api-reference)
- [人像风格重绘API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/portrait-style-redraw-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-style-redraw-api-reference)
- [虚拟模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md) · [官网](https://help.aliyun.com/zh/model-studio/virtual-model-api-details)
- [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erase-completion-api-reference)
- [鞋靴模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/shoe-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/shoe-model-api)
- [人物图像检测API详情](../../raw/_short/facechain-face-detection-api-3fa0c8f9a08beb3a.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-face-detection-api)
- [FaceChain人物形象训练快速开始](../../raw/_short/facechain-quick-start-20c922b5dddad051.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-quick-start)
- [FaceChain人物写真生成模型计量计费](../../raw/_short/facechain-billing-eb89b38a921f33a8.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-billing)
- [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-finetune-api)
- [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-generation-api-reference)
- [Vidu](../../raw/model-api-reference/image-generation/vidu-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-models)
- [人物写真生成FaceChain](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/facechain-portrait-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-portrait-generation)


