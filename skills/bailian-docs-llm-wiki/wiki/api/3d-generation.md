# 3d generation

百炼平台的 3D 生成能力基于 Tripo 模型提供端到端的 3D 内容创作流水线，覆盖从文/图生模型、Gaussian Splatting 表示、后处理（贴图、分割、补全、重拓扑、格式转换）到动画绑定与重定向的完整链路。所有接口均采用异步调用模式，需通过 `task_id` 轮询获取结果，且当前**仅支持华北2（北京）地域**。

## 支持的模型/功能

3D 生成能力分为三大类：

- **基础生成**：  
  - `Tripo/Tripo-H3.1`：高精度网格生成（最高 200 万面），支持 `geometry_quality`、`quad`、`smart_low_poly` 等高级参数；  
  - `Tripo/Tripo-P1.0`：快速专业生成（最高 2 万面），适用于对速度敏感的场景；  
  - `Tripo/Tripo-ImageToSplat`：单图生成 Gaussian Splat（`.splat`），适用于实时渲染与真实感重建 [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)。

- **后处理**：  
  包括贴图（`Tripo/Tripo-Texture`）、网格分割（`Tripo/Tripo-Segmentation`）、智能分割（`Tripo/Tripo-SmartSegmentation`）、网格补全（`Tripo/Tripo-MeshCompletion`）、重拓扑（`Tripo/Tripo-Retopology`）、格式转换（`Tripo/Tripo-ConvertFormat`）等，均支持通过 `original_model_task_id` 引用前序任务输出 [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md)。

- **动画**：  
  提供可绑骨检查（`Tripo/Tripo-RigCheck`）、自动绑骨（`Tripo/Tripo-AutoRig`）和动画重定向（`Tripo/Tripo-AnimationRetarget`）三步流程，其中绑骨需先验证兼容性，且 `mixamo` 规范绑骨的模型不可用于动画重定向 [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md)。

> **注意**：文档 2 中 `Tripo/Tripo-H3.1` 的 `geometry_quality: ultra` 描述为“等同于 Tripo 官方 API 的 `detailed`”，但文档 5 中 `Tripo/Tripo-Texture` 的 `texture_quality: detailed` 明确对应“高清贴图”，二者术语层级不一致；实际使用时请以各接口文档中 `parameters` 字段的枚举值为准，避免跨模块术语映射。

## 关键参数

| 参数名 | 所属模型 | 说明 | 取值示例 |
|--------|----------|------|----------|
| `input.prompt` / `input.image` / `input.images` | `Tripo/Tripo-H3.1`, `Tripo/Tripo-P1.0` | 三者互斥，分别对应文生、单图生、多图生（4视角：前/左/后/右） | `"一只可爱的猫"`；`"https://xxx.jpg"`；`[{"file_token":"...","type":"png"},...]` |
| `parameters.texture_quality` | `Tripo/Tripo-H3.1`, `Tripo/Tripo-P1.0`, `Tripo/Tripo-Texture` | 贴图质量，影响保真度与耗时 | `"standard"`（默认）、`"detailed"`、`"extreme"`（8K） |
| `parameters.geometry_quality` | `Tripo/Tripo-H3.1` only | 几何精度，`Tripo/Tripo-P1.0` 忽略该参数 | `"standard"`（150 万面）、`"ultra"`（200 万面） |
| `parameters.pbr` & `parameters.texture` | `Tripo/Tripo-H3.1`, `Tripo/Tripo-P1.0`, `Tripo/Tripo-Texture` | 控制 PBR 材质与贴图生成；若需无贴图模型，须同时设为 `false` | `true`（默认）、`false` |
| `parameters.quad` | `Tripo/Tripo-H3.1`, `Tripo/Tripo-Retopology`, `Tripo/Tripo-ConvertFormat` | 输出四边面网格（强制 FBX 格式） | `false`（默认）、`true` |
| `parameters.face_limit` | `Tripo/Tripo-Retopology`, `Tripo/Tripo-ConvertFormat` | 目标面数；`v2.0` 重拓扑下非必填，由模型自适应决定 | `5000`（三角面）、`10000`（四边面） |

## 使用方式

1. **前提条件**：  
   - 在[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)开通 Tripo 服务（华北2地域）；  
   - 配置北京地域的 [API Key](https://bailian.console.aliyun.com/model/settings/api-key) 并设置环境变量 `DASHSCOPE_API_KEY`；  
   - 获取业务空间 ID（`WorkspaceId`），构造请求 URL：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation`。

2. **调用流程（统一异步）**：  
   - **步骤1（创建任务）**：发送 `POST` 请求，必须携带请求头 `X-DashScope-Async: enable` 和 `Authorization: Bearer $DASHSCOPE_API_KEY`；  
   - **步骤2（轮询结果）**：使用返回的 `task_id` 调用状态查询接口（路径相同，方法为 `GET`，参数为 `?task_id=xxx`），直至 `task_status` 为 `SUCCEEDED`；  
   - **注意事项**：`task_id` 有效期 24 小时，禁止重复创建同一任务；新手建议参考 [Postman 指南](https://help.aliyun.com/zh/model-studio/first-call-to-image-and-video-api)。

3. **输入引用规范**：  
   - 后处理类接口（如贴图、分割、重拓扑）支持两种输入方式：  
     - `original_model_task_id`：引用前序任务（如 `Tripo/Tripo-H3.1` 生成任务）的 `task_id`，要求账号一致且任务已成功；  
     - `model_url`：直接传入公网可访问的模型文件 URL（GLB/GLTF/FBX/OBJ/STL，≤150MB）；  
   - 多图输入（`input.images`）必须严格按 `[front, left, back, right]` 顺序，缺失视角用空对象 `{}` 占位。

## 限制和注意事项

- **地域与认证强约束**：所有 3D 接口**仅限华北2（北京）地域**，且必须使用该地域的 API Key；跨地域调用或 Key 不匹配将直接报错 [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)。  
- **输入格式与大小**：  
  - 图像输入（文生/图生、Gaussian Splat）：JPEG/PNG/WebP，≤20MB，建议分辨率 ≥256×256；  
  - 模型输入（后处理、动画）：GLB/GLTF/FBX/OBJ/STL，≤150MB；  
  - 文本提示词（`prompt`）：≤1024 字符（含中文），支持多语言。  
- **参数兼容性**：  
  - `geometry_quality`、`smart_low_poly`、`quad` 仅对 `Tripo/Tripo-H3.1` 生效，传给 `Tripo/Tripo-P1.0` 会被忽略；  
  - `Tripo/Tripo-Retopology` 的 `face_limit` 在 `v2.0` 模式下非必填，而 `v1.0` 下为必填；  
  - `Tripo/Tripo-AnimationRetarget` **不支持** `spec: mixamo` 绑骨的模型，此限制在文档 14 和 15 中明确一致。  
- **计费与错误处理**：  
  - `Tripo/Tripo-ConvertFormat` 中 `quad=true`、`face_limit` 非默认值、`texture_size≠4096` 等均触发“高级转换”计费；  
  - 所有接口均返回标准 `request_id`，用于问题排查；错误码详见 [错误码文档](../../../preparations/error-code.md)。

## 来源文档

- [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md)
- [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)
- [3D模型生成](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-generation-api-reference.md)
- [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)
- [Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md)
- [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md)
- [Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md)
- [Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md)
- [Tripo-网格补全](../../raw/_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md)
- [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md)
- [Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md)
- [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md)
- [Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md)
- [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md)
- [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md)


