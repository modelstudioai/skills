# get started with models model list 3d generation

百炼平台的 3D 模型生成类目提供由 Tripo 供应的完整 3D 资产生产链路，涵盖从文本/图片生成 3D 网格、Gaussian Splat 重建，到贴图、分割、补全、重拓扑、格式转换及骨骼动画等后处理能力。所有模型均部署于华北2（北京）区域，以积分计费（1 积分 = 0.07 元），统一限流 RPM 为 300。开发者可根据场景需求组合调用各模型，构建端到端的 3D 内容生产管线。

## 支持的模型与功能

根据 [3D模型生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation.md) 目录，当前共上线 12 个模型，按功能可分为三大类：

### 核心生成模型

| 模型 | 功能定位 | 输入方式 |
|------|----------|----------|
| **Tripo/Tripo-H3.1** | 高精度 3D 生成，200 亿参数，支持十亿体素级分辨率与最高 200 万面多边形 | 文本 / 单图 / 多图 |
| **Tripo/Tripo-P1.0** | 面向实时应用的快速 3D 生成，约 2 秒出结果，输出干净拓扑 | 文本 / 单图 / 多图 |
| **Tripo/Tripo-ImageToSplat** | 单张图片生成 3D Gaussian Splat（.splat 格式），适用于实时渲染与场景重建 | 单张图片 |

> **注意**：H3.1 侧重极致视觉质量与细节还原（适合 3D 打印、高质量视觉制作），P1.0 侧重速度与引擎可用性（适合游戏、Web3D）。两者基础项价格不同——H3.1 文生 3D 为 10 积分，P1.0 为 30 积分；但 H3.1 提供更多附加项（高精度几何、四边面网格、智能低模、分部件生成），总成本可能更高。选型时应综合考虑质量需求与附加功能开销。

详见 [Tripo/Tripo-H3.1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-h3-1.md) 和 [Tripo/Tripo-P1.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-p1-0.md)。

### 后处理模型

| 模型 | 功能 | 关键特性 |
|------|------|----------|
| **Tripo-Texture** | AI 贴图生成 | 支持文字/图片输入，PBR 材质，2K/4K/8K 三档 |
| **Tripo-Segmentation** | 网格分割 | 自动识别部件，三档精度 |
| **Tripo-SmartSegmentation** | 智能分割 | 支持图片/模型输入，语义控制精准拆分 |
| **Tripo-MeshCompletion** | 网格补全 | AI 补齐拆分部件 + 快速封口两种模式 |
| **Tripo-Retopology** | 重拓扑 | v1.0 基础减面 / v2.0 智能重拓扑，支持四边面 |
| **Tripo-ConvertFormat** | 格式转换 | 多种主流 3D 格式互转，保留结构与材质 |

### 动画模型

| 模型 | 功能 | 说明 |
|------|------|------|
| **Tripo-RigCheck** | 可绑骨检查 | 检测模型是否满足自动绑骨要求，判断适用骨骼类型（免费） |
| **Tripo-AutoRig** | 自动绑骨 | 基于 UniRig 算法，自动生成骨骼、定位与蒙皮绑定 |
| **Tripo-AnimationRetarget** | 动画重定向 | 100 套预制动画，自动适配不同角色骨骼与体型 |

## 关键参数与计费

### 计费规则

所有模型以**积分**计价，**1 积分 = 0.07 元**。核心生成模型（H3.1、P1.0）采用"基础项 + 附加项"累加计费：每次调用只计一项基础项，附加项按需开启叠加。其余模型按次/按项单独计费。

#### 核心生成模型价格对比（积分/次）

| 计费项 | H3.1 | P1.0 |
|--------|-------|-------|
| 文生 3D（不含贴图） | 10 | 30 |
| 单图生 3D（不含贴图） | 20 | 40 |
| 多图生 3D（不含贴图） | 20 | 40 |
| 标准贴图（2K） | +10 | +10 |
| 高清贴图（4K） | +20 | +20 |
| 超清贴图（8K） | +30 | +30 |
| 高精度几何（Ultra） | +20 | — |
| 四边面网格 | +5 | — |
| 智能低模 | +10 | — |
| 分部件生成 | +20 | — |

#### 后处理与动画模型价格（积分/次）

| 模型 | 计费项 | 价格 |
|------|--------|------|
| ImageToSplat | 图片生成 Gaussian Splat | 30 |
| Texture | 2K / 4K / 8K 贴图 | 10 / 20 / 30 |
| Segmentation | 网格分割 | 40 |
| SmartSegmentation | 图片输入 / 模型输入 | 85 / 55 |
| MeshCompletion | AI 补全 / 快速封口 | 50 / 30 |
| Retopology | v1.0 基础 / v2.0 智能 | 10 / 30 |
| ConvertFormat | 基础转换 / 高级转换 | 5 / 10 |
| RigCheck | 可绑骨检查 | **0（免费）** |
| AutoRig | 绑骨 | 25 |
| AnimationRetarget | 动画重定向 | 10/每个动画 |

### 限流与并发

所有模型 RPM 均为 **300**。默认并发数按功能组共享：

| 并发组 | 默认并发数 | 包含模型 |
|--------|-----------|----------|
| 独立 | 10 | H3.1 |
| 独立 | 5 | P1.0、ImageToSplat |
| 后处理组 A | 10（共享） | Segmentation、SmartSegmentation、MeshCompletion、Retopology |
| 后处理组 B | 5（共享） | Texture、ConvertFormat |
| 动画组 | 10（共享） | RigCheck、AutoRig、AnimationRetarget |

> **注意**：同一并发组内的模型共享并发额度。例如同时调用 Segmentation 和 Retopology 时，两者合计不超过 10 个并发任务。在高吞吐场景下需合理调度同组模型的调用顺序，避免并发瓶颈。

## 使用方式

各模型通过百炼平台 API 异步调用，典型工作流如下：

1. **生成阶段**：调用 H3.1 或 P1.0，传入文本提示词或参考图片，获取 3D 网格资产。如需实时渲染场景，可调用 [Tripo/Tripo-ImageToSplat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-image-to-splat.md) 生成 .splat 文件。
2. **后处理阶段**：对生成的网格按需执行贴图（Texture）、重拓扑（Retopology）、分割（Segmentation / SmartSegmentation）、补全（MeshCompletion）、格式转换（ConvertFormat）等操作。
3. **动画阶段**：先调用 RigCheck 检查模型是否可绑骨（免费），通过后调用 AutoRig 完成骨骼绑定，最后用 AnimationRetarget 将预制动画应用到角色上。

各模型的具体 API 参数与请求格式，请参见对应的 API Reference 文档（位于 `model-api-reference/3d-generation/tripo-api-reference/` 目录下）。

## 限制和注意事项

- **区域限制**：当前所有 3D 生成模型仅部署于**华北2（北京）**区域。
- **上下文长度**：所有模型的上下文限制字段均标注为"—"，表示不适用传统 LLM 的 token 上下文概念，输入约束以各 API 文档中的具体参数为准。
- **推理服务供应商**：全部模型的推理服务均由 **Tripo** 提供。
- **价格时效性**：文档所列价格为原价，不含限时优惠活动。实际费用请以[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)显示为准。
- **并发共享机制**：后处理模型和动画模型分别存在并发共享组，批量调用时需关注组内总并发上限，必要时串行调度或申请提升配额。
- **输出格式**：核心生成模型输出三角面网格（H3.1 可选四边面），ImageToSplat 输出 .splat 格式。如需其他格式（如 FBX、GLB 等），需额外调用 ConvertFormat 进行转换。

## 来源文档

- [Tripo/Tripo-ImageToSplat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-image-to-splat.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-image-to-splat)
- [Tripo/Tripo-Segmentation](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-segmentation.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-segmentation)
- [Tripo/Tripo-P1.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-p1-0.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-p1-0)
- [Tripo/Tripo-MeshCompletion](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-mesh-completion.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-mesh-completion)
- [Tripo/Tripo-Retopology](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-retopology.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-retopology)
- [Tripo/Tripo-Texture](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-texture.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-texture)
- [Tripo/Tripo-RigCheck](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-rig-check.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-rig-check)
- [Tripo/Tripo-SmartSegmentation](../../raw/_short/tripo-smart-segmentation-ede2d50d94145a12.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-smart-segmentation)
- [Tripo/Tripo-ConvertFormat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-convert-format.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-convert-format)
- [Tripo/Tripo-AnimationRetarget](../../raw/_short/tripo-animation-retarget-5b2d9f1a09e22c56.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-retarget)
- [3D模型生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-3d-generation)
- [Tripo/Tripo-H3.1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-h3-1.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-h3-1)
- [Tripo/Tripo-AutoRig](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-auto-rig.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-auto-rig)


