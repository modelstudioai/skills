# get started with models model list 3d generation

百炼平台的 3D 生成能力目前全部由 **Tripo** 提供推理服务，覆盖从「文/图生 3D」到「贴图、分割、补全、重拓扑、格式转换」再到「绑骨与动画重定向」的完整资产生产链路，共 12 个模型。所有模型均部署在**华北2（北京）**地域，按**积分**计费（1 积分 = 0.07 元），统一 RPM 上限为 300，但并发额度按能力分组共享。本页汇总各模型的定位、计费项与调用入口，便于开发者选型和估算成本。

## 模型总览

完整清单见 [3D模型生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation.md)。

| 阶段 | 模型 ID | 作用 |
| --- | --- | --- |
| 生成 | `Tripo/Tripo-H3.1` | 高精度 3D 生成，最高 200 万面 |
| 生成 | `Tripo/Tripo-P1.0` | 快速生成引擎可用网格，干净拓扑 |
| 生成 | `Tripo/Tripo-ImageToSplat` | 单图生成 3D Gaussian Splat（`.splat`） |
| 后处理 | `Tripo/Tripo-Texture` | 为白模生成 PBR 材质贴图（最高 8K） |
| 后处理 | `Tripo/Tripo-Segmentation` | 自动部件分割，三档精度 |
| 后处理 | `Tripo/Tripo-SmartSegmentation` | 语义可控的精准分割（图片/模型输入） |
| 后处理 | `Tripo/Tripo-MeshCompletion` | 拆分后部件补全 / 封口 |
| 后处理 | `Tripo/Tripo-Retopology` | 减面与重拓扑，支持四边面 |
| 后处理 | `Tripo/Tripo-ConvertFormat` | 主流 3D 格式互转 |
| 动画 | `Tripo/Tripo-RigCheck` | 可绑骨检查与骨骼类型判定 |
| 动画 | `Tripo/Tripo-AutoRig` | UniRig 自动绑骨与蒙皮 |
| 动画 | `Tripo/Tripo-AnimationRetarget` | 100 套预制动画重定向 |

## 生成模型

### Tripo-H3.1（高精度）

参数规模 200 亿级，支持十亿体素级三维分辨率、最高 200 万面多边形；对参考图的还原度与对齐度高，适合角色面部、几何文字等复杂结构，以及高质量视觉制作与 3D 打印。详见 [Tripo/Tripo-H3.1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-h3-1.md)。

计费采用「基础项 + 附加项」：**基础项每次调用只计其中一项**，附加项按需开启并在基础项上累加。

| 类型 | 计费项 | 积分/次 |
| --- | --- | --- |
| 基础项 | 文生 3D（不含贴图） | 10 |
| 基础项 | 单图生 3D（不含贴图） | 20 |
| 基础项 | 多图生 3D（不含贴图） | 20 |
| 附加项 | 标准贴图 2K / 高清 4K / 超清 8K | 10 / 20 / 30 |
| 附加项 | 高精度几何（Ultra） | 20 |
| 附加项 | 四边面网格 | 5 |
| 附加项 | 智能低模 | 10 |
| 附加项 | 分部件生成 | 20 |

默认并发数：10（独占）。

### Tripo-P1.0（实时/生产管线）

面向游戏、Web3D 等实时场景，约 2 秒生成具备专业级拓扑的网格，强调「开箱即用」。详见 [Tripo/Tripo-P1.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-p1-0.md)。

| 类型 | 计费项 | 积分/次 |
| --- | --- | --- |
| 基础项 | 文生 3D（不含贴图） | 30 |
| 基础项 | 单图生 3D（不含贴图） | 40 |
| 基础项 | 多图生 3D（不含贴图） | 40 |
| 附加项 | 标准贴图 2K / 高清 4K / 超清 8K | 10 / 20 / 30 |

默认并发数：5（独占）。附加项少于 H3.1，无 Ultra 几何、四边面、智能低模、分部件生成选项。

> **注意**：P1.0 的基础项单价（30/40）高于定位更高精度的 H3.1（10/20）。若按「精度越高越贵」的直觉估算成本会出错，请以各自模型页的价格表为准，并在上线前到[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)确认最新价格与优惠。

### Tripo-ImageToSplat

单张图片生成 3D Gaussian Splat（`.splat`），适用于高质量实时渲染与真实感场景重建，输出可被主流 Gaussian Splat 查看器/渲染器加载。计费：图片生成 Gaussian Splat **30 积分/次**；默认并发数 5（独占）。注意其输出不是传统网格，无法直接进入网格类后处理链路。

## 后处理模型

| 模型 | 计费项 | 积分/次 |
| --- | --- | --- |
| [Tripo-Texture](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-texture.md) | 标准贴图 2K / 高清 4K / 超清 8K | 10 / 20 / 30 |
| Tripo-Segmentation | 网格分割 | 40 |
| Tripo-SmartSegmentation | 智能分割（图片输入） | 85 |
| Tripo-SmartSegmentation | 智能分割（模型输入） | 55 |
| Tripo-MeshCompletion | AI 补全 / 快速封口 | 50 / 30 |
| Tripo-Retopology | 重拓扑 v1.0（基础） / v2.0（智能） | 10 / 30 |
| Tripo-ConvertFormat | 基础转换 / 高级转换 | 5 / 10 |

选型要点：

- **贴图**：`Tripo-Texture` 支持文字或图片输入，为白模生成 PBR 材质；若使用 H3.1/P1.0 生成时已开启贴图附加项，无需重复调用。
- **分割**：只需自动分件用 `Segmentation`（三档精度）；需要指定部件、控制分割范围/精度等语义可控能力时用 `SmartSegmentation`，且**模型输入比图片输入便宜 30 积分**。
- **补全**：分割后的开放断面需 `MeshCompletion` 处理，`快速封口` 成本低但质量弱于 `AI 补全`，3D 打印等封闭性要求高的场景建议后者。
- **重拓扑**：v2.0（智能）生成拓扑更合理、支持四边面，便于后续编辑与动画；仅做 LOD 减面可用 v1.0。

## 骨骼与动画模型

推荐调用顺序：`RigCheck` → `AutoRig` → `AnimationRetarget`。

| 模型 | 计费项 | 价格 |
| --- | --- | --- |
| Tripo-RigCheck | 可绑骨检查 | **0 积分/次** |
| Tripo-AutoRig | 绑骨 | 25 积分/次 |
| Tripo-AnimationRetarget | 动画重定向 | 10 积分/**每个动画** |

- `RigCheck` 免费，可智能判断模型是否满足自动绑骨要求并推断适用骨骼类型，建议在 `AutoRig` 前无条件调用以避免无效计费。
- `AutoRig` 基于自研 UniRig，自动完成骨骼生成、定位与蒙皮权重分配。
- `AnimationRetarget` 提供 100 套预制动画，输入必须是**已绑定骨骼**的模型。

> **注意**：`AnimationRetarget` 的计费单位是「每个动画」而非「每次请求」。一次请求批量重定向 N 个动画将计 10×N 积分，批量提交前需按动画数量估算成本。

## 使用方式

各模型的具体请求参数、任务提交与结果查询方式见对应 API 参考（`model-api-reference/3d-generation/tripo-api-reference/` 下分为 generation / post-processing / animation 三组）：

- 生成类：`tripo-generation-api-reference`（含 [Tripo-图片生成Gaussian Splat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-image-to-splat.md) 所列接口）
- 后处理类：`tripo-post-processing-api-reference`（贴图、分割、智能分割、网格补全、重拓扑、格式转换）
- 动画类：`tripo-animation-api-reference`（可绑骨检查、自动绑骨、动画重定向）

典型工作流：

```text
文/图 → H3.1 或 P1.0 生成（可选贴图附加项）
      → Segmentation / SmartSegmentation 分件
      → MeshCompletion 补全断面
      → Retopology 减面/四边面
      → Texture 补贴图（若生成时未开启）
      → RigCheck → AutoRig → AnimationRetarget
      → ConvertFormat 导出目标引擎格式
```

> **注意**：[Tripo/Tripo-P1.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-p1-0.md) 与 [Tripo/Tripo-H3.1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-h3-1.md) 的模型页缺少「调用方式」章节（其余 10 个模型页均有），生成类接口入口需从 3D 生成 API 参考目录中查找。

## 限制与注意事项

### 限流与并发共享

所有模型 RPM 均为 **300**，但默认并发数按组共享，同组内多个能力并发调用会互相挤占额度：

| 并发组 | 默认并发数 | 覆盖模型 |
| --- | --- | --- |
| 生成（高精度） | 10 | H3.1 |
| 生成（快速） | 5 | P1.0 |
| Gaussian Splat | 5 | ImageToSplat |
| 贴图 / 格式转换 | 5 | Texture、ConvertFormat |
| 网格处理 | 10 | Segmentation、SmartSegmentation、MeshCompletion、Retopology |
| 骨骼动画 | 10 | RigCheck、AutoRig、AnimationRetarget |

设计批量流水线时，应按**组**而非按模型做并发控制与队列削峰；例如同时跑分割与重拓扑，总并发上限仍是 10。

### 其他

- **地域**：当前仅提供华北2（北京）地域的价格与限流数据，跨地域调用前需确认可用性。
- **上下文限制不适用**：所有 3D 模型页的「最大输入长度 / 最大输出长度 / 上下文长度」均为 `—`，这些字段对 3D 生成无意义，不要按文本模型的 token 逻辑理解。
- **价格口径**：文档列出的是**调用原价**，不含限时优惠；实际结算以控制台为准。积分为统一计价单位，1 积分 = 0.07 元。
- **累加计费**：仅 H3.1、P1.0 采用「基础项 + 附加项」结构，基础项每次只计一项，附加项逐项累加；其余模型为单一计费项按次（或按动画）计费。
- **输出格式差异**：`.splat` 与网格资产不通用，格式转换能力面向主流 3D 网格格式，选型时先确定下游渲染管线。

## 来源文档

- [Tripo/Tripo-P1.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-p1-0.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-p1-0)
- [Tripo/Tripo-ImageToSplat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-image-to-splat.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-image-to-splat)
- [Tripo/Tripo-Texture](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-texture.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-texture)
- [3D模型生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-3d-generation)
- [Tripo/Tripo-SmartSegmentation](../../raw/_short/tripo-smart-segmentation-ede2d50d94145a12.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-smart-segmentation)
- [Tripo/Tripo-Segmentation](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-segmentation.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-segmentation)
- [Tripo/Tripo-Retopology](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-retopology.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-retopology)
- [Tripo/Tripo-ConvertFormat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-convert-format.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-convert-format)
- [Tripo/Tripo-RigCheck](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-rig-check.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-rig-check)
- [Tripo/Tripo-AutoRig](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-auto-rig.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-auto-rig)
- [Tripo/Tripo-AnimationRetarget](../../raw/_short/tripo-animation-retarget-5b2d9f1a09e22c56.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-retarget)
- [Tripo/Tripo-MeshCompletion](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-mesh-completion.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-mesh-completion)
- [Tripo/Tripo-H3.1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-h3-1.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-h3-1)


