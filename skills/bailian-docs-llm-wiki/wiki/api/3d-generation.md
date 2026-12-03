# 3d generation

百炼平台的 3D generation 能力基于 Tripo 模型提供端到端的 3D 内容生成与后处理服务，覆盖从文本/图像输入生成基础 3D 模型（网格或 Gaussian Splat），到贴图、分割、补全、重拓扑、格式转换及动画绑定等完整工作流。所有接口均采用异步调用模式，需通过 `task_id` 轮询获取结果。

## 支持的模型/功能

Tripo 提供三大类核心能力：

- **基础生成**：支持文生 3D、单图生 3D、多图生 3D 网格模型（[Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)），以及单图生成 Gaussian Splat（[Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)）。
- **后处理**：包括贴图生成（[Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md)）、网格分割（[Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md)）、智能分割（[Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md)）、网格补全、重拓扑和格式转换。
- **动画**：提供可绑骨检查、自动绑骨（[Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md)）及动画重定向能力，构成完整的角色动画管线。

> **注意**：文档 4 中明确要求 `Tripo-文生/图生3D模型` 接口仅支持华北2（北京）地域；而文档 15（贴图）与文档 5（网格分割）同样强调该地域限制，但文档 1 的总览页未注明地域约束，实际开发中必须统一使用北京地域 endpoint 和对应 API Key，否则调用将失败。

## 关键参数

各接口共性关键参数如下（以 `Tripo-文生/图生3D模型` 为例）：

- **`model`**：必需字符串，指定模型标识，如 `Tripo/Tripo-H3.1`（高精度）、`Tripo/Tripo-P1.0`（快速）、`Tripo/Tripo-Segmentation` 等。
- **`input`**：必需对象，定义输入源：
  - 文生 3D：`prompt`（≤1024 字符）；
  - 单图生 3D：`image`（JPEG/PNG，≤20MB，建议 ≥256px）；
  - 多图生 3D：`images`（长度为 4 的数组，顺序为前/左/后/右）；
  - 后处理任务：通常为 `original_model_task_id`（引用前序任务）或 `model_url`（直接传模型 URL）。
- **`parameters`**：可选对象，控制生成质量与行为：
  - `texture_quality`: `standard`/`detailed`/`extreme`（影响贴图分辨率与积分消耗）；
  - `geometry_quality`: 仅 `Tripo-H3.1` 支持，`ultra` 可达 200 万面；
  - `pbr`: 布尔值，启用后强制生成 PBR 材质贴图（base_color/metallic/roughness/normal）；
  - `quad`: 布尔值，启用后输出四边面网格（FBX 格式）；
  - `face_limit`: 控制目标面数，不同后处理接口（如重拓扑、格式转换）对此参数的必填性与取值范围要求不一致，需按具体文档校验。

## 使用方式

1. **前提准备**：  
   - 在 [百炼控制台（北京地域）](https://bailian.console.aliyun.com/cn-beijing/model/market) 开通 Tripo 服务；  
   - 获取并配置北京地域的 [API Key](https://bailian.console.aliyun.com/model/settings/api-key)，设置环境变量 `DASHSCOPE_API_KEY`；  
   - 确保业务空间 ID（`WorkspaceId`）与北京地域 endpoint（`{WorkspaceId}.cn-beijing.maas.aliyuncs.com`）匹配。

2. **异步调用流程（所有接口通用）**：  
   - **步骤 1（创建任务）**：发送 `POST /api/v1/services/aigc/video-generation/3d-generation` 请求，携带 `X-DashScope-Async: enable`、`Authorization: Bearer <key>` 及完整请求体；  
   - **步骤 2（轮询结果）**：使用返回的 `task_id` 调用 `GET /api/v1/tasks/{task_id}` 查询状态（`SUCCEEDED`/`FAILED`），`task_id` 有效期为 24 小时；  
   - **注意事项**：禁止重复创建相同任务；`X-DashScope-Async` 头缺失将报错“current user api does not [support](../guides/support.md) synchronous calls”。

3. **任务依赖链**：  
   - 后处理（如分割、贴图、重拓扑）通常依赖前序生成任务的 `task_id`；  
   - 动画重定向（`Tripo-AnimationRetarget`）**严格要求**前序任务为 `Tripo-AutoRig` 且 `spec` ≠ `mixamo`；  
   - 智能分割（`Tripo-SmartSegmentation`）支持图像或 GLB 模型直接输入，无需前置生成任务。

## 限制和注意事项

- **地域强约束**：全部 3D generation 接口（含生成、后处理、动画）**仅支持华北2（北京）地域**，跨地域调用必然失败，此限制在 [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)、[Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md) 等多篇文档中反复强调，开发者必须严格遵守。
- **输入格式与大小**：  
  - 图像输入（生成/分割/贴图）：JPEG/PNG/WebP，≤20MB；  
  - 3D 模型输入（后处理）：GLB/GLTF/FBX/OBJ/STL，≤150MB；  
  - 多图输入（`images` 数组）：必须提供正面视角，有效图片数为 2~4 张。
- **模型版本兼容性**：  
  - `Tripo-贴图` 接口的 `model_version` 参数（如 `v3.0-20250812`）需与源模型生成版本匹配，否则可能影响贴图质量；  
  - `Tripo-自动绑骨` 的 `model_version`（`v1.0-20240301` vs `v2.5-20260210`）与 `rig_type`（人形/动物）强绑定，混用将导致失败。
- **计费与高级功能**：  
  - `quad=true`、`face_limit` 非默认值、`texture_size≠4096`、`flatten_bottom=true` 等参数会触发高级转换计费；  
  - `Tripo-动画重定向` 中 `bake_animation` 参数已废弃，传入无效且不计费，应忽略。

## 来源文档

- [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md)
- [3D模型生成](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-generation-api-reference.md)
- [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md)
- [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)
- [Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md)
- [Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md)
- [Tripo-网格补全](../../raw/_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md)
- [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md)
- [Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md)
- [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md)
- [Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md)
- [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md)
- [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md)
- [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)
- [Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md)


