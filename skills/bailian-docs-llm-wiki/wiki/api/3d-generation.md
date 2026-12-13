# 3d generation

百炼平台的 3D 生成能力由 Tripo 系列模型提供，覆盖「文生/图生 3D 模型 → 模型后处理（贴图、分割、补全、重拓扑、格式转换）→ 绑骨与动画」的完整资产生产链路，另提供图片生成 Gaussian Splat 用于实时渲染场景。所有接口均为**异步任务制**（创建任务 → 轮询结果），且**仅在华北2（北京）地域可用**。本页汇总各接口的模型名、关键参数与调用约束，便于开发者快速集成。

## 支持的模型与功能

入口见 [3D模型生成](../../raw/model-api-reference/3d-generation.md) 与 [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md)。所有能力共用同一个 endpoint，通过请求体中的 `model` 字段区分。

| 分类 | `model` 取值 | 功能 |
| --- | --- | --- |
| 生成 | `Tripo/Tripo-H3.1` | 高精度文生/单图生/多图生 3D，最高 200 万面 |
| 生成 | `Tripo/Tripo-P1.0` | 专业版，最高 2 万面，速度更快 |
| 生成 | `Tripo/Tripo-ImageToSplat` | 单图生成 `.splat`（Gaussian Splatting） |
| 后处理 | `Tripo/Tripo-Texture` | 为已有模型生成贴图/PBR，最高 8K |
| 后处理 | `Tripo/Tripo-Segmentation` | 网格语义分割，拆分部件 |
| 后处理 | `Tripo/Tripo-SmartSegmentation` | 端到端智能分割（含自动建模） |
| 后处理 | `Tripo/Tripo-MeshCompletion` | 分割后部件补全 / 快速封口 |
| 后处理 | `Tripo/Tripo-Retopology` | 减面与重拓扑，三角面/四边面 |
| 后处理 | `Tripo/Tripo-ConvertFormat` | 导出 GLTF/USDZ/FBX/OBJ/STL/3MF |
| 动画 | `Tripo/Tripo-RigCheck` | 可绑骨检查，返回推荐 `rig_type` |
| 动画 | `Tripo/Tripo-AutoRig` | 自动绑骨（人形/四足/鸟类等） |
| 动画 | `Tripo/Tripo-AnimationRetarget` | 预设动画重定向，单次最多 5 个 |

选型建议：需要网格、贴图、可编辑资产走后处理链路；只需实时渲染或真实感重建走 [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)，其产物不含网格与贴图。

## 使用方式

### 前置准备

1. 在百炼控制台（北京地域）模型市场搜索 **Tripo**，单击「立即开通」并确认授权。
2. 获取**北京地域**的 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。使用其他地域的 Key 会鉴权失败。

### 步骤 1：创建任务

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation
```

`{WorkspaceId}` 替换为真实业务空间 ID。必需请求头：

- `Content-Type: application/json`
- `Authorization: Bearer $DASHSCOPE_API_KEY`
- `X-DashScope-Async: enable` —— **缺失会报错** `current user api does not support synchronous calls`

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation' \
  -H 'X-DashScope-Async: enable' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "Tripo/Tripo-H3.1",
    "input": { "prompt": "一只可爱的猫" },
    "parameters": { "texture_quality": "detailed", "geometry_quality": "ultra" }
  }'
```

返回 `output.task_id` 与 `output.task_status`（初始为 `PENDING`）。

### 步骤 2：轮询结果

用 `task_id` 查询任务，状态枚举：`PENDING` / `RUNNING` / `SUCCEEDED` / `FAILED` / `CANCELED` / `UNKNOWN`。`task_id` 有效期 **24 小时**，请勿重复创建任务。失败时返回 `code`、`message`，`request_id` 可用于问题排查。

### 任务串联

后处理与动画接口通过 `input.original_model_task_id` 引用前序任务的 `task_id`；部分接口（贴图、网格分割、重拓扑、可绑骨检查、自动绑骨）也支持 `input.model_url` 直接传入公网模型文件，二者二选一。

典型流水线：

```
文生/图生3D ──► 网格分割 ──► 网格补全 ──► 重拓扑 ──► 格式转换
                    └────────► 贴图（part_names 分局部贴图）
文生/图生3D ──► 可绑骨检查 ──► 自动绑骨 ──► 动画重定向
```

## 关键参数

### 3D 模型生成

详见 [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)。

- `input.prompt` / `input.image` / `input.images` **三者互斥**，同传报错。
  - `prompt`：多语言，最长 1024 字符（中英文均按 1 字符计）。
  - `image`：JPEG/PNG，边长 20~6000 px（建议 >256），≤20MB，公网 HTTP(S) URL。
  - `images`：数组长度**固定为 4**，顺序为**前、左、后、右**；不需要的视角传 `{}`，前视角必填，有效图 2~4 张；元素字段为 `type`（`jpeg`/`png`）与 `file_token`（URL）。
- `parameters.texture_quality`：`standard`（默认）/ `detailed` / `extreme`（8K）。
- `parameters.geometry_quality`：`standard`（默认，≤150 万面）/ `ultra`（≤200 万面）。**仅 H3.1 生效**，P1.0 传入被静默忽略。
- `parameters.pbr`：默认 `true`，产出 `pbr_model_url`（base_color/metallic/roughness/normal）；为 `true` 时强制 `texture=true`。
- `parameters.texture`：默认 `true`。要无贴图模型须 **`texture` 与 `pbr` 同时为 `false`**，产出 `base_model_url`。
- `parameters.quad`：默认 `false`；开启后**强制输出 FBX**，未设 `face_limit` 时默认 10,000 面。仅 H3.1 生效。

### Gaussian Splat

`input.image` 必填（PNG/JPEG/WebP，≤20MB，建议 ≥256×256，主体清晰、背景干净）；`parameters.model_seed` 取值 -2147483648~2147483647，相同种子 + 相同输入可复现同一 `.splat`。

### 贴图（Tripo-Texture）

参见 [Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md)。

- `texture_quality`：`standard` / `detailed` / `extreme`（8K，积分消耗更高）。
- `model_version`：`v3.0-20250812`（默认，适配 v3.0/v3.1 生成的模型）、`v2.5-20250123`。
- `texture_prompt`：`text` / `image` / `images` 互斥；`style_image` 只能与 `text` 搭配。`images` 推荐 key-value 写法（`front`/`left`/`back`/`right`），必须含 `front` 且至少 2 个视角。
- `part_names`：需传入**网格分割任务**的 `task_id` 才生效。

> **注意**：贴图接口的 `model_version` 默认值为 `v3.0-20250812`，而生成接口 H3.1 对应官方版本 `v3.1-20260211`。文档说明该默认值同时推荐用于 v3.1 模型，集成时不要误以为必须与生成版本号严格一致。另：前序任务若不是「文生/图生 3D」任务（如分割任务），**必须传 `texture_prompt`**，否则任务失败。

### 分割

- **网格分割**（[Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md)）：`model_version` 为 `v1.0-20250506`（默认，几何拓扑）或 `v2.0-20260430`（Beta，语义+几何）。`segmentation_granularity`（`simple`/`balanced`/`detailed`）、`split_by_connectivity`（默认 `true`）、`ref_image`（颜色编码分割 mask，≤20MB，建议 PNG）**仅 v2.0 生效**；v1.0 传 `ref_image` 返回 400。传 `ref_image` 后 granularity 与 connectivity 失效。
- **智能分割**（[Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md)）：`input.seg_type` 为 `image`（配 `image`，PNG/JPEG/WebP，≤20MB，不限分辨率）或 `model`（配 `model_url`，**仅 GLB**，≤150MB，且必须传 `parameters.transform`）。`transform` 为 4×4 **列主序** 16 个浮点数，缺失或个数不为 16 返回 400。`granularity`：`coarse`（2~3 类）/ `medium`（默认，4~8）/ `fine`（9~52）；`hint` 为辅助提示词。

> **注意**：两个分割接口的粒度参数命名与枚举不一致——网格分割用 `segmentation_granularity`（`simple`/`balanced`/`detailed`），智能分割用 `granularity`（`coarse`/`medium`/`fine`）。跨接口复用参数会导致参数被忽略或报错。

### 网格补全

`original_model_task_id` 必填，**仅接受网格分割任务的 `task_id`，或智能分割结果中的 `seg_task_id`**。`completion_mode`：`ai_completion`（默认，AI 扩散补全）/ `quick_cap`（快速封口），两者计费不同。`model_version` 目前仅 `v1.0-20250506`，传其他值返回 400。`face_limit` 不支持，传入被忽略。

### 重拓扑

参见 [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md)。

- `model_version`：`v2.0`（默认，智能低模，保留干净拓扑）/ `v1.0`（基础减面），计费不同。
- `face_limit`：**v1.0 必填**；v2.0 可省略由模型自适应。范围：v2.0 三角面 500~20,000、四边面 500~10,000；v1.0 三角面 500~2,000,000、四边面 500~150,000。
- `quad`：默认 `false`；`false` 输出 GLB，`true` 输出 FBX（GLB 无法保留四边面）。
- `bake`：默认 `true`，将贴图烘焙到减面模型；**v1.0 不支持**。
- `part_names`：v1.0 不支持。

### 格式转换

`input.format` 必填：`GLTF`（Web/Three.js/Babylon.js）、`USDZ`（Apple AR Quick Look）、`FBX`（Unreal/Unity/DCC）、`OBJ`（不支持动画）、`STL`（仅几何，3D 打印）、`3MF`。`format` 传 `glb` 等价于 `GLTF`。

`parameters` 中以下项**偏离默认值即按「高级转换」计费**：`quad=true`、`face_limit` 非 `null`、`flatten_bottom=true`、`flatten_bottom_threshold≠0.01`、`texture_size≠4096`、`texture_format≠JPEG`、`pivot_to_center_bottom=true` 等。`force_symmetry` 仅在 `quad=true` 时生效；`quad=true` 时输出强制 FBX 且默认 10,000 面。

### 绑骨与动画

- **可绑骨检查**：无 `parameters`，返回推荐 `rig_type`，建议在绑骨前调用。
- **自动绑骨**（[Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md)）：`rig_type` 默认 `biped`，可选 `quadruped`/`hexapod`/`octopod`/`avian`/`serpentine`/`aquatic`；`model_version` 默认 `v1.0-20240301`（仅人形，支持 90+ 预设动画），非人形须用 `v2.5-20260210`。`spec` 默认 `tripo`，仅 `biped` 生效；`out_format` 为 `glb`（默认）或 `fbx`。**传入未列出的字段返回 400**。
- **动画重定向**（[Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md)）：`animations` 数组最多 5 个，元素须带 `preset:` 前缀（如 `preset:walk`），**区分大小写**，非法名称创建任务即返回 400 且不扣费；**按动画个数计费**。`out_format` 默认 `glb`；`export_with_geometry` 默认 `true`；`animate_in_place` 默认 `false`（设 `true` 则动画无位移）。

> **注意**：动画重定向中的 `animation`（单数）为旧版参数，与 `animations` 互斥，等价于只传 1 个动画；`bake_animation` **已废弃**，传入不报错但不生效、不计费。新代码请统一使用 `animations`，并移除 `bake_animation`。

## 限制和注意事项

**地域与鉴权**
- 全部 Tripo 接口仅支持华北2（北京），必须使用该地域 API Key 与带 `{WorkspaceId}` 的北京域名。
- HTTP 只支持异步，`X-DashScope-Async: enable` 不可省略。

**任务引用规则**
- 前序任务必须已 `SUCCEEDED`；**调用账号须与前序任务账号一致**，跨账号引用返回 400。
- 部分接口对前序任务类型有硬约束：网格补全只接受分割任务（或 `seg_task_id`）；动画重定向只接受自动绑骨任务；格式转换的 `original_model_task_id` 为必填（不接受 `model_url`）。
- `part_names` 只在分割任务上下文中有效，部件名需从结果 GLB 的**节点名**读取（形如 `tripo_part_0`，编号可能不连续，接口不单独返回部件名列表）。**传入不存在的名称不报错但照常计费**。

**输入文件限制**
- 图片：一般 ≤20MB；生成接口 JPEG/PNG，边长 20~6000 px；Splat 与智能分割额外支持 WebP。
- 模型：≤150MB。贴图/分割/重拓扑/格式转换支持 GLB、GLTF、FBX、OBJ、STL；**可绑骨检查与自动绑骨不支持 GLTF**（仅 GLB/FBX/OBJ/STL）；智能分割 `seg_type=model` **仅 GLB**。
- 所有 URL 必须公网可访问。

**输出格式陷阱**
- 任何接口开启 `quad=true` 都会强制 FBX 输出（GLB 不保留四边面），且默认面数降为 10,000，需显式设置 `face_limit`。
- `pbr=true` 会强制启用贴图；只有 `texture=false` 且 `pbr=false` 才得到无贴图白模。
- 使用 `spec=mixamo` 绑骨的模型**不能**用于 Tripo 动画重定向，需重新用 `tripo` 规范绑骨。

**计费与幂等**
- 贴图 `extreme`、重拓扑 v2.0、补全 `ai_completion`、格式转换的高级选项、动画个数均影响积分消耗，建议在参数层做默认值收敛。
- `task_id` 24 小时内可查，超时后需重新创建任务；轮询而非重复提交，避免重复计费。
- 参数「静默忽略」与「返回 400」两种行为并存（如 P1.0 忽略 `geometry_quality`/`quad`，而自动绑骨对未知字段报 400），升级 SDK 时需按接口逐一核对。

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
- [Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-rig-check-api-reference)
- [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-auto-rig-api-reference)
- [3D模型生成](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-generation-api-reference)
- [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-retarget-api-reference)


