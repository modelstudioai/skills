# 3d generation

百炼平台的 3D 生成能力由 Tripo 系列模型提供，覆盖从文本/图片生成 3D 网格、Gaussian Splat 重建，到贴图、分割、补全、重拓扑、格式转换以及绑骨与动画的完整链路。所有接口共用同一个异步任务端点，通过 `model` 字段区分具体能力，采用"创建任务 → 轮询获取"的调用模式。本文汇总各接口的模型标识、关键参数与依赖关系，便于开发者快速选型和串联工作流。

## 前提条件

1. **开通服务**：在[阿里云百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)搜索 "Tripo"，在模型卡片上单击**立即开通**并确认授权。
2. **配置 API Key**：获取 API Key 并写入环境变量（如 `DASHSCOPE_API_KEY`）。
3. **地域限制**：当前全部 Tripo 接口仅适用于**华北2（北京）**地域，必须使用该地域的 API Key。

> **注意**：虽然接口路径位于 `video-generation/3d-generation` 下，但它属于 3D 生成能力，与视频生成无关；请勿按视频生成的域名或鉴权方式调用。

## 支持的模型与功能

按用途分为三大类，详见 [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md) 目录页。

### 1. 3D 模型生成

| model | 功能 | 输入 | 输出 |
| --- | --- | --- | --- |
| `Tripo/Tripo-H3.1` | 高精度文生/图生 3D，最高 200 万面（对应官方 `v3.1-20260211`） | [prompt](../guides/prompt.md) / image / images | GLB（含 PBR），quad 时 FBX |
| `Tripo/Tripo-P1.0` | 专业版文生/图生 3D，最高 2 万面，速度更快（对应官方 `P1-20260311`） | [prompt](../guides/prompt.md) / image / images | GLB |
| `Tripo/Tripo-ImageToSplat` | 单图生成 3D Gaussian Splat | image | `.splat` |

- 文生/图生 3D 的三种输入互斥，详见 [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)。
- 需要实时渲染或真实感场景重建时用 Gaussian Splat；需要可编辑网格、贴图资产时用文生/图生 3D，参见 [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)。

### 2. 模型后处理

| model | 功能 | 输入来源 |
| --- | --- | --- |
| `Tripo/Tripo-Texture` | 为已有模型生成贴图，支持 PBR、最高 8K | task_id 或 model_url |
| `Tripo/Tripo-Segmentation` | 网格语义分割，拆分部件 | task_id 或 model_url |
| `Tripo/Tripo-SmartSegmentation` | 端到端智能分割（含自动建模） | image 或 GLB model_url |
| `Tripo/Tripo-MeshCompletion` | 补全分割后的部件缺失区域 | 仅分割任务 task_id |
| `Tripo/Tripo-Retopology` | 减面/重拓扑，输出三角面或四边面 | task_id 或 model_url |
| `Tripo/Tripo-ConvertFormat` | 转换为 GLTF/USDZ/FBX/OBJ/STL/3MF | 仅 task_id |

完整清单见 [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md)。

### 3. 动画

| model | 功能 | 输入来源 |
| --- | --- | --- |
| `Tripo/Tripo-RigCheck` | 判断模型是否可绑骨，返回推荐骨骼类型 | task_id 或 model_url |
| `Tripo/Tripo-AutoRig` | 自动骨骼绑定，支持多种骨骼类型 | task_id 或 model_url |
| `Tripo/Tripo-AnimationRetarget` | 将预设动画应用到已绑骨模型，单次最多 5 个 | 仅自动绑骨 task_id |

典型链路：**生成模型 → 可绑骨检查 → 自动绑骨 → 动画重定向**。

## 使用方式

### 统一端点与请求头

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation
```

将 `{WorkspaceId}` 替换为真实的业务空间 ID。必选请求头：

| Header | 值 | 说明 |
| --- | --- | --- |
| `Content-Type` | `application/json` | 固定 |
| `Authorization` | `Bearer sk-xxxx` | 百炼 API Key |
| `X-DashScope-Async` | `enable` | **必填**，HTTP 仅支持异步 |

> **注意**：缺少 `X-DashScope-Async: enable` 会报错 `current user api does not support synchronous calls`。

### 调用流程

1. **创建任务**：POST 请求体包含 `model`、`input`、可选 `parameters`，成功后返回 `output.task_id`（有效期 24 小时）。
2. **轮询获取**：用 `task_id` 查询状态，直到终态。**不要重复创建任务**。

任务状态枚举：`PENDING`、`RUNNING`、`SUCCEEDED`、`FAILED`、`CANCELED`、`UNKNOWN`。失败时响应含 `code` 与 `message`，成功时不返回这两个字段。

### 最小示例（文生 3D）

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation' \
  -H 'X-DashScope-Async: enable' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "Tripo/Tripo-H3.1",
    "input": { "prompt": "一只可爱的猫" }
  }'
```

## 关键参数

### 生成类

- **输入互斥**：`input.prompt`（≤1024 字符，多语言）、`input.image`（单图 URL）、`input.images`（多图数组）三者只能选一。
  - 单图：JPEG/PNG，宽高 [20, 6000] px（建议 >256），≤20MB。
  - 多图：数组长度固定 4，顺序为**前、左、后、右**；前视角必填，有效图 2~4 张，空视角传 `{}`；元素含 `type`（jpeg/png）与 `file_token`（URL）。
- `texture_quality`：`standard`（默认）/ `detailed` / `extreme`（8K）。
- `geometry_quality`：`standard`（默认，≤150 万面）/ `ultra`（≤200 万面）。**仅 H3.1 生效**，P1.0 传入被忽略且不报错。
- `pbr`（默认 `true`）：生成 PBR 材质（base_color/metallic/roughness/normal），返回 `pbr_model_url`；开启时强制启用贴图。
- `texture`（默认 `true`）：无贴图模型需同时把 `texture` 和 `pbr` 设为 `false`，返回 `base_model_url`。
- `quad`（默认 `false`）：输出四边面，**仅 H3.1 生效**；开启后强制 FBX，未设 `face_limit` 时默认 10000 面。
- Gaussian Splat 仅支持 `model_seed`（-2147483648~2147483647），相同种子+相同输入结果一致；源图支持 PNG/JPEG/WebP。

### 后处理类

- **输入二选一**：`original_model_task_id`（前序任务 ID）或 `model_url`（公网模型 URL）。多数后处理支持 GLB/GLTF/FBX/OBJ/STL，≤150MB。
- **贴图**（[Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md)）：`texture_quality`、`pbr`、`model_version`（`v3.0-20250812` 默认 / `v2.5-20250123`）、`texture_prompt`（`text`/`image`/`images` 互斥，`style_image` 仅配 `text`）。前序非文生/图生任务时必须传 `texture_prompt`。
- **网格分割**：`model_version`（`v1.0-20250506` 几何拓扑 / `v2.0-20260430` Beta 语义）；`segmentation_granularity`、`split_by_connectivity`、`ref_image` 仅 v2.0 生效，传 `ref_image` 后前两者失效。
- **智能分割**：`seg_type`（`image` / `model`）；`granularity`（coarse/medium/fine）、`hint`；`seg_type=model` 时必须传 16 元素列主序 `transform` 矩阵，且仅接受 GLB。
- **网格补全**：`completion_mode`（`ai_completion` 默认 / `quick_cap`）、`part_names`；`face_limit` 不支持会被忽略。
- **重拓扑**：`model_version`（`v2.0` 默认智能低模 / `v1.0` 基础减面）、`face_limit`（v1.0 必填）、`quad`、`bake`（v1.0 不支持）、`part_names`（v1.0 不支持）。
- **格式转换**：`format`（GLTF/USDZ/FBX/OBJ/STL/3MF，`glb` 等价 GLTF）；`quad`、`force_symmetry`、`face_limit`、`flatten_bottom`、`texture_size`（默认 4096）、`texture_format`（默认 JPEG）、`pivot_to_center_bottom` 等，偏离默认值多按高级转换计费。

### 动画类

- **自动绑骨**：`rig_type`（biped/quadruped/hexapod/octopod/avian/serpentine/aquatic）、`spec`（`tripo` 默认 / `mixamo`，仅 biped 生效）、`out_format`（glb/fbx）、`model_version`（`v1.0-20240301` 人形 / `v2.5-20260210` 非人形动物）。
- **动画重定向**：`animations`（数组，≤5，带 `preset:` 前缀，区分大小写）与旧版 `animation`（单个）互斥；`out_format`、`export_with_geometry`（默认 true）、`animate_in_place`（默认 false）。

## 任务依赖关系

部分接口对前序任务有强约束，串联时需注意：

- **网格补全**：`original_model_task_id` 必须是网格分割任务（或智能分割返回的 `seg_task_id`）。
- **格式转换**：只接受 `original_model_task_id`，不支持 `model_url`；用 `part_names` 时须为网格分割任务。
- **动画重定向**：只接受自动绑骨任务的 `task_id`，且该绑骨 `spec` 不能为 `mixamo`。
- **`part_names`**（补全/重拓扑/贴图/转换）：部件名取自分割结果 GLB 的节点名（形如 `tripo_part_0`），编号可能不连续，需读取 GLB 节点名获取；传入不存在的名称不报错但照常计费。

## 限制与注意事项

- **账号一致性**：引用他人账号创建的 `task_id` 一律返回 400 错误。
- **前序状态**：被引用的前序任务必须已 `SUCCEEDED`。
- **task_id 有效期 24 小时**，过期后无法查询，请及时保存产物 URL。
- **四边面与格式**：GLB 无法保留四边面，凡开启 `quad` 的接口输出都会强制切换为 FBX。
- **计费差异**：`extreme` 贴图、重拓扑不同版本、格式转换的高级选项、动画按个数计费等均影响积分消耗，选型时留意。

> **注意**：`geometry_quality` 的 `ultra` 等同于 Tripo 官方 API 的 `detailed`，而贴图参数 `texture_quality` 也有 `detailed` 取值，二者含义不同（前者控制几何面数，后者控制贴图保真度），请勿混淆。

> **注意**：动画重定向中的 `bake_animation` 已废弃，传入不报错也不生效、不计费，仅为向后兼容保留，新代码无需传入；单个动画请优先使用 `animations` 数组而非旧版 `animation` 字段。

> **注意**：网格分割 v2.0（`v2.0-20260430`）为 Beta 版本，`ref_image` 在 v1.0 下传入会直接返回 400 错误，升级算法版本前请确认参数兼容性。

## 来源文档

- [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-api-reference)
- [3D模型生成](../../raw/model-api-reference/3d-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/3d-generation)
- [3D模型生成](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-generation-api-reference)
- [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-3d-generation-api-reference)
- [Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-texture-api-reference)
- [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-image-to-splat-api-reference)
- [Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-smart-segmentation-api-reference)
- [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-post-processing-api-reference)
- [Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-segmentation-api-reference)
- [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-retopology-api-reference)
- [Tripo-网格补全](../../raw/_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-mesh-completion-api-reference)
- [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-api-reference)
- [Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-rig-check-api-reference)
- [Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-convert-format-api-reference)
- [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-auto-rig-api-reference)
- [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-retarget-api-reference)


