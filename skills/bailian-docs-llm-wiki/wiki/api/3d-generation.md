# 3d generation

百炼平台的 3D 生成能力由 Tripo 系列模型提供，覆盖从文本/图片生成 3D 网格、Gaussian Splat 重建，到贴图、分割、重拓扑、格式转换和骨骼动画的完整链路。所有接口共用同一个异步任务端点，通过 `model` 字段区分具体能力，采用"创建任务 → 轮询获取"两步式调用。

> **注意**：当前所有 Tripo 接口仅适用于**华北2（北京）**地域，且必须使用该地域的 API Key。其他地域的 Key 无法调用。

## 支持的模型与功能

按用途分为三大类，详见 [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md) 的能力索引。

### 3D 模型生成

| model 取值 | 功能 | 输入 |
| --- | --- | --- |
| `Tripo/Tripo-H3.1` | 高精度文生/图生 3D，最高 200 万面（对应官方 `v3.1-20260211`） | prompt / image / images |
| `Tripo/Tripo-P1.0` | 专业版文生/图生 3D，最高 2 万面，速度更快（对应官方 `P1-20260311`） | prompt / image / images |
| `Tripo/Tripo-ImageToSplat` | 单图生成 `.splat`（3D Gaussian Splatting） | image |

文生/图生的三种输入互斥，同时传入会报错；多图模式数组长度固定为 4，顺序为**前、左、后、右**，前视角必填，有效图片 2~4 张。参数细节见 [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)。

需要实时渲染或真实感场景重建时用 Gaussian Splat；需要网格、贴图或可编辑资产时用文生/图生 3D，参见 [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)。

### 模型后处理

| model 取值 | 功能 | 输入来源 |
| --- | --- | --- |
| `Tripo/Tripo-Texture` | 为已有模型生成贴图，支持 PBR 与 8K | task_id 或 model_url |
| `Tripo/Tripo-Segmentation` | 语义/几何网格分割，拆分为部件 | task_id 或 model_url |
| `Tripo/Tripo-SmartSegmentation` | 端到端智能分割（含自动建模） | image 或 GLB model_url |
| `Tripo/Tripo-MeshCompletion` | 补全分割后的部件、修复缺失区域 | 仅分割任务 task_id |
| `Tripo/Tripo-Retopology` | 减面/重拓扑，输出三角面或四边面 | task_id 或 model_url |
| `Tripo/Tripo-ConvertFormat` | 转换为 GLTF/USDZ/FBX/OBJ/STL/3MF | 仅 task_id |

完整列表见 [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md)。

### 动画

| model 取值 | 功能 |
| --- | --- |
| `Tripo/Tripo-RigCheck` | 判断模型是否可绑骨，返回推荐 `rig_type` |
| `Tripo/Tripo-AutoRig` | 自动骨骼绑定，支持 biped/quadruped/hexapod/octopod/avian/serpentine/aquatic |
| `Tripo/Tripo-AnimationRetarget` | 将预设动画应用到已绑骨模型，单次最多 5 个 |

典型链路：生成模型 → 可绑骨检查 → 自动绑骨 → 动画重定向。索引见 [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md)。

## 使用方式

### 前提条件

1. 在[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)搜索 "Tripo"，点击**立即开通**并确认授权。
2. 获取北京地域 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。

### 步骤 1：创建任务

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation
```

`{WorkspaceId}` 替换为真实业务空间 ID。必需请求头：

- `Content-Type: application/json`
- `Authorization: Bearer $DASHSCOPE_API_KEY`
- `X-DashScope-Async: enable` —— **缺失会报 "current user api does not [support](../guides/support.md) synchronous calls"**，HTTP 只支持异步。

示例（文生 3D）：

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

返回 `output.task_id` 与 `output.task_status`（初始为 `PENDING`）。

### 步骤 2：轮询结果

用 `task_id` 查询任务状态，枚举值：`PENDING` / `RUNNING` / `SUCCEEDED` / `FAILED` / `CANCELED` / `UNKNOWN`。

- `task_id` 有效期 **24 小时**。
- **不要重复创建任务**，创建一次后轮询即可。
- 失败时响应包含 `code` 与 `message`，配合 `request_id` 排查。

### 串联后处理任务

后处理接口通过 `input.original_model_task_id` 引用上游任务的产物，或直接传 `input.model_url`（部分接口不支持）：

- 上游任务必须已 `SUCCEEDED`。
- **必须同一账号**，跨账号引用返回 400。
- 使用 `part_names` 指定部件时，上游必须是网格分割任务（或智能分割返回的 `seg_task_id`）。部件名需从结果 GLB 的节点名读取（形如 `tripo_part_0`），编号可能不连续，接口不单独返回部件名列表。

## 关键参数

### 生成质量

- `texture_quality`：`standard`（默认）/ `detailed` / `extreme`（8K，消耗更多积分）。
- `geometry_quality`：`standard`（≤150 万面）/ `ultra`（≤200 万面）。**仅 H3.1 生效**，P1.0 传入被静默忽略。
- `pbr`（默认 `true`）：生成 base_color / metallic / roughness / normal 贴图，返回 `pbr_model_url`；开启时强制 `texture=true`。
- `texture`（默认 `true`）：要无贴图模型需同时将 `texture` 和 `pbr` 设为 `false`，返回 `base_model_url`。
- `quad`（默认 `false`）：输出四边面，**格式强制 FBX**，未设 `face_limit` 时默认 10,000 面。仅 H3.1 生效。
- `smart_low_poly`（默认 `false`）：手工建模风格低模，`face_limit` 范围三角面 500~20,000、四边面 500~10,000；与 `generate_parts` 同开时后者失效。仅 H3.1 生效。

### 分割

网格分割（[Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md)）：

- `model_version`：`v1.0-20250506`（默认，几何拓扑）/ `v2.0-20260430`（Beta，语义+几何）。
- `segmentation_granularity`：`simple` / `balanced`（默认）/ `detailed`，仅 v2.0 生效。
- `split_by_connectivity`（默认 `true`）、`ref_image`（颜色编码分割 mask）仅 v2.0 支持；v1.0 传 `ref_image` 返回 400。传 `ref_image` 后 granularity 与 connectivity 失效。

智能分割（[Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md)）：

- `seg_type`：`image`（PNG/JPEG/WebP）或 `model`（**仅 GLB**）。
- `granularity`：`coarse`（2~3 类）/ `medium`（默认，4~8 个）/ `fine`（9~52 个）。
- `hint`：辅助识别提示词，如"把杯身和杯盖分开"。
- `transform`：`seg_type=model` 时**必填**，16 个浮点数的 4×4 列主序矩阵，个数不对返回 400。

### 重拓扑与补全

[Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md)：

- `model_version`：`v2.0`（默认，智能低模）/ `v1.0`（基础减面），按版本分别计费。
- `face_limit`：**v1.0 必填**；v2.0 可省略由模型自适应。范围 v2.0 三角面 500~20,000 / 四边面 500~10,000；v1.0 三角面 500~2,000,000 / 四边面 500~150,000。
- `bake`（默认 `true`）、`part_names` 均**不支持 v1.0**。

[Tripo-网格补全](../../raw/_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md)：

- `completion_mode`：`ai_completion`（默认，AI 扩散补全）/ `quick_cap`（快速封口），分别计费。
- `model_version` 目前仅 `v1.0-20250506`，传其他值返回 400。
- `face_limit` 不支持，传入被忽略。

### 格式转换

[Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md) 的 `format` 可选 `GLTF`（兼容写法 `glb`）、`USDZ`、`FBX`、`OBJ`、`STL`、`3MF`。以下参数偏离默认值会按**高级转换**计费：`quad=true`、`face_limit` 非 null、`flatten_bottom=true`、`flatten_bottom_threshold≠0.01`、`texture_size≠4096`、`texture_format≠JPEG`、`pivot_to_center_bottom=true`、`scale_factor≠1.0`。

### 绑骨与动画

- [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md)：`rig_type` 默认 `biped`，建议先调 RigCheck 取推荐值；`model_version` 为 `v1.0-20240301`（人形，90+ 预设动画）或 `v2.5-20260210`（非人形动物）。`spec` 仅 biped 生效，`mixamo` 规范绑骨的模型**不能用于动画重定向**。传入未列出的 parameters 字段返回 400。
- [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md)：`animations` 数组最多 5 个，元素须带 `preset:` 前缀且区分大小写（如 `preset:walk`），非法名称创建时返回 400 且不扣费；**按动画个数计费**。`animate_in_place=true` 可原地播放不产生位移。

## 限制与注意事项

**输入文件限制**

- 图片：文生/图生 3D 支持 JPEG/PNG，边长 [20, 6000] px（建议 >256），≤20MB；Gaussian Splat 与智能分割额外支持 WebP。
- 模型 URL：多数后处理接口支持 GLB/GLTF/FBX/OBJ/STL，≤150MB。
- 所有 URL 必须公网可访问（HTTP/HTTPS）。

> **注意**：各接口对模型格式的支持并不一致——[Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md) 与自动绑骨仅列出 GLB/FBX/OBJ/STL（不含 GLTF），智能分割的 `model` 输入仅接受 GLB。接入前请按目标接口文档核对，不要假设格式通用。

**接口差异**

- 网格补全、格式转换、动画重定向**只接受 `original_model_task_id`**，不支持 `model_url`；其余后处理接口两者二选一。
- 贴图接口若上游不是文生/图生 3D 任务（如分割任务），**必须传 `texture_prompt`**，否则任务失败。`texture_prompt` 内 `text`/`image`/`images` 互斥，`style_image` 只能与 `text` 搭配。
- 贴图的 `model_version` 需匹配源模型生成版本：`v3.0-20250812`（默认，适配 v3.0/v3.1 模型）或 `v2.5-20250123`。

**静默忽略 vs 报错**

不同接口对无效参数的处理策略不统一，容易踩坑：

- P1.0 传 `geometry_quality` / `quad` / `smart_low_poly`：忽略，不报错。
- 网格补全传 `face_limit`：忽略。
- 重拓扑/补全传不存在的 `part_names`：**不报错但照常计费**。
- 自动绑骨传未定义字段、智能分割 transform 元素数不为 16、v1.0 分割传 `ref_image`：返回 400。

> **注意**：动画重定向的 `bake_animation` 已废弃，传入不报错也不生效、不计费，仅为向后兼容保留；单个动画的 `animation` 参数为旧版写法，新代码请统一使用 `animations` 数组。

**其他**

- `model_seed`（Gaussian Splat）取值 -2147483648~2147483647，相同种子+相同输入可复现完全一致的 `.splat`。
- 文生 3D 的 `prompt` 最大 1024 字符，中英文均按 1 字符计。
- `scale_factor` 传 0 或负数不报错但结果不可保证，务必自行校验 > 0。

## 来源文档

- [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md)
- [3D模型生成](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-generation-api-reference.md)
- [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)
- [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)
- [Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md)
- [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md)
- [Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md)
- [Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md)
- [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md)
- [Tripo-网格补全](../../raw/_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md)
- [Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md)
- [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md)
- [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md)
- [Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md)
- [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md)


