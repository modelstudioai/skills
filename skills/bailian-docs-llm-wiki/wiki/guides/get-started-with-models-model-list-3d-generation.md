# get started with models model list 3d generation

百炼平台集成了 Tripo 系列模型，提供从高精度 3D 资产生成、实时网格优化到动画绑骨的全链路能力。开发者可根据场景需求选择侧重视觉质量的 H3.1 或侧重效率的 P1.0 模型，并配合贴图、分割、重拓扑等后处理工具构建完整的 3D 生产管线。所有模型均通过 API 调用，计费以积分为单位（1 积分 = 0.07 元）。

## 核心生成模型

Tripo 提供了两款主要的 3D 生成基础模型，分别针对不同的应用场景进行了优化：

### Tripo/Tripo-H3.1
专为高质量视觉制作与 3D 打印设计。该模型参数规模达 200 亿级，支持十亿体素级三维分辨率及最高 200 万面多边形生成。其在角色形体、面部细节及几何文字等复杂结构上表现优异，适合对还原度和细节有极致要求的场景。详见 [Tripo/Tripo-H3.1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-h3-1.md)。

*   **输入方式**：文生 3D、单图生 3D、多图生 3D。
*   **关键特性**：支持标准/高清/超清贴图（2K/4K/8K）、高精度几何（Ultra）、四边面网格及智能低模。
*   **限流配置**：RPM 300，默认并发数 10。

### Tripo/Tripo-P1.0
面向实时应用与游戏开发管线。该模型可在约 2 秒内生成具备专业级拓扑结构的 3D 资产，输出网格干净且引擎可用，适用于 Web3D、游戏及 UGC 内容生产。详见 [Tripo/Tripo-P1.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-p1-0.md)。

*   **输入方式**：文生 3D、单图生 3D、多图生 3D。
*   **关键特性**：极速生成，支持标准至超清贴图。
*   **限流配置**：RPM 300，默认并发数 5。

> **注意**：H3.1 和 P1.0 的基础项计费逻辑不同。H3.1 的文生 3D 为 10 积分/次，而 P1.0 为 30 积分/次；两者在附加项（如贴图）上的价格一致，但 H3.1 提供更多高级选项（如分部件生成、智能低模）。请根据实际成本预算选择模型。

## 3D 表示与渲染

除了传统 Mesh 网格，平台还支持 Gaussian Splatting 技术，适用于高质量实时渲染与真实感场景重建。

### Tripo/Tripo-ImageToSplat
基于单张图片生成 `.splat` 格式的 3D Gaussian Splat 文件。输出的文件可直接被主流 Gaussian Splat 查看器与渲染器加载。详见 [Tripo/Tripo-ImageToSplat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-image-to-splat.md)。

*   **计费**：30 积分/次。
*   **限流**：RPM 300，默认并发数 5。

## 后处理与工作流工具

为了完善 3D 资产的生产流程，Tripo 提供了一系列独立的后处理模型，涵盖材质、拓扑、分割及格式转换。

| 功能模块 | 模型名称 | 主要用途 | 计费参考 (积分/次) |
| :--- | :--- | :--- | :--- |
| **材质贴图** | Tripo/Tripo-Texture | 为白模自动生成 PBR/8K 材质贴图 | 2K: 10, 4K: 20, 8K: 30 |
| **网格分割** | Tripo/Tripo-Segmentation | AI 自动识别并完成模型部件分割 | 40 |
| **智能分割** | Tripo/Tripo-SmartSegmentation | 端到端语义分割，支持图片/模型输入，可控性更高 | 图片输入: 85, 模型输入: 55 |
| **网格补全** | Tripo/Tripo-MeshCompletion | 对拆分后的部件进行 AI 补齐或快速封口 | AI补全: 50, 快速封口: 30 |
| **重拓扑** | Tripo/Tripo-Retopology | 高模减面，生成合理拓扑（支持四边面），便于 LOD 制作 | v1.0: 10, v2.0: 30 |
| **格式转换** | Tripo/Tripo-ConvertFormat | 主流 3D 格式间转换，保留结构与材质信息 | 基础: 5, 高级: 10 |

> **注意**：部分后处理模型共享并发资源。例如，`Tripo-Segmentation`、`Tripo-SmartSegmentation`、`Tripo-MeshCompletion` 和 `Tripo-Retopology` 共享 10 个默认并发数；`Tripo-Texture` 与 `Tripo-ConvertFormat` 共享 5 个默认并发数。在高并发场景下需注意队列等待时间。

## 动画与骨骼绑定

针对角色动画制作，平台提供了从检查、绑骨到动作重定向的一站式解决方案。

*   **Tripo/Tripo-RigCheck**：免费（0 积分/次）。智能检测模型是否满足自动绑骨要求，判断适用骨骼类型。
*   **Tripo/Tripo-AutoRig**：25 积分/次。基于 UniRig 算法，自动完成骨骼生成、定位与蒙皮绑定，精准识别脊椎弯曲路径等运动维度。
*   **Tripo/Tripo-AnimationRetarget**：10 积分/每个动画。提供 100 套预制动画，可自动适配不同角色的骨骼结构与体型差异，实现快速重定向。

这三款模型共享 10 个默认并发数，RPM 均为 300。建议在工作流中先使用 RigCheck 进行前置判断，再执行 AutoRig 和 AnimationRetarget。

## 使用限制与注意事项

1.  **上下文限制**：目前所有列出的 3D 生成模型在文档中未明确标注具体的最大输入/输出长度限制（显示为“—”），这通常意味着它们不遵循 LLM 式的 Token 限制，而是受限于文件大小、分辨率或计算复杂度。具体输入图像尺寸或文本长度限制请参考各模型的 API 参考文档。
2.  **地域部署**：上述所有模型当前仅在 **华北2（北京）** 区域提供服务。
3.  **计费模式**：
    *   基础项每次调用只计其中一项。
    *   附加项（如贴图、高精度几何）按需开启，并在基础项积分上累加计费。
    *   价格不含限时优惠，请以 [百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market) 实时数据为准。
4.  **API 调用**：所有模型均需通过对应的 API 接口调用，详细参数定义请查阅各子模型的 API Reference 链接。

## 来源文档

- [3D模型生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-3d-generation)
- [Tripo/Tripo-H3.1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-h3-1.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-h3-1)
- [Tripo/Tripo-P1.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-p1-0.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-p1-0)
- [Tripo/Tripo-ImageToSplat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-image-to-splat.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-image-to-splat)
- [Tripo/Tripo-Texture](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-texture.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-texture)
- [Tripo/Tripo-Segmentation](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-segmentation.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-segmentation)
- [Tripo/Tripo-MeshCompletion](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-mesh-completion.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-mesh-completion)
- [Tripo/Tripo-SmartSegmentation](../../raw/_short/tripo-smart-segmentation-ede2d50d94145a12.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-smart-segmentation)
- [Tripo/Tripo-Retopology](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-retopology.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-retopology)
- [Tripo/Tripo-ConvertFormat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-convert-format.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-convert-format)
- [Tripo/Tripo-RigCheck](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-rig-check.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-rig-check)
- [Tripo/Tripo-AutoRig](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-auto-rig.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-auto-rig)
- [Tripo/Tripo-AnimationRetarget](../../raw/_short/tripo-animation-retarget-5b2d9f1a09e22c56.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-retarget)


