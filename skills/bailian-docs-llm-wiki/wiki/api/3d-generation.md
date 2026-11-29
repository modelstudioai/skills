# 3d generation

百炼平台的 3D generation 能力基于 Tripo 模型提供端到端的 3D 内容生成与后处理服务，覆盖从文/图生 3D、Gaussian Splatting 到模型优化、动画绑定等全链路场景。所有接口均采用异步调用模式，需通过 `task_id` 轮询获取结果，且当前**仅支持华北2（北京）地域**。

## 支持的模型/功能

3D generation 提供两类核心能力：**基础生成**与**后处理/增强**。

- **基础生成**
  - `Tripo/Tripo-H3.1` 与 `Tripo/Tripo-P1.0`：支持文生3D、单图生3D、多图生3D，输出带贴图/材质的网格模型（GLB/FBX）[Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)。
  - `Tripo/Tripo-ImageToSplat`：根据单张图像生成 Gaussian Splatting 格式（`.splat`），适用于高质量实时渲染 [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)。

- **后处理与增强**
  - **模型优化**：贴图生成（`Tripo/Tripo-Texture`）、网格分割（`Tripo/Tripo-Segmentation`）、智能分割（`Tripo/Tripo-SmartSegmentation`）、网格补全（`Tripo/Tripo-MeshCompletion`）、重拓扑（`Tripo/Tripo-Retopology`）、格式转换（`Tripo/Tripo-ConvertFormat`）。
  - **动画支持**：可绑骨检查（`Tripo/Tripo-RigCheck`）、自动绑骨（`Tripo/Tripo-AutoRig`）、动画重定向（`Tripo/Tripo-AnimationRetarget`）[Tripo-动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md)。

> **注意**：文档中提及的 `Tripo/Tripo-H3.1` 和 `Tripo/Tripo-P1.0` 均明确要求输入参数 `prompt`/`image`/`images` 三者互斥；但部分旧版示例未强调此约束，实际调用时若同时传入将返回 400 错误。

## 关键参数

| 参数名 | 类型 | 说明 | 所属模型 |
|--------|------|------|----------|
| `model` | `string` | 必填，指定模型标识符，如 `Tripo/Tripo-H3.1`、`Tripo/Tripo-ImageToSplat` 等 | 全部 |
| `X-DashScope-Async` | `string` | 必填请求头，值必须为 `enable`；缺失将报错 `"current user api does not support synchronous calls"` | 全部 |
| `texture_quality` | `string` | 可选，`standard`/`detailed`/`extreme`（8K），影响贴图分辨率与耗时 | `Tripo/Tripo-H3.1`, `Tripo/Tripo-Texture` |
| `geometry_quality` | `string` | 仅 `Tripo/Tripo-H3.1` 支持，`standard`（≤150万面）或 `ultra`（≤200万面） | `Tripo/Tripo-H3.1` |
| `pbr` | `boolean` | 控制是否生成 PBR 材质（含 metallic/roughness/normal 贴图）；设为 `true` 时会强制启用 `texture` | `Tripo/Tripo-H3.1`, `Tripo/Tripo-Texture` |
| `original_model_task_id` | `string` | 后处理类接口（如贴图、分割、重拓扑）的必填输入，引用前序生成任务 ID | 后处理类全部 |
| `format` | `string` | `Tripo/Tripo-ConvertFormat` 必填，目标格式如 `GLTF`、`USDZ`、`FBX` 等 | `Tripo/Tripo-ConvertFormat` |

## 使用方式

1. **开通与配置**  
   在百炼控制台 [华北2（北京）地域](https://bailian.console.aliyun.com/cn-beijing/model/market) 搜索并开通 Tripo 服务；获取该地域专属 API Key 并配置至环境变量（如 `DASHSCOPE_API_KEY`）。

2. **发起异步任务**  
   所有接口统一使用 POST 请求：
   ```bash
   POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation
   ```
   替换 `{WorkspaceId}` 为真实业务空间 ID，并在请求头中设置：
   - `Content-Type: application/json`
   - `Authorization: Bearer $DASHSCOPE_API_KEY`
   - `X-DashScope-Async: enable`

3. **轮询获取结果**  
   创建任务成功后，保存响应中的 `task_id`（有效期 24 小时），通过相同 endpoint + `GET /{task_id}`（或按文档约定的查询接口）轮询 `task_status`，直至状态为 `SUCCEEDED`。

4. **输入方式选择**  
   - 文生/图生：通过 `input.prompt` 或 `input.image`/`input.images` 提供内容；
   - 后处理：优先使用 `input.original_model_task_id` 引用前序任务；也可用 `input.model_url` 直接传公网 URL（需符合格式与大小限制）。

## 限制和注意事项

- **地域强绑定**：所有 3D generation 接口**仅支持华北2（北京）地域**，跨地域调用将失败。API Key、WorkspaceId、控制台开通操作均需在同一地域完成。
- **输入限制**：
  - 图像：PNG/JPEG/WebP，≤20MB，建议 ≥256×256 像素；
  - 3D 模型（GLB/GLTF/FBX/OBJ/STL）：≤150MB；
  - 多图生3D：`input.images` 数组长度固定为 4（前/左/后/右），缺失视角需用空对象 `{}` 占位。
- **账号隔离**：后处理接口（如贴图、分割、重拓扑）的 `original_model_task_id` **必须与当前调用账号一致**，引用其他账号任务将返回 400 错误。
- **模型兼容性**：`Tripo-动画重定向` 明确要求前序绑骨任务的 `spec` **不能为 `mixamo`**；使用 `mixamo` 规范绑骨的模型无法用于此接口 [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md)。
- **计费差异**：部分高级参数（如 `Tripo/Tripo-ConvertFormat` 中的 `quad=true`、`flatten_bottom=true`、非默认 `texture_size`）触发高级转换计费，需留意配额消耗。

## 来源文档

- [3D模型生成](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-generation-api-reference.md)
- [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md)
- [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)
- [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)
- [Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md)
- [Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md)
- [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md)
- [Tripo-网格补全](../../raw/_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md)
- [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md)
- [Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md)
- [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md)
- [Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md)
- [Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md)
- [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md)
- [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md)


