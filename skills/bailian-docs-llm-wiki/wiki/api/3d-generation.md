# 3d generation

百炼平台的 3D 生成能力由 Tripo 系列模型提供，覆盖从文本/图像生成 3D 网格、Gaussian Splat 重建，到贴图、分割、补全、重拓扑、格式转换以及绑骨与动画的完整链路。所有接口共用同一个异步端点，通过请求体中的 `model` 字段区分具体能力，调用流程统一为"创建任务 → 轮询获取结果"。

## 前提条件

1. **开通服务**：在[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)搜索 "Tripo"，在模型卡片中点击**立即开通**并确认授权。
2. **配置 API Key**：获取并配置到环境变量（如 `DASHSCOPE_API_KEY`）。
3. **地域限制**：目前仅支持**华北2（北京）**地域，且必须使用该地域的 API Key。详见 [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)。

> **注意**：虽然接口路径位于 `video-generation/3d-generation` 下，但这是 3D 资产生成接口，与视频生成无关，不要按视频接口的参数习惯套用。

## 支持的模型与功能

### 3D 模型生成

| model | 说明 |
| --- | --- |
| `Tripo/Tripo-H3.1` | 高精度生成，最高 200 万面，对应官方版本 `v3.1-20260211` |
| `Tripo/Tripo-P1.0` | 专业快速生成，最高 2 万面，对应官方版本 `P1-20260311` |
| `Tripo/Tripo-ImageToSplat` | 单图生成 `.splat` 文件（3D Gaussian Splatting） |

H3.1 / P1.0 支持三种互斥输入方式：`prompt`（文生）、`image`（单图生）、`images`（多图生）。三者同时传入会报错。

- `prompt`：多语言，最长 1024 字符（中英文均按 1 字符计）。
- `image`：JPEG/PNG，宽高 ∈ [20, 6000] px（建议 > 256 px），≤ 20 MB，公网 HTTP(S) URL。
- `images`：**数组长度固定为 4**，顺序为前、左、后、右；不需要的视角传空对象 `{}`；前视角必填，有效图片 2~4 张。每个元素含 `type`（`jpeg`/`png`）和 `file_token`（URL）。各图分辨率与宽高比无需一致，但建议同一物体、一致光照。

Gaussian Splat 走独立接口逻辑，输入仅 `image`（PNG/JPEG/WebP，≤ 20 MB，建议 ≥ 256×256），可选 `model_seed`（-2147483648~2147483647）复现结果。需要实时渲染/场景重建选它；需要网格、贴图或可编辑资产请用 H3.1/P1.0，参见 [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)。

### 模型后处理

| model | 用途 | 输入来源 |
| --- | --- | --- |
| `Tripo/Tripo-Texture` | 为已有模型生成贴图，支持 PBR、最高 8K | `original_model_task_id` 或 `model_url` |
| `Tripo/Tripo-Segmentation` | 网格语义分割，拆分部件 | `original_model_task_id` 或 `model_url` |
| `Tripo/Tripo-SmartSegmentation` | 端到端分割（含自动建模） | `image` 或 GLB `model_url` |
| `Tripo/Tripo-MeshCompletion` | 补全分割后的部件、修复缺失区域 | 仅分割任务的 `task_id` / `seg_task_id` |
| `Tripo/Tripo-Retopology` | 减面 / 智能低模重拓扑 | `original_model_task_id` 或 `model_url` |
| `Tripo/Tripo-ConvertFormat` | 导出 GLTF/USDZ/FBX/OBJ/STL/3MF | 仅 `original_model_task_id` |

### 动画

| model | 用途 |
| --- | --- |
| `Tripo/Tripo-RigCheck` | 判断模型能否绑骨，返回推荐 `rig_type` |
| `Tripo/Tripo-AutoRig` | 自动骨骼绑定，支持双足/四足/六足/八足/鸟类/蛇形/水生 |
| `Tripo/Tripo-AnimationRetarget` | 将预设动画应用到已绑骨模型，单次最多 5 个 |

典型链路：生成模型 → 可绑骨检查 → 自动绑骨 → 动画重定向。

## 关键参数

### 生成阶段（H3.1 / P1.0）

- `texture_quality`：`standard`（默认）/ `detailed` / `extreme`（8K）。
- `geometry_quality`：`standard`（默认，≤150 万面）/ `ultra`（≤200 万面）。**仅 H3.1 生效**，P1.0 传入被静默忽略。
- `pbr`：默认 `true`，生成 base_color / metallic / roughness / normal 贴图，返回 `pbr_model_url`；设为 `true` 会强制 `texture=true`。
- `texture`：默认 `true`。要输出无贴图白模，需**同时**把 `texture` 和 `pbr` 设为 `false`，此时返回 `base_model_url`。
- `quad`：默认 `false`。开启后输出强制为 FBX，未设 `face_limit` 时默认 10,000 面。**仅 H3.1 生效**。

### 贴图（Tripo-Texture）

- `texture_quality`：同上三档，`extreme` 消耗更多积分。
- `model_version`：`v3.0-20250812`（默认，适配 v3.0/v3.1 生成的模型）/ `v2.5-20250123`。
- `texture_prompt`：`text` / `image` / `images` 三者互斥，`style_image` 只能与 `text` 搭配。`images` 推荐 key-value 写法（`front`/`left`/`back`/`right`），正面必传且至少 2 个视角。

> **注意**：当前序任务不是文生/图生 3D 任务（例如网格分割任务）时，`texture_prompt` 为**必传**，否则任务失败。这一点容易被"可选参数"的标注误导，详见 [Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md)。

### 分割

- **网格分割**：`model_version` 为 `v1.0-20250506`（默认，几何拓扑）或 `v2.0-20260430`（Beta，语义+几何）。`segmentation_granularity`（`simple`/`balanced`/`detailed`）、`split_by_connectivity`（默认 `true`）、`ref_image`（颜色编码分割 mask）**仅 v2.0 生效**；v1.0 传 `ref_image` 直接返回 400。传入 `ref_image` 后，粒度与连通域参数失效。
- **智能分割**：`seg_type` 为 `image` 或 `model`。`granularity` 为 `coarse`（2~3 类）/ `medium`（默认，4~8 个）/ `fine`（9~52 个）；`hint` 为自然语言提示。`seg_type=model` 时**必须**传 `parameters.transform`——16 个浮点数的 4×4 列主序矩阵，缺失或个数不对返回 400；仅支持 GLB。

### 补全与重拓扑

- **网格补全**：`completion_mode` 为 `ai_completion`（默认，AI 扩散补全）或 `quick_cap`（快速封口），两者计费不同。`part_names` 指定部件，不传则处理全部。`face_limit` 不支持，传入被忽略。
- **重拓扑**：`model_version` 为 `v2.0`（默认，智能低模）或 `v1.0`（基础减面）。`face_limit` 在 v1.0 下必填；取值范围 v2.0 三角面 500~20,000 / 四边面 500~10,000，v1.0 三角面 500~2,000,000 / 四边面 500~150,000。`quad=true` 时输出 FBX（GLB 无法保留四边面）。`bake`（默认 `true`）和 `part_names` 在 v1.0 下不支持。

> **注意**：`part_names` 的部件名需从分割结果 GLB 的节点名读取（形如 `tripo_part_0`），任务响应字段**不会单独返回部件名**，且编号可能不连续。传入不存在的名称不报错但照常计费，务必先解析 GLB 校验。参见 [Tripo-网格补全](../../raw/_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md)。

### 格式转换

`format` 必填：`GLTF`（Web/Three.js/Babylon.js）、`USDZ`（Apple AR Quick Look）、`FBX`（Unreal/Unity/Maya/Blender）、`OBJ`（不支持动画）、`STL`/`3MF`（3D 打印）。传 `glb` 等价于 `GLTF`。

以下参数偏离默认值即按**高级转换**计费：`quad=true`、`face_limit` 非 null、`flatten_bottom=true`、`flatten_bottom_threshold≠0.01`、`texture_size≠4096`、`texture_format≠JPEG`、`pivot_to_center_bottom=true`。`force_symmetry` 仅在 `quad=true` 时生效。

### 绑骨与动画

- `rig_type`：`biped`（默认）/ `quadruped` / `hexapod` / `octopod` / `avian` / `serpentine` / `aquatic`，建议取自 RigCheck 返回值。
- `model_version`：`v1.0-20240301`（默认，仅双足人形，支持 90+ 预设动画）/ `v2.5-20260210`（非人形动物）。
- `spec`：`tripo`（默认）/ `mixamo`，仅 `biped` 生效。
- `out_format`：`glb`（默认）/ `fbx`，其他值返回 400。AutoRig 的 `parameters` 传入未列出字段直接 400。
- 动画重定向：`animations`（数组，最多 5 个，按个数计费）与旧版 `animation`（单个）互斥；名称须带 `preset:` 前缀且区分大小写，如 `preset:walk`，非法名称创建时即 400 且不扣费。`animate_in_place=true` 可让模型原地播放不产生位移；`export_with_geometry` 默认 `true`。

> **注意**：使用 `spec=mixamo` 绑骨的模型**不能**用于动画重定向，若后续需要动画请保持 `spec=tripo`。另外 `bake_animation` 已废弃，传入不报错也不生效，新代码不要再传。见 [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md)。

## 使用方式

所有能力共用一个端点：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation
```

`{WorkspaceId}` 替换为真实业务空间 ID。必需请求头：

- `Content-Type: application/json`
- `Authorization: Bearer $DASHSCOPE_API_KEY`
- `X-DashScope-Async: enable` —— **缺失会报 "current user api does not [support](../guides/support.md) synchronous calls"**，HTTP 只支持异步。

### 步骤 1：创建任务

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation' \
  -H 'X-DashScope-Async: enable' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "Tripo/Tripo-H3.1",
    "input": { "prompt": "一只可爱的猫" },
    "parameters": { "texture_quality": "detailed", "pbr": true }
  }'
```

返回 `output.task_id` 与 `output.task_status`（初始为 `PENDING`），保存 `task_id`。

### 步骤 2：轮询结果

用 `task_id` 查询任务状态，直到终态。状态枚举：`PENDING` / `RUNNING` / `SUCCEEDED` / `FAILED` / `CANCELED` / `UNKNOWN`。失败时响应含 `code` 与 `message`，成功时不返回这两个字段；`request_id` 可用于问题排查。

### 串联后处理

后处理任务通过 `input.original_model_task_id` 引用上游任务的 `task_id`，系统自动取其输出模型；部分接口也支持 `input.model_url` 直接传公网模型 URL（GLB/GLTF/FBX/OBJ/STL，≤150 MB；RigCheck 与 AutoRig 的支持列表不含 GLTF）。

```bash
# 对已生成模型做重拓扑
-d '{
  "model": "Tripo/Tripo-Retopology",
  "input": { "original_model_task_id": "ca51d54a-ffba-4ecc-8e42-xxxxxx" },
  "parameters": { "model_version": "v2.0", "face_limit": 8000, "quad": false }
}'
```

## 限制与注意事项

- **地域**：仅华北2（北京），跨地域 API Key 不可用。
- **task_id 有效期 24 小时**，过期无法查询。创建成功后请轮询，**不要重复创建任务**。
- **账号一致性**：引用其他账号创建的 `task_id` 一律返回 400；上游任务必须已 `SUCCEEDED`。
- **输入依赖是硬约束**：MeshCompletion 只接受分割任务（或智能分割的 `seg_task_id`）；ConvertFormat 只接受 `original_model_task_id`，不支持 `model_url`；AnimationRetarget 只接受 AutoRig 任务。
- **文件限制**：图片 ≤ 20 MB；模型文件 ≤ 150 MB；智能分割的模型输入仅 GLB，非 GLB 返回 400。
- **静默忽略 vs 报错**：P1.0 对 `geometry_quality`、`quad` 是静默忽略；而 v1.0 分割传 `ref_image`、AutoRig 传未知参数、`out_format` 非法值等是直接 400。集成时不要假设"多传参数总是安全的"。
- **计费敏感项**：`extreme` 贴图、`ai_completion`、重拓扑 v2.0、格式转换的高级选项、动画个数均影响积分消耗；无效 `part_names` 也照常计费。
- **输出格式联动**：任何开启 `quad` 的场景都会强制 FBX 输出，下游若假定 GLB 需相应调整。

## 来源文档

- [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-api-reference)
- [3D模型生成](../../raw/model-api-reference/3d-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/3d-generation)
- [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-3d-generation-api-reference)
- [3D模型生成](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-generation-api-reference)
- [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-image-to-splat-api-reference)
- [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-post-processing-api-reference)
- [Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-texture-api-reference)
- [Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-segmentation-api-reference)
- [Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-smart-segmentation-api-reference)
- [Tripo-网格补全](../../raw/_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-mesh-completion-api-reference)
- [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-retopology-api-reference)
- [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-api-reference)
- [Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-convert-format-api-reference)
- [Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-rig-check-api-reference)
- [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-auto-rig-api-reference)
- [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-retarget-api-reference)


