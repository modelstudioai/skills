# get started with models model list 3d generation

百炼平台的 3D 模型生成能力由 Tripo 提供推理服务，覆盖从文本/图片生成 3D 资产、贴图与网格后处理，到骨骼绑定与动画重定向的完整生产链路。当前共上线 12 个模型，全部部署在华北2（北京）地域，按积分计费（**1 积分 = 0.07 元**）。本页汇总各模型的定位、价格与限流约束，便于开发者选型和容量规划。

## 模型总览

完整清单见 [3D模型生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation.md)，按用途可分为四类：

| 类别 | 模型 | 用途 |
| --- | --- | --- |
| 3D 生成 | `Tripo/Tripo-H3.1` | 高精度生成，最高 200 万面多边形 |
| 3D 生成 | `Tripo/Tripo-P1.0` | 实时应用向，约 2 秒产出干净拓扑网格 |
| 3D 生成 | `Tripo/Tripo-ImageToSplat` | 单图生成 3D Gaussian Splat（`.splat`） |
| 后处理 | `Tripo/Tripo-Texture` | 为白模生成 PBR 材质贴图（2K/4K/8K） |
| 后处理 | `Tripo/Tripo-Segmentation` | 自动部件分割，三档精度 |
| 后处理 | `Tripo/Tripo-SmartSegmentation` | 语义可控分割，支持图片或模型输入 |
| 后处理 | `Tripo/Tripo-MeshCompletion` | 拆分部件补齐 / 快速封口 |
| 后处理 | `Tripo/Tripo-Retopology` | 高模减面，支持四边面，v1.0/v2.0 |
| 后处理 | `Tripo/Tripo-ConvertFormat` | 主流 3D 格式互转 |
| 动画 | `Tripo/Tripo-RigCheck` | 检测是否可绑骨并判断骨骼类型 |
| 动画 | `Tripo/Tripo-AutoRig` | 基于 UniRig 自动绑骨与蒙皮 |
| 动画 | `Tripo/Tripo-AnimationRetarget` | 100 套预制动画重定向 |

### 生成模型选型

- **H3.1**：参数规模 200 亿级，支持十亿体素级三维分辨率，对参考图的还原度与对齐度更高，适合角色形体、面部细节、几何文字等复杂结构，以及 3D 打印等高精度场景。详见 [Tripo/Tripo-H3.1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-h3-1.md)。
- **P1.0**：面向游戏、Web3D 与 UGC 管线，强调"开箱即用"的引擎可用网格与生成速度。详见 [Tripo/Tripo-P1.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-p1-0.md)。
- **ImageToSplat**：输出不是三角网格而是高斯泼溅表示，适用于真实感场景重建与实时渲染，需用支持 Gaussian Splat 的查看器/渲染器加载。

> **注意**：H3.1 定位"高精度"，但基础项单价（文生 3D 10 积分、图生 3D 20 积分）低于 P1.0（30 / 40 积分）。两者差异体现在附加项：H3.1 独有高精度几何（Ultra）、四边面网格、智能低模、分部件生成等选项，开启后总价可能高于 P1.0。不要仅凭基础价推断质量档位。

## 关键参数与计费

### 生成模型（基础项 + 附加项）

基础项每次调用只计其中一项；附加项按需开启，在基础项之上累加。

| 计费项 | H3.1（积分/次） | P1.0（积分/次） |
| --- | --- | --- |
| 文生 3D（不含贴图） | 10 | 30 |
| 单图生 3D（不含贴图） | 20 | 40 |
| 多图生 3D（不含贴图） | 20 | 40 |
| 标准贴图 2K | 10 | 10 |
| 高清贴图 4K | 20 | 20 |
| 超清贴图 8K | 30 | 30 |
| 高精度几何 Ultra | 20 | — |
| 四边面网格 | 5 | — |
| 智能低模 | 10 | — |
| 分部件生成 | 20 | — |

### 后处理与动画模型

| 模型 | 计费项 | 积分 | 单位 |
| --- | --- | --- | --- |
| ImageToSplat | 图片生成 Gaussian Splat | 30 | 每次 |
| Texture | 2K / 4K / 8K 贴图 | 10 / 20 / 30 | 每次 |
| Segmentation | 网格分割 | 40 | 每次 |
| SmartSegmentation | 图片输入 / 模型输入 | 85 / 55 | 每次 |
| MeshCompletion | AI 补全 / 快速封口 | 50 / 30 | 每次 |
| Retopology | v1.0 基础 / v2.0 智能 | 10 / 30 | 每次 |
| ConvertFormat | 基础转换 / 高级转换 | 5 / 10 | 每次 |
| RigCheck | 可绑骨检查 | 0 | 每次 |
| AutoRig | 绑骨 | 25 | 每次 |
| AnimationRetarget | 动画重定向 | 10 | **每个动画** |

> **注意**：`AnimationRetarget` 的计费单位是"每个动画"而非"每次调用"，一次请求选择多个动画会按数量累加，做成本估算时需区分。另外 `SmartSegmentation` 的图片输入（85）明显贵于模型输入（55），若已有网格应优先走模型输入路径。

以上均为原价，不含限时优惠。实际活动价请查询[百炼控制台模型市场](https://bailian.console.aliyun.com/cn-beijing/model/market)。

## 使用方式

各模型通过独立的 API 接口调用，接口文档位于 `model-api-reference/3d-generation/tripo-api-reference/` 下，按功能分为三组：

- **生成类**（`tripo-generation-api-reference`）：如 [Tripo-图片生成Gaussian Splat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-image-to-splat.md) 中列出的调用入口。
- **后处理类**（`tripo-post-processing-api-reference`）：贴图、分割、智能分割、网格补全、重拓扑、格式转换。
- **动画类**（`tripo-animation-api-reference`）：可绑骨检查、自动绑骨、动画重定向。

典型工作流串联顺序：

```
文生/图生 3D (H3.1 或 P1.0)
  → Texture（白模上材质）
  → Segmentation / SmartSegmentation（拆件）
  → MeshCompletion（补齐拆件断面）
  → Retopology（减面 / 四边面化）
  → RigCheck（免费预检）
  → AutoRig（绑骨）
  → AnimationRetarget（套用预制动画）
  → ConvertFormat（导出目标引擎格式）
```

建议在 `AutoRig` 前先调用免费的 `RigCheck`，避免对不满足绑骨条件的模型付费调用失败。参见 [Tripo/Tripo-RigCheck](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-rig-check.md)。

## 限制与注意事项

### 限流

所有模型 RPM 统一为 **300**，但默认并发数不同，且部分模型**共享同一并发池**——这是容量规划中最容易踩坑的点：

| 并发池 | 默认并发数 | 涉及模型 |
| --- | --- | --- |
| 独立 | 10 | H3.1 |
| 独立 | 5 | P1.0 |
| 独立 | 5 | ImageToSplat |
| 共享池 A | 5 | Texture、ConvertFormat |
| 共享池 B | 10 | Segmentation、SmartSegmentation、MeshCompletion、Retopology |
| 共享池 C | 10 | RigCheck、AutoRig、AnimationRetarget |

即：贴图和格式转换合计最多 5 个并发任务；四个网格后处理模型合计最多 10 个；三个动画相关模型合计最多 10 个。批量流水线中若同时跑分割与重拓扑，需按共享池总量而非单模型配额来做节流。

### 其他

- **地域**：目前仅提供华北2（北京）地域的价格与限流数据，跨地域调用前请确认可用性。
- **上下文限制**：所有 3D 模型的最大输入长度、最大输出长度、上下文长度均标注为"—"，即不适用文本类上下文概念，输入约束以各自 API 文档中的图片尺寸、网格规格等参数为准。
- **供应商**：全部 12 个模型的推理服务供应商均为 Tripo，非阿里自研，SLA 与问题排查需考虑第三方链路。
- **输出格式**：`ImageToSplat` 输出 `.splat`，不能直接被常规网格管线消费；需要网格资产请使用 H3.1 / P1.0，或用 `ConvertFormat` 处理已生成的网格。

## 来源文档

- [3D模型生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-3d-generation)
- [Tripo/Tripo-P1.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-p1-0.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-p1-0)
- [Tripo/Tripo-H3.1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-h3-1.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-h3-1)
- [Tripo/Tripo-ImageToSplat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-image-to-splat.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-image-to-splat)
- [Tripo/Tripo-Texture](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-texture.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-texture)
- [Tripo/Tripo-Segmentation](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-segmentation.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-segmentation)
- [Tripo/Tripo-SmartSegmentation](../../raw/_short/tripo-smart-segmentation-ede2d50d94145a12.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-smart-segmentation)
- [Tripo/Tripo-MeshCompletion](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-mesh-completion.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-mesh-completion)
- [Tripo/Tripo-Retopology](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-retopology.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-retopology)
- [Tripo/Tripo-RigCheck](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-rig-check.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-rig-check)
- [Tripo/Tripo-ConvertFormat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-convert-format.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-convert-format)
- [Tripo/Tripo-AutoRig](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-auto-rig.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-auto-rig)
- [Tripo/Tripo-AnimationRetarget](../../raw/_short/tripo-animation-retarget-5b2d9f1a09e22c56.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-retarget)


