# 3d generation

百炼平台的 3D 生成能力由 Tripo 系列模型提供，覆盖从文本/图片生成 3D 网格、Gaussian Splat 表示，到贴图、分割、补全、重拓扑、格式转换以及绑骨动画的完整链路。所有接口共用同一个异步任务端点，通过 `model` 字段区分具体能力，采用"创建任务 → 轮询获取"两步式调用。

## 前提条件与地域限制

1. **开通服务**：在[阿里云百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)搜索 "Tripo"，在模型卡片上单击**立即开通**并确认授权。
2. **配置 API Key**：获取华北2（北京）地域的 API Key，并配置到环境变量 `DASHSCOPE_API_KEY`。

> **注意**：全部 Tripo 接口目前**仅支持华北2（北京）地域**，必须使用该地域的 API Key 与业务空间 ID（WorkspaceId），跨地域调用会失败。详见 [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)。

## 支持的模型与功能

### 模型生成

| model 取值 | 功能 | 说明 |
| --- | --- | --- |
| `Tripo/Tripo-H3.1` | 高精度文生/单图生/多图生 3D | 最高 200 万面，对应官方 `v3.1-20260211` |
| `Tripo/Tripo-P1.0` | 专业版文生/图生 3D | 最高 2 万面，速度更快，对应官方 `P1-20260311` |
| `Tripo/Tripo-ImageToSplat` | 单图生成 Gaussian Splat | 输出 `.splat`，用于实时渲染与场景重建 |

需要网格、贴图或可编辑资产时用文生/图生 3D；需要实时渲染或真实感重建时用 [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)，两者产物形态不同，不可互换。

### 模型后处理

| model 取值 | 功能 |
| --- | --- |
| `Tripo/Tripo-Texture` | 为已有模型生成贴图，支持 PBR 与最高 8K |
| `Tripo/Tripo-Segmentation` | 网格语义分割，拆分部件 |
| `Tripo/Tripo-SmartSegmentation` | 端到端智能分割（含自动建模） |
| `Tripo/Tripo-MeshCompletion` | 分割部件补全 / 开放边界封口 |
| `Tripo/Tripo-Retopology` | 减面与重拓扑，三角面或四边面 |
| `Tripo/Tripo-ConvertFormat` | 转换为 GLTF/USDZ/FBX/OBJ/STL/3MF |

### 动画

| model 取值 | 功能 |
| --- | --- |
| `Tripo/Tripo-RigCheck` | 判断模型是否可绑骨，返回推荐骨骼类型 |
| `Tripo/Tripo-AutoRig` | 自动骨骼绑定 |
| `Tripo/Tripo-AnimationRetarget` | 将预设动画应用到已绑骨模型，单次最多 5 个 |

## 使用方式

### 统一端点

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation
```

将 `{WorkspaceId}` 替换为真实业务空间 ID。

### 必需请求头

| Header | 值 |
| --- | --- |
| `Content-Type` | `application/json` |
| `Authorization` | `Bearer sk-xxxx` |
| `X-DashScope-Async` | `enable`（**必填**） |

缺少 `X-DashScope-Async` 会报错 `current user api does not support synchronous calls`——HTTP 只支持异步。

### 调用示例（文生 3D）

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

创建成功返回 `output.task_id` 与 `task_status: PENDING`，随后用 `task_id` 轮询查询结果。

### 任务状态

`PENDING`（排队）、`RUNNING`（处理中）、`SUCCEEDED`、`FAILED`、`CANCELED`、`UNKNOWN`（不存在或未知）。失败时返回 `code` 与 `message`，`request_id` 可用于问题溯源。

### 后处理任务的输入方式

多数后处理/动画接口支持两种输入，二选一：

- `original_model_task_id`：前序任务的 `task_id`，系统自动取其输出模型；
- `model_url`：模型文件的公网 URL。

例外情况：
- **格式转换**、**网格补全**、**动画重定向**只接受 `original_model_task_id`，且对前序任务类型有约束（补全需网格分割任务或其 `seg_task_id`；重定向需自动绑骨任务）。
- **智能分割**用 `seg_type` 指定 `image` 或 `model`，模型输入仅支持 GLB，且必须传 `parameters.transform`（16 个浮点数的 4×4 列主序矩阵）。

## 关键参数

### 生成类

- `input.prompt` / `input.image` / `input.images` **三者互斥**。`prompt` 最长 1024 字符（中英文均按 1 字符计）；`images` 数组长度固定为 4，顺序为**前、左、后、右**，前视角必填，有效图片 2~4 张，缺省视角传 `{}`。
- `texture_quality`：`standard`（默认）/ `detailed` / `extreme`（8K）。
- `geometry_quality`：`standard`（≤150 万面）/ `ultra`（≤200 万面），**仅 H3.1 生效**，P1.0 传入被忽略且不报错。
- `pbr`（默认 `true`）：生成 base_color / metallic / roughness / normal 贴图，返回 `pbr_model_url`；设为 `true` 会强制 `texture=true`。要无贴图模型须同时把 `texture` 和 `pbr` 设为 `false`，返回 `base_model_url`。
- `quad`（默认 `false`，仅 H3.1）：输出四边面，**格式强制 FBX**，未设 `face_limit` 时默认 10,000 面。
- Gaussian Splat 仅支持 `model_seed`（-2147483648~2147483647），相同种子 + 相同输入结果完全一致。

### 贴图

`texture_quality`、`pbr`、`model_version`（`v3.0-20250812` 默认 / `v2.5-20250123`）、`texture_prompt`（`text` / `image` / `images` 互斥，`style_image` 只能与 `text` 搭配）、`part_names`。

> **注意**：贴图的 `model_version` 默认值为 `v3.0-20250812`，但文档说明它同样推荐用于 `v3.1-20260211` 生成的模型；即版本号与生成模型版本并非一一对应，请按源模型的生成版本选择，不要按字面匹配。参见 [Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md)。

### 分割

- **网格分割**：`model_version` = `v1.0-20250506`（默认，几何拓扑）/ `v2.0-20260430`（Beta，语义+几何）。`segmentation_granularity`（`simple`/`balanced`/`detailed`）、`split_by_connectivity`（默认 `true`）、`ref_image`（颜色编码分割 mask）**仅 v2.0 生效**；v1.0 传 `ref_image` 返回 400。传入 `ref_image` 后粒度与连通域参数失效。
- **智能分割**：`granularity` = `coarse`（2~3 类）/ `medium`（默认，4~8 个）/ `fine`（9~52 个），可用 `hint` 提示词辅助识别。

> **注意**：网格分割与智能分割的粒度参数名和枚举值不同（`segmentation_granularity`: simple/balanced/detailed vs `granularity`: coarse/medium/fine），迁移代码时不能直接复用。

### 重拓扑

`model_version` = `v2.0`（默认，智能低模）/ `v1.0`（基础减面）；`face_limit` 在 v1.0 下**必填**，v2.0 可自适应。取值范围：v2.0 三角面 500~20,000、四边面 500~10,000；v1.0 三角面 500~2,000,000、四边面 500~150,000。`quad=true` 输出 FBX，否则 GLB。`bake`（默认 `true`）与 `part_names` **v1.0 不支持**。

### 格式转换

`format` 必填（`GLTF`/`USDZ`/`FBX`/`OBJ`/`STL`/`3MF`，`glb` 等价于 `GLTF`）。可选 `quad`、`force_symmetry`、`face_limit`、`flatten_bottom`(+`_threshold`)、`texture_size`（默认 4096）、`texture_format`（默认 JPEG）、`pivot_to_center_bottom` 等。**偏离默认值的多数选项按"高级转换"计费**，详见 [Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md)。

### 绑骨与动画

- `rig_type`：`biped`（默认）/ `quadruped` / `hexapod` / `octopod` / `avian` / `serpentine` / `aquatic`。建议先调 [Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md) 取推荐值。
- `model_version`：`v1.0-20240301`（默认，仅双足人形，支持 90+ 预设动画）/ `v2.5-20260210`（非人形动物）。
- `spec`：`tripo`（默认）/ `mixamo`，仅 `biped` 生效。
- 动画重定向：`animations`（数组，最多 5 个，元素须带 `preset:` 前缀且区分大小写，如 `preset:walk`）与旧版 `animation`（单个）互斥；`out_format` = `glb`/`fbx`；`animate_in_place`（默认 `false`）、`export_with_geometry`（默认 `true`）。

> **注意**：使用 `spec=mixamo` 绑骨的模型**不能**用于动画重定向；若后续需要重定向，绑骨时必须保留默认 `tripo` 规范。另外 `bake_animation` 已废弃，传入不报错也不生效，无需再传。

## 限制与注意事项

**输入文件限制**

| 类型 | 格式 | 大小 | 分辨率 |
| --- | --- | --- | --- |
| 文生/图生 3D 图片 | JPEG、PNG | ≤20MB | 宽高 [20, 6000] px，建议 >256 px |
| Gaussian Splat 图片 | PNG、JPEG、WebP | ≤20MB | 建议 ≥256×256 |
| 智能分割图片 | PNG、JPEG、WebP | ≤20MB | 不限 |
| 后处理模型（贴图/分割/重拓扑/格式转换） | GLB、GLTF、FBX、OBJ、STL | ≤150MB | — |
| 绑骨/可绑骨检查模型 | GLB、FBX、OBJ、STL（**不含 GLTF**） | ≤150MB | — |
| 智能分割模型输入 | 仅 GLB | ≤150MB | — |

**任务与账号约束**

- `task_id` 查询有效期 **24 小时**；创建成功后请轮询，**不要重复创建任务**。
- 引用前序任务时，前序任务必须已 `SUCCEEDED`，且**调用账号须与前序任务账号一致**，跨账号引用返回 400。
- `part_names` 中的部件名取自分割结果 GLB 的节点名（形如 `tripo_part_0`），编号可能不连续，任务响应不单独返回部件名，需自行读取 GLB 节点。**传入不存在的名称不报错但照常计费**。
- 贴图任务的前序任务若不是文生/图生 3D（例如分割任务），必须传 `texture_prompt`，否则任务失败。
- 自动绑骨的 `parameters` 传入未列出字段会返回 400；网格补全忽略 `face_limit`。

**计费提示**

`extreme` 贴图、重拓扑 v1.0/v2.0、补全 `ai_completion`/`quick_cap`、格式转换的高级选项均按不同积分档位计费；动画重定向**按动画个数计费**，非法动画名在创建阶段返回 400 且不扣费。

## 来源文档

- [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-api-reference)
- [3D模型生成](../../raw/model-api-reference/3d-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/3d-generation)
- [3D模型生成](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-generation-api-reference)
- [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-post-processing-api-reference)
- [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-3d-generation-api-reference)
- [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-image-to-splat-api-reference)
- [Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-texture-api-reference)
- [Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-smart-segmentation-api-reference)
- [Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-segmentation-api-reference)
- [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-retopology-api-reference)
- [Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-convert-format-api-reference)
- [Tripo-网格补全](../../raw/_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-mesh-completion-api-reference)
- [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-api-reference)
- [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-auto-rig-api-reference)
- [Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-rig-check-api-reference)
- [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-retarget-api-reference)



