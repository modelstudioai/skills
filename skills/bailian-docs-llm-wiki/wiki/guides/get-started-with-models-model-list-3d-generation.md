# get started with models model list 3d generation

百炼平台提供由 Tripo 驱动的完整 3D 模型生成与后处理服务，涵盖从文本/图片生成 3D 资产、贴图生成、网格分割与补全、重拓扑、格式转换到骨骼绑定与动画重定向的全流程能力。所有模型均部署于华北2（北京）区域，采用积分计费体系（1 积分 = 0.07 元），统一限流为 300 RPM。开发者可根据场景需求选择高精度生成或实时生产管线，并通过后处理 API 对资产进行精细化加工。

---

## 支持的模型与功能概览

平台当前提供 12 个 Tripo 系列模型，按功能可分为三大类：

### 3D 生成模型

| 模型 | 定位 | 核心能力 |
|------|------|----------|
| [Tripo-H3.1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-h3-1.md) | 高精度生成 | 200 亿参数，支持十亿体素级分辨率，最高 200 万面多边形；适用于高质量视觉制作与 3D 打印 |
| [Tripo-P1.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-p1-0.md) | 实时生产管线 | 约 2 秒生成专业级拓扑结构资产；面向游戏、Web3D 等实时交互场景 |
| [Tripo-ImageToSplat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-image-to-splat.md) | Gaussian Splatting | 单张图片生成 `.splat` 格式 3D Gaussian Splat，适用于实时渲染与真实感场景重建 |

H3.1 和 P1.0 均支持**文生 3D、单图生 3D、多图生 3D**三种输入模式。

### 后处理模型

| 模型 | 功能 | 说明 |
|------|------|------|
| [Tripo-Texture](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-texture.md) | AI 贴图 | 为白模生成 PBR 材质贴图，支持 2K/4K/8K 分辨率 |
| [Tripo-Segmentation](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-segmentation.md) | 网格分割 | AI 自动识别并分割模型部件，三档精度可选 |
| [Tripo-SmartSegmentation](../../raw/_short/tripo-smart-segmentation-ede2d50d94145a12.md) | 智能分割 | 支持图片或模型输入，可按语义指定拆分特定部件 |
| [Tripo-MeshCompletion](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-mesh-completion.md) | 网格补全 | 对拆分后的部件进行 AI 自动补齐，支持快速封口 |
| [Tripo-Retopology](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-retopology.md) | 重拓扑 | 高模减面，支持四边面输出，满足 LOD 制作需求 |
| [Tripo-ConvertFormat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-convert-format.md) | 格式转换 | 多种主流 3D 格式互转，保留结构与材质信息 |

### 动画模型

| 模型 | 功能 | 说明 |
|------|------|------|
| [Tripo-RigCheck](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-rig-check.md) | 可绑骨检查 | 检测模型是否满足自动绑骨要求，判断适用骨骼类型（免费） |
| [Tripo-AutoRig](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-auto-rig.md) | 自动绑骨 | 基于 UniRig 算法，自动完成骨骼生成、定位与蒙皮绑定 |
| [Tripo-AnimationRetarget](../../raw/_short/tripo-animation-retarget-5b2d9f1a09e22c56.md) | 动画重定向 | 100 套预制动画，自动适配不同角色骨骼结构与体型差异 |

---

## 计费详情

所有模型价格以积分计，**1 积分折合 0.07 元**。以下仅展示原价，活动优惠请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看。

### 生成模型计费

生成模型采用**基础项 + 附加项**累加计费，每次调用基础项只计其中一项。

**Tripo-H3.1：**

| 计费类型 | 计费项 | 积分 |
|----------|--------|------|
| 基础项 | 文生 3D（不含贴图） | 10 |
| 基础项 | 单图生 3D（不含贴图） | 20 |
| 基础项 | 多图生 3D（不含贴图） | 20 |
| 附加项 | 标准贴图（2K） | 10 |
| 附加项 | 高清贴图（4K） | 20 |
| 附加项 | 超清贴图（8K） | 30 |
| 附加项 | 高精度几何（Ultra） | 20 |
| 附加项 | 四边面网格 | 5 |
| 附加项 | 智能低模 | 10 |
| 附加项 | 分部件生成 | 20 |

**Tripo-P1.0：**

| 计费类型 | 计费项 | 积分 |
|----------|--------|------|
| 基础项 | 文生 3D（不含贴图） | 30 |
| 基础项 | 单图生 3D（不含贴图） | 40 |
| 基础项 | 多图生 3D（不含贴图） | 40 |
| 附加项 | 标准贴图（2K） | 10 |
| 附加项 | 高清贴图（4K） | 20 |
| 附加项 | 超清贴图（8K） | 30 |

> **注意**：P1.0 的基础项单价高于 H3.1（文生 3D：30 vs 10 积分），但 P1.0 不支持高精度几何、四边面网格、智能低模、分部件生成等附加项。选型时需综合考虑速度需求与功能覆盖，而非单纯比较基础价格。

**Tripo-ImageToSplat：** 30 积分/次。

### 后处理与动画模型计费

| 模型 | 计费项 | 积分 |
|------|--------|------|
| Texture | 标准贴图 2K / 高清 4K / 超清 8K | 10 / 20 / 30 |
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

所有模型的 RPM 均为 **300**。默认并发数因模型而异，且部分模型**共享并发池**：

| 并发池 | 默认并发数 | 包含模型 |
|--------|-----------|----------|
| 独立 | 10 | H3.1 |
| 独立 | 5 | P1.0 |
| 独立 | 5 | ImageToSplat |
| 共享池 A | 10 | Segmentation、SmartSegmentation、MeshCompletion、Retopology |
| 共享池 B | 5 | Texture、ConvertFormat |
| 共享池 C | 10 | RigCheck、AutoRig、AnimationRetarget |

> **注意**：共享并发池内的模型合计请求不能超过该池的并发上限。例如同时调用 Segmentation 和 Retopology 时，两者并发总和不得超过 10。在高吞吐场景下需合理调度，避免互相抢占。

---

## 使用方式

各模型通过独立的 API 端点调用，具体接口文档如下：

- **生成类**：参见各模型详情页中的"调用方式"链接，如 [Tripo-ImageToSplat API](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-image-to-splat.md)
- **后处理类**：统一位于 `tripo-post-processing-api-reference` 路径下，包括贴图、分割、智能分割、网格补全、重拓扑、格式转换
- **动画类**：统一位于 `tripo-animation-api-reference` 路径下，包括可绑骨检查、自动绑骨、动画重定向

典型工作流示例：

```
文/图 → H3.1/P1.0 生成 → Texture 贴图 → Segmentation 分割
→ MeshCompletion 补全 → Retopology 减面 → ConvertFormat 导出
→ RigCheck 检查 → AutoRig 绑骨 → AnimationRetarget 动画
```

---

## 限制与注意事项

1. **区域限制**：当前所有 3D 生成模型仅部署于**华北2（北京）**区域。
2. **上下文长度**：所有模型的上下文限制字段均标注为"—"，表示不适用传统 LLM 的 token 上下文概念，输入输出约束请参考各 API 文档。
3. **推理供应商**：全部模型的推理服务均由 **Tripo** 提供。
4. **贴图重复计费**：H3.1/P1.0 的附加项贴图与独立 Texture 模型的贴图价格一致（2K=10, 4K=20, 8K=30）。如果在生成时已开启贴图附加项，无需再单独调用 Texture 模型，避免重复计费。
5. **动画重定向按动画数计费**：AnimationRetarget 的单位是"每个动画"而非"每次调用"，批量重定向时费用会线性增长。
6. **RigCheck 免费但必要**：建议在调用 AutoRig 前先执行 RigCheck（0 积分），确认模型满足绑骨条件，避免无效调用浪费积分。

## 来源文档

- [3D模型生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-3d-generation)
- [Tripo/Tripo-H3.1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-h3-1.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-h3-1)
- [Tripo/Tripo-P1.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-p1-0.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-p1-0)
- [Tripo/Tripo-Segmentation](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-segmentation.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-segmentation)
- [Tripo/Tripo-SmartSegmentation](../../raw/_short/tripo-smart-segmentation-ede2d50d94145a12.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-smart-segmentation)
- [Tripo/Tripo-MeshCompletion](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-mesh-completion.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-mesh-completion)
- [Tripo/Tripo-Retopology](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-retopology.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-retopology)
- [Tripo/Tripo-ConvertFormat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-convert-format.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-convert-format)
- [Tripo/Tripo-ImageToSplat](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-image-to-splat.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-image-to-splat)
- [Tripo/Tripo-RigCheck](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-rig-check.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-rig-check)
- [Tripo/Tripo-AnimationRetarget](../../raw/_short/tripo-animation-retarget-5b2d9f1a09e22c56.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-animation-retarget)
- [Tripo/Tripo-Texture](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-texture.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-texture)
- [Tripo/Tripo-AutoRig](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-3d-generation/tripo-auto-rig.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-auto-rig)


