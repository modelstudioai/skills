# get started with models model list world model

百炼平台的世界模型系列（HappyOyster）提供了基于多模态输入的实时交互式视频生成能力，支持开放式世界探索、沉浸式演绎及角色互动。该系列包含 Adventure、Directing 和 Acting 三个子模型，分别适用于不同的交互场景，目前主要部署在新加坡和美国（弗吉尼亚）区域，部分功能在华北2（北京）区域可用。开发者可通过文本或图像输入创建世界，并通过实时指令控制镜头移动、剧情走向或角色行为。

## 支持的模型与功能差异

世界模型系列由 [happyoyster-1.0-adventure](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-adventure.md)、[happyoyster-1.0-directing](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-directing.md) 和 [happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md) 组成，各模型的核心定位如下：

| 模型名称 | 核心定位 | 关键特性 | 状态 |
| :--- | :--- | :--- | :--- |
| **happyoyster-1.0-adventure** | 实时交互、可探索互动的开放式世界 | 支持位移和镜头控制的沉浸式无边探索；不支持时间线控制。 | 正式可用 |
| **happyoyster-1.0-directing** | 实时交互、可沉浸演绎的开放式世界 | 支持通过文本驱动世界实时演绎；支持时间线控制。 | 正式可用 |
| **happyoyster-1.0-acting** | 实时交互的角色演绎 | 基于指定人设风格生成角色和场景；通过文本驱动角色互动。 | **邀测阶段** |

> **注意**：根据文档描述，`happyoyster-1.0-adventure` 在华北2（北京）区域明确标注“时间线控制”为“不支持”，而 `happyoyster-1.0-directing` 在新加坡和美国区域均支持“时间线控制”。若需使用时间线回溯或编辑功能，请优先选择 Directing 模型并确认所在区域的支持情况。

## 关键参数与能力矩阵

所有世界模型均接受 **Text** 和 **Image** 作为输入模态，输出模态均为 **Video**。以下是各模型在不同区域的能力支持详情：

### happyoyster-1.0-adventure
*   **华北2（北京）**：支持实时交互、衍生世界创建；**不支持**时间线控制。
*   **新加坡 / 美国（弗吉尼亚）**：支持实时交互、衍生世界创建。

### happyoyster-1.0-directing
*   **新加坡 / 美国（弗吉尼亚）**：支持实时交互、衍生世界创建、**时间线控制**。
*   *注：当前文档未列出该模型在华北2（北京）的具体能力表，建议以控制台实际开通情况为准。*

### happyoyster-1.0-acting
*   **新加坡 / 美国（弗吉尼亚）**：支持角色演绎相关功能。
*   *注：由于处于邀测阶段，具体能力细节可能随版本迭代调整，请参考最新 API 文档。*

## 计费标准

世界模型的计费主要由“世界创建”、“指令注入”（仅部分模型）和“世界体验时长”构成。价格因区域和分辨率而异。以下为原价参考（单位：人民币元）：

### happyoyster-1.0-adventure
| 区域 | 世界创建 (每次) | 世界体验 480P (每秒) |
| :--- | :--- | :--- |
| 华北2（北京） | 0.05 | 0.2 |
| 新加坡 | ~0.056 | ~0.225 |
| 美国（弗吉尼亚） | 0.05 | 0.2 |

### happyoyster-1.0-directing
| 区域 | 世界创建 (无/有参考图) | 指令注入 (每次) | 世界体验 480P/720P (每秒) |
| :--- | :--- | :--- | :--- |
| 新加坡 | ~2.27 / ~0.056 | ~0.112 | ~0.393 / ~0.626 |
| 美国（弗吉尼亚） | 2.0 / 0.05 | 0.1 | 0.35 / 0.55 |

### happyoyster-1.0-acting
| 区域 | 世界创建 (每次) | 指令注入 (每次) | 世界体验 480P/720P (每秒) |
| :--- | :--- | :--- | :--- |
| 新加坡 | ~0.056 | ~0.056 | ~0.225 / ~0.337 |
| 美国（弗吉尼亚） | 0.05 | 0.05 | 0.2 / 0.3 |

> **注意**：`happyoyster-1.0-directing` 在无参考图情况下创建世界的成本显著高于其他模型（约 2 元/次 vs 0.05 元/次），请在规划预算时特别注意此差异。此外，所有价格不包含限时优惠，请以 [百炼控制台](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/all) 实时显示为准。

## 限制与注意事项

1.  **上下文限制**：目前所有世界模型文档中，“最大输入长度”、“最大输出长度”及“上下文长度”均标记为 `—`，表明这些传统 LLM 指标不适用于视频生成模型，或尚未公开具体数值。实际使用中应关注视频生成的时长限制而非 Token 数量。
2.  **限流策略**：各区域的 RPM（每分钟请求数）限制目前在文档中未明确给出具体数值（显示为 `—`）。对于高并发场景，建议提前联系阿里云技术支持申请配额提升。
3.  **模型可用性**：`happyoyster-1.0-acting` 目前处于**邀测阶段**，非白名单用户可能无法直接调用。如需使用，请先申请内测资格。
4.  **区域差异**：不同区域的功能支持存在细微差别（如时间线控制仅在 Directing 模型的部分区域支持，Adventure 模型在北京不支持时间线控制）。开发前请务必确认目标部署区域的能力列表。

## 来源文档

- [世界模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-world-model)
- [happyoyster-1.0-adventure](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-adventure.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-adventure)
- [happyoyster-1.0-directing](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-directing.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-directing)
- [happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-acting)


