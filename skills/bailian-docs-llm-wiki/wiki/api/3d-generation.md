# 3d generation

百炼平台提供基于 Tripo 模型的端到端 3D 内容生成与后处理能力，覆盖文生/图生/多图生 3D 网格、Gaussian Splatting、网格分割、贴图生成、重拓扑、格式转换、自动绑骨及动画重定向等全链路功能。所有接口均采用异步调用模式，需通过 `task_id` 轮询获取结果，且当前**仅支持华北2（北京）地域**。

## 支持的模型/功能

- **基础生成**：  
  - 文生/图生/多图生 3D 网格模型（[Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)）  
  - 单图生成 Gaussian Splat（.splat）文件（[Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)）

- **后处理能力**：  
  - 网格分割（v1.0 几何分割 / v2.0 语义分割）、智能分割（端到端建模+分割）  
  - 网格补全（AI 扩散补全 / 快速封口）、重拓扑（v2.0 智能低模 / v1.0 基础减面）  
  - 贴图生成（PBR 材质、8K 贴图）、格式转换（GLTF/USDZ/FBX/OBJ/STL/3MF 等）  
  - 动画管线：可绑骨检查 → 自动绑骨 → 动画重定向（[Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md)）

> **注意**：文档中多次强调“仅适用于华北2（北京）地域”，但文档 2（`tripo-api-reference.md`）未明确地域限制，而文档 1、3、4、6–15 均统一声明该限制。因此以多数文档为准，实际调用必须使用北京地域 Endpoint 和对应 API Key。

## 关键参数

| 参数名 | 适用模型 | 说明 | 取值示例 |
|--------|----------|------|----------|
| `model` | 全部 | 模型标识符，严格区分大小写和版本号 | `Tripo/Tripo-H3.1`, `Tripo/Tripo-ImageToSplat`, `Tripo/Tripo-Retopology` |
| `input.prompt` / `input.image` / `input.images` | `Tripo-H3.1` / `Tripo-P1.0` | 三者互斥，仅选其一；`images` 数组长度固定为 4（前/左/后/右），缺失视角传空对象 `{}` | `"一只机械猫"`, `"https://x.jpg"`, `[{"type":"png","file_token":"..."},{},{"type":"jpeg","file_token":"..."},{}]` |
| `parameters.texture_quality` | 生成类 & 贴图类 | 影响输出贴图分辨率与耗时 | `standard` / `detailed` / `extreme` |
| `parameters.geometry_quality` | 仅 `Tripo-H3.1` | 控制面数上限（`standard`: ≤150万面；`ultra`: ≤200万面）；`Tripo-P1.0` 忽略此参数 |
| `parameters.pbr` | 生成类 & 贴图类 | 设为 `true` 时强制启用贴图并返回 `pbr_model_url`；设为 `false` 且 `texture=false` 时返回无贴图 `base_model_url` | `true`（默认） / `false` |
| `parameters.quad` | `Tripo-H3.1`, `Tripo-ConvertFormat`, `Tripo-Retopology` | 启用四边面输出，强制输出 FBX 格式；未设 `face_limit` 时默认面数为 10,000 | `true` / `false`（默认） |
| `parameters.model_version` | 多个后处理模型 | 版本强绑定输入模型来源（如 `Tripo-Texture` 的 `v3.0-20250812` 推荐用于 `v3.1-20260211` 生成的模型） | `v2.0-20260430`, `v1.0-20250506`, `v2.5-20260210` |

> **注意**：文档 3 中 `Tripo-文生/图生3D模型` 的 `geometry_quality` 描述为“等同于 Tripo 官方 API 的 `detailed`”，但文档 11（重拓扑）中 `v2.0` 版本描述为“智能低模重拓扑”，二者语义不一致；此处以各接口自身参数定义为准，`geometry_quality` 仅作用于生成阶段，不影响后处理算法选择。

## 使用方式

1. **前提准备**：  
   - 在 [百炼控制台（北京地域）](https://bailian.console.aliyun.com/cn-beijing/model/market) 开通 Tripo 服务；  
   - 配置北京地域的 [API Key](https://bailian.console.aliyun.com/model/settings/api-key) 到环境变量或请求头；  
   - 获取业务空间 ID（WorkspaceId），用于构造 Endpoint。

2. **调用流程（统一异步模式）**：  
   - **步骤1：创建任务**  
     向 `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation` 发送请求，必须携带：  
     - Header：`Content-Type: application/json`, `Authorization: Bearer <API_KEY>`, `X-DashScope-Async: enable`  
     - Body：`model` + `input`（按模型要求填 `prompt`/`image`/`images` 等）+ 可选 `parameters`  
     - 成功响应含 `task_id`（24 小时有效）  

   - **步骤2：轮询结果**  
     使用 `task_id` 调用通用查询接口（文档未显式给出 URL，但所有任务均遵循统一轮询机制，详见 [错误码文档](../../../preparations/error-code.md)）；状态为 `SUCCEEDED` 后，`output` 中返回模型下载 URL（如 `pbr_model_url`, `splat_url`, `converted_model_url` 等）。

3. **输入依赖关系**：  
   - 后处理类接口（如分割、贴图、重拓扑）通常支持两种输入方式：  
     - `original_model_task_id`：引用前序 Tripo 任务的 `task_id`（需同账号、任务成功）；  
     - `model_url`：直接传入公网可访问的模型文件 URL（GLB/GLTF/FBX/OBJ/STL，≤150MB）。  
   - 部分功能有强依赖链：例如 `Tripo-AnimationRetarget` **必须**使用 `Tripo-AutoRig` 生成的模型，且 `spec` 不能为 `mixamo`（见 [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md)）。

## 限制和注意事项

- **地域与认证强约束**：所有 3D 相关接口仅支持华北2（北京）地域，Endpoint、API Key、控制台开通均需匹配该地域，跨地域调用必然失败。
- **输入互斥性**：生成类接口中 `prompt`/`image`/`images` 三者严格互斥，同时传入任两个将返回 400 错误；后处理类接口中 `original_model_task_id` 与 `model_url` 同样互斥。
- **模型兼容性要求**：  
  - `Tripo-Texture` 的 `model_version` 参数需与源模型生成版本对齐（如 `v3.1-20260211` 生成的模型应优先选 `v3.0-20250812`）；  
  - `Tripo-AnimationRetarget` 明确禁止使用 `spec=mixamo` 的绑骨结果（[Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md)）；  
  - `Tripo-MeshCompletion` 仅接受 `Tripo-Segmentation` 或 `Tripo-SmartSegmentation` 的 `task_id` 作为输入。
- **资源与计费提示**：  
  - `quad=true`、`face_limit` 非默认值、`texture_size≠4096`、`flatten_bottom=true` 等高级参数将触发额外积分消耗；  
  - `Tripo-AnimationRetarget` 按动画个数计费（最多 5 个），`animations` 数组长度即计费数量。

## 来源文档

- [3D模型生成](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-generation-api-reference.md)
- [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md)
- [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)
- [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)
- [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md)
- [Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md)
- [Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md)
- [Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md)
- [Tripo-网格补全](../../raw/_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md)
- [Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md)
- [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md)
- [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md)
- [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md)
- [Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md)
- [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md)


