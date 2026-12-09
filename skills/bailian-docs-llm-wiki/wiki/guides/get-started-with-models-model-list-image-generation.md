# get started with models model list image generation

百炼平台的图像生成类目涵盖通义千问（Qwen-Image）、万相（Wan/Wanx）、可灵（Kling）、Vidu 等多个模型系列，支持文生图、图像编辑、多图参考生成、图片翻译及电商场景专用能力。本文汇总各模型的定位、关键参数、计费与限流信息，帮助开发者快速选型并接入。完整模型索引见 [图像生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation.md)。

## 模型分类总览

### Qwen-Image 系列（通用生成与编辑）

| 模型 | 定位 | 输入模态 | 负向提示词 | 提示词改写 |
| --- | --- | --- | --- | --- |
| qwen-image-3.0-pro | 旗舰版，4.5k token 输入，10px 小字渲染，12 国语言，复杂版面一次生成 | Text + Image | 支持 | 支持 |
| qwen-image-3.0 | 加速版，同等文字渲染能力，适合批量产出 | Text + Image | 支持 | 支持 |
| qwen-image-2.1-pro | 70 亿参数轻量架构，原生 RGBA 透明支持，最多 10 张参考图编辑 | Text + Image | 不支持 | 支持 |
| qwen-image-2.1-turbo | 性价比最优，生成与编辑一体化，多参考图局部控制 | Text + Image | 不支持 | 支持 |
| qwen-image-2.0-pro | 满血版，1k token 指令，最强文字渲染与真实质感 | Text + Image | 支持 | 支持 |
| qwen-image-2.0 | 加速版，效果与性能平衡 | Text + Image | 支持 | 支持 |

详细能力说明参见 [qwen-image-3.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0-pro.md) 和 [qwen-image-2.1-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-1-pro.md)。

> **注意**：qwen-image-2.1 系列（pro/turbo）**不支持负向提示词**，而 2.0 和 3.0 系列均支持。从旧版本迁移时需调整调用逻辑。

### Qwen-MT-Image（图片翻译）

| 模型 | 单价（北京） | RPM |
| --- | --- | --- |
| qwen-mt-image | 0.003 元/张 | 60 |
| qwen-mt-image-2.0 | 0.004 元/张 | 1 |

支持中、英、日等 11 种语言的图片翻译，保留原始排版，支持术语定义与敏感词过滤。可通过控制台 Playground 在线体验。详见 [qwen-mt-image](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-mt-image.md)。

> **注意**：qwen-mt-image-2.0 的 RPM 仅为 1，远低于 qwen-mt-image 的 60。高并发场景应优先使用 qwen-mt-image。

### 万相（Wan）系列

#### 新一代统一模型（2.6 / 2.7）

| 模型 | 能力 | 单价（北京） | RPM（北京） |
| --- | --- | --- | --- |
| wan2.7-image-pro | 文生图/组图、图生组图、编辑、多图参考、交互式编辑 | 0.5 元/张 | 300 |
| wan2.7-image | 同上，标准版 | 0.2 元/张 | 300 |
| wan2.6-image | 图文一体化推理，多图融合，美学迁移，镜头光影控制 | 0.2 元/张 | 300 |
| wan2.6-t2i | 纯文生图，艺术风格精准控制，长文本生图 | 0.2 元/张 | 60 |

wan2.7 系列在文字渲染、主体一致性和复杂指令遵循上进一步增强，详见 [wan2.7-image-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-7-image-pro.md)。

#### Preview 模型（2.5）

| 模型 | 能力 | 单价（北京） | RPM |
| --- | --- | --- | --- |
| wan2.5-t2i-preview | 文生图，中英文及小语种文字生成，结构化长文本/图表 | 0.2 元/张 | 300 |
| wan2.5-i2i-preview | 图像编辑，指令控制，多图参考，高一致性保持 | 0.2 元/张 | 300 |

#### 经典文生图（2.0–2.2）

| 模型 | 特点 | 单价（北京） | RPM |
| --- | --- | --- | --- |
| wan2.2-t2i-plus | 丰富细节，最大 200 万像素 | 0.2 元/张 | 120 |
| wan2.2-t2i-flash | 更快生成速度，最大 200 万像素 | 0.14 元/张 | 120 |
| wanx2.1-t2i-plus | 语义理解强，风格泛化 | 0.2 元/张 | 120 |
| wanx2.1-t2i-turbo | 加速版 | 0.14 元/张 | 120 |
| wanx2.0-t2i-turbo | 质感人像与创意设计 | 0.04 元/张 | 120 |
| wanx-v1 | 中英双语，水彩/油画/中国画/素描等风格 | 0.16 元/张 | 120 |

> **注意**：`wan2.1-t2i-plus` / `wan2.1-t2i-turbo`（无 x 前缀）仅部署在新加坡区域，面向国际用户；`wanx2.1-t2i-plus` / `wanx2.1-t2i-turbo`（有 x 前缀）部署在北京区域。两者功能等价但服务区域不同，请根据部署需求选择正确的模型 ID。

#### 图像编辑与专用工具

| 模型 | 用途 | 单价（北京） |
| --- | --- | --- |
| wanx2.1-imageedit | 风格化、线稿生图、局部重绘、外扩、超分等 | 0.14 元/张 |
| wanx-style-repaint-v1 | 人像风格重绘 | 0.12 元/张 |
| wanx-sketch-to-image-lite | 涂鸦作画（5 种风格） | 0.06 元/张 |
| wanx-x-painting | 基于 mask 的局部重绘 | 暂无公开定价 |
| image-erase-completion | 擦除补全（人物/物体/文字/水印），不支持 [prompt](prompt.md) 消除 | 暂无公开定价 |
| image-instance-segmentation | 人物实例分割，像素级 mask | 暂无公开定价 |

#### 电商场景

| 模型 | 用途 |
| --- | --- |
| wanx-poster-generation-v1 | 创意海报自动生成（背景 + 文字排版） |
| wanx-virtualmodel / virtualmodel-v2 | 虚拟模特换装，保持姿态不变 |
| shoemodel-v1 | 鞋靴 AI 试穿，多视角输入 |
| facechain-facedetect | 人脸质量检测（用于 facechain 微调前置校验） |

### Z-Image

| 模型 | 特点 | 单价（北京） | RPM |
| --- | --- | --- | --- |
| z-image-turbo | 60 亿参数，8 步推理，照片级真实感，中英双语渲染 | 标准 0.1 / 思考 0.2 元/张 | 120 |

z-image-turbo 区分"标准"和"思考"两种生成模式，思考模式价格翻倍但语义理解更强。

### 第三方模型：可灵（Kling）

| 模型 | 能力 | 计费方式 | RPM |
| --- | --- | --- | --- |
| kling/kling-v4-image-generation | 文生图、参考图、组图、多图主体参考 | 按积分，0.025 元/积分 | 300 |
| kling/kling-v4-long-image-generation | 电商详情页 / 网页设计长图 | 按积分，0.025 元/积分 | 300 |
| kling/kling-v3-omni-image-generation | 影视级叙事，系列组图，2K/4K 直出 | 1K/2K: 0.2，4K: 0.4 元/张 | 300 |
| kling/kling-v3-image-generation | 最多 10 张参考图，风格转绘，局部重绘 | 1K/2K: 0.2 元/张 | 300 |

可灵 v4 系列采用积分计费，输入参考图和输出图像均消耗积分，并发数上限为 10（共享）。调用方式与百炼自有模型不同，需参见专用 API 参考文档。

### 第三方模型：Vidu

| 模型 | 定位 | 1K 单价 | 2K 单价 | 4K 单价 |
| --- | --- | --- | --- | --- |
| vidu/vidu-image-pro_reference2image | Pro 版，高精度 | 1.6875 | 3.1875 | 5.125 |
| vidu/vidu-image_reference2image | 标准版 | 0.625 | 1.0 | 1.46875 |
| vidu/vidu-image-lite_reference2image | Lite 版，低成本 | 0.3125 | 0.34375 | 0.40625 |
| vidu/viduq3-fast_reference2image | Q3 快速版 | 0.46875 | 0.78125 | 1.09375 |
| vidu/viduq3.1-fast_reference2image | Q3.1 快速版 | 0.25 | 0.34375 | 0.71875 |
| vidu/viduq2-pro_reference2image | Q2 Pro，复杂逻辑 | 0.9375 | 0.9375 | 1.71875 |
| vidu/viduq2-fast_reference2image | Q2 快速版 | 0.28125 | — | — |
| vidu/vidu-i2.5-fos_reference2image | I2.5 FOS，透明背景，多图输出 | 按积分 0.03125 元/积分 | | |
| vidu/vidu-i2.5-solis_reference2image | I2.5 Solis，同上 | 按积分 0.03125 元/积分 | | |

单位均为元/张（积分制除外）。所有 Vidu 模型支持 0–14 张参考图输入，RPM 均为 300。

> **注意**：Vidu 参考生图系列的多个模型（pro/lite/标准/q3-fast/q2-pro/q2-fast/q3.1-fast）**共享 5 个并发任务**。同一 API Key 下这些模型的运行中任务总数不能超过 5，而非每个模型独立 5 个并发。I2.5 系列同样共享 5 个并发。

## 关键参数说明

### 输入能力

- **输入模态**：Qwen-Image 和 Wan 2.5+ 系列支持 Text + Image 双模态输入；早期 Wanx 文生图模型仅支持 Text 输入。
- **最大输入长度**：qwen-image-3.0 系列支持 4.5k token；qwen-image-2.0 系列支持 1k token。其他模型的上下文限制字段未公开具体数值。
- **参考图数量**：qwen-image-2.1-pro 最多 10 张；kling-v3 最多 10 张；Vidu 系列最多 14 张。

### 输出控制

- **分辨率**：Wan 2.0–2.2 系列最大 200 万像素；Kling v3-omni 支持 1K/2K/4K；Vidu 支持 1K/2K/4K 及自定义尺寸。
- **透明背景**：qwen-image-2.1 系列原生支持 RGBA 输出；Vidu I2.5 系列支持透明背景。
- **负向提示词**：仅 Qwen-Image 2.0/3.0 系列支持，2.1 系列不支持。
- **提示词改写**：Qwen-Image 全系列及 Wan 系列均支持智能提示词改写。

### 快照版本

部分模型提供日期快照版本以锁定行为：
- `qwen-image-2.0-pro` 等同于 `qwen-image-2.0-pro-2026-04-22`（另有 `2026-06-22` 快照）
- `qwen-image-2.0` 等同于 `qwen-image-2.0-2026-03-03`

生产环境建议使用快照版本以避免模型更新导致输出变化。

## 部署区域与可用性

| 区域 | 覆盖模型 |
| --- | --- |
| 华北2（北京） | 几乎所有模型 |
| 新加坡 | Qwen-Image 全系列、Wan 2.5+、wan2.1-t2i-plus/turbo（国际版）、wan2.2 系列 |
| 日本（东京） | Qwen-Image 2.1+/3.0、wan2.7-image、wan2.6-image/t2i |
| 德国（法兰克福） | Qwen-Image 2.1+/3.0、wan2.6-image/t2i |
| 美国（弗吉尼亚） | Qwen-Image 2.1+/3.0、wan2.6-image/t2i |
| 中国香港 | Qwen-Image 2.1+/3.0 |

第三方模型（Kling、Vidu）目前仅在华北2（北京）区域提供服务。

> **注意**：同一模型在不同区域的 RPM 可能差异显著。例如 wan2.6-image 在北京 RPM 为 300，而在美国（弗吉尼亚）RPM 高达 6000 且附带 TPM 限制（60,000,000）。选型时需结合目标区域的实际限流配额。

## 计费模式

1. **按张计费**：大多数百炼自有模型和部分第三方模型采用固定单价（元/张），不同分辨率可能对应不同价格档位。
2. **按积分计费**：Kling v4 系列和 Vidu I2.5 系列按积分计费，输入参考图和输出图像均消耗积分。积分单价分别为 0.025 元/积分（Kling）和 0.03125 元/积分（Vidu）。
3. **暂无公开定价**：wanx-poster-generation-v1、wanx-virtualmodel、virtualmodel-v2、shoemodel-v1、facechain-facedetect、image-erase-completion、image-instance-segmentation、wanx-x-painting 等模型未在文档中公开价格，需联系平台确认。

国际区域价格通常略高于北京区域（含汇率换算），具体以控制台实时展示为准。

## 限流与并发

- **RPM 范围**：最低 1（qwen-mt-image-2.0）、2（qwen-image-2.0-pro），最高 6000（wan2.6 系列美国区域）。主流模型 RPM 在 120–300 之间。
- **TPM 限制**：部分模型额外施加 TPM 限制，如 wanx-v1（3,000）、wanx-sketch-to-image-lite（3,000）、wan2.7-image 东京区域（1,000,000）。
- **并发共享**：Kling v4 系列共享 10 个并发；Vidu 参考生图系列共享 5 个并发。超出并发限制的请求将排队或拒绝。

## 使用方式

- **百炼自有模型**（Qwen-Image、Wan/Wanx、Z-Image）：通过百炼统一 API 调用，推理服务供应商为阿里云百炼。
- **可灵模型**：推理服务供应商为可灵 AI，需使用专用 API 接口，参见可灵图像生成 API 参考文档。
- **Vidu 模型**：推理服务供应商为 Vidu，通过百炼平台代理调用。
- **在线体验**：qwen-mt-image 系列提供控制台 Playground，可在编码前验证效果。

## 来源文档

- [图像生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-image-generation)
- [qwen-image-3.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-3-0-pro)
- [qwen-image-2.1-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-1-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-2-1-turbo)
- [qwen-image-2.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-0-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-2-0-pro)
- [qwen-image-2.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-2-0)
- [qwen-mt-image](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-mt-image.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-image)
- [qwen-mt-image-2.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-mt-image-2-0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-image-2-0)
- [wan2.7-image-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-7-image-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-7-image-pro)
- [wan2.7-image](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-7-image.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-7-image)
- [wan2.6-image](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-6-image.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-6-image)
- [wan2.6-t2i](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-6-t2i.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-6-t2i)
- [wan2.5-i2i-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-5-i2i.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-5-i2i)
- [wan2.5-t2i-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-5-t2i.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-5-t2i)
- [wan2.2-t2i-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-2-t2i-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-2-t2i-flash)
- [wan2.2-t2i-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-2-t2i-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-2-t2i-plus)
- [wanx2.1-imageedit](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-imageedit.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-imageedit)
- [wan2.1-t2i-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-1-t2i-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-1-t2i-plus)
- [wanx2.1-t2i-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-t2i-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-t2i-plus)
- [wan2.1-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-1-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-1-t2i-turbo)
- [wanx2.1-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-t2i-turbo)
- [wanx-sketch-to-image-lite](../../raw/_short/wanx-sketch-to-image-lite-8dac3bc2d1179eef.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-sketch-to-image-lite)
- [wanx2.0-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-0-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-0-t2i-turbo)
- [wanx-poster-generation-v1](../../raw/_short/wanx-poster-generation-v1-4789907bb9ad7880.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-poster-generation-v1)
- [wanx-virtualmodel](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-virtualmodel.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-virtualmodel)
- [wanx-x-painting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-x-painting.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-x-painting)
- [z-image-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/z-image-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-turbo)
- [virtualmodel-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/virtualmodel-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/virtualmodel-v2)
- [shoemodel-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/shoemodel-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/shoemodel-v1)
- [facechain-facedetect](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/facechain-facedetect.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-facedetect)
- [image-erase-completion](../../raw/_short/image-erase-completion-a4406c94956ddf76.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erase-completion)
- [image-instance-segmentation](../../raw/_short/model-image-instance-segmentation-5f046ae59c681103.md) · [官网](https://help.aliyun.com/zh/model-studio/model-image-instance-segmentation)
- [kling/kling-v4-image-generation](../../raw/_short/kling-v4-image-generation-bb497c802abba4de.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v4-image-generation)
- [wanx-style-repaint-v1](../../raw/_short/wanx-style-repaint-v1-263f38ea208f7a8e.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-style-repaint-v1)
- [kling/kling-v4-long-image-generation](../../raw/_short/kling-v4-long-image-generation-7fafc13d4241e14f.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v4-long-image-generation)
- [kling/kling-v3-omni-image-generation](../../raw/_short/kling-v3-omni-image-generation-00a050d6e1dca59f.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v3-omni-image-generation)
- [kling/kling-v3-image-generation](../../raw/_short/kling-v3-image-generation-bb95fc4435bd7d49.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v3-image-generation)
- [vidu/vidu-image_reference2image](../../raw/_short/vidu-image-reference2image-7e821c1528310c26.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-reference2image)
- [vidu/vidu-image-pro_reference2image](../../raw/_short/vidu-image-pro-reference2image-e43b5b00850a669a.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-pro-reference2image)
- [vidu/vidu-image-lite_reference2image](../../raw/_short/vidu-image-lite-reference2image-99d749cca4ba6359.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-lite-reference2image)
- [vidu/viduq2-fast_reference2image](../../raw/_short/viduq2-fast-reference2image-8e4ef3717e4b44fa.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq2-fast-reference2image)
- [vidu/viduq2-pro_reference2image](../../raw/_short/viduq2-pro-reference2image-e1754bee1be8c0c6.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq2-pro-reference2image)
- [vidu/viduq3.1-fast_reference2image](../../raw/_short/viduq3-1-fast-reference2image-09b0b9c98dde0e9a.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq3-1-fast-reference2image)
- [vidu/vidu-i2.5-fos_reference2image](../../raw/_short/vidu-i2-5-fos-reference2image-f1c78315657fe477.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-i2-5-fos-reference2image)
- [wanx-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-v1)
- [vidu/vidu-i2.5-solis_reference2image](../../raw/_short/vidu-i2-5-solis-reference2image-39e09043e76a3b0b.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-i2-5-solis-reference2image)
- [vidu/viduq3-fast_reference2image](../../raw/_short/viduq3-fast-reference2image-4c390633bdbaac3f.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq3-fast-reference2image)
- [qwen-image-2.1-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-1-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-2-1-pro)
- [qwen-image-3.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-3-0)


