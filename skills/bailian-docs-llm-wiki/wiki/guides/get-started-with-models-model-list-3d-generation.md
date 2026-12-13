# get started with models model list 3d generation

百炼平台的 3D 生成能力由 Tripo 系列模型提供，覆盖「资产生成 → 后处理 → 骨骼动画」的完整链路，共 12 个模型，推理服务供应商均为 Tripo，当前仅在**华北2（北京）**地域提供。所有模型按调用次数以积分计费（**1 积分 = 0.07 元**），生成类模型采用「基础项 + 附加项」累加计费，后处理与动画类模型按功能档位单独计费。完整模型清单见 [3D模型生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation.md)。

## 一、模型分类与能力

### 1. 资产生成

| 模型 | 输入 | 输出/定位 |
| --- | --- | --- |
| `Tripo/Tripo-H3.1` | 文本 / 单图 / 多图 | 高精度模型，200 亿参数级，支持十亿体素级分辨率、最高 200 万面；适合高质量视觉制作、3D 打印 |
| `Tripo/Tripo-P1.0` | 文本 / 单图 / 多图 | 约 2 秒生成，专业级干净拓扑、引擎可直接使用；适合游戏、Web3D、UGC 实时场景 |
| `Tripo/Tripo-ImageToSplat` | 单张图片 | 3D Gaussian Splat（`.splat`），用于实时渲染与真实感场景重建 |

选型建议：追求几何/纹理细节与参考图还原度选 H3.1（详见 [Tripo/Tripo-H3.1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-h3-1.md)）；追求生成速度与开箱即用的实时管线选 P1.0（详见 [Tripo/Tripo-P1.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-p1-0.md)）；需要 Gaussian Splatting 表示而非网格时使用 ImageToSplat。

### 2. 后处理

| 模型 | 功能 | 关键说明 |
| --- | --- | --- |
| `Tripo/Tripo-Texture` | 为白模生成材质贴图 | 支持文字或图片输入，PBR 材质，2K/4K/8K 三档 |
| `Tripo/Tripo-Segmentation` | AI 网格分割 | 三档分割精度，无需分件/拓扑经验 |
| `Tripo/Tripo-SmartSegmentation` | 语义可控分割 | 支持图片或模型输入，可指定部件、控制分割范围与精度 |
| `Tripo/Tripo-MeshCompletion` | 拆分后部件补全 | AI 补全 / 快速封口两种模式 |
| `Tripo/Tripo-Retopology` | 高模减面、重拓扑 | v1.0 基础 / v2.0 智能，支持四边面，用于 LOD 制作 |
| `Tripo/Tripo-ConvertFormat` | 3D 格式互转 | 基础 / 高级两档，保留结构与材质信息 |

### 3. 骨骼与动画

| 模型 | 功能 | 关键说明 |
| --- | --- | --- |
| `Tripo/Tripo-RigCheck` | 可绑骨检查 | 判断模型是否满足自动绑骨要求并推荐骨骼类型，**免费** |
| `Tripo/Tripo-AutoRig` | 自动绑骨 | 基于 UniRig 算法，自动完成骨骼生成、定位与蒙皮 |
| `Tripo/Tripo-AnimationRetarget` | 动画重定向 | 100 套预制动画，自动适配骨骼结构与体型差异 |

典型链路：`H3.1/P1.0 生成 → Segmentation/SmartSegmentation 分割 → MeshCompletion 补全 → Retopology 减面 → Texture 贴图 → RigCheck → AutoRig → AnimationRetarget → ConvertFormat 导出`。

## 二、关键参数与计费

### 生成类模型（基础项每次只计一项，附加项按需累加）

| 计费项 | H3.1（积分/次） | P1.0（积分/次） |
| --- | --- | --- |
| 文生 3D（不含贴图） | 10 | 30 |
| 单图生 3D（不含贴图） | 20 | 40 |
| 多图生 3D（不含贴图） | 20 | 40 |
| 标准贴图 2K | 10 | 10 |
| 高清贴图 4K | 20 | 20 |
| 超清贴图 8K | 30 | 30 |
| 高精度几何（Ultra） | 20 | 不支持 |
| 四边面网格 | 5 | 不支持 |
| 智能低模 | 10 | 不支持 |
| 分部件生成 | 20 | 不支持 |

计费示例：H3.1 单图生 3D + 4K 贴图 = 20 + 20 = 40 积分 = 2.8 元。

> **注意**：原始文档中高精度模型 H3.1 的基础项单价（10/20/20）低于主打速度的 P1.0（30/40/40），与常规定价直觉相反，可能为阶段性定价或文档未同步。上线前请以[百炼控制台模型市场](https://bailian.console.aliyun.com/cn-beijing/model/market)的实际价格与活动优惠为准。

### 其他模型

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

> **注意**：`AnimationRetarget` 的计费单位是「每个动画」而非「每次调用」，一次请求重定向多个动画会按动画数量累计计费，批量调用时需据此估算成本。

## 三、使用方式

各模型通过对应的 Tripo API 调用，API 参考按能力分为三组：

- **生成类**：`tripo-generation-api-reference`（如 Tripo-图片生成 Gaussian Splat，入口见 [Tripo/Tripo-ImageToSplat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-image-to-splat.md)）
- **后处理类**：`tripo-post-processing-api-reference`（贴图、分割、智能分割、网格补全、重拓扑、格式转换）
- **动画类**：`tripo-animation-api-reference`（可绑骨检查、自动绑骨、动画重定向）

调用要点：

1. 在百炼控制台开通 Tripo 系列模型并获取 API Key，地域选择华北2（北京）。
2. 生成与后处理均为异步任务型接口，需按「提交任务 → 轮询任务状态 → 获取产物 URL」的方式集成，产物为模型文件或 `.splat` 文件。
3. 后处理接口以生成结果的模型标识/文件作为输入，建议在业务侧持久化任务 ID 与产物映射，便于串联多步流水线。
4. 自动绑骨前先调用免费的 `RigCheck` 判定可绑骨性与骨骼类型，可避免无效的 25 积分绑骨调用。

> **注意**：`Tripo-H3.1` 与 `Tripo-P1.0` 的模型介绍页未列出「调用方式」章节，其具体请求参数需查阅 Tripo 生成类 API 参考文档，不要直接套用 ImageToSplat 的参数结构。

## 四、限流与并发

所有 12 个模型的 **RPM 均为 300**（华北2 北京），默认并发数分两类，且部分模型**共享同一并发池**：

| 并发池 | 默认并发 | 涉及模型 |
| --- | --- | --- |
| 高精度生成 | 10 | H3.1 |
| 快速生成 | 5 | P1.0 |
| Splat 生成 | 5 | ImageToSplat |
| 贴图/转换池 | 5 | Texture、ConvertFormat |
| 网格处理池 | 10 | Segmentation、SmartSegmentation、MeshCompletion、Retopology |
| 动画池 | 10 | RigCheck、AutoRig、AnimationRetarget |

工程建议：

- 共享并发池内的模型需**合并统计在途任务数**，例如同时跑分割与重拓扑时，总并发上限为 10 而非各 10。
- 客户端应实现队列 + 指数退避重试，避免瞬时提交超过并发上限导致任务被拒。
- RPM 300 是请求频率上限，与并发上限是两个独立约束，长耗时任务通常先受并发限制。

## 五、限制与注意事项

- **地域限制**：目前仅华北2（北京）提供上述模型与价格，其他地域不可用。
- **上下文限制不适用**：所有 3D 模型文档中的「最大输入长度 / 最大输出长度 / 上下文长度」均为 `—`，这类 LLM 指标对 3D 模型无意义，不要据此设计输入截断逻辑；输入图片尺寸、面数上限等约束需查阅对应 API 参考。
- **能力边界**：P1.0 的附加项仅支持贴图，不提供 Ultra 高精度几何、四边面、智能低模、分部件生成；若管线依赖这些能力，须使用 H3.1 或配合 Retopology / Segmentation 后处理补齐。
- **输出格式差异**：ImageToSplat 输出 `.splat`，不是网格，无法直接进入网格后处理与绑骨链路，需使用主流 Gaussian Splat 查看器/渲染器加载。
- **绑骨前置条件**：AnimationRetarget 只接受**已绑定骨骼**的模型，未绑骨模型需先经 RigCheck + AutoRig。
- **价格时效性**：文档价格均为原价，不含限时优惠；积分与人民币换算固定为 1:0.07，实际结算请以控制台账单为准。

## 来源文档

- [3D模型生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-3d-generation)
- [Tripo/Tripo-P1.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-p1-0.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-p1-0)
- [Tripo/Tripo-ImageToSplat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-image-to-splat.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-image-to-splat)
- [Tripo/Tripo-H3.1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-h3-1.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-h3-1)
- [Tripo/Tripo-Segmentation](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-segmentation.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-segmentation)
- [Tripo/Tripo-SmartSegmentation](../../raw/_short/tripo-smart-segmentation-ede2d50d94145a12.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-smart-segmentation)
- [Tripo/Tripo-Texture](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-texture.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-texture)
- [Tripo/Tripo-Retopology](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-retopology.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-retopology)
- [Tripo/Tripo-MeshCompletion](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-mesh-completion.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-mesh-completion)
- [Tripo/Tripo-ConvertFormat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-convert-format.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-convert-format)
- [Tripo/Tripo-AnimationRetarget](../../raw/_short/tripo-animation-retarget-5b2d9f1a09e22c56.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-retarget)
- [Tripo/Tripo-RigCheck](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-rig-check.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-rig-check)
- [Tripo/Tripo-AutoRig](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-auto-rig.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-auto-rig)


