# get started with models model list 3d generation

百炼平台的 3D 生成能力目前由 Tripo 系列模型提供，覆盖「生成 → 后处理 → 骨骼动画」的完整资产生产链路，共 12 个模型。所有模型的推理服务供应商均为 Tripo，部署地域为华北2（北京），按调用次数以积分计费（**1 积分 = 0.07 元**）。本页汇总模型清单、计费项、限流与并发共享关系，便于开发者选型和容量规划。

## 模型总览

完整清单见 [3D模型生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation.md)，按用途可分为三类：

### 1. 资产生成

| 模型 | 能力 | 典型场景 |
| --- | --- | --- |
| `Tripo/Tripo-H3.1` | 高精度生成，200 亿参数、十亿体素级分辨率、最高 200 万面；支持文生 3D / 单图生 3D / 多图生 3D | 高质量视觉制作、3D 打印 |
| `Tripo/Tripo-P1.0` | 约 2 秒生成具备专业级拓扑的网格，开箱即用 | 游戏、Web3D、UGC 实时管线 |
| `Tripo/Tripo-ImageToSplat` | 单图生成 3D Gaussian Splat（`.splat`） | 实时渲染、真实感场景重建 |

H3.1 与 P1.0 的取舍是「精度 vs 速度」：前者强调参考图还原度、面部与几何文字等复杂结构表达（详见 [Tripo/Tripo-H3.1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-h3-1.md)），后者强调干净拓扑与引擎可用性（详见 [Tripo/Tripo-P1.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-p1-0.md)）。

### 2. 后处理

| 模型 | 能力 |
| --- | --- |
| `Tripo/Tripo-Texture` | 为白模生成材质贴图，支持文字或图片输入，PBR / 最高 8K |
| `Tripo/Tripo-Segmentation` | 自动部件分割，三档精度 |
| `Tripo/Tripo-SmartSegmentation` | 语义可控分割，支持图片或模型输入，可指定部件、范围、精度 |
| `Tripo/Tripo-MeshCompletion` | 拆分后部件的 AI 补齐 / 快速封口 |
| `Tripo/Tripo-Retopology` | 高模减面、LOD 制作，支持四边面 |
| `Tripo/Tripo-ConvertFormat` | 主流 3D 格式互转，保留结构与材质信息 |

### 3. 骨骼与动画

| 模型 | 能力 |
| --- | --- |
| `Tripo/Tripo-RigCheck` | 检测模型是否满足自动绑骨要求，判断适用骨骼类型 |
| `Tripo/Tripo-AutoRig` | 基于 UniRig 算法自动骨骼生成、定位与蒙皮绑定 |
| `Tripo/Tripo-AnimationRetarget` | 100 套预制动画重定向到已绑骨模型，自动适配体型差异 |

推荐调用顺序：`RigCheck` → `AutoRig` → `AnimationRetarget`。

## 计费

### 生成类模型（基础项 + 附加项）

基础项每次调用**只计其中一项**，附加项按需开启并在基础项上**累加**。

| 计费项 | H3.1（积分/次） | P1.0（积分/次） |
| --- | --- | --- |
| 文生 3D（不含贴图，基础项） | 10 | 30 |
| 单图生 3D（不含贴图，基础项） | 20 | 40 |
| 多图生 3D（不含贴图，基础项） | 20 | 40 |
| 标准贴图 2K（附加项） | 10 | 10 |
| 高清贴图 4K（附加项） | 20 | 20 |
| 超清贴图 8K（附加项） | 30 | 30 |
| 高精度几何 Ultra（附加项） | 20 | — |
| 四边面网格（附加项） | 5 | — |
| 智能低模（附加项） | 10 | — |
| 分部件生成（附加项） | 20 | — |

计费示例：H3.1 单图生 3D + 4K 贴图 + 高精度几何 = 20 + 20 + 20 = 60 积分 ≈ 4.2 元。

> **注意**：P1.0 虽然主打「更快」，但基础项单价高于 H3.1（文生 3D 30 vs 10、图生 3D 40 vs 20）。选型时不要以速度推断价格。

### 其他模型（单一计费项）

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

> **注意**：`AnimationRetarget` 的计费单位是「每个动画」而非「每次调用」，一次请求返回多个动画时费用按动画数量累加，做预算估算时需特别处理。`RigCheck` 单价为 0 积分，可作为绑骨前的免费前置校验。

以上均为调用原价，不含限时优惠；实际优惠以[百炼控制台模型市场](https://bailian.console.aliyun.com/cn-beijing/model/market)为准。

## 限流与并发共享

所有 3D 模型的 **RPM 均为 300**（华北2 北京）。默认并发数按功能组分池，**同组模型共享配额**：

| 并发池 | 默认并发 | 包含模型 |
| --- | --- | --- |
| 高精度生成 | 10 | H3.1 |
| 快速生成 | 5 | P1.0 |
| Splat 生成 | 5 | ImageToSplat |
| 贴图 / 格式转换 | 5 | Texture、ConvertFormat |
| 网格处理 | 10 | Segmentation、SmartSegmentation、MeshCompletion、Retopology |
| 骨骼动画 | 10 | RigCheck、AutoRig、AnimationRetarget |

工程含义：

- 网格处理链路（分割 → 补全 → 重拓扑）串行调用时，同一时刻只能占用该池的 10 个并发，不要按「每个模型 10 并发」做容量估算。
- 贴图与格式转换共享 5 并发，批量导出资产时容易成为瓶颈，建议做队列与退避重试。
- 各池独立，生成任务与后处理任务可并行调度。

## 使用方式

后处理与动画类模型均提供独立的 API 参考文档，位于 `model-api-reference/3d-generation/tripo-api-reference/` 下：

- 生成类：`tripo-generation-api-reference/tripo-image-to-splat-api-reference`
- 后处理类：`tripo-post-processing-api-reference/` 下的 `tripo-texture`、`tripo-segmentation`、`tripo-smart-segmentation`、`tripo-mesh-completion`、`tripo-retopology`、`tripo-convert-format`
- 动画类：`tripo-animation-api-reference/` 下的 `tripo-rig-check`、`tripo-auto-rig`、`tripo-animation-retarget`

例如格式转换的调用细节参见 [Tripo/Tripo-ConvertFormat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-convert-format.md) 中的「调用方式」章节。

> **注意**：原始文档中 `Tripo-H3.1`、`Tripo-P1.0` 两页未列出「调用方式」章节，仅 `ImageToSplat` 及后处理/动画类模型给出了 API 参考链接。H3.1/P1.0 的请求参数需另行查阅 Tripo 生成类 API 文档确认。

## 限制与注意事项

- **上下文长度不适用**：所有 3D 模型的最大输入长度、最大输出长度、上下文长度在文档中均标注为 `—`，这些是 LLM 概念，对 3D 生成无意义；实际输入约束（图片尺寸/格式、网格面数上限等）需查对应 API 参考。
- **地域限制**：当前仅在华北2（北京）提供，价格与限流数据也只覆盖该地域。
- **输出格式**：`ImageToSplat` 输出 `.splat`，需使用支持 Gaussian Splatting 的查看器/渲染器加载，与传统 mesh 管线不通用；mesh 资产跨引擎使用请走 `ConvertFormat`。
- **功能重叠**：H3.1 的附加项「四边面网格」（5 积分）、「智能低模」（10 积分）与独立模型 `Retopology`（v1.0 10 积分 / v2.0 30 积分）能力相近，「分部件生成」（20 积分）与 `Segmentation`（40 积分）/`SmartSegmentation`（55~85 积分）亦有重叠。生成阶段一次性开启附加项通常比事后调用独立模型更省积分，但可控性较低，需按工作流权衡。
- **分割精度选择**：`Segmentation` 为全自动、三档精度、40 积分固定价；需要按语义指定部件时才用 `SmartSegmentation`，其图片输入（85）明显贵于模型输入（55），已有 mesh 时优先传模型。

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


