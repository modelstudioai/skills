# 3d generation

百炼平台的 3D 生成能力由 Tripo 系列模型提供，覆盖从文本/图片生成 3D 网格、Gaussian Splat 表示，到贴图、分割、补全、重拓扑、格式转换以及绑骨与动画的完整链路。所有接口共用同一个异步任务端点，通过 `model` 字段区分具体能力，采用"创建任务 → 轮询获取"的调用模式。

## 支持的模型与功能

### 3D 资产生成

| model | 功能 | 输入 |
| --- | --- | --- |
| `Tripo/Tripo-H3.1` | 高精度文生/图生 3D，最高 200 万面（对应官方 `v3.1-20260211`） | prompt / image / images |
| `Tripo/Tripo-P1.0` | 专业版文生/图生 3D，最高 2 万面，速度更快（对应官方 `P1-20260311`） | prompt / image / images |
| `Tripo/Tripo-ImageToSplat` | 单图生成 `.splat`（Gaussian Splatting），面向实时渲染与真实感重建 | image |

详见 [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md) 与 [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)。需要网格、贴图或可编辑资产时用前者；只需实时渲染场景时用后者。

### 模型后处理

| model | 功能 | 关键参数 |
| --- | --- | --- |
| `Tripo/Tripo-Texture` | 为已有模型生成贴图，支持 PBR、最高 8K | `texture_quality`、`pbr`、`texture_prompt`、`model_version` |
| `Tripo/Tripo-Segmentation` | 对已有模型做语义/拓扑分割 | `model_version`（v1.0 几何拓扑 / v2.0 Beta 语义）、`segmentation_granularity`、`ref_image` |
| `Tripo/Tripo-SmartSegmentation` | 端到端分割（含自动建模），输入图像或 GLB | `seg_type`、`granularity`、`hint`、`transform` |
| `Tripo/Tripo-MeshCompletion` | 补全分割后的部件缺失区域 | `completion_mode`（`ai_completion` / `quick_cap`）、`part_names` |
| `Tripo/Tripo-Retopology` | 减面/重拓扑，输出三角面或四边面 | `model_version`（v2.0 智能低模 / v1.0 基础减面）、`face_limit`、`quad`、`bake` |
| `Tripo/Tripo-ConvertFormat` | 导出 GLTF/USDZ/FBX/OBJ/STL/3MF | `format`、`quad`、`face_limit`、`texture_size`、`texture_format` 等 |

参考 [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md)、[Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md)、[Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md)、[Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md)。

### 动画

| model | 功能 | 说明 |
| --- | --- | --- |
| `Tripo/Tripo-RigCheck` | 判断模型是否可绑骨并返回推荐 `rig_type` | 建议在绑骨前调用 |
| `Tripo/Tripo-AutoRig` | 自动骨骼绑定 | `rig_type`、`spec`、`model_version`、`out_format` |
| `Tripo/Tripo-AnimationRetarget` | 将预设动画应用到已绑骨模型 | `animations`（最多 5 个，按个数计费）、`out_format`、`animate_in_place` |

参考 [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md)、[Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md)、[Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md)。

## 使用方式

### 前置准备

1. 在百炼控制台（华北2·北京）搜索 **Tripo**，点击「立即开通」并确认授权。
2. 获取**北京地域**的 API Key，并配置到环境变量 `DASHSCOPE_API_KEY`。

> **注意**：全部 Tripo 接口目前仅适用于华北2（北京）地域，必须使用该地域的 API Key，其他地域的 Key 无法调用。

### 统一端点与请求头

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation
```

`{WorkspaceId}` 替换为真实业务空间 ID。必需请求头：

- `Content-Type: application/json`
- `Authorization: Bearer $DASHSCOPE_API_KEY`
- `X-DashScope-Async: enable` —— HTTP 仅支持异步，缺失会报 `current user api does not support synchronous calls`

### 调用流程

1. **创建任务**：提交 `model` + `input` + `parameters`，返回 `task_id`（有效期 24 小时）。请勿重复创建，直接轮询。
2. **轮询结果**：用 `task_id` 查询，`task_status` 枚举为 `PENDING` / `RUNNING` / `SUCCEEDED` / `FAILED` / `CANCELED` / `UNKNOWN`。失败时返回 `code` 与 `message`。

示例（文生 3D）：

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

### 任务串联

后处理与动画类接口通过 `original_model_task_id` 引用前序任务的产物，部分接口也支持 `model_url` 直传公网模型文件：

- **通用后处理**（贴图、网格分割、重拓扑、格式转换、可绑骨检查、自动绑骨）：`original_model_task_id` 或 `model_url` 二选一（格式转换仅支持 task_id）。
- **网格补全**：只接受网格分割任务的 `task_id`，或智能分割返回的 `seg_task_id`。
- **动画重定向**：只接受自动绑骨任务的 `task_id`。
- **部件级操作**（`part_names`）：必须引用网格分割任务的 `task_id`；部件名需从结果 GLB 的节点名读取（形如 `tripo_part_0`，编号可能不连续）。

典型链路：文生/图生 3D → 网格分割 → 网格补全 / 重拓扑 → 格式转换；或 文生/图生 3D → 可绑骨检查 → 自动绑骨 → 动画重定向。

## 关键参数速查

**生成类**

- `input.prompt` / `image` / `images` 三者互斥。prompt 最长 1024 字符（中英文均按 1 字符计）。
- `images` 数组长度固定为 4，顺序为**前、左、后、右**；前视角必填，有效图片 2~4 张，缺省视角传 `{}`。元素字段为 `type`（`jpeg`/`png`）与 `file_token`（公网 URL）。
- `texture_quality`：`standard`（默认）/ `detailed` / `extreme`（8K）。
- `geometry_quality`：`standard`（≤150 万面）/ `ultra`（≤200 万面），仅 H3.1 生效。
- `pbr` 默认 `true`，开启会强制 `texture=true`，结果含 `pbr_model_url`；要无贴图模型须同时把 `pbr` 和 `texture` 设为 `false`，结果含 `base_model_url`。
- `quad=true` 时输出强制 FBX，未设 `face_limit` 时默认 10,000 面。
- ImageToSplat 仅支持 `model_seed`（-2147483648~2147483647），相同种子+相同输入可复现结果。

**后处理类**

- 重拓扑 `face_limit`：v2.0 三角面 500~20,000、四边面 500~10,000；v1.0 三角面 500~2,000,000、四边面 500~150,000，且 v1.0 下 `face_limit` 必填。v1.0 不支持 `bake` 与 `part_names`。
- 网格分割 v2.0（Beta）才支持 `segmentation_granularity`、`split_by_connectivity`、`ref_image`；传入 `ref_image` 后前两者失效，v1.0 传 `ref_image` 返回 400。
- 智能分割 `seg_type=model` 时必须传 `parameters.transform`（16 个浮点数的 4×4 列主序矩阵），否则 400。
- 格式转换中 `quad`、非 null 的 `face_limit`、`flatten_bottom`、非默认 `texture_size`/`texture_format` 等均按**高级转换**计费。

**动画类**

- `rig_type`：`biped`（默认）/ `quadruped` / `hexapod` / `octopod` / `avian` / `serpentine` / `aquatic`。
- `model_version`：`v1.0-20240301` 仅用于双足人形（支持 90+ 预设动画）；`v2.5-20260210` 用于非人形动物。
- `spec=mixamo` 绑骨的模型**不能**用于动画重定向。
- 动画名须带 `preset:` 前缀且区分大小写（如 `preset:walk`），非法名称在创建任务时返回 400 且不扣费。

## 限制与注意事项

**输入文件限制**

- 生成类图片：文生/图生 3D 支持 JPEG/PNG，宽高 20~6000 px（建议 >256 px），≤20MB；ImageToSplat 支持 PNG/JPEG/WebP，≤20MB，建议 ≥256×256；智能分割图像支持 PNG/JPEG/WebP，≤20MB，不限分辨率。
- 模型文件：多数接口支持 GLB/GLTF/FBX/OBJ/STL，≤150MB；**可绑骨检查与自动绑骨仅支持 GLB/FBX/OBJ/STL**（不含 GLTF）；**智能分割的 `model_url` 仅支持 GLB**，非 GLB 返回 400。
- 所有 URL 必须公网可访问（HTTP/HTTPS）。

**账号与任务约束**

- 引用他人账号创建的 `task_id` 一律返回 400。
- 前序任务必须已 `SUCCEEDED`。
- `task_id` 查询有效期 24 小时，过期需重新创建任务。

**易踩坑点**

- 贴图接口：当前序任务不是文生/图生 3D 任务（如网格分割）时，必须传 `texture_prompt`，否则任务失败。`texture_prompt` 内 `text`/`image`/`images` 互斥，`style_image` 只能与 `text` 搭配。
- `part_names` 传入不存在的部件名**不报错但照常计费**。
- 网格补全忽略 `face_limit`；P1.0 忽略 `geometry_quality` 与 `quad`（不报错）。
- 自动绑骨的 `parameters` 传入未列出字段会返回 400。

> **注意**：贴图的 `model_version` 默认值为 `v3.0-20250812`，文档同时推荐将其用于 `v3.1-20260211` 生成的模型；而生成接口当前仅提供 `Tripo-H3.1`（v3.1）与 `Tripo-P1.0`（P1）两个版本，文档中提到的 `v2.5-20250123` 源模型已无对应的生成入口。对 P1.0 产出的模型做贴图时应如何选择 `model_version`，原始文档未明确说明，建议实测验证。

> **注意**：动画重定向的 `animation`（单个字符串）为旧版参数，与 `animations` 互斥，新代码请统一使用 `animations` 数组；`bake_animation` 已废弃，传入不生效也不计费，无需保留。

> **注意**：格式转换的 `format` 兼容小写 `glb`（等价于 `GLTF`），但其余取值文档均以大写列出；不同接口对大小写的容忍度不一致（如动画名严格区分大小写），建议按文档原样传值。

## 来源文档

- [3D模型生成](../../raw/model-api-reference/3d-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/3d-generation)
- [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-api-reference)
- [3D模型生成](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-generation-api-reference)
- [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-image-to-splat-api-reference)
- [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-3d-generation-api-reference)
- [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-post-processing-api-reference)
- [Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-texture-api-reference)
- [Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-smart-segmentation-api-reference)
- [Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-segmentation-api-reference)
- [Tripo-网格补全](../../raw/_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-mesh-completion-api-reference)
- [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-api-reference)
- [Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-convert-format-api-reference)
- [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-retopology-api-reference)
- [Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-rig-check-api-reference)
- [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-retarget-api-reference)
- [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-auto-rig-api-reference)


