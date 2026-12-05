# get started with models model list 3d generation

百炼平台提供由 Tripo 驱动的 3D 模型生成与后处理能力，涵盖从文本/图片生成 3D 资产、贴图生成、网格分割与补全、重拓扑、格式转换到自动绑骨与动画重定向的完整工作流。所有模型均部署于华北2（北京）区域，以积分计费（1 积分 = 0.07 元），统一限流 RPM 为 300。本文汇总各模型的功能定位、价格与并发限制，帮助开发者快速选型与集成。

---

## 支持的模型一览

根据 [3D模型生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation.md) 目录，当前共提供 12 个模型，按功能可分为三大类：

### 3D 资产生成

| 模型 | 功能 | 适用场景 |
|------|------|----------|
| **Tripo-H3.1** | 高精度 3D 生成，200 亿参数，支持十亿体素级分辨率、最高 200 万面 | 高质量视觉制作、3D 打印 |
| **Tripo-P1.0** | 快速 3D 生成，约 2 秒出结果，专业级拓扑 | 游戏、Web3D、实时交互、UGC |
| **Tripo-ImageToSplat** | 单图生成 3D Gaussian Splat（.splat 格式） | 实时渲染、真实感场景重建 |

### 后处理

| 模型 | 功能 |
|------|------|
| **Tripo-Texture** | AI 贴图生成，支持 PBR/8K 材质 |
| **Tripo-Segmentation** | 自动网格分割，三档精度 |
| **Tripo-SmartSegmentation** | 语义控制智能分割，支持图片/模型输入 |
| **Tripo-MeshCompletion** | 拆分部件 AI 补齐 / 快速封口 |
| **Tripo-Retopology** | 高模减面重拓扑，支持四边面，v1.0（基础）/ v2.0（智能） |
| **Tripo-ConvertFormat** | 多格式互转，保留结构与材质信息 |

### 骨骼与动画

| 模型 | 功能 |
|------|------|
| **Tripo-RigCheck** | 可绑骨检查（免费），判断模型是否满足绑骨条件 |
| **Tripo-AutoRig** | 基于 UniRig 算法自动绑骨与蒙皮 |
| **Tripo-AnimationRetarget** | 100 套预制动画重定向至已绑骨模型 |

---

## 关键参数与价格

### 生成模型对比

详细参数见 [Tripo/Tripo-H3.1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-h3-1.md) 和 [Tripo/Tripo-P1.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-p1-0.md)。

| 计费项 | H3.1（积分） | P1.0（积分） |
|--------|-------------|-------------|
| 文生 3D（不含贴图） | 10 | 30 |
| 单图生 3D（不含贴图） | 20 | 40 |
| 多图生 3D（不含贴图） | 20 | 40 |
| 标准贴图（2K）附加 | +10 | +10 |
| 高清贴图（4K）附加 | +20 | +20 |
| 超清贴图（8K）附加 | +30 | +30 |
| 高精度几何（Ultra）附加 | +20 | — |
| 四边面网格附加 | +5 | — |
| 智能低模附加 | +10 | — |
| 分部件生成附加 | +20 | — |

> **注意**：H3.1 的基础生成价格低于 P1.0，但 H3.1 侧重精度与细节，P1.0 侧重速度与引擎可用拓扑。两者定位不同，不应仅按价格选型。H3.1 默认并发数为 10，P1.0 为 5。

### 后处理与动画价格速查

| 模型 | 计费项 | 积分/次 |
|------|--------|---------|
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

---

## 并发与限流

所有模型 RPM 均为 **300**。默认并发数按共享组划分：

| 共享组 | 包含模型 | 默认并发数 |
|--------|----------|-----------|
| 独立 | Tripo-H3.1 | 10 |
| 独立 | Tripo-P1.0 | 5 |
| 独立 | Tripo-ImageToSplat | 5 |
| 贴图 + 格式转换 | Texture, ConvertFormat | 5（共享） |
| 网格处理 | Segmentation, SmartSegmentation, MeshCompletion, Retopology | 10（共享） |
| 骨骼动画 | RigCheck, AutoRig, AnimationRetarget | 10（共享） |

> **注意**：同一共享组内的模型共用并发额度。例如同时调用 Segmentation 和 Retopology 时，总并发不能超过 10。设计批量管线时需注意调度。

---

## 使用方式

各模型通过百炼 API 异步调用，典型流程：

1. **提交任务** — 调用对应模型的创建接口，传入文本 prompt 或图片 URL / 模型文件
2. **轮询状态** — 查询任务 ID 获取进度
3. **获取结果** — 任务完成后下载生成的 3D 文件

具体 API 参考：

- 生成类：参见 [Tripo/Tripo-ImageToSplat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-image-to-splat.md) 中的调用方式链接
- 后处理类：Texture / Segmentation / SmartSegmentation / MeshCompletion / Retopology / ConvertFormat 各有独立 API Reference
- 动画类：RigCheck → AutoRig → AnimationRetarget 构成标准绑骨动画管线

### 推荐工作流示例

```
文本/图片 → H3.1 或 P1.0 生成基础网格
         → Texture 生成贴图
         → Segmentation 分割部件
         → MeshCompletion 补齐部件
         → Retopology 减面优化
         → ConvertFormat 导出目标格式
         → RigCheck 检查 → AutoRig 绑骨 → AnimationRetarget 添加动画
```

---

## 限制与注意事项

- **区域限制**：当前所有 3D 生成模型仅部署于华北2（北京）。
- **上下文长度**：所有模型的上下文限制字段均为"—"，表示不适用传统 token 限制，输入约束以各 API 文档为准。
- **计费规则**：生成模型（H3.1 / P1.0）基础项每次只计一项，附加项按需累加；后处理模型按单次调用独立计费。
- **Gaussian Splat 输出**：ImageToSplat 输出 `.splat` 格式，需使用支持 Gaussian Splatting 的查看器/渲染器加载，与传统 mesh 格式不兼容。
- **绑骨前置检查**：建议在调用 AutoRig 前先调用免费的 RigCheck，确认模型满足绑骨条件，避免无效计费。
- **活动优惠**：文档所列价格为原价，实际可能存在限时优惠，以百炼控制台为准。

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


