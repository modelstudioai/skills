# 3d generation

百炼平台的 3D 生成能力由 Tripo 系列模型提供，覆盖从文本/图片生成 3D 网格、Gaussian Splat 重建，到贴图、分割、补全、重拓扑、格式转换以及绑骨与动画的完整链路。所有接口共用同一个异步任务端点，通过 `model` 字段区分具体能力，采用「创建任务 → 轮询获取」两步式调用。本文汇总各接口的模型标识、关键参数与使用约束，便于开发者快速选型和串联工作流。

## 支持的模型与功能

Tripo 能力分为三大类：[Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md) 下的 [3D模型生成](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-generation-api-reference.md)、[模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md) 和 [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md)。

| 类别 | 功能 | `model` 取值 |
| --- | --- | --- |
| 生成 | 文生 / 单图生 / 多图生 3D（高精度） | `Tripo/Tripo-H3.1` |
| 生成 | 文生 / 图生 3D（专业版，最高 2 万面，更快） | `Tripo/Tripo-P1.0` |
| 生成 | 单图生成 Gaussian Splat（`.splat`） | `Tripo/Tripo-ImageToSplat` |
| 后处理 | 为已有模型生成贴图 / PBR | `Tripo/Tripo-Texture` |
| 后处理 | 网格语义分割 | `Tripo/Tripo-Segmentation` |
| 后处理 | 智能分割（含自动建模） | `Tripo/Tripo-SmartSegmentation` |
| 后处理 | 分割部件补全 / 封口 | `Tripo/Tripo-MeshCompletion` |
| 后处理 | 减面与重拓扑 | `Tripo/Tripo-Retopology` |
| 后处理 | 导出格式转换 | `Tripo/Tripo-ConvertFormat` |
| 动画 | 可绑骨检查 | `Tripo/Tripo-RigCheck` |
| 动画 | 自动绑骨 | `Tripo/Tripo-AutoRig` |
| 动画 | 预设动画重定向 | `Tripo/Tripo-AnimationRetarget` |

选型建议：需要网格、贴图或可编辑资产走 [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)；只需实时渲染或真实感场景重建走 [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)，后者不产出可编辑网格。

## 使用方式

### 前提条件

1. 在百炼控制台（北京地域）搜索 **Tripo**，单击「立即开通」并确认授权。
2. 获取该地域的 API Key 并配置到环境变量（如 `DASHSCOPE_API_KEY`）。

> **注意**：全部 Tripo 接口目前**仅适用于华北2（北京）地域**，必须使用该地域签发的 API Key，跨地域调用会鉴权失败。

### 统一端点与请求头

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation
```

`{WorkspaceId}` 替换为真实业务空间 ID。必选请求头：

- `Content-Type: application/json`
- `Authorization: Bearer sk-xxxx`
- `X-DashScope-Async: enable` —— HTTP 仅支持异步，缺失将报 `current user api does not support synchronous calls`

### 两步式调用

1. **创建任务**：提交 `model` + `input` + `parameters`，返回 `output.task_id` 与 `task_status=PENDING`。
2. **轮询结果**：用 `task_id` 查询状态，直到 `SUCCEEDED` / `FAILED`。

任务状态枚举：`PENDING`、`RUNNING`、`SUCCEEDED`、`FAILED`、`CANCELED`、`UNKNOWN`。

> **注意**：`task_id` 有效期为 **24 小时**，创建成功后请轮询获取，**不要重复创建任务**。

最小示例（文生 3D）：

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation' \
  -H 'X-DashScope-Async: enable' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "Tripo/Tripo-H3.1",
    "input": { "prompt": "一只可爱的猫" },
    "parameters": { "texture_quality": "standard", "pbr": true }
  }'
```

### 后处理任务的输入来源

多数后处理与动画接口通过以下两种方式之一指定源模型（二选一）：

- `original_model_task_id`：前序任务的 `task_id`，系统自动取其输出模型。
- `model_url`：模型文件的公网 URL。

例外：[Tripo-网格补全](../../raw/_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md)、[Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md) 与 [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md) **只接受 `original_model_task_id`**，且对前序任务类型有强约束（见下文）。

## 关键参数

### 3D 模型生成（H3.1 / P1.0）

- `input.prompt` / `input.image` / `input.images` **三者互斥**，同时传入报错。
  - `prompt`：多语言，最长 1024 字符（中英文均按 1 字符计）。
  - `image`：JPEG/PNG，边长 [20, 6000] px（建议 > 256），≤ 20MB。
  - `images`：固定长度 4 的数组，顺序为**前、左、后、右**；前视角必填，有效图 2~4 张，缺失视角传 `{}`；元素含 `type`（`jpeg`/`png`）与 `file_token`（URL）。
- `parameters.texture_quality`：`standard`（默认）/ `detailed` / `extreme`（8K）。
- `parameters.geometry_quality`：`standard`（默认，≤150 万面）/ `ultra`（≤200 万面）。**仅 H3.1 生效**。
- `parameters.pbr`：默认 `true`，开启会强制 `texture=true`，返回 `pbr_model_url`。
- `parameters.texture`：默认 `true`；要无贴图模型需同时置 `texture=false` 且 `pbr=false`，返回 `base_model_url`。
- `parameters.quad`：默认 `false`，开启后强制输出 FBX，未设 `face_limit` 时默认 10,000 面。**仅 H3.1 生效**。
- `parameters.smart_low_poly`：默认 `false`，生成干净拓扑低模；开启后 `face_limit` 范围为三角面 500~20,000、四边面 500~10,000。**仅 H3.1 生效**。

> **注意**：`geometry_quality`、`quad`、`smart_low_poly` 传给 `Tripo/Tripo-P1.0` 会被**静默忽略且不报错**，容易误以为已生效，请在调用前确认模型型号。

### Gaussian Splat

`input.image` 必填（PNG/JPEG/WebP，≤20MB，建议 ≥256×256，主体清晰、背景干净）；`parameters.model_seed` 可选，范围 -2147483648~2147483647，相同种子 + 相同输入可复现同一 `.splat`。

### 贴图（Texture）

- `texture_quality`：`standard` / `detailed` / `extreme`（8K，消耗更多积分）。
- `model_version`：`v3.0-20250812`（默认，适配 v3.0/v3.1 生成的模型）、`v2.5-20250123`（适配 v2.5 模型）。
- `texture_prompt`：`text` / `image` / `images` 三者互斥，`style_image` 只能与 `text` 搭配；`images` 支持 key-value（`front`/`left`/`back`/`right`）或长度 4 数组两种写法，必须含正面且至少 2 个视角。
- `model_url` 支持 GLB/GLTF/FBX/OBJ/STL，≤150MB。

> **注意**：当前序任务**不是**文生/图生 3D 任务（例如网格分割任务）时，`texture_prompt` 为**必传**，否则任务失败；使用 `part_names` 时必须传入网格分割任务的 `task_id`。

### 分割

[Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md)：

- `model_version`：`v1.0-20250506`（默认，几何拓扑）/ `v2.0-20260430`（Beta，语义 + 几何）。
- `segmentation_granularity`：`simple` / `balanced`（默认）/ `detailed`，**仅 v2.0 生效**。
- `split_by_connectivity`：默认 `true`，**仅 v2.0 生效**。
- `ref_image`：颜色编码分割 mask（≤20MB，建议 PNG），**仅 v2.0 支持**；传入后 `segmentation_granularity` 与 `split_by_connectivity` 失效。

[Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md)：

- `seg_type`：`image`（配 `image`，PNG/JPEG/WebP，≤20MB，不限分辨率）或 `model`（配 `model_url`，**仅 GLB**，≤150MB）。
- `granularity`：`coarse`（2~3 类）/ `medium`（默认，4~8 件）/ `fine`（9~52 件）。
- `hint`：辅助识别提示词，如「把杯身和杯盖分开」。
- `transform`：4×4 **列主序**矩阵，必须恰好 16 个浮点数，`seg_type=model` 时必填。

> **注意**：两个分割接口的粒度参数命名与取值完全不同（`segmentation_granularity: simple/balanced/detailed` vs `granularity: coarse/medium/fine`），不可混用；`ref_image` 传给网格分割 v1.0、`transform` 缺失或元素数不为 16、非 GLB 模型均返回 400。

### 补全与重拓扑

- 补全 `completion_mode`：`ai_completion`（默认，AI 扩散生成几何）/ `quick_cap`（快速封口，不用 AI），两者计费不同；`model_version` 目前仅 `v1.0-20250506`。
- [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md) `model_version`：`v2.0`（默认，智能低模）/ `v1.0`（基础减面）。
- `face_limit`：v1.0 **必填**，三角面 500~2,000,000、四边面 500~150,000；v2.0 可不传（自适应），范围三角面 500~20,000、四边面 500~10,000。
- `quad`：默认 `false`；`false` 输出 GLB，`true` 输出 FBX（GLB 无法保留四边面）。
- `bake`：默认 `true`，v1.0 不支持。
- `part_names`：按部件处理，名称取自分割结果 GLB 的节点名（形如 `tripo_part_0`，编号可能不连续，需读取 GLB 获取），v1.0 不支持。

> **注意**：`face_limit` 在网格补全接口中不被支持，传入会被忽略；`part_names` 传入不存在的名称**不报错但照常计费**，务必先校验节点名。

### 格式转换

`input.format` 必填：`GLTF`（Web/Three.js/Babylon.js）、`USDZ`（Apple AR Quick Look）、`FBX`（Unreal/Unity/DCC）、`OBJ`（无动画）、`STL`、`3MF`（3D 打印）；也兼容传 `glb`，等价于 `GLTF`。

常用 `parameters`：`quad`、`force_symmetry`（仅 quad 生效）、`face_limit`（默认 `null` 不限面）、`flatten_bottom` + `flatten_bottom_threshold`（默认 0.01）、`texture_size`（默认 4096，建议 512~8192）、`texture_format`（默认 JPEG）、`pivot_to_center_bottom`、`scale_factor`（默认 1.0，须 > 0）、`bake`（默认 true）、`pack_uv`。

> **注意**：格式转换按「基础/高级」分档计费——`quad=true`、`face_limit` 非 null、`flatten_bottom=true`、阈值非 0.01、`texture_size` 非 4096、`texture_format` 非 JPEG、`pivot_to_center_bottom=true`、`scale_factor` 非 1.0 都会触发**高级转换计费**。另外 `scale_factor` 传 0 或负数不报错但结果不可保证。

### 绑骨与动画

[Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md) 返回推荐 `rig_type`，建议在 [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md) 前先调用。

- `rig_type`：`biped`（默认）、`quadruped`、`hexapod`、`octopod`、`avian`、`serpentine`、`aquatic`。
- `model_version`：`v1.0-20240301`（默认，仅双足人形，支持 90+ 预设动画）、`v2.5-20260210`（非人形动物）。
- `spec`：`tripo`（默认）/ `mixamo`，仅 `rig_type=biped` 生效。
- `out_format`：`glb`（默认）/ `fbx`，其他值返回 400；`parameters` 中传入未列出字段同样返回 400。
- 动画重定向：`animations`（数组，最多 5 个，**按动画个数计费**）与旧版 `animation`（单个）互斥；名称须带 `preset:` 前缀且区分大小写（如 `preset:walk`），非法名称在创建任务时返回 400 且不扣费。另有 `out_format`、`export_with_geometry`（默认 true）、`animate_in_place`（默认 false，true 时无位移）。

> **注意**：使用 `spec=mixamo` 绑骨的模型**不能**用于动画重定向；`bake_animation` 参数已废弃，传入不报错也不生效，新代码请勿使用。

## 典型工作流

```
文生/图生 3D ──┬─→ 贴图(Texture) ─→ 格式转换(ConvertFormat)
               ├─→ 网格分割(Segmentation) ─→ 网格补全(MeshCompletion)
               │                          └─→ 重拓扑(Retopology, part_names)
               └─→ 可绑骨检查(RigCheck) ─→ 自动绑骨(AutoRig, spec=tripo) ─→ 动画重定向(AnimationRetarget)

单图 ─→ 智能分割(SmartSegmentation) ─→ seg_task_id ─→ 补全 / 重拓扑
单图 ─→ ImageToSplat（独立分支，产物为 .splat）
```

## 限制与注意事项

- **地域**：仅华北2（北京），API Key 与业务空间需匹配该地域。
- **账号隔离**：引用其他账号创建的 `task_id` 一律返回 400；前序任务必须已 `SUCCEEDED`。
- **文件体积**：图片 ≤ 20MB；模型文件 ≤ 150MB。

## 来源文档

- [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-api-reference)
- [3D模型生成](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-generation-api-reference)
- [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-3d-generation-api-reference)
- [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-image-to-splat-api-reference)
- [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-post-processing-api-reference)
- [Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-texture-api-reference)
- [Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-smart-segmentation-api-reference)
- [Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-segmentation-api-reference)
- [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-retopology-api-reference)
- [Tripo-网格补全](../../raw/_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-mesh-completion-api-reference)
- [Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-convert-format-api-reference)
- [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-api-reference)
- [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-auto-rig-api-reference)
- [Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-rig-check-api-reference)
- [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-retarget-api-reference)


