# 3d generation

百炼平台的 3D 生成能力由 Tripo 系列模型提供，覆盖从文本/图片生成 3D 网格、Gaussian Splat 重建，到贴图、分割、补全、重拓扑、格式转换以及绑骨与动画的完整链路。所有接口共用同一个异步任务端点，通过 `model` 字段区分具体能力，采用"创建任务 → 轮询获取"的调用模式。

> **注意**：当前所有 Tripo 相关文档均标注**仅适用于华北2（北京）地域**，且必须使用该地域的 API Key。跨地域调用会失败。

## 支持的模型与功能

按用途分为三大类，详见 [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md)。

### 1. 3D 资产生成

| model | 功能 | 输入 |
| --- | --- | --- |
| `Tripo/Tripo-H3.1` | 高精度文生/图生 3D，最高 200 万面（对应官方 `v3.1-20260211`） | [prompt](../guides/prompt.md) / image / images |
| `Tripo/Tripo-P1.0` | 专业版文生/图生 3D，最高 2 万面，速度更快（对应官方 `P1-20260311`） | [prompt](../guides/prompt.md) / image / images |
| `Tripo/Tripo-ImageToSplat` | 单图生成 Gaussian Splat（`.splat`），用于实时渲染与真实感重建 | image |

文生/图生的三种输入互斥，详见 [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)；需要可编辑网格、贴图资产时用此接口，需要实时渲染场景时用 [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)。

### 2. 模型后处理

| model | 功能 | 输入来源 |
| --- | --- | --- |
| `Tripo/Tripo-Texture` | 为已有模型生成贴图，支持 PBR、最高 8K | task_id 或 model_url |
| `Tripo/Tripo-Segmentation` | 语义/几何网格分割，拆分为部件 | task_id 或 model_url |
| `Tripo/Tripo-SmartSegmentation` | 端到端智能分割（含自动建模） | image 或 GLB model_url |
| `Tripo/Tripo-MeshCompletion` | 补全分割后的部件缺失区域 | 仅分割任务 task_id |
| `Tripo/Tripo-Retopology` | 减面/重拓扑，输出三角面或四边面 | task_id 或 model_url |
| `Tripo/Tripo-ConvertFormat` | 转换为 GLTF/USDZ/FBX/OBJ/STL/3MF | 仅 task_id |

### 3. 动画

| model | 功能 |
| --- | --- |
| `Tripo/Tripo-RigCheck` | 判断模型是否可绑骨，返回推荐 `rig_type` |
| `Tripo/Tripo-AutoRig` | 自动骨骼绑定，支持双足/四足/六足/八足/鸟类/蛇形/水生 |
| `Tripo/Tripo-AnimationRetarget` | 将预设动画应用到已绑骨模型，单次最多 5 个 |

典型链路：**生成 → （可选）分割 → 补全/重拓扑 → 格式转换**；动画链路：**RigCheck → AutoRig → AnimationRetarget**。

## 使用方式

### 前置准备

1. 在[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)搜索 "Tripo"，开通模型并确认授权。
2. 获取北京地域 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。

### 统一端点与请求头

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation
```

`{WorkspaceId}` 替换为真实业务空间 ID。必需请求头：

- `Content-Type: application/json`
- `Authorization: Bearer $DASHSCOPE_API_KEY`
- `X-DashScope-Async: enable` —— **缺失会报错** `current user api does not support synchronous calls`，HTTP 仅支持异步。

### 请求体结构

```json
{
  "model": "Tripo/Tripo-H3.1",
  "input": { "prompt": "一只可爱的猫" },
  "parameters": { "texture_quality": "detailed", "pbr": true }
}
```

后处理/动画类接口的 `input` 通常二选一：

- `original_model_task_id`：前序任务的 `task_id`，系统自动取其输出模型。**前序任务必须已成功，且账号必须一致**，否则返回 400。
- `model_url`：模型文件公网 URL（部分接口如 ConvertFormat、MeshCompletion、AnimationRetarget 不支持）。

### 轮询结果

创建成功返回 `output.task_id` 与 `task_status`，状态枚举：`PENDING` / `RUNNING` / `SUCCEEDED` / `FAILED` / `CANCELED` / `UNKNOWN`。`task_id` 有效期 **24 小时**，请勿重复创建任务，轮询即可。失败时返回 `code` 与 `message`。

## 关键参数

### 生成质量（H3.1 / P1.0）

- `texture_quality`：`standard`（默认）/ `detailed` / `extreme`（8K）。
- `geometry_quality`：`standard`（≤150 万面）/ `ultra`（≤200 万面）。**仅 H3.1 生效**，P1.0 传入被忽略且不报错。
- `pbr`：默认 `true`，开启会强制启用贴图，返回 `pbr_model_url`。
- `texture`：默认 `true`。要生成无贴图模型需同时把 `texture` 和 `pbr` 设为 `false`，返回 `base_model_url`。
- `quad`：四边面网格，默认 `false`。**仅 H3.1 生效**；开启后输出强制 FBX，未设 `face_limit` 时默认 10,000 面。

### 输入约束

- 文生 `prompt`：多语言，最大 1024 字符（中英文均按 1 字符计）。
- 单图 `image`：JPEG/PNG，边长 [20, 6000] px（建议 >256），≤20MB。
- 多图 `images`：数组长度固定 4，顺序为**前、左、后、右**；前视角必填，有效图 2~4 张，缺省视角传 `{}`；元素含 `type`（jpeg/png）与 `file_token`（URL）。
- ImageToSplat 的 `image`：PNG/JPEG/WebP，≤20MB，建议 ≥256×256；可用 `model_seed` 复现结果。

### 分割

- 网格分割 `model_version`：`v1.0-20250506`（默认，几何拓扑）/ `v2.0-20260430`（Beta，语义+几何）。`segmentation_granularity`（simple/balanced/detailed）、`split_by_connectivity`、`ref_image` **仅 v2.0 生效**；v1.0 传 `ref_image` 返回 400；传入 `ref_image` 后 granularity 与 connectivity 失效。
- 智能分割 `granularity`：`coarse`（2~3 类）/ `medium`（默认，4~8）/ `fine`（9~52）；`hint` 辅助识别；`seg_type=model` 时必须传 16 元素的列主序 `transform` 矩阵，仅支持 GLB。

### 补全与重拓扑

- MeshCompletion `completion_mode`：`ai_completion`（默认，AI 扩散补全）/ `quick_cap`（快速封口），分别计费；`face_limit` 不支持，传入被忽略。
- Retopology `model_version`：`v2.0`（默认，智能低模）/ `v1.0`（基础减面）。`face_limit` 在 v1.0 必填；取值范围 v2.0 三角面 500~20,000、四边面 500~10,000，v1.0 三角面 500~2,000,000、四边面 500~150,000。`bake`、`part_names` **v1.0 不支持**。`quad=true` 输出 FBX，否则 GLB。

### 格式转换

`format` 必填：GLTF / USDZ / FBX / OBJ / STL / 3MF（`glb` 等价于 `GLTF`）。以下参数偏离默认值会按**高级转换计费**：`quad=true`、`face_limit` 非 null、`flatten_bottom=true`、`flatten_bottom_threshold≠0.01`、`texture_size≠4096`、`texture_format≠JPEG`、`pivot_to_center_bottom=true` 等。

### 绑骨与动画

- AutoRig `rig_type`：biped（默认）/ quadruped / hexapod / octopod / avian / serpentine / aquatic，建议取自 RigCheck 返回值。
- `model_version`：`v1.0-20240301`（默认，仅双足人形，支持 90+ 预设动画）/ `v2.5-20260210`（非人形动物）。
- `spec`：`tripo`（默认）/ `mixamo`，仅 biped 生效。
- AnimationRetarget `animations`：带 `preset:` 前缀、区分大小写，最多 5 个，**按动画个数计费**；非法名称创建时即返回 400 且不扣费。`animate_in_place=true` 原地播放，`export_with_geometry` 默认 `true`。

## 限制与注意事项

- **地域限制**：全部接口仅限华北2（北京），API Key 必须匹配。
- **文件大小**：图片 ≤20MB；模型文件 ≤150MB。
- **模型格式支持不一致**：Texture / Segmentation / Retopology 支持 GLB、GLTF、FBX、OBJ、STL；而 [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md) 与 RigCheck 仅支持 GLB、FBX、OBJ、STL（**不含 GLTF**）；SmartSegmentation 的 `model_url` 仅支持 GLB。
- **部件名获取**：`part_names` 取自分割结果 GLB 的节点名（形如 `tripo_part_0`），编号可能不连续，任务响应不单独返回部件名，需自行解析 GLB。传入不存在的名称**不报错但照常计费**。
- **账号一致性**：引用他人任务的 `task_id` 一律返回 400。
- **贴图引导**：Texture 接口中，若前序任务不是文生/图生 3D（如分割任务），必须传 `texture_prompt`，否则任务失败；`text`/`image`/`images` 互斥，`style_image` 只能与 `text` 搭配。

> **注意**：AnimationRetarget 的 `bake_animation` 参数**已废弃**，传入不报错也不生效，仅为向后兼容保留；`animation`（单数）为旧版参数，建议统一使用 `animations` 数组。

> **注意**：使用 `spec=mixamo` 绑骨的模型**不能**用于 [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md)，需要后续重定向时请使用默认的 `tripo` 规范。

> **注意**：Texture 接口的 `model_version` 需与源模型生成版本匹配——`v3.0-20250812`（默认）推荐用于 v3.0/v3.1 生成的模型，`v2.5-20250123` 推荐用于 v2.5 生成的模型，选错可能影响贴图效果。

## 来源文档

- [3D模型生成](../../raw/model-api-reference/3d-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/3d-generation)
- [3D模型生成](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-generation-api-reference)
- [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-api-reference)
- [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-post-processing-api-reference)
- [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-image-to-splat-api-reference)
- [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-3d-generation-api-reference)
- [Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-segmentation-api-reference)
- [Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-smart-segmentation-api-reference)
- [Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-texture-api-reference)
- [Tripo-网格补全](../../raw/_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-mesh-completion-api-reference)
- [Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-convert-format-api-reference)
- [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-retopology-api-reference)
- [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-api-reference)
- [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-auto-rig-api-reference)
- [Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-rig-check-api-reference)
- [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-retarget-api-reference)



