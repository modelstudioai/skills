# get started with models model list image generation

百炼平台提供了丰富的图像生成模型，涵盖通义千问（Qwen-Image）、万相（Wanx/Wan）系列以及第三方厂商（如可灵、Vidu）的模型。这些模型支持文生图、图生图、图像编辑、透明背景生成及特定场景（如海报、虚拟模特）等功能，开发者可根据对画质、速度、成本及特定能力的需求选择合适的模型进行调用。

## 支持的模型与功能分类

根据推理服务供应商和功能特性，图像生成模型主要分为以下几类：

### 1. 通义千问图像系列 (Qwen-Image)
该系列由阿里云百炼提供推理服务，主打指令理解、文字渲染和统一生成/编辑能力。
*   **旗舰版**：[qwen-image-3.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0-pro.md) 和 [qwen-image-3.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0.md)。支持最大 4.5k token 输入，擅长复杂图文指令、小字渲染及多语言界面仿真。
*   **平衡版**：[qwen-image-2.1-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-1-pro.md) 和 [qwen-image-2.1-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-1-turbo.md)。采用轻量级架构，支持原生透明 RGBA 图像生成、主体提取及多图参考编辑。
*   **加速版**：[qwen-image-2.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-0-pro.md) 和 [qwen-image-2.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-0.md)。在效果与性能间取得最佳平衡，支持图片生成与编辑融合。

> **注意**：关于负向提示词（Negative Prompt）的支持情况存在差异。`qwen-image-3.0` 系列和 `qwen-image-2.0` 系列明确支持负向提示词；而 `qwen-image-2.1-pro` 和 `qwen-image-2.1-turbo` 在部分区域文档中标记为“不支持”或仅列出提示词改写能力。建议在调用前查阅具体模型的最新 API 文档确认参数兼容性。

### 2. 万相系列 (Wanx / Wan)
同样由阿里云百炼提供推理服务，分为通用生成、编辑及特定垂直场景模型。
*   **通用文生图/图生图**：包括 `wan2.7-image-pro`、`wan2.6-image`、`wan2.5-t2i-preview` 等。新版本（如 2.6/2.7）在美学表现、指令遵循和多图创意融合上有所升级。
*   **图像编辑与局部重绘**：`wanx2.1-imageedit` 支持预设编辑任务（风格化、线稿生图、局部重绘等）；`wanx-x-painting` 专注于基于 Mask 的局部重绘。
*   **垂直场景模型**：
    *   **图片翻译**：`qwen-mt-image` 和 `qwen-mt-image-2.0`，专注将中、英、日等 11 种语言的图片内容翻译并还原排版。
    *   **虚拟模特**：`wanx-virtualmodel` 和 `virtualmodel-v2`，用于替换商品展示图中的模特和背景。
    *   **其他**：`wanx-poster-generation-v1`（海报生成）、`wanx-sketch-to-image-lite`（涂鸦作画）、`wanx-style-repaint-v1`（人像风格重绘）。

### 3. 第三方厂商模型
百炼平台集成了多家外部厂商的图像生成能力，通过统一的 API 接口调用。
*   **可灵 AI (Kling)**：提供 `kling/kling-v4-image-generation`、`kling/kling-v3-image-generation` 等模型，支持文本生成图像、参考图生成及长图生成（电商详情页）。计费方式通常按积分计算。
*   **Vidu**：提供 `vidu/vidu-image-pro_reference2image`、`vidu/viduq3-fast_reference2image` 等模型，支持最多 14 张参考图输入，擅长 UI/图表像素级还原及复杂逻辑处理。
*   **Z-Image**：`z-image-turbo`，以高效著称，仅用 60 亿参数实现照片级真实感生成，适合对成本敏感且追求速度的场景。

## 关键参数与使用方式

### 输入模态
大多数现代模型（如 Qwen-Image 2.1+、Wan 2.6+、Kling V3+）均支持 **Text** 和 **Image** 作为输入模态，输出模态通常为 **Image**。这意味着开发者可以进行文生图（T2I）、图生图（I2I）以及基于参考图的编辑操作。

### 核心控制参数
*   **提示词改写 (Prompt Rewriting)**：多数模型支持此功能，系统会自动优化用户输入的简短提示词以提升生成质量。
*   **负向提示词 (Negative Prompt)**：用于排除不需要的元素。如前所述，需根据具体模型版本确认是否支持。
*   **分辨率与画幅**：不同模型支持的最大像素数不同（如 Wan 系列支持最高 200 万像素，Vidu Pro 支持 4K）。部分模型允许指定宽高比。
*   **参考图数量**：例如 Vidu 系列支持输入 0-14 张参考图，Qwen-Image-2.1-Pro 支持最多 10 张参考图进行局部编辑。

### 调用方式
所有模型均通过阿里云百炼的标准 API 接口进行调用。对于第三方模型（如 Kling、Vidu），虽然底层供应商不同，但百炼平台封装了统一的请求格式，开发者只需更改 `model` 参数即可切换模型。具体 API 参考请查阅各模型的详细文档页面。

## 限制与注意事项

### 限流策略 (Rate Limiting)
不同模型的 RPM（每分钟请求数）限制差异较大，开发者需根据业务并发量选择模型或申请提额：
*   **高并发模型**：`wan2.6-image`、`wan2.7-image`、`kling/v3` 等在华北2（北京）区域的 RPM 可达 300 甚至更高（部分全球部署节点如美国弗吉尼亚可达 6000 RPM）。
*   **低并发模型**：`qwen-image-2.0-pro` 的 RPM 仅为 2，`qwen-mt-image` 为 60。此类模型适合低频、高质量要求的场景，不适合高吞吐批量处理。
*   **共享并发**：部分第三方模型（如 Vidu 系列）在同一 API Key 下共享并发数（例如 Vidu 参考生图系列共享 5 个并发任务），需注意整体配额管理。

### 计费模式
*   **按张计费**：大多数阿里云自研模型（Qwen, Wan）按生成的图片数量计费，价格从 0.04 元/张（wanx2.0-t2i-turbo）到 0.5 元/张（qwen-image-2.0-pro）不等。
*   **按积分计费**：第三方模型（Kling, Vidu 部分型号）通常按积分计费，积分单价固定，但生成一张图消耗的积分数取决于分辨率、参考图数量等因素。
*   **Token 计费**：少数模型（如 Vidu i2.5-fos/solis）可能涉及输入输出 Token 换算积分，需仔细核对计费规则。

### 地域可用性
模型在不同地域（华北2-北京、新加坡、美国-弗吉尼亚等）的可用性和价格可能不同。例如，`qwen-image-3.0` 在全球多个主要区域均可用，而部分旧版万相模型可能仅在特定区域提供服务。建议在生产环境部署前，确认目标区域是否支持所需模型及其对应的限流配置。

## 来源文档

- [图像生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-image-generation)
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
- [wan2.2-t2i-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-2-t2i-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-2-t2i-flash)
- [wan2.2-t2i-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-2-t2i-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-2-t2i-plus)
- [wanx2.1-imageedit](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-imageedit.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-imageedit)
- [wan2.1-t2i-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-1-t2i-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-1-t2i-plus)
- [wanx2.1-t2i-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-t2i-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-t2i-plus)
- [wan2.1-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-1-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-1-t2i-turbo)
- [wanx2.1-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-t2i-turbo)
- [wanx2.0-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-0-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-0-t2i-turbo)
- [wanx-poster-generation-v1](../../raw/_short/wanx-poster-generation-v1-4789907bb9ad7880.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-poster-generation-v1)
- [wanx-sketch-to-image-lite](../../raw/_short/wanx-sketch-to-image-lite-8dac3bc2d1179eef.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-sketch-to-image-lite)
- [wanx-style-repaint-v1](../../raw/_short/wanx-style-repaint-v1-263f38ea208f7a8e.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-style-repaint-v1)
- [wanx-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-v1)
- [wanx-virtualmodel](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-virtualmodel.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-virtualmodel)
- [wanx-x-painting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-x-painting.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-x-painting)
- [z-image-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/z-image-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-turbo)
- [virtualmodel-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/virtualmodel-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/virtualmodel-v2)
- [qwen-image-3.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-3-0-pro)
- [facechain-facedetect](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/facechain-facedetect.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-facedetect)
- [shoemodel-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/shoemodel-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/shoemodel-v1)
- [image-instance-segmentation](../../raw/_short/model-image-instance-segmentation-5f046ae59c681103.md) · [官网](https://help.aliyun.com/zh/model-studio/model-image-instance-segmentation)
- [kling/kling-v4-image-generation](../../raw/_short/kling-v4-image-generation-bb497c802abba4de.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v4-image-generation)
- [kling/kling-v4-long-image-generation](../../raw/_short/kling-v4-long-image-generation-7fafc13d4241e14f.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v4-long-image-generation)
- [kling/kling-v3-image-generation](../../raw/_short/kling-v3-image-generation-bb95fc4435bd7d49.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v3-image-generation)
- [image-erase-completion](../../raw/_short/image-erase-completion-a4406c94956ddf76.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erase-completion)
- [vidu/vidu-image-pro_reference2image](../../raw/_short/vidu-image-pro-reference2image-e43b5b00850a669a.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-pro-reference2image)
- [vidu/vidu-image-lite_reference2image](../../raw/_short/vidu-image-lite-reference2image-99d749cca4ba6359.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-lite-reference2image)
- [vidu/viduq2-pro_reference2image](../../raw/_short/viduq2-pro-reference2image-e1754bee1be8c0c6.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq2-pro-reference2image)
- [vidu/viduq3-fast_reference2image](../../raw/_short/viduq3-fast-reference2image-4c390633bdbaac3f.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq3-fast-reference2image)
- [vidu/viduq3.1-fast_reference2image](../../raw/_short/viduq3-1-fast-reference2image-09b0b9c98dde0e9a.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq3-1-fast-reference2image)
- [vidu/vidu-i2.5-fos_reference2image](../../raw/_short/vidu-i2-5-fos-reference2image-f1c78315657fe477.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-i2-5-fos-reference2image)
- [vidu/vidu-i2.5-solis_reference2image](../../raw/_short/vidu-i2-5-solis-reference2image-39e09043e76a3b0b.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-i2-5-solis-reference2image)
- [vidu/vidu-image_reference2image](../../raw/_short/vidu-image-reference2image-7e821c1528310c26.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-reference2image)
- [kling/kling-v3-omni-image-generation](../../raw/_short/kling-v3-omni-image-generation-00a050d6e1dca59f.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v3-omni-image-generation)
- [vidu/viduq2-fast_reference2image](../../raw/_short/viduq2-fast-reference2image-8e4ef3717e4b44fa.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq2-fast-reference2image)


