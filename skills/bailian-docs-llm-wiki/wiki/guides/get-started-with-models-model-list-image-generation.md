# get started with models model list image generation

百炼平台提供丰富的图像生成模型，涵盖通义千问（Qwen-Image）系列、万相（Wan/Wanx）系列以及第三方模型（可灵 AI、Vidu），支持文生图、图像编辑、多图参考生成、图片翻译等多种能力。本文汇总各模型的核心参数、定价与限流信息，帮助开发者快速选型并接入。

## 模型总览

完整模型列表见 [图像生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation.md)。按供应商和功能可分为以下几类：

### Qwen-Image 系列（阿里云百炼）

| 模型 | 定位 | 输入模态 | 负向提示词 | 北京单价（元/张） | RPM |
|------|------|----------|-----------|-------------------|-----|
| qwen-image-3.0-pro | 旗舰版，4.5k token 输入，10px 小字渲染，12 国语言 | Text + Image | ✅ | — | — |
| qwen-image-3.0 | 标准版，批量产出性价比优 | Text + Image | ✅ | — | — |
| qwen-image-2.1-pro | 统一生成与编辑，原生 RGBA 透明，最多 10 张参考图 | Text + Image | ❌ | — | — |
| qwen-image-2.1-turbo | 轻量高性价比，生成与编辑一体化 | Text + Image | ❌ | 0.1 | — |
| qwen-image-2.0-pro | 满血版，最强文字渲染与真实质感 | Text + Image | ✅ | 0.5 | 2 |
| qwen-image-2.0 | 加速版，效果与性能平衡 | Text + Image | ✅ | 0.2 | 120 |

> **注意**：qwen-image-2.1-pro/turbo 在北京区域明确标注"负向提示词：不支持"，而 qwen-image-3.0 系列和 2.0 系列均支持。海外区域（新加坡等）的 2.1 系列文档中未列出负向提示词字段，请以实际 API 行为为准。详见 [qwen-image-2.1-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-1-pro.md) 和 [qwen-image-3.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0-pro.md)。

### 图片翻译模型

| 模型 | 功能 | 北京单价（元/张） | RPM |
|------|------|-------------------|-----|
| qwen-mt-image | 11 语言图片翻译，支持术语定义、敏感词过滤 | 0.003 | 60 |
| qwen-mt-image-2.0 | 同上，升级版 | 0.004 | 60 |

### 万相（Wan/Wanx）系列（阿里云百炼）

| 模型 | 定位 | 北京单价（元/张） | RPM |
|------|------|-------------------|-----|
| wan2.7-image-pro | 旗舰版，文生图/组图/编辑/多图参考/交互式编辑 | 0.5 | 300 |
| wan2.7-image | 标准版，同上能力 | 0.2 | 300 |
| wan2.6-image | 全能图像生成，多图融合、一致性控制 | 0.2 | 300 |
| wan2.6-t2i | 文生图，艺术风格与人像升级 | 0.2 | 60 |
| wan2.5-i2i-preview | 图像编辑 Preview | 0.2 | 300 |
| wan2.5-t2i-preview | 文生图 Preview，擅长结构化长文本 | 0.2 | 300 |
| wan2.2-t2i-plus | 文生图 Plus，最大 200 万像素 | 0.2 | 120 |
| wan2.2-t2i-flash | 文生图 Flash，更快生成速度 | 0.14 | 120 |
| wanx2.1-imageedit | 图像编辑（风格化、局部重绘、超分等） | 0.14 | 120 |
| wanx2.1-t2i-plus / wan2.1-t2i-plus | 文生图 Plus | 0.2 | 120 |
| wanx2.1-t2i-turbo / wan2.1-t2i-turbo | 文生图 Turbo | 0.14 | 120 |
| wanx2.0-t2i-turbo | 文生图，质感人像与创意设计 | 0.04 | 120 |
| z-image-turbo | 60 亿参数 8 步推理，照片级真实感 | 0.1（标准）/ 0.2（思考） | 120 |

> **注意**：`wan2.1-t2i-plus` 与 `wanx2.1-t2i-plus` 为同一能力的不同命名版本（前者仅部署新加坡，后者部署北京）。`wan2.1-t2i-turbo` 与 `wanx2.1-t2i-turbo` 同理。选型时注意区域可用性。

### 专用工具模型（阿里云百炼）

| 模型 | 功能 | 北京单价（元/张） |
|------|------|-------------------|
| wanx-poster-generation-v1 | 创意海报自动生成 | 暂无公开定价 |
| wanx-sketch-to-image-lite | 涂鸦作画（5 种风格） | 0.06 |
| wanx-style-repaint-v1 | 人像风格重绘 | 0.12 |
| wanx-v1 | 中英文文生图（水彩、油画等） | 0.16 |
| wanx-virtualmodel / virtualmodel-v2 | 虚拟模特商品展示 | 暂无公开定价 |
| shoemodel-v1 | 鞋靴 AI 试穿 | 暂无公开定价 |
| image-erase-completion | 图像擦除补全（mask 指定区域） | 暂无公开定价 |
| image-instance-segmentation | 人物实例分割 | 暂无公开定价 |
| facechain-facedetect | 人脸检测（facechain 微调前置） | 暂无公开定价 |
| wanx-x-painting | 图像局部重绘 | 暂无公开定价 |

### 第三方模型

#### 可灵 AI（Kling）

| 模型 | 功能 | 计费方式 | RPM |
|------|------|----------|-----|
| kling/kling-v4-image-generation | 文生图、参考图、组图、多图主体参考 | 0.025 元/积分 | 300 |
| kling/kling-v4-long-image-generation | 电商详情页/网页长图 | 0.025 元/积分 | 300 |
| kling/kling-v3-omni-image-generation | 影视级叙事，2K/4K 直出 | 0.2（1K/2K）/ 0.4（4K）元/张 | 300 |
| kling/kling-v3-image-generation | 最多 10 张参考图，风格锁定 | 0.2 元/张（1K/2K） | 300 |

可灵 v4 系列并发数为 10（共享），调用方式参见 [kling/kling-v4-image-generation](../../raw/_short/kling-v4-image-generation-bb497c802abba4de.md)。

#### Vidu

| 模型 | 1K 单价（元/张） | 2K | 4K | RPM |
|------|------------------|----|----|-----|
| vidu/vidu-image-pro_reference2image | 1.6875（1080P） | 3.1875 | 5.125 | 300 |
| vidu/vidu-image_reference2image | 0.625 | 1.0 | 1.46875 | 300 |
| vidu/vidu-image-lite_reference2image | 0.3125（1080P） | 0.34375 | 0.40625 | 300 |
| vidu/viduq3-fast_reference2image | 0.46875 | 0.78125 | 1.09375 | 300 |
| vidu/viduq3.1-fast_reference2image | 0.25 | 0.34375 | 0.71875 | 300 |
| vidu/viduq2-pro_reference2image | 0.9375 | 0.9375 | 1.71875 | 300 |
| vidu/viduq2-fast_reference2image | 0.28125 | — | — | 300 |
| vidu/vidu-i2.5-solis_reference2image | 按积分计费（0.03125 元/积分） | — | — | 300 |
| vidu/vidu-i2.5-fos_reference2image | 按积分计费（0.03125 元/积分） | — | — | 300 |

所有 Vidu 参考生图系列共享 **5 个并发数**（同一 API Key 下运行中任务总数不超过 5）。支持 0–14 张参考图输入。

## 关键参数说明

- **输入模态**：Qwen-Image 系列支持 Text + Image 输入；万相文生图模型仅接受 Text；编辑类模型接受 Image + Text。
- **负向提示词（negative_prompt）**：用于排除不期望的元素，仅部分模型支持（见上表）。
- **提示词改写（prompt_rewrite）**：Qwen-Image 全系列及万相 2.x 系列均支持智能提示词改写。
- **最大像素**：万相 2.x 文生图系列支持最大 200 万像素输出。
- **分辨率档位**：第三方模型（Kling、Vidu）按 1K/2K/4K 分档计费，分辨率越高单价越贵。
- **快照版本**：部分模型提供日期快照（如 `qwen-image-2.0-pro-2026-06-22`），用于锁定特定版本行为。

## 区域部署与定价差异

- **华北2（北京）**：所有模型均可用，价格为基准价。
- **新加坡**：大部分模型可用，价格略高于北京（约 10%–80% 溢价）。
- **日本（东京）、德国（法兰克福）、美国（弗吉尼亚）**：部分模型可用，全球部署区域价格通常与北京一致。
- Qwen-Image 3.0 系列覆盖全部 6 个区域；万相早期模型（wanx-v1 等）仅限北京。

> **注意**：qwen-image-2.0-pro 的 RPM 仅为 **2**（北京和新加坡均为 2），远低于同系列加速版的 120。高并发场景应优先选用 qwen-image-2.0 或 qwen-image-2.1-turbo。详见 [qwen-image-2.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-0-pro.md)。

## 使用方式

1. **API 调用**：通过百炼 DashScope API 或 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)调用，传入 `model` 参数指定模型名称。
2. **在线体验**：图片翻译模型可通过控制台 [Playground](https://bailian.console.aliyun.com/mt_image_playground) 先行体验。
3. **第三方模型**：可灵和 Vidu 模型通过百炼统一网关调用，具体 API 格式参见各模型的 API 参考文档。
4. **异步任务**：图像生成通常为异步接口，提交任务后轮询获取结果。

## 限制与注意事项

- 部分专用工具模型（海报生成、虚拟模特、鞋靴模特等）暂无公开定价，需联系商务确认。
- 第三方模型的并发限制为**共享**机制，同一 API Key 下多个模型共用并发额度。
- 模型价格以百炼控制台实时展示为准，文档仅列原价，不含限时优惠。
- `image-erase-completion` 不支持通过 prompt 指定消除内容，仅支持 mask 区域指定。
- qwen-image-2.1-pro 支持透明 RGBA 生成和主体提取，但**不支持**单次请求拆分多个独立图层。

## 来源文档

- [图像生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-image-generation)
- [qwen-image-3.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-3-0-pro)
- [qwen-image-3.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-3-0)
- [qwen-image-2.1-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-1-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-2-1-pro)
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
- [wan2.2-t2i-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-2-t2i-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-2-t2i-plus)
- [wanx2.1-imageedit](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-imageedit.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-imageedit)
- [wan2.1-t2i-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-1-t2i-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-1-t2i-plus)
- [wanx2.1-t2i-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-t2i-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-t2i-plus)
- [wan2.2-t2i-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-2-t2i-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-2-t2i-flash)
- [wanx2.1-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-t2i-turbo)
- [wan2.1-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-1-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-1-t2i-turbo)
- [wanx2.0-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-0-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-0-t2i-turbo)
- [wanx-sketch-to-image-lite](../../raw/_short/wanx-sketch-to-image-lite-8dac3bc2d1179eef.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-sketch-to-image-lite)
- [wanx-poster-generation-v1](../../raw/_short/wanx-poster-generation-v1-4789907bb9ad7880.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-poster-generation-v1)
- [wanx-style-repaint-v1](../../raw/_short/wanx-style-repaint-v1-263f38ea208f7a8e.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-style-repaint-v1)
- [wanx-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-v1)
- [wanx-virtualmodel](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-virtualmodel.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-virtualmodel)
- [wanx-x-painting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-x-painting.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-x-painting)
- [virtualmodel-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/virtualmodel-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/virtualmodel-v2)
- [z-image-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/z-image-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-turbo)
- [facechain-facedetect](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/facechain-facedetect.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-facedetect)
- [shoemodel-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/shoemodel-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/shoemodel-v1)
- [image-erase-completion](../../raw/_short/image-erase-completion-a4406c94956ddf76.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erase-completion)
- [image-instance-segmentation](../../raw/_short/model-image-instance-segmentation-5f046ae59c681103.md) · [官网](https://help.aliyun.com/zh/model-studio/model-image-instance-segmentation)
- [kling/kling-v4-image-generation](../../raw/_short/kling-v4-image-generation-bb497c802abba4de.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v4-image-generation)
- [kling/kling-v4-long-image-generation](../../raw/_short/kling-v4-long-image-generation-7fafc13d4241e14f.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v4-long-image-generation)
- [kling/kling-v3-omni-image-generation](../../raw/_short/kling-v3-omni-image-generation-00a050d6e1dca59f.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v3-omni-image-generation)
- [kling/kling-v3-image-generation](../../raw/_short/kling-v3-image-generation-bb95fc4435bd7d49.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v3-image-generation)
- [vidu/vidu-image_reference2image](../../raw/_short/vidu-image-reference2image-7e821c1528310c26.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-reference2image)
- [vidu/vidu-image-lite_reference2image](../../raw/_short/vidu-image-lite-reference2image-99d749cca4ba6359.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-lite-reference2image)
- [vidu/vidu-image-pro_reference2image](../../raw/_short/vidu-image-pro-reference2image-e43b5b00850a669a.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-pro-reference2image)
- [vidu/viduq2-fast_reference2image](../../raw/_short/viduq2-fast-reference2image-8e4ef3717e4b44fa.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq2-fast-reference2image)
- [vidu/viduq2-pro_reference2image](../../raw/_short/viduq2-pro-reference2image-e1754bee1be8c0c6.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq2-pro-reference2image)
- [vidu/viduq3-fast_reference2image](../../raw/_short/viduq3-fast-reference2image-4c390633bdbaac3f.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq3-fast-reference2image)
- [vidu/viduq3.1-fast_reference2image](../../raw/_short/viduq3-1-fast-reference2image-09b0b9c98dde0e9a.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq3-1-fast-reference2image)
- [vidu/vidu-i2.5-solis_reference2image](../../raw/_short/vidu-i2-5-solis-reference2image-39e09043e76a3b0b.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-i2-5-solis-reference2image)
- [vidu/vidu-i2.5-fos_reference2image](../../raw/_short/vidu-i2-5-fos-reference2image-f1c78315657fe477.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-i2-5-fos-reference2image)


