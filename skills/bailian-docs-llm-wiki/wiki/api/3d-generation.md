# 3d generation

百炼平台的 3D generation 能力基于 Tripo 模型提供端到端的 3D 内容生成与后处理服务，覆盖从文本/图像输入生成基础 3D 模型（网格或 Gaussian Splat），到贴图、分割、补全、重拓扑、格式转换及动画绑定等完整工作流。所有接口均采用异步调用模式，需通过 `task_id` 轮询获取结果。

## 支持的模型/功能

3D generation 功能由 Tripo 系列模型提供，按用途分为三类：

- **基础生成**：  
  - `Tripo/Tripo-H3.1`：高精度网格生成（最高 200 万面），支持 `texture_quality`、`geometry_quality`、`pbr` 等精细控制；  
  - `Tripo/Tripo-P1.0`：快速专业网格生成（最高 2 万面），不支持 `geometry_quality`、`quad`、`smart_low_poly` 等高级参数；  
  - `Tripo/Tripo-ImageToSplat`：单图生成 `.splat` 格式 Gaussian Splatting 表示，适用于实时渲染与场景重建 [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)。

- **后处理**：  
  包括贴图（`Tripo/Tripo-Texture`）、网格分割（`Tripo/Tripo-Segmentation`）、智能分割（`Tripo/Tripo-SmartSegmentation`）、网格补全（`Tripo/Tripo-MeshCompletion`）、重拓扑（`Tripo/Tripo-Retopology`）、格式转换（`Tripo/Tripo-ConvertFormat`）等 [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md)。

- **动画**：  
  提供可绑骨检查（`Tripo/Tripo-RigCheck`）、自动绑骨（`Tripo/Tripo-AutoRig`）和动画重定向（`Tripo/Tripo-AnimationRetarget`）能力，构成完整的骨骼驱动流程 [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md)。

> **注意**：文档中 `Tripo/Tripo-H3.1` 的 `geometry_quality=ultra` 描述为“等同于 Tripo 官方 API 的 `detailed`”，但其对应版本号为 `v3.1-20260211`；而 `Tripo/Tripo-P1.0` 对应 `P1-20260311`。两模型版本命名不一致，且 `P1.0` 文档未明确说明是否兼容 `v3.1` 的几何增强特性，建议以实际 API 返回的 `model_version` 字段为准。

## 关键参数

| 参数名 | 所属模型 | 说明 | 取值示例 |
|--------|----------|------|----------|
| `texture_quality` | `Tripo-H3.1`, `Tripo-P1.0`, `Tripo-Texture` | 贴图质量等级 | `standard` / `detailed` / `extreme` |
| `geometry_quality` | `Tripo-H3.1` only | 几何精度（`P1.0` 忽略） | `standard` / `ultra` |
| `pbr` & `texture` | `Tripo-H3.1`, `Tripo-P1.0`, `Tripo-Texture` | 控制 PBR 材质与贴图生成开关；设 `pbr=false` 且 `texture=false` 才输出无贴图模型 | `true` / `false` |
| `quad` | `Tripo-H3.1`, `Tripo-Retopology`, `Tripo-ConvertFormat` | 输出四边面网格（强制 FBX 格式） | `true` / `false` |
| `face_limit` | `Tripo-H3.1`（配合 `smart_low_poly`）、`Tripo-Retopology`、`Tripo-ConvertFormat` | 目标面数上限；`Retopology v1.0` 下为必填 | `5000` |
| `model_version` | 多个后处理模型（如 `Tripo-Texture`, `Tripo-Segmentation`, `Tripo-AutoRig`） | 指定算法版本，影响兼容性与能力 | `v3.0-20250812`, `v2.0-20260430`, `v2.5-20260210` |

## 使用方式

所有 3D generation 接口均遵循统一调用范式：

1. **前提条件**：  
   - 仅支持华北2（北京）地域，必须使用该地域的 [API Key](https://bailian.console.aliyun.com/model/settings/api-key)；  
   - 在百炼控制台开通 Tripo 服务，并配置 `DASHSCOPE_API_KEY` 环境变量；  
   - 获取业务空间 ID（`WorkspaceId`），用于构造请求 URL。

2. **HTTP 调用**：  
   - 统一 endpoint：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation`；  
   - 请求头必须包含：`Content-Type: application/json`、`Authorization: Bearer <API_KEY>`、`X-DashScope-Async: enable`；  
   - 请求体含 `model`（模型标识）、`input`（输入源）、`parameters`（可选参数）；  
   - 输入源支持 `prompt`（文生3D）、`image`/`images`（图生3D）、`original_model_task_id`（引用前序任务）或 `model_url`（公网模型文件）；  
   - 创建成功后返回 `task_id`，有效期 24 小时，需轮询 `GET /api/v1/tasks/{task_id}` 获取状态与结果。

3. **输入互斥规则**：  
   - `Tripo-文生/图生3D模型` 中 `prompt`、`image`、`images` 三者互斥，不可同时传入；  
   - `Tripo-贴图`、`Tripo-网格分割` 等后处理接口中，`original_model_task_id` 与 `model_url` 二选一。

## 限制和注意事项

- **地域与认证强约束**：全部接口仅限华北2（北京）地域，且必须使用该地域生成的 API Key，跨地域调用将失败 [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)。  
- **输入格式与大小限制**：  
  - 图像输入（`image`/`images`）：JPEG/PNG/WebP，≤20MB，建议分辨率 ≥256×256；  
  - 模型文件输入（`model_url`）：GLB/GLTF/FBX/OBJ/STL，≤150MB；  
  - 文本提示词（`prompt`）：≤1024 字符（含中文）。  
- **任务依赖与账号一致性**：引用前序任务（如 `original_model_task_id`）时，发起调用的账号必须与创建该任务的账号完全一致，否则返回 400 错误。  
- **参数兼容性陷阱**：  
  - `Tripo-P1.0` 不支持 `geometry_quality`、`quad`、`smart_low_poly`，传入会被忽略；  
  - `Tripo-重拓扑` 的 `v1.0` 版本不支持 `bake` 和 `part_names` 参数，传入将被忽略；  
  - `Tripo-动画重定向` 明确禁止使用 `mixamo` 规格绑骨的模型，否则任务失败。  
- **计费差异**：部分参数（如 `Tripo-ConvertFormat` 的 `quad=true`、`face_limit≠null`、`flatten_bottom=true`）触发高级转换，按更高积分计费，需在生产环境评估成本。

## 来源文档

- [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md)
- [3D模型生成](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-generation-api-reference.md)
- [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)
- [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md)
- [Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md)
- [Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md)
- [Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md)
- [Tripo-网格补全](../../raw/_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md)
- [Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md)
- [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md)
- [Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md)
- [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md)
- [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md)
- [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)
- [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md)


