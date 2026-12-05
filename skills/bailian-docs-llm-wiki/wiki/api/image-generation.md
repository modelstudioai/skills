# image generation

百炼平台的图像生成能力涵盖文生图（T2I）、图生图/图像编辑（I2I）、多图参考生成、组图输出及多种创意工具。平台提供千问（Qwen-Image）、万相（Wan）、Z-Image、可灵（Kling）、Vidu 等多个模型系列，支持通过 OpenAI 兼容协议、DashScope HTTP API 或 DashScope SDK 调用。开发者可根据质量、速度、分辨率和功能需求选择合适的模型。

---

## 支持的模型与功能

### 千问（Qwen-Image）系列

千问系列同时支持文生图和图像编辑，擅长复杂文本渲染与精细语义遵循。详见 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)。

| 模型名称 | 定位 | 关键能力 |
|---|---|---|
| `qwen-image-3.0-pro` | 旗舰版 | T2I + I2I，最高质量 |
| `qwen-image-3.0` | 标准版 | T2I + I2I，兼顾质量与速度 |
| `qwen-image-2.1-pro` | Pro 版 | I2I 支持最多 10 张参考图，自动判断是否输出透明通道 |
| `qwen-image-2.1-turbo` | 性价比最优 | 同上，综合表现与成本最优 |

早期版本（`qwen-image-2.0-pro`、`qwen-image-2.0` 等）仍可用，文生图与图像编辑分别对应独立 API，详见 [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md) 和 [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md)。

> **注意**：千问 3.0 / 2.1 系列将文生图与图像编辑合并为统一 API；而 2.0 及更早版本的文生图和图像编辑使用不同的 endpoint 和参数结构。迁移时需注意接口差异。

### 万相（Wan）系列

万相系列覆盖文生图、图像编辑、涂鸦作画、局部重绘等场景。

| 模型名称 | 功能 | 说明 |
|---|---|---|
| `wan2.7-image-pro` / `wan2.7-image` | 文生图、文生组图、图生组图、图像编辑、多图参考 | Pro 版文生图支持 4K 输出 |
| `wan2.6-image` | 图像编辑、图文混排输出 | 纯文生图建议用 `wan2.6-t2i` |
| `wan2.6-t2i` / `wan2.5-t2i-preview` | 文生图 | 支持自由尺寸，总像素 1280×1280 ~ 1440×1440 |
| `wan2.5-i2i-preview` | 单图编辑、多图融合 | 默认输出 1280×1280 总像素 |
| `wan2.2-t2i-flash` / `wan2.2-t2i-plus` | 文生图 | 宽高均在 512~1440 像素 |
| `wanx2.1-t2i-turbo` / `wanx2.1-t2i-plus` | 文生图 | 早期版本 |
| `wanx-sketch-to-image-lite` | 涂鸦作画 | 手绘 + 文字描述生成图像 |
| `wanx-x-painting` | 局部重绘 | 仅免费体验，额度用完不可付费续用 |

详见 [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md) 和 [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)。

> **注意**：`wan2.6-t2i` 支持 HTTP 同步调用，而 `wan2.5` 及以下版本的文生图模型仅支持异步调用，不支持 HTTP 同步。开发时需根据模型版本选择正确的调用模式。

### Z-Image

轻量级文生图模型，主打快速生成，支持中英文字渲染。

| 模型名称 | 输出规格 |
|---|---|
| `z-image-turbo` | 总像素 512×512 ~ 2048×2048，PNG，固定 1 张 |

支持 HTTP 同步调用。详见 [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md)。

### 可灵（Kling）

| 模型名称 | 能力 | 输出规格 |
|---|---|---|
| `kling/kling-v4-image-generation` | 文生图、多图参考、关联组图 | 2K/4K/8K，单图 1~9 张，组图 2~10 张 |
| `kling/kling-v3-omni-image-generation` | 文生图、多图参考、分镜组图 | 1K/2K/4K |
| `kling/kling-v3-image-generation` | 文生图、单图参考 | 1K/2K |
| `kling/kling-v4-long-image-generation` | 电商详情页 / 网页设计长图 | 单次生成一张完整长图 |

可灵模型需先在控制台开通服务。采用异步调用，通常耗时 1~5 分钟。

### Vidu

| 模型名称 | 特点 | 输出规格 |
|---|---|---|
| `vidu/vidu-i2.5-fos_reference2image` 等 | 自定义尺寸，多张输出，支持透明背景 | 最长边 ≤ 3840px，1~10 张，PNG/JPEG/WebP |
| `vidu/vidu-image_reference2image` 等 | 精准文字渲染，适合海报/信息图 | 1K/2K/4K，1 张，PNG |
| `vidu/viduq3-fast_reference2image` | 高速低成本 | 1K/2K/4K，1 张，PNG |

Vidu 同样需在控制台开通，采用异步调用。

### 创意工具

平台还提供一系列专用创意工具模型：

- **人像风格重绘**（`wanx-style-repaint-v1`）：将人物照片转换为预设或自定义艺术风格
- **虚拟模特**（`virtualmodel-v2`）：替换商品展示图中的模特和背景
- **鞋靴模特**（`shoemodel-v1`）：鞋靴 AI 试穿
- **创意海报生成**（`wanx-poster-generation-v1`）：自动生成海报背景与文字排版
- **人物实例分割**（`image-instance-segmentation`）：像素级人物掩码提取
- **图像擦除补全**（`image-erase-completion`）：移除指定区域元素并补全背景
- **FaceChain 人物写真**：基于少量照片训练专属形象，批量生成写真

> **注意**：虚拟模特、鞋靴模特、创意海报、人物实例分割、图像擦除补全、局部重绘等创意工具模型当前仅提供免费体验（通常 500 张），额度用完后不可调用且不支持付费。建议使用千问或万相的通用图像编辑能力作为替代方案。

---

## 关键参数

### 通用请求参数

| 参数 | 说明 |
|---|---|
| `model` | 模型 ID，如 `qwen-image-3.0-pro`、`wan2.7-image-pro` |
| `input.messages` / `input.prompt` | 提示词内容，具体结构因模型而异 |
| `parameters.size` | 输出图像尺寸，格式 `宽*高`（像素），不指定时由模型自动推荐 |
| `parameters.n` | 输出图像张数（部分模型支持） |

### 分辨率约束速查

| 模型系列 | 总像素范围 | 备注 |
|---|---|---|
| 千问 3.0 / 2.1 | 512×512 ~ 2048×2048 | 不指定 size 时自动推荐 |
| 千问 2.0（文生图） | 512×512 ~ 2048×2048 | 默认 2048×2048 |
| 千问 2.0（图像编辑） | 512×512 ~ 2048×2048 | 默认接近 1024×1024，宽高比跟随输入图 |
| 万相 2.6 / 2.5 t2i | 1280×1280 ~ 1440×1440 | 宽高比 1:4 ~ 4:1 |
| 万相 2.2 及以下 t2i | 单边 512 ~ 1440 | — |
| Z-Image | 512×512 ~ 2048×2048 | — |
| 可灵 v4 | 2K / 4K / 8K | 通过预设档位选择 |

### 输出格式

绝大多数模型输出 PNG 格式。Vidu 的部分模型额外支持 JPEG 和 WebP。千问 2.1 系列可根据提示词自动输出带透明通道的 PNG。

---

## 使用方式

### 地域与鉴权

- 模型、Endpoint URL 和 API Key 必须属于**同一地域**，跨地域调用会失败。
- 主要地域：华北2（北京）、新加坡、美国（弗吉尼亚）。不同模型支持的地域不同，调用前请确认。
- 推荐使用业务空间专属域名以获得更好的性能和稳定性：
  - 北京：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
  - 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`

### 调用模式

| 模式 | 适用模型 | 流程 |
|---|---|---|
| **HTTP 同步** | 千问全系列、万相 2.7/2.6、Z-Image、wan2.6-t2i | 一次请求直接返回结果 |
| **HTTP 异步** | 万相 2.5 及以下 t2i、可灵、Vidu、创意工具 | 提交任务 → 获取 `task_id` → 轮询结果 |
| **OpenAI 兼容** | 千问系列 | 使用 OpenAI SDK 格式调用 |
| **DashScope SDK** | 大部分模型 | Python / Java SDK |

异步调用时，需在请求头中设置 `X-DashScope-Async: enable`。生成的图像 URL 有效期通常为 **24 小时**，请及时下载保存。

### 典型 Endpoint

```
# 千问 / 万相 2.6+ / Z-Image（同步，multimodal-generation）
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation

# 万相 t2i V1/V2（异步，text2image）
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/text2image/image-synthesis

# 可灵 / Vidu（异步，image-generation）
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/image-generation/generation
```

---

## 限制和注意事项

1. **地域隔离**：API Key 与 Endpoint 严格绑定地域，不可混用。可灵和 Vidu 目前仅支持北京地域。
2. **第三方模型需开通**：可灵、Vidu 等第三方模型需在百炼控制台手动开通并完成授权后方可调用。
3. **限流**：各模型对任务下发 QPS 和并发处理任务数有独立限制（通常 QPS 2~5，并发 1~2），主账号与 RAM 子账号共享配额。
4. **免费体验模型不可续费**：多个创意工具模型（局部重绘、虚拟模特、鞋靴模特、海报生成、图像擦除补全、人物实例分割）仅限免费体验，额度耗尽后无法继续使用，需迁移至通用编辑模型。
5. **图像 URL 时效**：异步任务返回的图像 URL 有效期 24 小时，过期后需重新生成。
6. **FaceChain 训练流程**：需先上传照片 → 调用人物形象训练 API 获取 resource → 再基于 resource 生成写真，训练费用 2.5 元/次。

## 来源文档

- [图像生成](../../raw/model-api-reference/image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation)
- [千问](../../raw/model-api-reference/image-generation/qwen-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api-reference)
- [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-generation-and-editing-api-reference)
- [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api)
- [千问-早期图像模型](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-qwen-image-models)
- [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-edit-api)
- [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-v2-api-reference)
- [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-api-reference)
- [万相-文生图V1版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-api-reference)
- [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-api-reference)
- [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-and-editing-api-reference)
- [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-5-image-edit-api-reference)
- [万相-通用图像编辑API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-image-edit-api-reference)
- [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vary-region-api-reference)
- [万相-涂鸦作画API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-sketch-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-sketch-to-image-api-reference)
- [Z-Image](../../raw/model-api-reference/image-generation/z-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-generation-api-reference)
- [可灵](../../raw/model-api-reference/image-generation/kling-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-api-reference)
- [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-api-reference)
- [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-generation-api-reference)
- [可灵-长图生成 API 参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-long-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-long-image-generation-api-reference)
- [Vidu](../../raw/model-api-reference/image-generation/vidu-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-models)
- [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-generation-api-reference)
- [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-creative-tools-api-reference)
- [虚拟模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md) · [官网](https://help.aliyun.com/zh/model-studio/virtual-model-api-details)
- [人像风格重绘API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/portrait-style-redraw-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-style-redraw-api-reference)
- [鞋靴模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/shoe-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/shoe-model-api)
- [创意海报生成API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/creative-poster-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/creative-poster-generation-api)
- [人物实例分割API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-instance-segmentation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-instance-segmentation-api-reference)
- [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erase-completion-api-reference)
- [FaceChain人物形象训练快速开始](../../raw/_short/facechain-quick-start-20c922b5dddad051.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-quick-start)
- [人物写真生成FaceChain](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/facechain-portrait-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-portrait-generation)
- [人物图像检测API详情](../../raw/_short/facechain-face-detection-api-3fa0c8f9a08beb3a.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-face-detection-api)
- [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-finetune-api)
- [FaceChain人物写真生成模型计量计费](../../raw/_short/facechain-billing-eb89b38a921f33a8.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-billing)



