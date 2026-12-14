# 3D generation

百炼平台通过集成 Tripo 模型提供端到端的 3D 内容生成能力，涵盖从文本/图像生成 3D 网格、Gaussian Splatting 场景重建，到贴图、分割、重拓扑及动画绑骨等全流程后处理。所有接口均采用异步调用模式，仅支持华北2（北京）地域，开发者需配置对应地域的 API Key 并遵循“创建任务 -> 轮询获取”的标准工作流。

## 支持的模型与功能

Tripo 系列模型在百炼平台上分为三大核心功能模块：基础生成、模型后处理和动画制作。

### 1. 基础生成
*   **文生/图生 3D 模型**：支持通过 Prompt、单张图片或四视角图片生成带贴图的 3D 网格模型。主要模型包括 `Tripo/Tripo-H3.1`（高精度，最高200万面）和 `Tripo/Tripo-P1.0`（专业级，速度更快，最高2万面）。详见 [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)。
*   **图片生成 Gaussian Splat**：基于单张图片生成 `.splat` 格式文件，适用于高质量实时渲染和真实感场景重建，而非传统网格资产。详见 [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)。

### 2. 模型后处理
针对已生成的 3D 模型进行精细化调整：
*   **贴图 (Texture)**：为无贴图或低质量模型重新生成 PBR 材质贴图，支持最高 8K 分辨率。
*   **网格分割 (Segmentation)**：将模型拆分为独立部件，支持几何拓扑版（v1.0）和语义标注版（v2.0）。
*   **智能分割 (Smart Segmentation)**：端到端流程，支持直接输入图像或 GLB 模型，自动完成建模与分割。
*   **网格补全 (Mesh Completion)**：修复分割后部件的缺失区域，支持 AI 扩散补全和快速封口。
*   **重拓扑 (Retopology)**：减少模型面数以优化性能，支持智能低模（v2.0）和基础减面（v1.0），可输出三角面或四边面。
*   **格式转换 (Convert Format)**：将模型转换为 GLTF, USDZ, FBX, OBJ, STL, 3MF 等格式，并支持烘焙贴图和网格处理。

### 3. 动画制作
*   **可绑骨检查 (Rig Check)**：判断模型是否适合绑骨并推荐骨骼类型。
*   **自动绑骨 (Auto Rig)**：为模型添加骨骼绑定，支持双足、四足、六足等多种生物形态。
*   **动画重定向 (Animation Retarget)**：将预设动画应用到已绑骨模型上，单次最多支持 5 个动画。

## 关键参数说明

不同功能模块的核心参数有所差异，以下是通用及高频参数的解析：

| 参数名 | 适用场景 | 说明 |
| :--- | :--- | :--- |
| `model` | 所有接口 | 指定具体模型名称，如 `Tripo/Tripo-H3.1`, `Tripo/Tripo-Texture` 等。 |
| `input.prompt` | 文生3D | 文本描述，最大长度 1024 字符。 |
| `input.image` / `images` | 图生3D/Splat | 图像 URL。多图生3D时数组长度固定为4（前、左、后、右）。 |
| `parameters.texture_quality` | 生成/贴图 | 贴图质量：`standard`(默认), `detailed`, `extreme`(8K)。 |
| `parameters.geometry_quality` | H3.1模型 | 几何精度：`standard`(150万面), `ultra`(200万面)。P1.0模型忽略此参数。 |
| `parameters.pbr` | 生成/贴图 | 是否生成 PBR 材质（包含金属度、粗糙度等），默认 `true`。 |
| `parameters.quad` | 生成/重拓扑/转换 | 是否输出四边面网格。开启后通常强制输出 FBX 格式。 |
| `parameters.face_limit` | 重拓扑/转换 | 目标面数限制。重拓扑 v1.0 必填；v2.0 可选。 |
| `parameters.rig_type` | 自动绑骨 | 骨骼类型：`biped`(双足), `quadruped`(四足) 等。建议先运行 Rig Check 获取推荐值。 |

> **注意**：部分参数存在模型兼容性限制。例如 `geometry_quality` 和 `quad` 仅在 `Tripo/Tripo-H3.1` 中生效，传入 `Tripo/Tripo-P1.0` 会被忽略且不报错。此外，使用 `mixamo` 规格绑骨的模型无法用于后续的动画重定向。

## 使用方式

所有 3D 生成接口均采用 **HTTP 异步调用** 机制，必须包含特定的请求头。

### 1. 前置准备
*   **开通服务**：在阿里云百炼控制台搜索 "Tripo" 并开通授权。
*   **地域限制**：**仅支持华北2（北京）地域**。必须使用该地域的 API Key。
*   **Endpoint**：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation`

### 2. 请求示例 (以文生3D为例)

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation' \
    -H 'X-DashScope-Async: enable' \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -H 'Content-Type: application/json' \
    -d '{
    "model": "Tripo/Tripo-H3.1",
    "input": {
        "prompt": "一只可爱的猫"
    },
    "parameters": {
        "texture_quality": "detailed",
        "pbr": true
    }
}'
```

**关键请求头说明**：
*   `X-DashScope-Async: enable`：**必选**。缺少此头将报错 "current user api does not [support](../guides/support.md) synchronous calls"。
*   `Content-Type: application/json`：必选。
*   `Authorization`: 使用北京地域的 API Key。

### 3. 结果查询
创建任务成功后，响应中将返回 `task_id`。开发者需使用通用的任务查询接口轮询该 ID 的状态，直到状态变为 `SUCCEEDED` 或 `FAILED`。
*   **Task ID 有效期**：24 小时。
*   **状态枚举**：`PENDING`, `RUNNING`, `SUCCEEDED`, `FAILED`, `CANCELED`, `UNKNOWN`。

## 限制与注意事项

1.  **地域强绑定**：所有文档明确指出，相关 API 仅适用于华北2（北京）地域。跨地域调用或使用其他地域的 API Key 会导致失败。
2.  **账号一致性**：在后处理任务（如贴图、分割、重拓扑）中，若使用 `original_model_task_id` 引用前序任务，发起调用的账号必须与前序任务的创建账号一致，否则返回 400 错误。
3.  **文件格式与大小**：
    *   输入图像：JPEG/PNG/WebP，不超过 20MB。
    *   输入模型：GLB/GLTF/FBX/OBJ/STL，不超过 150MB。
    *   智能分割 (`SmartSegmentation`) 若输入模型，仅支持 GLB 格式且必须提供 `transform` 矩阵。
4.  **计费差异**：部分高级参数会触发额外计费。例如在格式转换中，设置非默认的 `face_limit`、开启 `quad`、修改 `texture_size` 或 `flatten_bottom_threshold` 等参数时，按“高级转换”计费。
5.  **废弃参数**：在动画重定向接口中，`bake_animation` 参数已废弃，传入不会生效也不会计费，仅为向后兼容保留，建议不再使用。

## 来源文档

- [3D模型生成](../../raw/model-api-reference/3d-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/3d-generation)
- [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-api-reference)
- [3D模型生成](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-generation-api-reference)
- [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-3d-generation-api-reference)
- [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-image-to-splat-api-reference)
- [Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-texture-api-reference)
- [Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-segmentation-api-reference)
- [Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-smart-segmentation-api-reference)
- [Tripo-网格补全](../../raw/_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-mesh-completion-api-reference)
- [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-retopology-api-reference)
- [Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-convert-format-api-reference)
- [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-api-reference)
- [Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-rig-check-api-reference)
- [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-auto-rig-api-reference)
- [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-post-processing-api-reference)
- [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-retarget-api-reference)


