# 3d generation

百炼平台的 3D 生成能力由 Tripo 系列模型提供，覆盖从文本/图像生成 3D 网格、Gaussian Splat 重建，到贴图、分割、补全、重拓扑、格式转换以及绑骨与动画的完整链路。所有接口共用同一个异步任务端点，通过 `model` 字段区分具体能力，采用"创建任务 → 轮询获取"的调用模式。

## 前提条件

1. **开通服务**：在[阿里云百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)搜索 "Tripo"，在模型卡片中单击**立即开通**并确认授权。
2. **配置 API Key**：获取北京地域的 API Key 并配置到环境变量（如 `DASHSCOPE_API_KEY`）。

> **注意**：全部 Tripo 接口目前**仅适用于华北2（北京）地域**，必须使用该地域签发的 API Key，其他地域的 Key 无法调用。

## 支持的模型与功能

### 3D 模型生成

| model | 说明 |
| --- | --- |
| `Tripo/Tripo-H3.1` | 高精度生成，最高 200 万面，对应官方版本 `v3.1-20260211` |
| `Tripo/Tripo-P1.0` | 专业版，最高 2 万面，速度更快，对应官方版本 `P1-20260311` |
| `Tripo/Tripo-ImageToSplat` | 单图生成 `.splat` 文件（3D Gaussian Splatting），面向实时渲染与场景重建 |

[Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md) 支持三种互斥输入：`prompt`（文本）、`image`（单图）、`images`（多图）。需要网格、贴图或可编辑资产时用该接口；只需实时渲染表示时用 [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)。

### 模型后处理

| model | 功能 | 关键参数 |
| --- | --- | --- |
| `Tripo/Tripo-Texture` | 为已有模型生成贴图，支持 PBR 与 8K | `texture_quality`、`pbr`、`texture_prompt`、`model_version` |
| `Tripo/Tripo-Segmentation` | 语义/拓扑分割为部件 | `model_version`（v1.0 几何 / v2.0 语义 Beta）、`segmentation_granularity`、`ref_image` |
| `Tripo/Tripo-SmartSegmentation` | 端到端分割（含自动建模），输入图像或 GLB | `seg_type`、`granularity`、`hint`、`transform` |
| `Tripo/Tripo-MeshCompletion` | 补全分割后的部件 | `completion_mode`（`ai_completion` / `quick_cap`）、`part_names` |
| `Tripo/Tripo-Retopology` | 减面与重拓扑 | `model_version`（v2.0 智能低模 / v1.0 基础减面）、`face_limit`、`quad`、`bake` |
| `Tripo/Tripo-ConvertFormat` | 导出 GLTF/USDZ/FBX/OBJ/STL/3MF | `format`、`quad`、`face_limit`、`texture_size`、`texture_format`、`scale_factor` |

详见 [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md) 下的各子文档。

### 动画

| model | 功能 |
| --- | --- |
| `Tripo/Tripo-RigCheck` | 判断模型是否可绑骨，返回推荐 `rig_type` |
| `Tripo/Tripo-AutoRig` | 自动绑骨，支持 biped/quadruped/hexapod/octopod/avian/serpentine/aquatic |
| `Tripo/Tripo-AnimationRetarget` | 将预设动画应用到已绑骨模型，单次最多 5 个 |

推荐链路：[Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md) → [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md) → [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md)。

## 使用方式

### 统一端点与请求头

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation
```

`{WorkspaceId}` 替换为真实业务空间 ID。必需请求头：

- `Content-Type: application/json`
- `Authorization: Bearer $DASHSCOPE_API_KEY`
- `X-DashScope-Async: enable` —— HTTP 只支持异步，缺失会报 `current user api does not support synchronous calls`

### 步骤 1：创建任务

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

用 `task_id` 查询任务状态，枚举值为 `PENDING`、`RUNNING`、`SUCCEEDED`、`FAILED`、`CANCELED`、`UNKNOWN`。成功后从输出中取模型 URL（如 `pbr_model_url`、`base_model_url`）。失败时响应包含 `code` 与 `message`，配合 `request_id` 排查。

### 串联后处理任务

后处理接口通过 `input.original_model_task_id` 引用前序任务的产物，部分接口也支持 `input.model_url` 直接传入公网模型文件。典型链路：

```
文生/图生3D → 网格分割 → 网格补全 / 重拓扑（按 part_names）→ 格式转换
                    ↘ 贴图（part_names 需引用分割任务）
文生/图生3D → 可绑骨检查 → 自动绑骨 → 动画重定向
```

## 关键参数速查

**生成质量**

- `texture_quality`：`standard`（默认）/ `detailed` / `extreme`（8K，消耗更多积分）
- `geometry_quality`：`standard`（≤150 万面）/ `ultra`（≤200 万面），仅 H3.1 生效
- `pbr`：默认 `true`，开启会强制启用 `texture`；要无贴图模型须同时把 `pbr` 和 `texture` 设为 `false`
- `quad`：输出四边面，强制 FBX 格式，未设 `face_limit` 时默认 10,000 面
- `smart_low_poly`：手工建模风格低模，三角面 500~20,000 / 四边面 500~10,000

**输入约束**

- 文本 `prompt`：多语言，最长 1024 字符（中英文均按 1 字符计）
- 单图：JPEG/PNG，宽高 20~6000 px（建议 >256 px），≤20 MB
- 多图 `images`：数组长度固定 4，顺序为**前、左、后、右**；前视角必填，有效图 2~4 张，缺失视角传 `{}`
- Splat 输入：PNG/JPEG/WebP，≤20 MB，建议 ≥256×256
- 后处理模型文件：GLB/GLTF/FBX/OBJ/STL，≤150 MB（绑骨类接口不含 GLTF；智能分割仅接受 GLB）

**重拓扑面数范围**

| 版本 | 三角面 | 四边面 |
| --- | --- | --- |
| v2.0（默认） | 500~20,000 | 500~10,000 |
| v1.0 | 500~2,000,000 | 500~150,000 |

v1.0 下 `face_limit` 必填，且不支持 `bake` 与 `part_names`。

## 限制与注意事项

- **task_id 有效期 24 小时**，创建成功后请轮询获取，**不要重复创建任务**。
- **账号一致性**：引用其他账号创建的 `original_model_task_id` 会返回 400。
- **前序任务类型限制**：网格补全只接受网格分割任务（或智能分割返回的 `seg_task_id`）；动画重定向只接受自动绑骨任务；格式转换只支持 `original_model_task_id`，不支持 `model_url`。
- **`part_names` 取值**：来自分割结果 GLB 的节点名（形如 `tripo_part_0`），编号可能不连续，需读取 GLB 获取；传入不存在的名称不报错但照常计费。
- **参数被静默忽略的情况**：P1.0 传入 `geometry_quality`、`quad`、`smart_low_poly` 会被忽略且不报错；网格补全忽略 `face_limit`；`smart_low_poly` 与 `generate_parts` 同开时后者失效。
- **贴图引导必填场景**：贴图任务的前序任务不是文生/图生 3D 任务时（如分割任务），必须传 `texture_prompt`，否则任务失败。`text`/`image`/`images` 三者互斥，`style_image` 只能与 `text` 搭配。
- **分割版本差异**：`segmentation_granularity`、`split_by_connectivity`、`ref_image` 仅 v2.0 生效；v1.0 传 `ref_image` 返回 400；传入 `ref_image` 后前两个参数失效。
- **绑骨规范冲突**：`spec=mixamo` 绑骨的模型**不能**用于动画重定向。`model_version` 为 `v1.0-20240301` 仅适用双足人形，非人形动物需用 `v2.5-20260210`。
- **智能分割的 transform**：`seg_type=model` 时必须传 16 个浮点数的 4×4 列主序矩阵，缺失或个数不对返回 400。
- **计费敏感项**：格式转换中 `quad=true`、非默认 `face_limit`、`flatten_bottom`、非默认 `texture_size`/`texture_format`/`scale_factor`、`pivot_to_center_bottom` 等均按高级转换计费；动画重定向按动画个数计费。

> **注意**：`Tripo-动画重定向` 中的 `bake_animation` 已废弃，传入不报错也不生效，仅为向后兼容保留；`animation`（单个字符串）为旧版参数，新代码请统一使用 `animations` 数组。

> **注意**：贴图接口的 `model_version` 默认值为 `v3.0-20250812`，而当前生成模型 H3.1 对应官方版本 `v3.1-20260211`。文档说明默认贴图版本同时推荐用于这两个生成版本，若源模型来自 `v2.5-20250123`，需显式指定对应的贴图版本以获得更好效果。

> **注意**：格式转换的 `format` 支持兼容写法 `glb`（等价于 `GLTF`），但输出扩展名与命名以 `GLTF` 为准；开启 `quad` 时无论 `format` 传什么都会强制输出 FBX，因为 GLB 无法保留四边面。

## 来源文档

- [Tripo](../../raw/model-api-reference/3d-generation/tripo-api-reference.md)
- [3D模型生成](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-generation-api-reference.md)
- [Tripo-文生/图生3D模型](../../raw/_short/tripo-3d-generation-api-reference-a4c298b3ddebaa99.md)
- [Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)
- [Tripo-贴图](../../raw/_short/tripo-texture-api-reference-4bba6c052f4d945b.md)
- [模型后处理](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-post-processing-api-reference.md)
- [Tripo-网格分割](../../raw/_short/tripo-segmentation-api-reference-cec9c68cea8a90f7.md)
- [Tripo-智能分割](../../raw/_short/tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md)
- [Tripo-网格补全](../../raw/_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md)
- [动画](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference.md)
- [Tripo-重拓扑](../../raw/_short/tripo-retopology-api-reference-41eecbead5b85b83.md)
- [Tripo-格式转换](../../raw/_short/tripo-convert-format-api-reference-cd6936a75ce8dce3.md)
- [Tripo-可绑骨检查](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-rig-check-api-reference.md)
- [Tripo-自动绑骨](../../raw/model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md)
- [Tripo-动画重定向](../../raw/_short/tripo-animation-retarget-api-reference-63dd4c8b61a39d8b.md)


