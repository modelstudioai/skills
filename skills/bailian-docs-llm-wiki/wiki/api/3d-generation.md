# 3d generation

百炼平台通过集成 Tripo 模型提供端到端的 3D 内容生成能力，支持从文本或图像直接生成高精度 3D 网格、Gaussian Splatting 场景，以及后续的贴图、分割、重拓扑和动画绑骨等全流程处理。所有接口均采用异步调用模式，适用于游戏开发、AR/VR 及数字孪生等需要快速构建 3D 资产的场景。

## 支持的模型与功能

Tripo 系列 API 覆盖了 3D 生成的完整生命周期，主要包含以下三类核心功能：

### 1. 基础生成
*   **文生/图生 3D 模型**：支持通过 Prompt、单张图片或四视角图片生成带贴图的 3D 网格（GLB/FBX）。提供 `Tripo-H3.1`（高精度，最高 200 万面）和 `Tripo-P1.0`（专业级，速度更快，最高 2 万面）两个版本 [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)。
*   **图片生成 Gaussian Splat**：基于单张图片生成 `.splat` 文件，适用于高质量实时渲染和真实感场景重建，而非可编辑的网格资产 [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)。

### 2. 模型后处理
针对已生成的 3D 模型进行精细化调整：
*   **贴图 (Texture)**：为无贴图模型生成 PBR 材质，支持标清至 8K 高清贴图质量。
*   **分割 (Segmentation)**：将模型拆分为独立部件。包括基于几何拓扑的“网格分割”和包含自动建模流程的“智能分割”。
*   **补全 (Mesh Completion)**：修复分割后部件的缺失区域，支持 AI 扩散补全和快速封口。
*   **重拓扑 (Retopology)**：减少模型面数以优化性能，支持保留干净拓扑结构的 v2.0 智能低模算法。
*   **格式转换 (Convert Format)**：在 GLTF, USDZ, FBX, OBJ, STL, 3MF 之间转换，并支持烘焙贴图、压平底部等导出设置 [Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md)。

### 3. 动画与绑骨
*   **可绑骨检查 (Rig Check)**：判断模型兼容性并推荐骨骼类型。
*   **自动绑骨 (Auto Rig)**：为模型添加骨骼绑定，支持双足、四足、六足、八足、鸟类及水生生物等多种骨骼规范。
*   **动画重定向 (Animation Retarget)**：将预设动画应用到已绑骨模型上，单次最多支持 5 个动画 [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md)。

## 关键参数说明

不同接口的具体参数有所差异，以下是通用且关键的配置项：

| 参数名 | 类型 | 说明 |
| :--- | :--- | :--- |
| `model` | string | **必选**。指定模型名称，如 `Tripo/Tripo-H3.1`, `Tripo/Tripo-Texture` 等。 |
| `input.prompt` | string | 文生 3D 时的文本描述，最大 1024 字符。 |
| `input.image` | string | 单图输入时的公网 URL。格式支持 JPEG/PNG/WebP，大小 ≤20MB。 |
| `input.images` | array | 多图输入时的对象列表，固定长度为 4（前、左、后、右），用于提高几何精度。 |
| `parameters.texture_quality` | string | 贴图质量：`standard` (默认), `detailed`, `extreme` (8K)。 |
| `parameters.geometry_quality` | string | 仅 `Tripo-H3.1` 支持：`standard` (150万面), `ultra` (200万面)。 |
| `parameters.pbr` | boolean | 是否生成 PBR 材质，默认 `true`。若设为 `false` 则需同时关闭 `texture`。 |
| `parameters.quad` | boolean | 是否输出四边面网格。开启后强制输出 FBX 格式。 |
| `parameters.face_limit` | integer | 目标面数限制。在重拓扑中必填（v1.0），其他场景可选。 |
| `parameters.rig_type` | string | 绑骨类型：`biped`, `quadruped`, `hexapod`, `octopod`, `avian`, `serpentine`, `aquatic`。 |

> **注意**：部分参数具有模型特异性。例如 `geometry_quality` 仅在 `Tripo-H3.1` 中生效，传入 `Tripo-P1.0` 会被忽略但不报错；`quad` 参数在开启时会将输出格式强制锁定为 FBX。

## 使用方式

所有 3D 生成接口均遵循统一的 **异步调用** 流程：

1.  **创建任务**：
    *   发送 `POST` 请求至 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation`。
    *   **必须**在 Header 中设置 `X-DashScope-Async: enable`，否则报错 "current user api does not [support](../guides/support.md) synchronous calls"。
    *   返回 `task_id`，有效期 24 小时。

2.  **轮询获取结果**：
    *   使用 `task_id` 定期查询任务状态。
    *   状态枚举值：`PENDING` (排队), `RUNNING` (处理中), `SUCCEEDED` (成功), `FAILED` (失败), `CANCELED` (取消), `UNKNOWN` (未知)。
    *   任务成功后，响应中将包含模型文件的下载 URL（如 `pbr_model_url`, `base_model_url` 或 `.splat` 文件链接）。

**前置条件**：
*   必须在阿里云百炼控制台开通 Tripo 服务。
*   必须使用 **华北2（北京）** 地域的 API Key。

## 限制与注意事项

*   **地域限制**：当前文档所述的所有 Tripo 3D 生成接口仅适用于 **华北2（北京）** 地域，跨区域调用将失败。
*   **账号一致性**：在后处理任务（如贴图、分割、重拓扑）中，如果通过 `original_model_task_id` 引用前序任务，发起调用的账号必须与前序任务的创建账号一致，否则返回 400 错误。
*   **文件格式约束**：
    *   输入图像建议分辨率不低于 256x256 像素，主体清晰，背景干净。
    *   多视角输入时，第 1 个元素（正面）必须有效，其余可为空对象 `{}`。
    *   重拓扑开启 `quad` 时，输出格式强制为 FBX，因为 GLB 无法完美保留四边面拓扑结构。
*   **计费提示**：部分高级参数（如 `extreme` 贴图质量、`ai_completion` 补全、非默认 `face_limit` 的重拓扑）可能消耗更多积分，请在调用前确认配额。
*   **Mixamo 兼容性**：若使用 `spec: mixamo` 进行自动绑骨，生成的模型 **不能** 用于后续的“动画重定向”接口。

## 来源文档

- [3D模型生成](../../raw/model-api-reference/3d-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/3d-generation)
- [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-api-reference)
- [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-3d-generation-api-reference)
- [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-image-to-splat-api-reference)
- [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-post-processing-api-reference)
- [Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-texture-api-reference)
- [Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-segmentation-api-reference)
- [Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-smart-segmentation-api-reference)
- [Tripo-网格补全](../../raw/_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-mesh-completion-api-reference)
- [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-retopology-api-reference)
- [Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-convert-format-api-reference)
- [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-api-reference)
- [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-auto-rig-api-reference)
- [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-retarget-api-reference)
- [3D模型生成](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-generation-api-reference)
- [Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-rig-check-api-reference)


