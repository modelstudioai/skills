# get started with models model list image generation

百炼平台的图像生成类目涵盖文生图、图像编辑、图像翻译及多种垂直场景模型，包括阿里云自研的 Qwen-Image 系列、万相（Wan）系列，以及第三方供应商可灵 AI 和 Vidu 提供的模型。本文汇总各类目下可用模型的核心能力、定价、限流及部署区域信息，帮助开发者快速选型并接入。

---

## 一、模型总览与分类

根据 [图像生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation.md) 模型列表页，当前平台提供以下主要类别：

| 类别 | 代表模型 | 核心能力 |
|------|---------|---------|
| **Qwen-Image 通用生成/编辑** | qwen-image-3.0-pro、qwen-image-3.0、qwen-image-2.1-pro/turbo、qwen-image-2.0-pro/2.0 | 文生图 + 图像编辑融合，文字渲染，多语言支持 |
| **图像翻译** | qwen-mt-image、qwen-mt-image-2.0 | 11 语种图片翻译，保留排版 |
| **万相通用生成** | wan2.7-image-pro/image、wan2.6-image/t2i、wan2.5-t2i/i2i-preview、wan2.2-t2i-plus/flash | 文生图、组图、多图参考、交互式编辑 |
| **万相早期版本** | wanx2.1-t2i-plus/turbo、wanx2.0-t2i-turbo、wanx-v1 | 文生图，风格泛化 |
| **万相垂直场景** | wanx-poster-generation-v1、wanx-sketch-to-image-lite、wanx-style-repaint-v1、wanx-virtualmodel、shoemodel-v1 等 | 海报、涂鸦作画、人像风格重绘、虚拟模特、鞋靴试穿 |
| **图像工具** | image-erase-completion、image-instance-segmentation、facechain-facedetect、wanx-x-painting | 擦除补全、实例分割、人脸检测、局部重绘 |
| **Z-Image** | z-image-turbo | 高效文生图，60 亿参数 8 步推理 |
| **可灵 AI（第三方）** | kling/kling-v4-image-generation、kling-v4-long-image-generation、kling-v3-image-generation、kling-v3-omni-image-generation | 文生图、参考图生成、组图、长图 |
| **Vidu（第三方）** | vidu/vidu-image-pro_reference2image、viduq3-fast、viduq3.1-fast、vidu-i2.5-fos/solis 等 | 参考生图、文生图、图片编辑，最高 4K |

---

## 二、重点模型详解

### 2.1 Qwen-Image 系列

#### qwen-image-3.0-pro / qwen-image-3.0

据 [qwen-image-3.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0-pro.md) 文档：

- **输入**：Text + Image，最大 4.5k token
- **输出**：Image
- **关键能力**：10px 小字精准渲染、12 国语言原生字体、图中图密集排版（报纸/分镜/菜单/试卷）、微表情/毛孔/发丝级细节
- **负向提示词**：支持
- **提示词改写**：支持
- **部署区域**：华北2（北京）、新加坡、中国香港、日本（东京）、德国（法兰克福）、美国（弗吉尼亚）

[qwen-image-3.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0.md) 为同系列标准版，同样支持 4.5k token 输入和 12 国语言渲染，侧重批量产出场景的成本优化。

#### qwen-image-2.1-pro / qwen-image-2.1-turbo

据 [qwen-image-2.1-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-1-pro.md) 文档：

- **架构**：70 亿参数，32 层单流 DiT
- **核心特性**：原生透明 RGBA 图像生成与编辑、主体提取、最多 10 张参考图、圆形/手绘标注/蒙版局部编辑
- **负向提示词**：**不支持**（华北2北京明确标注）
- **提示词改写**：支持

> **注意**：qwen-image-2.1-pro/turbo 在北京区域明确标注"负向提示词：不支持"，而 qwen-image-3.0-pro/3.0 和 qwen-image-2.0-pro/2.0 均支持负向提示词。选型时需注意此差异。此外，2.1 系列在非北京区域的文档中未列出负向提示词字段，建议以实际 API 行为为准。

qwen-image-2.1-turbo 定价 **0.1 元/张**（北京），是该系列性价比最优选项。

#### qwen-image-2.0-pro / qwen-image-2.0

- 1k token 指令支持，图片生成与编辑融合
- **qwen-image-2.0-pro**：0.5 元/张（北京），RPM = 2
- **qwen-image-2.0**（加速版）：0.2 元/张（北京），RPM = 120
- 快照版本机制：pro 等同于 `qwen-image-2.0-pro-2026-04-22`，标准版等同于 `qwen-image-2.0-2026-03-03`

> **注意**：qwen-image-2.0-pro 的 RPM 仅为 2，远低于同系列其他模型（通常 120–300）。高并发场景应优先选择 qwen-image-2.0 或更新版本。

### 2.2 图像翻译模型

[qwen-mt-image](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-mt-image.md) 和 qwen-mt-image-2.0 专注图片翻译：

| 模型 | 价格（北京） | RPM |
|------|-------------|-----|
| qwen-mt-image | 0.003 元/张 | 60 |
| qwen-mt-image-2.0 | 0.004 元/张 | 1 |

支持中、英、日等 11 语种互译，保留原始排版，支持术语定义、敏感词过滤、商品主体检测。可通过控制台 Playground 在线体验。

> **注意**：qwen-mt-image-2.0 的 RPM 仅为 1，而旧版 qwen-mt-image 为 60。如需批量翻译，当前应使用 qwen-mt-image。

### 2.3 万相（Wan）系列

#### 最新一代：wan2.7

据 [wan2.7-image-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-7-image-pro.md) 和 [wan2.7-image](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-7-image.md)：

- 支持文生图、文生组图、图生组图、图像编辑、多图参考生成、交互式编辑
- 文字渲染、主体一致性、复杂指令遵循增强

| 模型 | 价格（北京） | 价格（新加坡） | RPM |
|------|-------------|---------------|-----|
| wan2.7-image-pro | 0.5 元/张 | 0.562065 元/张 | 300 |
| wan2.7-image | 0.2 元/张 | 0.224826 元/张 | 300 |

wan2.7-image 额外部署于日本（东京），该区域 TPM = 1,000,000。

#### wan2.6 系列

- **wan2.6-image**：全能图像生成，图文一体化推理，多图创意融合，商用级一致性。部署于北京、新加坡、法兰克福、弗吉尼亚。美国弗吉尼亚 RPM 高达 6000，TPM = 60,000,000。
- **wan2.6-t2i**：纯文生图，艺术风格控制、真实感人像、长文本生图。北京 RPM = 60，新加坡 RPM = 300。

#### wan2.5 Preview 系列

- **wan2.5-t2i-preview**：文生图，擅长中英文和小语种文字生成，支持结构化长文本和图表/架构图。0.2 元/张，RPM = 300。
- **wan2.5-i2i-preview**：图像编辑，指令控制编辑，多图参考生成。0.2 元/张，RPM = 300。

#### wan2.2 / wan2.1 / wanx 早期版本

| 模型 | 价格（北京） | RPM | 说明 |
|------|-------------|-----|------|
| wan2.2-t2i-plus | 0.2 元/张 | 120 | 丰富画面细节，最大 200 万像素 |
| wan2.2-t2i-flash | 0.14 元/张 | 120 | 更快生成速度 |
| wanx2.1-t2i-plus | 0.2 元/张 | 120 | 仅北京 |
| wanx2.1-t2i-turbo | 0.14 元/张 | 120 | 仅北京 |
| wanx2.0-t2i-turbo | 0.04 元/张 | 120 | 最低价位文生图 |
| wanx-v1 | 0.16 元/张 | 120 | 中英文双语，多种艺术风格 |

> **注意**：wan2.1-t2i-plus 和 wan2.1-t2i-turbo（不带 "x" 前缀）仅在新加坡区域部署，而 wanx2.1-t2i-plus/turbo 仅在北京部署。命名相似但部署区域不同，接入时请确认模型 ID 与目标区域匹配。

### 2.4 Z-Image

[z-image-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/z-image-turbo.md)：60 亿参数，8 步推理即可生成照片级真实感图像。

| 计费项 | 北京 | 新加坡 |
|--------|------|--------|
| 标准模式 | 0.1 元/张 | 0.110089 元/张 |
| 思考模式 | 0.2 元/张 | 0.220177 元/张 |

RPM = 120（两个区域相同）。

### 2.5 第三方模型：可灵 AI

| 模型 | 能力 | 计费方式 | RPM |
|------|------|---------|-----|
| kling/kling-v4-image-generation | 文生图、参考图、组图、多图主体参考 | 按积分，0.025 元/积分 | 300，并发 10（共享） |
| kling/kling-v4-long-image-generation | 电商详情页/网页设计长图 | 按积分，0.025 元/积分 | 300，并发 10（共享） |
| kling/kling-v3-image-generation | 最多 10 张参考图，风格转绘/局部重绘 | 1K/2K: 0.2 元/张 | 300 |
| kling/kling-v3-omni-image-generation | 系列组图，2K/4K 直出，影视级叙事 | 1K/2K: 0.2 元/张，4K: 0.4 元/张 | 300 |

可灵 v4 系列采用积分计费，输入参考图和输出图像均消耗积分，具体积分换算规则参见模型计费文档。v3 系列按张计费，更直观。

### 2.6 第三方模型：Vidu

Vidu 系列均支持 0–14 张参考图输入，文生图、参考生图和图片编辑。

| 模型 | 1K/1080P | 2K | 4K | 特点 |
|------|----------|-----|-----|------|
| vidu-image-pro_reference2image | 1.6875 | 3.1875 | 5.125 | 最高质量，中英文字精准渲染 |
| vidu-image_reference2image | 0.625 | 1.0 | 1.46875 | 标准版 |
| vidu-image-lite_reference2image | 0.3125 | 0.34375 | 0.40625 | 轻量版 |
| viduq3-fast_reference2image | 0.46875 | 0.78125 | 1.09375 | 高速，成本比 Pro 降约 50% |
| viduq3.1-fast_reference2image | 0.25 | 0.34375 | 0.71875 | 最新快速版 |
| viduq2-pro_reference2image | 0.9375 | 0.9375 | 1.71875 | 复杂逻辑，工业级稳定性 |
| viduq2-fast_reference2image | 0.28125 | — | — | 仅 1K |
| vidu-i2.5-fos/solis_reference2image | 按积分 0.03125 元/积分 | — | — | 自定义尺寸，透明背景，多图输出 |

（价格单位：元/张，北京区域）

**并发限制**：同一 API Key 下，Vidu 参考生图系列所有模型共享 **5 个并发**（包括 pro、lite、标准、q3-fast、q2-pro、q2-fast、q3.1-fast）。RPM 均为 300。

---

## 三、关键参数速查

### 3.1 输入/输出模态

- **Qwen-Image 系列**（3.0/2.1/2.0）：输入 Text + Image → 输出 Image
- **万相系列**：大部分为 Text → Image；wan2.7/2.6-image 和 wan2.5-i2i 支持 Image 输入
- **图像翻译**：Image → Image
- **第三方模型**：Text + Image（可选）→ Image

### 3.2 负向提示词与提示词改写

| 模型 | 负向提示词 | 提示词改写 |
|------|-----------|-----------|
| qwen-image-3.0-pro / 3.0 | ✅ | ✅ |
| qwen-image-2.1-pro / turbo | ❌ | ✅ |
| qwen-image-2.0-pro / 2.0 | ✅ | ✅ |
| 万相系列 | 文档未明确列出 | 部分支持智能提示词改写 |

### 3.3 上下文长度

Qwen-Image 3.0 系列支持最大 **4.5k token** 输入；2.0 系列支持 **1k token**。其余模型的上下文限制在文档中标注为"—"，需参考具体 API 文档。

---

## 四、部署区域与定价差异

多数模型部署于**华北2（北京）**，部分扩展至海外区域。海外定价通常略高于国内：

| 区域 | 典型溢价幅度 |
|------|-------------|
| 新加坡 | 约 10%–80%（因模型而异） |
| 日本（东京） | 与北京持平（wan2.7-image） |
| 德国（法兰克福） | 与北京持平（wan2.6 系列） |
| 美国（弗吉尼亚） | 与北京持平（wan2.6 系列） |

> **注意**：wan2.2-t2i-plus 新加坡价格为 0.366962 元/张，相比北京的 0.2 元/张溢价约 83%，而 wan2.6-image 新加坡仅溢价约 10%。不同模型的海外定价策略差异较大，请以各模型文档为准。

---

## 五、垂直场景模型

以下模型面向特定业务场景，大部分仅部署于北京，部分暂无公开定价：

| 模型 | 场景 | 价格 | RPM |
|------|------|------|-----|
| wanx-poster-generation-v1 | 创意海报自动生成 | 暂无公开定价 | 120 |
| wanx-sketch-to-image-lite | 涂鸦作画（5 种风格） | 0.06 元/张 | 120 |
| wanx-style-repaint-v1 | 人像风格重绘 | 0.12 元/张 | 120 |
| wanx-virtualmodel / virtualmodel-v2 | 虚拟模特换装 | 暂无公开定价 | 120 |
| shoemodel-v1 | 鞋靴 AI 试穿 | 暂无公开定价 | 120 |
| wanx-x-painting | 图像局部重绘 |

## 来源文档

- [图像生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-image-generation)
- [qwen-image-3.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-3-0-pro)
- [qwen-image-2.1-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-1-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-2-1-pro)
- [qwen-image-3.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-3-0)
- [qwen-image-2.1-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-1-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-2-1-turbo)
- [qwen-image-2.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-0-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-2-0-pro)
- [qwen-image-2.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-2-0)
- [qwen-mt-image-2.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-mt-image-2-0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-image-2-0)
- [qwen-mt-image](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-mt-image.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-image)
- [wan2.7-image](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-7-image.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-7-image)
- [wan2.6-image](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-6-image.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-6-image)
- [wan2.7-image-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-7-image-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-7-image-pro)
- [wan2.6-t2i](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-6-t2i.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-6-t2i)
- [wan2.5-t2i-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-5-t2i.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-5-t2i)
- [wan2.5-i2i-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-5-i2i.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-5-i2i)
- [wan2.2-t2i-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-2-t2i-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-2-t2i-flash)
- [wanx2.1-imageedit](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-imageedit.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-imageedit)
- [wan2.2-t2i-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-2-t2i-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-2-t2i-plus)
- [wan2.1-t2i-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-1-t2i-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-1-t2i-plus)
- [wan2.1-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-1-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-1-t2i-turbo)
- [wanx2.1-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-t2i-turbo)
- [wanx2.1-t2i-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-t2i-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-t2i-plus)
- [wanx2.0-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-0-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-0-t2i-turbo)
- [wanx-poster-generation-v1](../../raw/_short/wanx-poster-generation-v1-4789907bb9ad7880.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-poster-generation-v1)
- [wanx-sketch-to-image-lite](../../raw/_short/wanx-sketch-to-image-lite-8dac3bc2d1179eef.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-sketch-to-image-lite)
- [wanx-style-repaint-v1](../../raw/_short/wanx-style-repaint-v1-263f38ea208f7a8e.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-style-repaint-v1)
- [wanx-virtualmodel](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-virtualmodel.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-virtualmodel)
- [wanx-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-v1)
- [wanx-x-painting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-x-painting.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-x-painting)
- [shoemodel-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/shoemodel-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/shoemodel-v1)
- [z-image-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/z-image-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-turbo)
- [virtualmodel-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/virtualmodel-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/virtualmodel-v2)
- [facechain-facedetect](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/facechain-facedetect.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-facedetect)
- [image-erase-completion](../../raw/_short/image-erase-completion-a4406c94956ddf76.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erase-completion)
- [image-instance-segmentation](../../raw/_short/model-image-instance-segmentation-5f046ae59c681103.md) · [官网](https://help.aliyun.com/zh/model-studio/model-image-instance-segmentation)
- [kling/kling-v4-image-generation](../../raw/_short/kling-v4-image-generation-bb497c802abba4de.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v4-image-generation)
- [kling/kling-v4-long-image-generation](../../raw/_short/kling-v4-long-image-generation-7fafc13d4241e14f.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v4-long-image-generation)
- [kling/kling-v3-image-generation](../../raw/_short/kling-v3-image-generation-bb95fc4435bd7d49.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v3-image-generation)
- [vidu/vidu-image-pro_reference2image](../../raw/_short/vidu-image-pro-reference2image-e43b5b00850a669a.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-pro-reference2image)
- [kling/kling-v3-omni-image-generation](../../raw/_short/kling-v3-omni-image-generation-00a050d6e1dca59f.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v3-omni-image-generation)
- [vidu/vidu-image_reference2image](../../raw/_short/vidu-image-reference2image-7e821c1528310c26.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-reference2image)
- [vidu/viduq2-fast_reference2image](../../raw/_short/viduq2-fast-reference2image-8e4ef3717e4b44fa.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq2-fast-reference2image)
- [vidu/vidu-image-lite_reference2image](../../raw/_short/vidu-image-lite-reference2image-99d749cca4ba6359.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-lite-reference2image)
- [vidu/viduq2-pro_reference2image](../../raw/_short/viduq2-pro-reference2image-e1754bee1be8c0c6.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq2-pro-reference2image)
- [vidu/viduq3-fast_reference2image](../../raw/_short/viduq3-fast-reference2image-4c390633bdbaac3f.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq3-fast-reference2image)
- [vidu/vidu-i2.5-fos_reference2image](../../raw/_short/vidu-i2-5-fos-reference2image-f1c78315657fe477.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-i2-5-fos-reference2image)
- [vidu/viduq3.1-fast_reference2image](../../raw/_short/viduq3-1-fast-reference2image-09b0b9c98dde0e9a.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq3-1-fast-reference2image)
- [vidu/vidu-i2.5-solis_reference2image](../../raw/_short/vidu-i2-5-solis-reference2image-39e09043e76a3b0b.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-i2-5-solis-reference2image)


