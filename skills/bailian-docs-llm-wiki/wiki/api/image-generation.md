# image generation

百炼平台提供多种图像生成能力，覆盖文生图（T2I）、图生图（I2I）、图像编辑、局部重绘、风格迁移、创意工具等全场景需求。核心模型包括千问图像系列、万相（WanX）、Z-Image、可灵（Kling）、Vidu 及 FaceChain 等，支持同步/异步调用、多地域部署与 OpenAI 兼容协议。所有服务均需严格遵循地域隔离原则，API Key、Endpoint 与模型必须同属一个地域。

## 支持的模型/功能

平台图像生成能力按技术路径与定位分为三类：

- **通用文生图与编辑模型**：  
  - `qwen-image-3.0-pro` / `qwen-image-3.0`（支持 T2I + I2I，[千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)）；  
  - `wan2.7-image-pro` / `wan2.7-image`（支持文生图、组图、图生图、编辑，4K 输出仅限文生图场景）；  
  - `wan2.6-t2i`（V2 文生图专用，支持自由尺寸，总像素约束为 [1280×1280, 1440×1440]）；  
  - `z-image-turbo`（轻量级文生图，响应快，支持中英文字渲染）。

- **专业编辑与创意工具**：  
  - `wan2.5-i2i-preview`（通用图像编辑，支持单图编辑与多图融合）；  
  - `wanx-style-repaint-v1`（人像风格重绘）、`wanx-virtualmodel`（虚拟模特）、`shoemodel-v1`（鞋靴试穿）等均属创意工具类，但当前仅限免费体验，额度用尽后不可调用且不支持付费，详见[创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md)；  
  - `facechain-finetune`（人物形象训练）与 `facechain-facedetect`（人脸检测）构成 FaceChain 写真生成闭环，需先完成训练再生成，计费为 2.5 元/次训练。

- **视频/多模态延伸模型**：  
  - `kling/kling-v3-omni-image-generation`（支持分镜组图生成）；  
  - `vidu/viduq3.1-fast_reference2image`（支持分辨率与画幅比例显式指定）。

> **注意**：文档中 `wanx-x-painting`（图像局部重绘）、`wanx-virtualmodel`、`shoemodel-v1`、`image-erase-completion` 等模型在多篇文档（如 [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md)、[虚拟模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md)）中明确标注“仅提供免费体验，额度用尽后不可调用且不支持付费”，与常规付费模型能力策略不一致，开发者应避免将其纳入生产环境长期依赖链路。

## 关键参数

| 参数名 | 类型 | 说明 | 示例值 |
|--------|------|------|--------|
| `model` | string | 必选。模型唯一标识符，须与所选地域支持列表一致 | `"qwen-image-3.0-pro"`, `"wan2.7-image-pro"` |
| `size` | string | 可选。输出图像分辨率，格式为 `"宽*高"`（像素），部分模型支持自动推荐 | `"1024*1024"`, `"2048*1024"`；`qwen-image-3.0-pro` 默认不指定时由模型自动推荐 |
| `n` | integer | 可选。生成图像张数（部分模型支持），范围通常为 1–9 | `4`（`kling/kling-v3-image-generation`） |
| `series_amount` | integer | 仅 `kling/kling-v3-omni-image-generation` 支持，用于组图模式 | `3` |
| `input.image_url` | string | 图生图/I2I 场景必选，公网可访问的 PNG/JPEG 图像 URL | `"https://example.com/ref.png"` |
| `prompt` | string | 必选。文本提示词，支持中英文及复杂语义描述 | `"水墨风格江南园林，飞檐翘角，雾气氤氲"` |

> **注意**：`size` 参数行为存在模型间差异：`wan2.5-i2i-preview` 默认生成 `1280*1280` 并保持输入图宽高比；而 `qwen-image-3.0-pro` 在未指定 `size` 时由模型根据提示词自动推荐分辨率，二者逻辑不统一，调用前须查阅对应模型文档。

## 使用方式

### 调用协议与模式
- **同步调用**：适用于 `qwen-image-3.0-pro`、`wan2.7-image-pro`、`z-image-turbo` 等低延迟模型，一次 HTTP POST 即返回结果（含 base64 或 image URL）。Endpoint 示例：  
  `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`
- **异步调用**：适用于耗时较长任务（如 `wan2.5-i2i-preview`、`kling/kling-v3-image-generation`、`vidu/vidu-image_pro_reference2image`），需两步：  
  1. `POST /generation` 创建任务，获取 `task_id`；  
  2. `GET /tasks/{task_id}` 轮询状态，成功后返回图像 URL（有效期 24 小时）。  
  所有异步请求必须携带 `X-DashScope-Async: enable` 请求头，缺失将报错 `current user api does not support synchronous calls`。

### 地域与域名要求
- **强制同地域**：API Key、Endpoint URL 与模型必须属于同一地域（如华北2北京、新加坡、美国弗吉尼亚），跨地域调用必然失败（见 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)）。
- **推荐使用业务空间专属域名**：华北2（北京）和新加坡地域已启用 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com` 等新域名，性能与稳定性更优，旧域名 `dashscope.aliyuncs.com` 仍可用但非首选。

## 限制和注意事项

- **分辨率与格式限制**：  
  - 所有主流模型输出格式均为 `PNG`；  
  - 分辨率下限普遍为 `512*512`，上限因模型而异：`qwen-image-3.0-pro` 和 `z-image-turbo` 支持至 `2048*2048`，`wan2.6-t2i` 限定在 `[1280*1280, 1440*1440]`，`kling` 和 `vidu` 明确支持 `1K/2K/4K` 阶梯选项。

- **地域与认证隔离**：  
  华北2（北京）、新加坡、美国（弗吉尼亚）地域拥有独立 API Key 与 Endpoint，不可混用。例如，`wan2.6-image` 在弗吉尼亚地域仅支持异步调用，而北京/新加坡支持同步（见 [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md)）。

- **免费模型与额度风险**：  
  多个创意工具类模型（如 `wanx-style-repaint-v1`、`image-erase-completion`、`wanx-poster-generation-v1`）及 FaceChain 相关服务虽提供免费额度，但额度用尽后**完全不可调用且无付费通道**。生产系统应避免依赖此类模型，或自行实现降级策略（如回退至 `qwen-image-3.0` 编辑能力）。

- **输入质量要求**：  
  FaceChain 训练对输入图像有严格要求（单人脸、≥128×128 像素、无遮挡、光照均匀），不符合条件将导致训练失败（见 [人物图像检测API详情](../../raw/_short/facechain-face-detection-api-3fa0c8f9a08beb3a.md)）。

## 来源文档

- [千问](../../raw/model-api-reference/image-generation/qwen-image-api-reference.md)
- [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)
- [千问-早期图像模型](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models.md)
- [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md)
- [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md)
- [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md)
- [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md)
- [万相-文生图V1版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md)
- [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)
- [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md)
- [万相-通用图像编辑API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-image-edit-api-reference.md)
- [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md)
- [万相-涂鸦作画API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-sketch-to-image-api-reference.md)
- [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md)
- [Z-Image](../../raw/model-api-reference/image-generation/z-image-generation-api-reference.md)
- [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md)
- [可灵](../../raw/model-api-reference/image-generation/kling-image-api-reference.md)
- [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md)
- [Vidu](../../raw/model-api-reference/image-generation/vidu-image-models.md)
- [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md)
- [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md)
- [人像风格重绘API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/portrait-style-redraw-api-reference.md)
- [虚拟模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md)
- [鞋靴模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/shoe-model-api.md)
- [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md)
- [创意海报生成API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/creative-poster-generation-api.md)
- [人物实例分割API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-instance-segmentation-api-reference.md)
- [人物写真生成FaceChain](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/facechain-portrait-generation.md)
- [人物图像检测API详情](../../raw/_short/facechain-face-detection-api-3fa0c8f9a08beb3a.md)
- [FaceChain人物形象训练快速开始](../../raw/_short/facechain-quick-start-20c922b5dddad051.md)
- [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md)
- [FaceChain人物写真生成模型计量计费](../../raw/_short/facechain-billing-eb89b38a921f33a8.md)


