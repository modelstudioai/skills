# get started with models model list 3d generation

百炼平台集成了 Tripo 系列模型，提供从高精度 3D 资产生成、实时拓扑优化到动画绑骨的全链路能力。开发者可根据场景需求选择侧重视觉质量的 H3.1 或侧重效率的 P1.0，并结合贴图、分割、重拓扑等后处理工具构建完整的 3D 生产管线。所有模型均通过 API 调用，计费以积分为单位（1 积分 = 0.07 元）。

## 核心生成模型

Tripo 提供了两款主要的 3D 生成基础模型，分别针对不同的应用场景进行了优化：

### Tripo/Tripo-H3.1
专为高质量视觉制作和 3D 打印设计的高精度模型。支持十亿体素级分辨率与最高 200 万面多边形生成，在角色形体、面部细节及几何文字等复杂结构上表现优异。
*   **适用场景**：影视级资产、高精度打印、需要极致细节的场景。
*   **关键特性**：支持文生 3D、单/多图生 3D；可选附加项包括高清贴图（4K/8K）、高精度几何（Ultra）、四边面网格及智能低模。
*   **参考文档**：[Tripo/Tripo-H3.1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-h3-1.md)

### Tripo/Tripo-P1.0
面向实时应用与游戏引擎的生产型模型，主打速度与“开箱即用”的专业拓扑结构。可在约 2 秒内生成具备干净拓扑的 3D 资产。
*   **适用场景**：游戏开发、Web3D、UGC 内容快速生产、实时交互应用。
*   **关键特性**：极速生成、引擎友好型网格；支持标准至超清贴图选项。
*   **参考文档**：[Tripo/Tripo-P1.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-p1-0.md)

> **注意**：H3.1 与 P1.0 的基础计费逻辑不同。H3.1 的文生 3D 基础项为 10 积分，而 P1.0 为 30 积分；P1.0 虽速度快但单次调用成本较高，且默认并发数较低（5 vs 10），请根据业务吞吐量需求进行选择。

## 后处理与增强功能

除了基础生成，Tripo 还提供了一系列独立的 API 用于优化模型质量、格式转换及动画准备。这些功能可单独调用，也可作为生成流程的后续步骤。

| 功能模块 | 模型名称 | 主要用途 | 关键参数/限制 |
| :--- | :--- | :--- | :--- |
| **Gaussian Splatting** | `Tripo-ImageToSplat` | 单图转 3D Gaussian Splat (.splat) | 适用于真实感重建，输出文件需专用查看器加载。 |
| **材质贴图** | `Tripo-Texture` | 为白模自动生成 PBR/8K 材质 | 支持 2K/4K/8K 分辨率；与格式转换共享并发池。 |
| **网格分割** | `Tripo-Segmentation` | AI 自动识别并分割模型部件 | 无需分件经验，适配 3D 打印和游戏资产拆分。 |
| **智能分割** | `Tripo-SmartSegmentation` | 基于语义控制的精准分割 | 支持图片/模型输入，可控性更高，价格较普通分割更贵。 |
| **网格补全** | `Tripo-MeshCompletion` | 补齐拆分后的部件完整性 | 包含 AI 补全与快速封口两种模式。 |
| **重拓扑** | `Tripo-Retopology` | 高模减面，生成合理拓扑 | 支持 v1.0 (基础) 和 v2.0 (智能)，便于后续编辑与动画。 |
| **格式转换** | `Tripo-ConvertFormat` | 主流 3D 格式互转 | 保留结构与材质信息，适配不同引擎与工作流。 |

> **注意**：部分后处理模型存在**并发共享机制**。例如，`Tripo-Texture` 与 `Tripo-ConvertFormat` 共享 5 个默认并发数；`Tripo-Segmentation`、`Tripo-SmartSegmentation`、`Tripo-MeshCompletion` 和 `Tripo-Retopology` 共享 10 个默认并发数。在高并发场景下，需注意资源竞争导致的排队延迟。

## 动画与骨骼绑定

针对角色动画工作流，Tripo 提供了从检查到绑骨再到动作重定向的一站式解决方案。

1.  **可绑骨检查 (`Tripo-RigCheck`)**：免费功能（0 积分），用于检测模型是否满足自动绑骨要求，并判断适用的骨骼类型。建议在执行绑骨前调用此接口以避免失败。
2.  **自动绑骨 (`Tripo-AutoRig`)**：基于 UniRig 算法，自动完成骨骼生成、定位与蒙皮权重分配，支持脊椎弯曲等复杂运动维度。
3.  **动画重定向 (`Tripo-AnimationRetarget`)**：提供 100 套预制动画，可将标准动作自动适配至已绑骨的模型，无需手动调整动画数据。

相关技术细节请参考 [Tripo/Tripo-AutoRig](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-auto-rig.md)。

## 使用方式与限制

*   **推理供应商**：所有列出的模型均由 **Tripo** 提供推理服务。
*   **上下文限制**：当前文档中各模型的“最大输入/输出长度”及“上下文长度”字段显示为 `—`，表明这些传统 LLM 指标不适用于 3D 生成任务，实际限制取决于上传的图片分辨率、模型文件大小及 API 超时设置。
*   **限流策略**：
    *   **RPM**：所有模型统一为 300 RPM（每分钟请求数）。
    *   **并发数**：根据模型类型不同，默认并发数在 5 到 10 之间，具体见上文表格及注意事项。
*   **API 调用**：需通过百炼平台的 API Reference 进行集成，不同子功能对应不同的 Endpoint。例如，图片转 Splat 需调用 `tripo-image-to-splat-api-reference`，而动画重定向需调用 `tripo-animation-retarget-api-reference`。

开发者应首先明确是追求极致画质（选 H3.1）还是实时性能（选 P1.0），随后根据是否需要动画或特定格式输出，组合使用后处理 API。

## 来源文档

- [3D模型生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-3d-generation)
- [Tripo/Tripo-H3.1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-h3-1.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-h3-1)
- [Tripo/Tripo-P1.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-p1-0.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-p1-0)
- [Tripo/Tripo-ImageToSplat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-image-to-splat.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-image-to-splat)
- [Tripo/Tripo-Texture](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-texture.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-texture)
- [Tripo/Tripo-Segmentation](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-segmentation.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-segmentation)
- [Tripo/Tripo-SmartSegmentation](../../raw/_short/tripo-smart-segmentation-ede2d50d94145a12.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-smart-segmentation)
- [Tripo/Tripo-MeshCompletion](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-mesh-completion.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-mesh-completion)
- [Tripo/Tripo-Retopology](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-retopology.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-retopology)
- [Tripo/Tripo-ConvertFormat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-convert-format.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-convert-format)
- [Tripo/Tripo-RigCheck](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-rig-check.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-rig-check)
- [Tripo/Tripo-AutoRig](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-auto-rig.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-auto-rig)
- [Tripo/Tripo-AnimationRetarget](../../raw/_short/tripo-animation-retarget-5b2d9f1a09e22c56.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-retarget)


