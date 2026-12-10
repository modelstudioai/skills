# 3d generation

百炼平台的 3D 生成能力由 Tripo 系列模型提供，覆盖从文本/图像生成 3D 网格模型、Gaussian Splat 重建，到贴图、分割、补全、重拓扑、格式转换等后处理，以及绑骨与动画重定向的完整链路。所有接口共用同一个异步任务端点，通过 `model` 字段区分能力，采用"创建任务 → 轮询获取"的调用模式。

> **注意**：3D 生成相关接口**仅适用于华北2（北京）地域**，且必须使用该地域的 API Key。调用前需在百炼控制台搜索 "Tripo" 并开通模型服务。

## 支持的模型与功能

所有能力共用端点：
`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation`
（`{WorkspaceId}` 替换为真实业务空间 ID）

| 分类 | `model` 取值 | 功能 |
| --- | --- | --- |
| 生成 | `Tripo/Tripo-H3.1` | 高精度文生/图生 3D，最高 200 万面（官方版本 `v3.1-20260211`） |
| 生成 | `Tripo/Tripo-P1.0` | 专业版，最高 2 万面，速度更快（官方版本 `P1-20260311`） |
| 生成 | `Tripo/Tripo-ImageToSplat` | 单图生成 `.splat`（3D Gaussian Splatting） |
| 后处理 | `Tripo/Tripo-Texture` | 为已有模型生成贴图，支持 PBR、最高 8K |
| 后处理 | `Tripo/Tripo-Segmentation` | 网格语义分割，拆分部件 |
| 后处理 | `Tripo/Tripo-SmartSegmentation` | 端到端智能分割（含自动建模），输入图像或 GLB |
| 后处理 | `Tripo/Tripo-MeshCompletion` | 分割部件补全 / 快速封口 |
| 后处理 | `Tripo/Tripo-Retopology` | 减面与重拓扑，三角面或四边面 |
| 后处理 | `Tripo/Tripo-ConvertFormat` | 转换为 GLTF/USDZ/FBX/OBJ/STL/3MF |
| 动画 | `Tripo/Tripo-RigCheck` | 可绑骨检查，返回推荐 `rig_type` |
| 动画 | `Tripo/Tripo-AutoRig` | 自动绑骨 |
| 动画 | `Tripo/Tripo-AnimationRetarget` | 预设动画重定向，单次最多 5 个 |

能力选型：需要网格、贴图或可编辑资产用 [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)；需要实时渲染或真实感场景重建用 [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)。

## 使用方式

### 1. 前置准备

1. 在百炼控制台开通 Tripo 模型并确认授权。
2. 获取北京地域 API Key，配置到环境变量 `DASHSCOPE_API_KEY`。
3. 后处理/动画类接口需先有产出 3D 模型的前序任务（或可公网访问的模型 URL）。

### 2. 请求头（所有接口一致）

| Header | 值 | 说明 |
| --- | --- | --- |
| `Content-Type` | `application/json` | 必选 |
| `Authorization` | `Bearer sk-xxxx` | 必选 |
| `X-DashScope-Async` | `enable` | **必选**，缺失报错 `current user api does not support synchronous calls` |

### 3. 创建任务示例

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

### 4. 轮询结果

用 `task_id` 轮询任务查询接口，状态枚举：`PENDING` / `RUNNING` / `SUCCEEDED` / `FAILED` / `CANCELED` / `UNKNOWN`。`task_id` 有效期 **24 小时**，**请勿重复创建任务**。失败时响应含 `code`、`message`；`request_id` 可用于问题排查。

### 5. 典型链路

- 资产生产：文生/图生 3D → 重拓扑（减面）→ 格式转换（USDZ/FBX 等）
- 部件编辑：网格分割 → 网格补全（`part_names` 指定部件）→ 贴图（传分割任务 `task_id` + `texture_prompt`）
- 动画：可绑骨检查 → 自动绑骨（`spec` 不为 `mixamo`）→ 动画重定向

## 关键参数

### 生成（H3.1 / P1.0）

- `input.prompt` / `input.image` / `input.images` **三者互斥**，同时传入报错。
  - `prompt`：多语言，最长 1024 字符。
  - `image`：JPEG/PNG，边长 [20, 6000] px（建议 >256），≤20MB。
  - `images`：数组长度固定 4，顺序为**前、左、后、右**；前视角必填，有效图 2~4 张，缺失视角传 `{}`；元素字段为 `type`（`jpeg`/`png`）与 `file_token`（公网 URL）。
- `parameters.texture_quality`：`standard`（默认）/ `detailed` / `extreme`（8K）。
- `parameters.geometry_quality`：`standard`（默认，≤150 万面）/ `ultra`（≤200 万面）。**仅 H3.1 支持**，P1.0 传入被静默忽略。
- `parameters.pbr`：默认 `true`，返回 `pbr_model_url`；为 `true` 时强制启用 `texture`。
- `parameters.texture`：默认 `true`；需无贴图模型时须同时置 `texture=false` 与 `pbr=false`，返回 `base_model_url`。
- `parameters.quad`：默认 `false`，**仅 H3.1 支持**；开启后输出强制 FBX，未设 `face_limit` 时默认 10,000 面。

### 后处理输入

- `original_model_task_id` 与 `model_url` 二选一（网格补全、格式转换、动画重定向仅支持 `original_model_task_id`）。
- `model_url` 支持 GLB/GLTF/FBX/OBJ/STL，≤150MB；绑骨类接口仅支持 GLB/FBX/OBJ/STL。
- 智能分割：`seg_type=image` 时传 `image`；`seg_type=model` 时传 `model_url`（仅 GLB）+ `parameters.transform`（16 个浮点数的 4×4 列主序矩阵，缺失或个数不为 16 返回 400）。
- 分割粒度：网格分割 v2.0 用 `segmentation_granularity`（`simple`/`balanced`/`detailed`）；智能分割用 `granularity`（`coarse` 2~3 类 / `medium` 4~8 部件 / `fine` 9~52 部件）。
- 重拓扑 `face_limit`：v2.0 三角面 500~20,000、四边面 500~10,000；v1.0 三角面 500~2,000,000、四边面 500~150,000（v1.0 必填）。
- 格式转换 `format`：`GLTF`（兼容写法 `glb`）/`USDZ`/`FBX`/`OBJ`/`STL`/`3MF`；`texture_size` 默认 4096，`texture_format` 默认 `JPEG`。
- 自动绑骨 `rig_type`：`biped`（默认）/`quadruped`/`hexapod`/`octopod`/`avian`/`serpentine`/`aquatic`；`spec` 仅 `biped` 生效（`tripo` 默认 / `mixamo`）；`model_version` 人形用 `v1.0-20240301`，非人形用 `v2.5-20260210`。
- 动画重定向 `animations`：最多 5 个，须带 `preset:` 前缀（如 `preset:walk`），区分大小写，**按动画个数计费**；`out_format` 默认 `glb`，`animate_in_place` 默认 `false`。

## 限制与注意事项

- **账号一致性**：引用其他账号创建的前序任务返回 400；前序任务必须已 `SUCCEEDED`。
- **部件名获取**：`part_names` 取自分割结果 GLB 的节点名（如 `tripo_part_0`），编号可能不连续，任务结果字段不单独返回部件名；传入不存在的名称**不报错但照常计费**。
- **贴图引导**：前序任务不是文生/图生 3D 任务（如分割任务）时，`texture_prompt` 必填，否则任务失败；`text`/`image`/`images` 互斥，`style_image` 仅可与 `text` 搭配。
- **计费敏感项**：格式转换中 `quad=true`、非 null 的 `face_limit`、`flatten_bottom=true`、非默认 `texture_size`/`texture_format`/`flatten_bottom_threshold` 均按高级转换计费；`extreme` 贴图、重拓扑 v2.0、`ai_completion` 与 `quick_cap` 积分不同。
- **静默忽略的参数**：P1.0 的 `geometry_quality`/`quad`、网格补全的 `face_limit`、`seg_type=image` 时的 `transform` 传入均被忽略而非报错；但自动绑骨 `parameters` 传入未列出字段会返回 400。
- **格式覆盖**：`quad=true` 会强制输出 FBX（GLB 无法保留四边面），重拓扑与格式转换均如此。

> **注意**：格式转换接口的 `input.format` 与 `parameters.quad` 存在冲突：`quad=true` 时输出被强制为 FBX，此时指定的 `USDZ`/`GLTF` 等目标格式不会生效。需要四边面时请直接以 FBX 为目标。

> **注意**：[Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md) 的 `model_version` 默认值为 `v3.0-20250812`，而生成接口 H3.1 对应官方版本 `v3.1-20260211`。文档说明该默认值同时推荐用于 v3.0 与 v3.1 生成的模型，无需为 H3.1 结果单独指定版本号；仅 v2.5 生成的模型需显式传 `v2.5-20250123`。

> **注意**：[Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md) 的 `segmentation_granularity`、`split_by_connectivity`、`ref_image` 仅在 `v2.0-20260430`（Beta）下生效；在默认 `v1.0-20250506` 下传 `ref_image` 会返回 400。此外传入 `ref_image` 后，粒度与连通域参数不再生效。

> **注意**：动画重定向中的 `animation`（单数）为旧版参数，与 `animations` 互斥，建议统一使用 `animations`；`bake_animation` 已废弃，传入不报错也不生效，无需传入。使用 `spec=mixamo` 绑骨的模型**不能**用于动画重定向。

> **注意**：各接口的 `model_version` 命名不统一：重拓扑使用短版本号 `v1.0`/`v2.0`，而分割、补全、贴图、绑骨使用带日期的版本号（如 `v1.0-20250506`）。网格补全目前仅接受 `v1.0-20250506`，传入其他值返回 400。

更多接口细节参见 [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md)、[Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md) 与 [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md)。

## 来源文档

- [3D模型生成](../../raw/model-api-reference/3d-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/3d-generation)
- [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-api-reference)
- [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-3d-generation-api-reference)
- [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-image-to-splat-api-reference)
- [3D模型生成](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-generation-api-reference)
- [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-post-processing-api-reference)
- [Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-texture-api-reference)
- [Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-segmentation-api-reference)
- [Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-smart-segmentation-api-reference)
- [Tripo-网格补全](../../raw/_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-mesh-completion-api-reference)
- [Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-convert-format-api-reference)
- [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-retopology-api-reference)
- [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-api-reference)
- [Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-rig-check-api-reference)
- [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-retarget-api-reference)
- [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-auto-rig-api-reference)


