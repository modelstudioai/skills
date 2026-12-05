# get started with models model list 3d generation

百炼平台的 3D 模型生成能力由 Tripo 提供推理服务，覆盖从文本/图片生成 3D 资产、贴图与网格后处理，到自动绑骨与动画重定向的完整链路。所有模型部署在华北2（北京）地域，按积分计费（1 积分 = 0.07 元），统一 RPM 上限为 300，但不同模型的并发配额存在差异且部分共享。完整的模型清单见 [3D模型生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation.md)。

## 支持的模型

### 核心生成模型

| 模型 | 定位 | 输入方式 |
| --- | --- | --- |
| `Tripo/Tripo-H3.1` | 高精度生成，200 亿参数，十亿体素级分辨率，最高 200 万面多边形；适合高质量视觉制作与 3D 打印 | 文生 3D、单图生 3D、多图生 3D |
| `Tripo/Tripo-P1.0` | 面向实时应用，约 2 秒生成专业级拓扑网格；适合游戏、Web3D、UGC 场景 | 文生 3D、单图生 3D、多图生 3D |
| `Tripo/Tripo-ImageToSplat` | 单图生成 3D Gaussian Splat（`.splat` 格式），用于实时渲染与真实感场景重建 | 单张图片 |

选型建议：追求几何细节与参考图还原度选 H3.1（详见 [Tripo/Tripo-H3.1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-h3-1.md)）；需要干净拓扑、快速接入引擎选 P1.0（详见 [Tripo/Tripo-P1.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-p1-0.md)）。

### 后处理模型

| 模型 | 功能 |
| --- | --- |
| `Tripo/Tripo-Texture` | 为白模生成材质贴图，支持文字或图片输入，PBR / 最高 8K |
| `Tripo/Tripo-Segmentation` | AI 自动部件分割，三档精度可选 |
| `Tripo/Tripo-SmartSegmentation` | 语义可控的智能分割，支持图片或模型输入，可指定拆分部件与范围 |
| `Tripo/Tripo-MeshCompletion` | 对拆分后的部件做 AI 补齐或快速封口 |
| `Tripo/Tripo-Retopology` | 高模减面，保持几何结构，支持四边面输出，适配 LOD 制作 |
| `Tripo/Tripo-ConvertFormat` | 主流 3D 格式互转，保留结构与材质信息 |

### 动画模型

| 模型 | 功能 |
| --- | --- |
| `Tripo/Tripo-RigCheck` | 检测模型是否满足自动绑骨条件并判断适用骨骼类型（免费） |
| `Tripo/Tripo-AutoRig` | 基于 UniRig 算法自动生成骨骼、定位与蒙皮绑定 |
| `Tripo/Tripo-AnimationRetarget` | 100 套预制动画重定向至已绑骨模型，自动适配体型差异 |

典型动画工作流：`RigCheck` → `AutoRig` → `AnimationRetarget`。建议先调用免费的可绑骨检查再执行绑骨，避免无效计费，参见 [Tripo/Tripo-RigCheck](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-rig-check.md)。

## 关键参数与计费

价格以积分计，**1 积分折合 0.07 元**。以下均为原价，活动优惠请以百炼控制台为准。

### 核心生成模型（基础项 + 附加项累加计费）

每次调用只计一项基础项，附加项按需开启并在基础项上累加。

| 计费项 | H3.1（积分/次） | P1.0（积分/次） |
| --- | --- | --- |
| 文生 3D（不含贴图） | 10 | 30 |
| 单图生 3D（不含贴图） | 20 | 40 |
| 多图生 3D（不含贴图） | 20 | 40 |
| 标准贴图（2K） | 10 | 10 |
| 高清贴图（4K） | 20 | 20 |
| 超清贴图（8K） | 30 | 30 |
| 高精度几何（Ultra） | 20 | — |
| 四边面网格 | 5 | — |
| 智能低模 | 10 | — |
| 分部件生成 | 20 | — |

> **注意**：H3.1 的基础项单价低于 P1.0，但两者定位不同——H3.1 侧重精度、P1.0 侧重速度与拓扑质量，不能仅按价格选型。另外「四边面网格」「智能低模」等能力在 H3.1 中作为附加项内置，也可通过独立的 Retopology 模型实现，两条路径的计费口径不同，请按实际调用接口确认。

### 其他模型

| 模型 | 计费项 | 积分 | 单位 |
| --- | --- | --- | --- |
| ImageToSplat | 图片生成 Gaussian Splat | 30 | 每次 |
| Texture | 标准 2K / 高清 4K / 超清 8K | 10 / 20 / 30 | 每次 |
| Segmentation | 网格分割 | 40 | 每次 |
| SmartSegmentation | 图片输入 / 模型输入 | 85 / 55 | 每次 |
| MeshCompletion | AI 补全 / 快速封口 | 50 / 30 | 每次 |
| Retopology | v1.0 基础 / v2.0 智能 | 10 / 30 | 每次 |
| ConvertFormat | 基础转换 / 高级转换 | 5 / 10 | 每次 |
| RigCheck | 可绑骨检查 | 0 | 每次 |
| AutoRig | 绑骨 | 25 | 每次 |
| AnimationRetarget | 动画重定向 | 10 | **每个动画** |

> **注意**：AnimationRetarget 的计费单位是「每个动画」而非「每次请求」。一次请求批量重定向多个动画时，费用按动画数量线性累加，批量调用前需评估成本。

## 使用方式

各模型均通过百炼 API 异步调用，具体请求参数与返回结构参见对应的 API 参考文档：

- 生成类：[Tripo-图片生成Gaussian Splat](../../raw/_short/tripo-image-to-splat-api-reference-6c649387c51a1d90.md)
- 后处理类：贴图、网格分割、智能分割、网格补全、重拓扑、格式转换，位于 `tripo-post-processing-api-reference` 目录下
- 动画类：可绑骨检查、自动绑骨、动画重定向，位于 `tripo-animation-api-reference` 目录下

> **注意**：原始文档中 H3.1 与 P1.0 页面未列出「调用方式」章节，其余 10 个模型均有明确 API 链接。这两个核心生成模型的接口定义需查阅 `tripo-generation-api-reference` 目录下的对应文档确认。

所有模型的上下文限制字段（最大输入长度、最大输出长度、上下文长度）在原文中均为空值，说明这类模型不适用文本 token 计量方式，输入约束以各自 API 文档中的图片尺寸、模型面数等参数为准。

## 限流与并发

全部模型 RPM 统一为 **300**，默认并发数分为三组，**同组内共享配额**：

| 并发组 | 默认并发数 | 包含模型 |
| --- | --- | --- |
| 独立 | 10 | H3.1 |
| 独立 | 5 | P1.0、ImageToSplat |
| 贴图组 | 5 | Texture、ConvertFormat |
| 网格组 | 10 | Segmentation、SmartSegmentation、MeshCompletion、Retopology |
| 动画组 | 10 | RigCheck、AutoRig、AnimationRetarget |

工程实践要点：

1. **共享并发是瓶颈**。网格组四个模型共用 10 个并发槽位，若流水线中同时跑分割 + 补全 + 重拓扑，实际吞吐远低于「4 × 10」的直觉预期。建议在客户端按组做统一的信号量控制，而不是按模型分别限流。
2. **RPM 与并发是两个维度**。RPM 300 表示每分钟可提交 300 次请求，但 3D 生成耗时长，实际吞吐通常先受并发数限制。提交速率应按「并发数 ÷ 平均任务耗时」估算。
3. **失败重试要计入配额**。重试请求同样占用 RPM 与并发，指数退避策略需考虑组内其他任务的挤占。

## 限制和注意事项

- **地域限制**：当前仅在华北2（北京）提供服务，跨地域调用需考虑网络延迟，尤其是上传大尺寸参考图或模型文件时。
- **供应商依赖**：全部 12 个模型的推理服务供应商均为 Tripo，属于第三方模型服务，SLA 与可用性以平台公告为准。
- **价格时效性**：文档列出的是原价，不含限时优惠。生产环境成本核算前应查询[百炼控制台模型市场](https://bailian.console.aliyun.com/cn-beijing/model/market)的实际价格。
- **附加项累加**：H3.1 与 P1.0 的贴图、高精度几何等为附加项，容易低估单次调用成本。例如 H3.1 单图生 3D + 8K 贴图 + Ultra 几何 + 分部件 = 20 + 30 + 20 + 20 = 90 积分（6.3 元），是基础价的 4.5 倍。
- **输出格式**：ImageToSplat 输出 `.splat` 文件，需使用支持 Gaussian Splatting 的查看器/渲染器加载，与传统 mesh 管线不通用；如需常规网格格式，应走 H3.1/P1.0 + ConvertFormat 路径。

## 来源文档

- [3D模型生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-3d-generation)
- [Tripo/Tripo-H3.1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-h3-1.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-h3-1)
- [Tripo/Tripo-ImageToSplat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-image-to-splat.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-image-to-splat)
- [Tripo/Tripo-P1.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-p1-0.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-p1-0)
- [Tripo/Tripo-Texture](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-texture.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-texture)
- [Tripo/Tripo-Segmentation](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-segmentation.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-segmentation)
- [Tripo/Tripo-SmartSegmentation](../../raw/_short/tripo-smart-segmentation-ede2d50d94145a12.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-smart-segmentation)
- [Tripo/Tripo-MeshCompletion](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-mesh-completion.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-mesh-completion)
- [Tripo/Tripo-Retopology](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-retopology.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-retopology)
- [Tripo/Tripo-ConvertFormat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-convert-format.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-convert-format)
- [Tripo/Tripo-AutoRig](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-auto-rig.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-auto-rig)
- [Tripo/Tripo-RigCheck](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-rig-check.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-rig-check)
- [Tripo/Tripo-AnimationRetarget](../../raw/_short/tripo-animation-retarget-5b2d9f1a09e22c56.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-retarget)


