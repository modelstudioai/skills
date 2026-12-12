# 3d generation

百炼平台的 3D 生成能力由 Tripo 系列模型提供，覆盖「生成 → 后处理 → 动画」的完整链路：从文本或图片生成 3D 网格模型（或 Gaussian Splat），再进行贴图、分割、补全、重拓扑、格式转换，最后绑骨并套用预设动画。所有接口共用同一个异步 HTTP 端点，通过 `model` 字段区分能力，通过 `task_id` 串联上下游任务。当前全部 Tripo 接口**仅支持华北2（北京）地域**。

## 支持的模型与功能

### 生成类

| model | 功能 | 输入 |
| --- | --- | --- |
| `Tripo/Tripo-H3.1` | 高精度文生/图生 3D，最高 200 万面（对应官方 `v3.1-20260211`） | `prompt` / `image` / `images` |
| `Tripo/Tripo-P1.0` | 专业版，最高 2 万面，速度更快（对应官方 `P1-20260311`） | 同上 |
| `Tripo/Tripo-ImageToSplat` | 单图生成 3D Gaussian Splat（`.splat`） | `image` |

详见 [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md) 与 [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)。需要网格、贴图或可编辑资产走前者；需要实时渲染/真实感重建走后者。

### 后处理类

| model | 功能 | 输入来源 |
| --- | --- | --- |
| `Tripo/Tripo-Texture` | 生成贴图，支持 PBR、最高 8K | `original_model_task_id` 或 `model_url` |
| `Tripo/Tripo-Segmentation` | 网格语义分割，拆分部件 | `original_model_task_id` 或 `model_url` |
| `Tripo/Tripo-SmartSegmentation` | 端到端分割（含自动建模） | `image` 或 `model_url`（仅 GLB） |
| `Tripo/Tripo-MeshCompletion` | 补全分割部件、修复缺失区域 | 仅分割任务的 `task_id` / `seg_task_id` |
| `Tripo/Tripo-Retopology` | 减面、重拓扑，可输出四边面 | `original_model_task_id` 或 `model_url` |
| `Tripo/Tripo-ConvertFormat` | 转 GLTF/USDZ/FBX/OBJ/STL/3MF | 仅 `original_model_task_id` |

### 动画类

| model | 功能 |
| --- | --- |
| `Tripo/Tripo-RigCheck` | 判断模型能否绑骨，返回推荐 `rig_type` |
| `Tripo/Tripo-AutoRig` | 自动绑骨，支持人形与多种动物骨骼 |
| `Tripo/Tripo-AnimationRetarget` | 将预设动画应用到已绑骨模型，单次最多 5 个 |

典型链路：生成 → （可选）分割 → 补全/重拓扑 → 贴图 → 格式转换；动画链路：RigCheck → AutoRig → AnimationRetarget。

## 使用方式

### 前提条件

1. 在百炼控制台模型市场搜索 **Tripo**，单击「立即开通」并确认授权。
2. 获取**北京地域**的 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。

### 异步调用流程

所有接口统一端点（`{WorkspaceId}` 替换为业务空间 ID）：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation
```

必需请求头：

- `Content-Type: application/json`
- `Authorization: Bearer $DASHSCOPE_API_KEY`
- `X-DashScope-Async: enable`（缺失会报 `current user api does not support synchronous calls`）

流程为「创建任务 → 轮询获取」：创建成功返回 `output.task_id` 与 `task_status`，随后用 `task_id` 查询结果。任务状态枚举：`PENDING`、`RUNNING`、`SUCCEEDED`、`FAILED`、`CANCELED`、`UNKNOWN`。失败时返回 `code` / `message`，`request_id` 可用于排查。

### 示例：文生 3D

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

### 示例：以前序任务为输入做后处理

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation' \
  -H 'X-DashScope-Async: enable' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "Tripo/Tripo-Retopology",
    "input": { "original_model_task_id": "ca51d54a-ffba-4ecc-8e42-xxxxxx" },
    "parameters": { "model_version": "v2.0", "face_limit": 8000, "quad": false }
  }'
```

## 关键参数

### 生成（H3.1 / P1.0）

- `input.prompt` / `input.image` / `input.images` **三者互斥**。`prompt` 最长 1024 字符（中英文均按 1 字符计）。
- `images` 数组长度固定为 4，顺序为**前、左、后、右**；前视角必填，有效图片 2~4 张，缺省视角传 `{}`；元素字段为 `type`（`jpeg`/`png`）与 `file_token`（公网 URL）。
- `texture_quality`：`standard`（默认）/ `detailed` / `extreme`（8K）。
- `geometry_quality`：`standard`（默认，≤150 万面）/ `ultra`（≤200 万面），**仅 H3.1 生效**。
- `pbr`（默认 `true`）：为 `true` 时强制 `texture=true`，结果含 `pbr_model_url`；要无贴图模型须同时置 `texture=false` 且 `pbr=false`，结果含 `base_model_url`。
- `quad`（默认 `false`，仅 H3.1）：开启后输出强制 FBX，未设 `face_limit` 时默认 10,000 面。

### Gaussian Splat

- `input.image`：PNG/JPEG/WebP，≤20MB，建议 ≥256×256，主体清晰、背景干净。
- `parameters.model_seed`：`-2147483648~2147483647`，相同种子 + 相同输入可复现同一 `.splat`。

### 贴图（Tripo-贴图）

- `texture_quality`：`standard` / `detailed` / `extreme`（8K，积分消耗更高）。
- `model_version`：`v3.0-20250812`（默认，适配 v3.0/v3.1 生成的模型）、`v2.5-20250123`（适配 v2.5 模型）。
- `texture_prompt`：`text` / `image` / `images` 三者互斥，`style_image` 只能与 `text` 搭配；`images` 须含 `front` 且至少 2 个视角（键为 `front`/`left`/`back`/`right`）。**前序任务不是文生/图生 3D 任务时必传**，否则任务失败。
- `part_names`：需传入网格分割任务的 `task_id`。

### 分割

- 网格分割：`model_version` = `v1.0-20250506`（默认，几何拓扑）/ `v2.0-20260430`（Beta，语义+几何）；`segmentation_granularity`（`simple`/`balanced`/`detailed`）、`split_by_connectivity`（默认 `true`）、`ref_image` **仅 v2.0 生效**；传入 `ref_image` 后前两者失效。
- 智能分割（[Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md)）：`seg_type` = `image` / `model`；`granularity` = `coarse`（2~3 类）/ `medium`（默认，4~8 个）/ `fine`（9~52 个）；`hint` 为辅助提示词；`seg_type=model` 时 **`parameters.transform` 必填**，为 16 个浮点数的 4×4 列主序矩阵。

### 补全与重拓扑

- 网格补全：`completion_mode` = `ai_completion`（默认，AI 扩散补全）/ `quick_cap`（快速封口），按方式分别计费；`model_version` 仅 `v1.0-20250506`。
- 重拓扑（[Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md)）：`model_version` = `v2.0`（默认，智能低模）/ `v1.0`（基础减面）；`face_limit` 在 v1.0 必填，v2.0 可自适应；`quad=true` 输出 FBX，否则 GLB；`bake`（默认 `true`）与 `part_names` 仅 v2.0 支持。
- `part_names` 通用规则：名称取自分割结果 GLB 的节点名（如 `tripo_part_0`），编号可能不连续，接口不单独返回部件名；不传则处理全部部件；**传入不存在的名称不报错但照常计费**。

### 格式转换

`input.format` 必填：`GLTF`（Web）、`USDZ`（Apple AR）、`FBX`（引擎/DCC）、`OBJ`（无动画）、`STL`/`3MF`（3D 打印）；`glb` 为 `GLTF` 的兼容写法。以下取值偏离默认会按**高级转换**计费：`quad=true`、`face_limit` 非 `null`、`flatten_bottom=true`、`flatten_bottom_threshold≠0.01`、`texture_size≠4096`、`texture_format≠JPEG`、`pivot_to_center_bottom=true` 等。

### 绑骨与动画

- AutoRig（[Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md)）：`rig_type` 默认 `biped`，另有 `quadruped`/`hexapod`/`octopod`/`avian`/`serpentine`/`aquatic`；`model_version` = `v1.0-20240301`（人形，支持 90+ 预设动画）/ `v2.5-20260210`（非人形）；`spec` = `tripo`（默认）/ `mixamo`；`out_format` = `glb`/`fbx`。**传入未列出的字段返回 400**。
- AnimationRetarget（[Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md)）：`animations` 最多 5 个，元素须带 `preset:` 前缀（如 `preset:walk`）且区分大小写，**按动画个数计费**；非法名称在创建任务时返回 400 且不扣费；`export_with_geometry` 默认 `true`，`animate_in_place` 默认 `false`。

## 限制和注意事项

- **地域**：所有 Tripo 接口仅支持华北2（北京），必须使用该地域的 API Key 与带 `{WorkspaceId}` 的北京端点。
- **任务有效期**：`task_id` 查询有效期 24 小时；创建成功后请轮询，**不要重复创建任务**。
- **账号一致性**：引用其他账号创建的前序任务返回 400；前序任务必须已 `SUCCEEDED`。
- **输入依赖**：网格补全只接受网格分割任务或智能分割的 `seg_task_id`；格式转换只接受 `original_model_task_id`（不支持 `model_url`）；动画重定向只接受自动绑骨任务，且 `spec=mixamo` 的模型不可用。
- **文件限制**：图片 ≤20MB；模型文件 ≤150MB。生成接口图片仅 JPEG/PNG，边长 [20, 6000] px；Splat 与智能分割图片支持 WebP。
- **模型格式差异**：贴图/分割/重拓扑/格式转换的 `model_url` 支持 GLB、GLTF、FBX、OBJ、STL；智能分割仅 GLB。

> **注意**：[Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md) 与 Tripo-自动绑骨 的 `model_url` 仅支持 **GLB、FBX、OBJ、STL**（不含 GLTF），与其他后处理接口不同，传入 GLTF 前请先转换格式。

> **注意**：版本号命名在不同接口间不统一。生成接口使用 `Tripo/Tripo-H3.1`（官方 `v3.1-20260211`）、`Tripo/Tripo-P1.0`（官方 `P1-20260311`）；贴图接口的 `model_version` 使用带日期的 `v3.0-20250812` / `v2.5-20250123`；重拓扑接口的 `model_version` 则为不带日期的 `v2.0` / `v1.0`。跨接口传参时不要直接复用版本字符串，需按各接口文档取值。

> **注意**：动画重定向中的 `bake_animation` **已废弃**，传入不报错也不生效、不计费；`animation`（单个字符串）为旧版参数，等价于 `animations` 只传 1 个，新代码请统一使用 `animations`。

> **注意**：部分参数在特定模型/版本下被静默忽略而非报错：`Tripo/Tripo-P1.0` 忽略 `geometry_quality` 与 `quad`；网格补全忽略 `face_limit`；网格分割 v1.0 传入 `ref_image` 则会返回 400（与上述静默忽略行为不同）。

## 来源文档

- [3D模型生成](../../raw/model-api-reference/3d-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/3d-generation)
- [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-api-reference)
- [3D模型生成](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-generation-api-reference)
- [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-image-to-splat-api-reference)
- [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-post-processing-api-reference)
- [Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-texture-api-reference)
- [Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-segmentation-api-reference)
- [Tripo-网格补全](../../raw/_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-mesh-completion-api-reference)
- [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-3d-generation-api-reference)
- [Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-convert-format-api-reference)
- [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-api-reference)
- [Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-rig-check-api-reference)
- [Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-smart-segmentation-api-reference)
- [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-auto-rig-api-reference)
- [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-retarget-api-reference)
- [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-retopology-api-reference)


