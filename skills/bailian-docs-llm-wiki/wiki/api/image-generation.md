# image generation

百炼平台的图像生成能力涵盖文生图（T2I）、图生图/图像编辑（I2I）、图像翻译、长图生成及多种创意工具，提供千问（Qwen-Image）、万相（Wan）、Z-Image、可灵（Kling）、Vidu 等多个模型系列。开发者可通过 OpenAI 兼容协议、DashScope HTTP API 或 DashScope SDK（Python/Java）接入，支持同步与异步两种调用模式。

---

## 支持的模型与功能

### 千问（Qwen-Image）系列

千问系列同时支持文生图和图像编辑，擅长复杂文本渲染与图文混合布局。详见 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)。

| 模型名称 | 定位 | 关键能力 |
|---|---|---|
| `qwen-image-3.0-pro` | 旗舰版 | T2I + I2I，最高质量 |
| `qwen-image-3.0` | 标准版 | T2I + I2I，兼顾质量与速度 |
| `qwen-image-2.1-pro` | Pro 版 | I2I 支持最多 10 张参考图，自动判断是否输出透明通道 |
| `qwen-image-2.1-turbo` | 性价比最优 | 同上，综合表现与成本最优 |

早期版本（`qwen-image-2.0-pro`、`qwen-image-2.0` 等）仍可用，文生图与图像编辑分别对应独立 API，参见 [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md) 和 [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md)。

**图像翻译**：`qwen-mt-image-2.0` 支持 55 种语言互译并保留原始排版；`qwen-mt-image` 仅支持中/英与其他语种之间的翻译。详见 [千问-图像翻译API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-mt-image-api.md)。

### 万相（Wan）系列

万相系列覆盖文生图、图像编辑、涂鸦作画、局部重绘等场景。

| 模型名称 | 功能 | 说明 |
|---|---|---|
| `wan2.7-image-pro` / `wan2.7-image` | 文生图、组图、图像编辑、多图参考 | Pro 版文生图支持 4K；编辑/组图最高 2K |
| `wan2.6-image` | 图像编辑、图文混排 | 纯文生图建议用 `wan2.6-t2i` |
| `wan2.6-t2i` / `wan2.5-t2i-preview` | 文生图 V2 | 自由尺寸，总像素 1280×1280 ~ 1440×1440 |
| `wan2.2-t2i-flash` / `wan2.2-t2i-plus` | 文生图 V2 | 宽高均在 512~1440 px |
| `wan2.5-i2i-preview` | 单图编辑、多图融合 | 默认总像素 1280×1280 |
| `wanx-v1` | 文生图 V1（旧版） | 推荐迁移至 V2 |
| `wanx-sketch-to-image-lite` | 涂鸦作画 | 手绘 + 文字描述生成图像 |
| `wanx-x-painting` | 局部重绘 | 仅免费体验，额度用完不可付费 |

详见 [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md) 和 [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)。

### Z-Image

轻量级文生图模型，快速生图，支持中英文字渲染。

| 模型名称 | 输出规格 |
|---|---|
| `z-image-turbo` | 总像素 512×512 ~ 2048×2048，PNG，固定 1 张 |

详见 [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md)。

### 可灵（Kling）

| 模型名称 | 能力 | 分辨率 |
|---|---|---|
| `kling/kling-v4-image-generation` | 文生图、多图参考、关联组图 | 2K / 4K / 8K |
| `kling/kling-v3-omni-image-generation` | 文生图、多图参考、分镜组图 | 1K / 2K / 4K |
| `kling/kling-v3-image-generation` | 文生图、单图参考 | 1K / 2K |
| `kling/kling-v4-long-image-generation` | 电商详情页 / 网页设计长图 | 异步，耗时 2~5 分钟 |

详见 [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md)。

### Vidu

支持文生图、参考生图、图片编辑，部分模型支持透明背景和多格式输出（PNG/JPEG/WebP）。

| 模型名称 | 特点 |
|---|---|
| `vidu/vidu-i2.5-fos_reference2image` | 自定义尺寸（最长边 ≤3840px），1~10 张，多格式 |
| `vidu/vidu-image-pro_reference2image` | 精准文字渲染，适合海报/信息图，1K/2K/4K |
| `vidu/viduq3-fast_reference2image` | 高速低成本，比 Pro 降低约 50% |
| `vidu/viduq2-pro_reference2image` | 复杂逻辑处理，工业级稳定性 |

详见 [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md)。

### 创意工具

面向特定场景的专用模型，多数仅适用于华北2（北京）地域：

- **人像风格重绘**（`wanx-style-repaint-v1`）：将人物照片转换为预设艺术风格
- **虚拟模特**（`wanx-virtualmodel` / `virtualmodel-v2`）：替换商品展示图中的模特和背景
- **鞋靴模特**（`shoemodel-v1`）：AI 试穿与模特鞋靴布局重绘
- **创意海报生成**（`wanx-poster-generation-v1`）：自动生成海报背景与文字排版
- **人物实例分割**（`image-instance-segmentation`）：像素级人物边界掩码
- **图像擦除补全**（`image-erase-completion`）：移除指定区域元素并补全背景
- **FaceChain 人物写真**：上传 2+ 张照片训练专属形象，批量生成多风格写真

> **注意**：虚拟模特、鞋靴模特、创意海报、人物实例分割、图像擦除补全、局部重绘等模型当前仅提供免费体验（通常 500 张），额度用完后不可调用且不支持付费。建议使用千问图像编辑或万相 2.5/2.7 作为替代方案。

---

## 关键参数

### 通用请求参数

| 参数 | 说明 |
|---|---|
| `model` | 模型名称（必选） |
| `input.prompt` / `input.messages` | 文本提示词，描述生成内容 |
| `input.image` / `input.images` | 参考图 URL 或 Base64（I2I 场景） |
| `parameters.size` | 输出分辨率，格式 `宽*高`（如 `1024*1024`） |
| `parameters.n` | 生成图像张数（部分模型支持 1~6 或 1~9） |
| `parameters.style` | 图像风格（部分模型支持） |
| `parameters.seed` | 随机种子，用于结果复现 |

### 分辨率约束速查

| 模型系列 | 总像素范围 | 默认行为 |
|---|---|---|
| Qwen-Image 3.0 / 2.1 | 512×512 ~ 2048×2048 | 不指定时模型自动推荐 |
| Qwen-Image 2.0（文生图） | 512×512 ~ 2048×2048 | 默认 2048×2048 |
| Qwen-Image 2.0（编辑） | 512×512 ~ 2048×2048 | 默认接近 1024×1024，宽高比跟随输入图 |
| Wan 2.6/2.5 t2i | 1280×1280 ~ 1440×1440 | 自由尺寸，宽高比 1:4 ~ 4:1 |
| Wan 2.2 及以下 t2i | 单边 512 ~ 1440 px | — |
| Wan 2.7 image-pro | 文生图最高 4K，编辑/组图最高 2K | — |
| Z-Image | 512×512 ~ 2048×2048 | — |
| Kling v4 | 2K / 4K / 8K | — |
| Vidu i2.5 | 最长边 ≤ 3840 px | 自定义 |

> **注意**：Qwen-Image 2.0 文生图默认分辨率为 2048×2048，而 3.0 系列不指定 size 时由模型自动推荐，两者行为不同。迁移时请注意显式设置 `size` 参数以获得一致输出。

---

## 使用方式

### 前提条件

1. 获取对应地域的 API Key 并配置到环境变量
2. 确保模型、Endpoint URL、API Key 属于**同一地域**（跨地域调用会失败）
3. 第三方模型（可灵、Vidu）需先在控制台开通服务

### 接入协议

| 协议 | 适用模型 | 说明 |
|---|---|---|
| OpenAI 兼容 | Qwen-Image 3.0/2.1 | 已基于 OpenAI SDK 的项目可无缝迁移 |
| DashScope HTTP | 所有模型 | 同步或异步，视模型而定 |
| DashScope SDK | 大部分模型 | Python / Java |

### 同步 vs 异步调用

**同步调用**：一次请求直接返回结果，流程简单。支持模型包括：
- Qwen-Image 3.0 / 2.1 系列
- Wan 2.7、Wan 2.6
- Z-Image
- `qwen-mt-image-2.0`（图像翻译）

**异步调用**：提交任务获取 `task_id`，再轮询查询结果。适用于：
- Wan 2.5 及以下文生图模型
- 所有创意工具模型
- 可灵、Vidu
- FaceChain 训练

异步调用需设置请求头 `X-DashScope-Async: enable`。生成的图像 URL 有效期通常为 **24 小时**。

### Endpoint URL

推荐使用业务空间专属域名（性能更优）：

```
# 华北2（北京）
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/...

# 新加坡
https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/aigc/...

# 美国（弗吉尼亚）— 部分模型支持
https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/api/v1/services/aigc/...
```

旧域名 `https://dashscope.aliyuncs.com` 仍可使用，但建议迁移。

### 典型 API 路径

| 场景 | 路径 |
|---|---|
| 文生图（V1/V2 旧版） | `/api/v1/services/aigc/text2image/image-synthesis` |
| 图像编辑 / 图生图 | `/api/v1/services/aigc/image2image/image-synthesis` |
| 多模态生成（新版） | `/api/v1/services/aigc/multimodal-generation/generation` |
| 图像生成（可灵/Vidu） | `/api/v1/services/aigc/image-generation/generation` |

---

## 限制和注意事项

### 地域限制

- 大部分模型支持华北2（北京）和新加坡
- 万相 2.6 额外支持美国（弗吉尼亚）
- 创意工具、FaceChain、可灵、Vidu 等**仅支持华北2（北京）**
- 万相 V1、涂鸦作画、局部重绘等旧模型仅限北京地域

### 限流

各模型独立限流，以账号（含 RAM 子账号）为单位。典型限制：
- 任务下发 QPS：2~5
- 同时处理中任务数：1~2（旧模型）；新模型并发更高，具体见各模型文档

### 输出格式

- 千问、万相、Z-Image、可灵：PNG
- 图像翻译（qwen-mt-image）：JPG
- Vidu i2.5 系列：PNG / JPEG / WebP，支持透明背景

### 其他注意事项

- 异步任务返回的图像 URL 有效期 24 小时，需及时下载保存
- 万相官网功能与 API 能力可能存在差异，以 API 文档为准
- FaceChain 人物写真需先完成形象训练（异步，约数分钟），获得 resource 后才能生成写真；训练费用 2.5 元/次
- 可灵长图生成每次返回一张完整长图，不会拆分为多张模块图

> **注意**：万相文生图 V1（`wanx-v1`）为旧版模型，官方推荐使用 V2 版（`wan2.6-t2i` 等）。V1 仅支持异步调用且仅限北京地域，新项目应直接使用 V2。

## 来源文档

- [千问](../../raw/model-api-reference/image-generation/qwen-image-api-reference.md)
- [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)
- [千问-早期图像模型](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models.md)
- [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md)
- [千问-图像翻译API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-mt-image-api.md)
- [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md)
- [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md)
- [万相-文生图V1版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md)
- [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md)
- [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)
- [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md)
- [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md)
- [万相-涂鸦作画API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-sketch-to-image-api-reference.md)
- [万相-通用图像编辑API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-image-edit-api-reference.md)
- [Z-Image](../../raw/model-api-reference/image-generation/z-image-generation-api-reference.md)
- [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md)
- [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md)
- [可灵](../../raw/model-api-reference/image-generation/kling-image-api-reference.md)
- [可灵-长图生成 API 参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-long-image-generation-api-reference.md)
- [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md)
- [创意海报生成API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/creative-poster-generation-api.md)
- [人物实例分割API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-instance-segmentation-api-reference.md)
- [虚拟模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md)
- [鞋靴模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/shoe-model-api.md)
- [人像风格重绘API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/portrait-style-redraw-api-reference.md)
- [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md)
- [FaceChain人物形象训练快速开始](../../raw/_short/facechain-quick-start-20c922b5dddad051.md)
- [人物写真生成FaceChain](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/facechain-portrait-generation.md)
- [人物图像检测API详情](../../raw/_short/facechain-face-detection-api-3fa0c8f9a08beb3a.md)
- [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md)
- [FaceChain人物写真生成模型计量计费](../../raw/_short/facechain-billing-eb89b38a921f33a8.md)
- [Vidu](../../raw/model-api-reference/image-generation/vidu-image-models.md)
- [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md)
- [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md)


