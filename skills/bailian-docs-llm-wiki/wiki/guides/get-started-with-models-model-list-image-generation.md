# get started with models model list image generation

百炼平台的图像生成类目涵盖通义千问（Qwen-Image）、万相（Wan/Wanx）、可灵（Kling）、Vidu 及 Z-Image 等多个模型系列，提供文生图、图像编辑、多图参考生成、图片翻译、虚拟模特等能力。本文汇总各模型的定位、价格、限流与部署区域差异，帮助开发者快速选型并接入 API。完整模型索引见 [图像生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation.md)。

## 支持的模型与功能

### Qwen-Image 系列（阿里云百炼自研）

| 模型 | 定位 | 输入模态 | 负向提示词 | 北京单价（元/张） |
|---|---|---|---|---|
| qwen-image-3.0-pro | 旗舰版，4.5k token 输入，10px 小字渲染，12 国语言 | Text + Image | 支持 | — |
| qwen-image-3.0 | 加速版，适合批量日常创作 | Text + Image | 支持 | — |
| qwen-image-2.1-pro | 7B DiT，原生 RGBA 透明图，最多 10 张参考图编辑 | Text + Image | 不支持 | — |
| qwen-image-2.1-turbo | 性价比最优，生成与编辑一体化 | Text + Image | 不支持 | 0.1 |
| qwen-image-2.0-pro | 满血版，1k token 指令，最强文字渲染 | Text + Image | 支持 | 0.5 |
| qwen-image-2.0 | 加速版，效果与性能平衡 | Text + Image | 支持 | 0.2 |

详见 [qwen-image-3.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0-pro.md) 和 [qwen-image-2.1-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-1-pro.md)。

> **注意**：qwen-image-2.1-pro/turbo 在北京区域明确标注"负向提示词：不支持"，而 3.0 系列和 2.0 系列均支持。海外区域的能力表中未列出负向提示词字段，不代表支持——请以北京区域能力表为准。

### 图片翻译模型

| 模型 | 北京单价（元/张） | RPM |
|---|---|---|
| qwen-mt-image | 0.003 | 60 |
| qwen-mt-image-2.0 | 0.004 | 1 |

两者均支持中、英、日等 11 种语言的图片翻译，保留原始排版。可通过控制台 Playground 在线体验后再编码接入。参见 [qwen-mt-image](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-mt-image.md)。

> **注意**：qwen-mt-image-2.0 的 RPM 仅为 1，远低于 qwen-mt-image 的 60。如需批量调用，优先使用 qwen-mt-image 或申请提额。

### 万相（Wan/Wanx）系列

| 模型 | 功能 | 北京单价（元/张） | RPM |
|---|---|---|---|
| wan2.7-image-pro | 文生图/组图/编辑/多图参考/交互式编辑（旗舰） | 0.5 | 300 |
| wan2.7-image | 同上（标准版） | 0.2 | 300 |
| wan2.6-image | 图文一体化推理，多图融合，镜头光影控制 | 0.2 | 300 |
| wan2.6-t2i | 纯文生图，艺术风格/人像/长文本 | 0.2 | 60 |
| wan2.5-t2i-preview | 文生图 Preview，结构化长文本/图表 | 0.2 | 300 |
| wan2.5-i2i-preview | 图像编辑 Preview，多图参考 | 0.2 | 300 |
| wan2.2-t2i-plus | 文生图，丰富细节，最大 200 万像素 | 0.2 | 120 |
| wan2.2-t2i-flash | 文生图，更快速度 | 0.14 | 120 |
| wanx2.1-imageedit | 预设编辑任务（风格化/线稿/重绘/超分等） | 0.14 | 120 |
| wanx2.1-t2i-plus / wan2.1-t2i-plus | 文生图 Plus | 0.2 | 120 |
| wanx2.1-t2i-turbo / wan2.1-t2i-turbo | 文生图 Turbo | 0.14 | 120 |
| wanx2.0-t2i-turbo | 质感人像/创意设计 | 0.04 | 120 |
| wanx-v1 | 中英文双语，多风格 | 0.16 | 120 |

> **注意**：`wan2.1-t2i-plus` 与 `wanx2.1-t2i-plus` 为同一模型的不同命名（国际版 vs 国内版），功能和定价一致。`wan2.1-*` 仅部署在新加坡，`wanx2.1-*` 仅部署在北京。选择时请根据部署区域决定模型 ID。

### 专用场景模型

| 模型 | 用途 | 北京单价（元/张） |
|---|---|---|
| wanx-poster-generation-v1 | 创意海报自动生成 | 暂无公开定价 |
| wanx-sketch-to-image-lite | 涂鸦作画（5 种风格） | 0.06 |
| wanx-style-repaint-v1 | 人像风格重绘 | 0.12 |
| wanx-virtualmodel / virtualmodel-v2 | 虚拟模特换装 | 暂无公开定价 |
| shoemodel-v1 | 鞋靴 AI 试穿 | 暂无公开定价 |
| wanx-x-painting | 局部重绘（mask + prompt） | 暂无公开定价 |
| image-erase-completion | 图像擦除补全（不支持 prompt 消除） | 暂无公开定价 |
| image-instance-segmentation | 人物实例分割（像素级 mask） | 暂无公开定价 |
| facechain-facedetect | 人脸质量检测（用于 facechain 微调前校验） | 暂无公开定价 |

### Z-Image

[z-image-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/z-image-turbo.md)：60 亿参数、8 步推理的高效开源模型，支持中英双语文字渲染。提供标准模式（0.1 元/张）和思考模式（0.2 元/张）两种计费档位。RPM 120。

### 第三方模型：可灵（Kling）

| 模型 | 功能 | 计费方式 | RPM |
|---|---|---|---|
| kling/kling-v4-image-generation | 文生图/参考图/组图/多图主体参考 | 按积分，0.025 元/积分 | 300 |
| kling/kling-v4-long-image-generation | 电商详情页/网页长图 | 按积分，0.025 元/积分 | 300 |
| kling/kling-v3-omni-image-generation | 影视级叙事，组图，2K/4K 直出 | 1K/2K: 0.2 元/张，4K: 0.4 元/张 | 300 |
| kling/kling-v3-image-generation | 最多 10 张参考图，风格转绘/局部重绘 | 1K/2K: 0.2 元/张 | 300 |

可灵 v4 系列并发数为 10（共享），调用方式与自研模型不同，需参见专用 API 参考文档。

### 第三方模型：Vidu

| 模型 | 1K/1080P 单价 | 2K 单价 | 4K 单价 | RPM |
|---|---|---|---|---|
| vidu/vidu-image-pro_reference2image | 1.6875 | 3.1875 | 5.125 | 300 |
| vidu/viduq2-pro_reference2image | 0.9375 | 0.9375 | 1.71875 | 300 |
| vidu/vidu-image_reference2image | 0.625 | 1.0 | 1.46875 | 300 |
| vidu/viduq3-fast_reference2image | 0.46875 | 0.78125 | 1.09375 | 300 |
| vidu/vidu-image-lite_reference2image | 0.3125 | 0.34375 | 0.40625 | 300 |
| vidu/viduq2-fast_reference2image | 0.28125 | — | — | 300 |
| vidu/viduq3.1-fast_reference2image | 0.25 | 0.34375 | 0.71875 | 300 |
| vidu/vidu-i2.5-fos_reference2image | 按积分 0.03125 元/积分 | — | — | 300 |
| vidu/vidu-i2.5-solis_reference2image | 按积分 0.03125 元/积分 | — | — | 300 |

所有 Vidu reference2image 模型支持 0–14 张参考图输入，兼容文生图、参考生图和图片编辑。

> **注意**：Vidu 参考生图系列的 7 个模型（pro/lite/标准/q3-fast/q2-pro/q2-fast/q3.1-fast）在同一 API Key 下**共享 5 个并发数**。即这些模型运行中的任务总数不能超过 5。vidu-i2.5-fos 和 vidu-i2.5-solis 也各自共享 5 并发。规划批量任务时务必考虑此限制。

## 关键参数

- **输入模态**：Qwen-Image 系列支持 Text + Image 输入；万相 t2i 系列仅 Text；i2i/imageedit 系列需 Image 输入。
- **负向提示词（negative_prompt）**：Qwen-Image 3.0/2.0 系列支持，2.1 系列不支持。万相系列通过智能提示词改写间接优化。
- **提示词改写**：所有 Qwen-Image 和万相 2.x 系列均支持。
- **最大分辨率**：万相 2.1/2.2 系列支持最大 200 万像素；Vidu/Kling 支持 1K–4K 分辨率档位。
- **透明背景（RGBA）**：qwen-image-2.1-pro/turbo 原生支持透明图生成与主体提取；vidu-i2.5-fos/solis 也支持透明背景输出。
- **多参考图**：qwen-image-2.1-pro 最多 10 张；kling-v3 最多 10 张；Vidu 系列最多 14 张。

## 使用方式

1. **获取 API Key**：在百炼控制台创建 API Key。
2. **选择模型与区域**：根据部署区域选择对应 endpoint（北京 `cn-beijing`、新加坡 `ap-southeast-1` 等）。
3. **调用 API**：自研模型（Qwen-Image / Wan / Wanx）使用统一的图像生成 API；第三方模型（Kling / Vidu）使用各自的专用 API 接口。
4. **异步任务**：图像生成通常为异步接口，提交任务后轮询结果。

在线体验入口：
- 图像翻译：[Playground](https://bailian.console.aliyun.com/mt_image_playground)
- 模型市场与优惠：[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)

## 部署区域与限流差异

| 区域 | 覆盖模型范围 | 典型 RPM |
|---|---|---|
| 华北2（北京） | 全部自研 + 第三方 | 60–300（因模型而异） |
| 新加坡 | Qwen-Image 全系、Wan 2.2+、Z-Image | 120–300 |
| 日本（东京） | wan2.7-image | 300 |
| 德国（法兰克福） | wan2.6-image/t2i | 60 |
| 美国（弗吉尼亚） | wan2.6-image/t2i | 6000 |

> **注意**：同一模型在不同区域的 RPM 可能差异极大。例如 wan2.6-t2i 在北京为 60 RPM，在美国（弗吉尼亚）为 6000 RPM。qwen-image-2.0-pro 在所有区域仅 2 RPM，不适合高并发场景。生产环境请提前确认目标区域的限流配额。

## 限制和注意事项

1. **上下文长度**：所有图像生成模型的上下文限制表中"最大输入长度"和"最大输出长度"均标注为"—"，实际输入限制以 prompt token 数为准（如 Qwen-Image 3.0 系列最大 4.5k token，2.0 系列最大 1k token）。
2. **快照版本**：部分模型提供日期快照（如 `qwen-image-2.0-pro-2026-06-22`），主模型 ID 始终指向最新快照。如需锁定行为，请使用快照版本。
3. **计费差异**：第三方模型（Kling v4、Vidu i2.5 系列）按积分计费而非按张计费，输入参考图也消耗积分，实际成本需根据用量计算。
4. **并发共享**：Kling v4 系列共享 10 并发，Vidu reference2image 系列共享 5 并发，跨模型任务会互相占用配额。
5. **部分模型无公开定价**：wanx-poster-generation-v1、wanx-virtualmodel、virtualmodel-v2、shoemodel-v1、wanx-x-painting、image-erase-completion、image-instance-segmentation、facechain-facedetect 暂无公开定价，使用前请联系商务确认。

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


