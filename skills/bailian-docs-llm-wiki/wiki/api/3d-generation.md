# 3d generation

百炼平台的 3D generation 能力基于 Tripo 模型提供端到端的 3D 内容生成与后处理服务，覆盖从文/图/多图生成基础 3D 网格、Gaussian Splatting 表示，到贴图、分割、补全、重拓扑、格式转换及动画绑定与重定向等完整工作流。所有接口均采用异步调用模式，需通过 `task_id` 轮询获取结果。

## 支持的模型/功能

3D generation 当前提供三大类能力：

- **基础生成**：支持文生 3D（`Tripo/Tripo-H3.1`, `Tripo/Tripo-P1.0`）、单图/多图生 3D（[Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)），以及单图生成 Gaussian Splat（`Tripo/Tripo-ImageToSplat`，[Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)）。
- **后处理**：涵盖模型优化与编辑，包括贴图生成（`Tripo/Tripo-Texture`）、网格分割（`Tripo/Tripo-Segmentation`）、智能分割（`Tripo/Tripo-SmartSegmentation`）、网格补全（`Tripo/Tripo-MeshCompletion`）、重拓扑（`Tripo/Tripo-Retopology`）和格式转换（`Tripo/Tripo-ConvertFormat`）。
- **动画**：提供可绑骨检查（`Tripo/Tripo-RigCheck`）、自动绑骨（`Tripo/Tripo-AutoRig`）和动画重定向（`Tripo/Tripo-AnimationRetarget`）三步流程，其中绑骨必须使用 `tripo` 规范（非 `mixamo`）才能用于后续重定向。

> **注意**：文档中 `Tripo/Tripo-P1.0` 模型在 [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md) 中明确说明不支持 `geometry_quality`、`quad` 和 `smart_low_poly` 参数，但 [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md) 文档未对此做限制性说明，实际调用时应以生成接口文档为准。

## 关键参数

核心参数按功能模块组织，部分参数具有模型依赖性：

- **生成参数**：
  - `texture_quality`: `standard`/`detailed`/`extreme`，控制贴图分辨率（最高 8K）。
  - `geometry_quality`: 仅 `Tripo/Tripo-H3.1` 支持，`standard`（≤150万面）或 `ultra`（≤200万面）。
  - `pbr`: 布尔值，启用后强制生成 PBR 材质（含 base_color/metallic/roughness/normal 贴图）。
  - `quad`: 布尔值，启用后输出四边面网格（FBX 格式），影响 `face_limit` 默认值。

- **后处理通用参数**：
  - `original_model_task_id`: 大多数后处理任务（如贴图、分割、重拓扑）均支持此参数，引用前序生成或分割任务的 `task_id`；若传入 `model_url` 则需确保 URL 公网可访问且格式合规（GLB/GLTF/FBX/OBJ/STL，≤150MB）。
  - `part_names`: 在分割、补全、重拓扑等任务中用于指定处理部件（如 `["tripo_part_0", "tripo_part_1"]`），需从前序任务输出的 GLB 文件节点名中提取。

- **动画参数**：
  - `rig_type`: 绑骨类型（`biped`, `quadruped` 等），**必须**与 [Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md) 返回结果一致。
  - `animations`: 动画重定向必需，为带 `preset:` 前缀的字符串数组（如 `["preset:walk", "preset:jump"]`），最多 5 个。

## 使用方式

所有 3D generation 接口均遵循统一异步调用范式：

1. **前置准备**：仅限华北2（北京）地域；开通 Tripo 服务；配置对应地域的 API Key（[获取与配置 API Key](../../raw/preparations/get-api-key.md)）；确认业务空间 ID（WorkspaceId）。
2. **创建任务**：向 `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation` 发起请求，请求头必须包含：
   - `Content-Type: application/json`
   - `Authorization: Bearer <your_api_key>`
   - `X-DashScope-Async: enable`
3. **轮询结果**：使用返回的 `task_id`（有效期 24 小时）调用状态查询接口（路径相同，方法为 `GET`，`task_id` 作为 query param），直至 `task_status` 为 `SUCCEEDED`。
4. **结果解析**：成功响应的 `output` 字段中包含产物 URL（如 `pbr_model_url`, `splat_url`, `converted_model_url` 等），具体字段因模型而异。

## 限制和注意事项

- **地域与认证强约束**：全部 3D generation 接口**仅支持华北2（北京）地域**，且必须使用该地域的 API Key，跨地域调用将失败。
- **输入规范**：
  - 图像输入（生成/Gaussian Splat/智能分割）：支持 JPEG/PNG/WebP，≤20MB，建议分辨率 ≥256×256；多图输入（`images` 数组）须严格按 `[front, left, back, right]` 顺序，至少提供 2 张（front 必填）。
  - 3D 模型输入（后处理/动画）：支持 GLB/GLTF/FBX/OBJ/STL，≤150MB；GLB 是多数后处理任务的推荐格式。
- **任务依赖链**：后处理与动画任务存在强依赖关系。例如，`Tripo-AnimationRetarget` **必须**以 `Tripo-AutoRig` 任务（且 `spec` ≠ `mixamo`）的 `task_id` 为输入；`Tripo-MeshCompletion` **必须**以 `Tripo-Segmentation` 或 `Tripo-SmartSegmentation` 的 `task_id` 为输入。
- **计费与兼容性**：`quad=true`、`face_limit` 非默认值、`texture_size` 非 4096 等高级选项会触发额外计费；`v2.0` 系列算法（如 `Tripo-Segmentation` v2.0）为 Beta 版本，其参数（如 `ref_image`）与旧版不兼容，传入错误参数将直接返回 400 错误。

## 来源文档

- [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md)
- [3D模型生成](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-generation-api-reference.md)
- [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)
- [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)
- [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md)
- [Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md)
- [Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md)
- [Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md)
- [Tripo-网格补全](../../raw/_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md)
- [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md)
- [Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md)
- [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md)
- [Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md)
- [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md)
- [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md)


