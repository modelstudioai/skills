# get started with models model list world model

百炼平台的世界模型（World Model）系列基于多模态输入（文本/图像）生成可实时交互的虚拟世界场景，输出为视频流。当前提供三个模型变体，分别面向开放探索、导演式演绎和角色互动三种使用场景。本文汇总各模型的能力差异、部署区域、计费方式和关键限制，帮助开发者快速选型。

## 支持的模型

根据[世界模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model.md)目录，当前共有三个模型：

| 模型 ID | 定位 | 核心差异 |
|---|---|---|
| `happyoyster-1.0-adventure` | 开放式世界探索 | 通过位移和镜头控制进行沉浸式无边探索；不支持时间线控制 |
| `happyoyster-1.0-directing` | 导演式世界演绎 | 支持时间线控制，可在任意时刻通过文本驱动世界实时演绎 |
| `happyoyster-1.0-acting` | 角色演绎互动 | 生成指定人设风格的角色，通过文本驱动角色实时互动 |

> **注意**：`happyoyster-1.0-acting` 目前处于**邀测阶段**，需申请开通后方可使用。详见 [happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md)。

## 模型能力对比

所有模型的输入模态均为 **Text + Image**，输出模态均为 **Video**。推理服务供应商统一为阿里云百炼。

| 能力项 | adventure | directing | acting |
|---|---|---|---|
| 实时交互 | ✅ | ✅ | ✅ |
| 衍生世界创建 | ✅ | ✅ | — (文档未列出) |
| 时间线控制 | ❌ | ✅ | — (文档未列出) |

> **注意**：[happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md) 的原始文档中未提供"模型能力"表格，上表中 acting 列的部分能力状态无法确认，请以控制台实际表现或联系技术支持为准。

## 部署区域

| 模型 | 华北2（北京） | 新加坡（国际） | 美国·弗吉尼亚（全球） |
|---|---|---|---|
| adventure | ✅ | ✅ | ✅ |
| directing | ❌ | ✅ | ✅ |
| acting | ❌ | ✅ | ✅ |

> **注意**：仅 `adventure` 在华北2（北京）区域可用。`directing` 和 `acting` 的原始文档中均未列出北京区域的部署信息。如需国内低延迟访问，当前只能选择 adventure。

## 计费说明

所有价格均为调用原价（单位：人民币元），不含限时优惠。活动价格请前往[百炼控制台模型广场](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/all)查看。

### adventure（以华北2/美国区为例）

| 计费项 | 价格 | 单位 |
|---|---|---|
| 世界创建 | 0.05 | 每次 |
| 世界体验（480P） | 0.2 | 每秒 |

详细区域定价见 [happyoyster-1.0-adventure](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-adventure.md)。

### directing（以美国区为例）

| 计费项 | 价格 | 单位 |
|---|---|---|
| 世界创建（无参考图） | 2.0 | 每次 |
| 世界创建（有参考图） | 0.05 | 每次 |
| 指令注入 | 0.1 | 每次 |
| 世界体验（480P） | 0.35 | 每秒 |
| 世界体验（720P） | 0.55 | 每秒 |

> **注意**：directing 模型在**无参考图**时世界创建费用显著高于有参考图（约 40 倍）。建议尽量提供参考图以降低成本。详见 [happyoyster-1.0-directing](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-directing.md)。

### acting（以美国区为例）

| 计费项 | 价格 | 单位 |
|---|---|---|
| 世界创建 | 0.05 | 每次 |
| 指令注入 | 0.05 | 每次 |
| 世界体验（480P） | 0.2 | 每秒 |
| 世界体验（720P） | 0.3 | 每秒 |

### 区域价格差异

新加坡区域的价格普遍高于美国（弗吉尼亚）和华北2（北京），例如 adventure 的世界体验（480P）在新加坡为 0.2246 元/秒，而北京和美国均为 0.2 元/秒。选型时需综合考虑延迟与成本。

## 上下文限制与限流

三个模型的上下文限制（最大输入长度、最大输出长度、上下文长度）以及 RPM（每分钟请求数）在原始文档中均标注为 **—**（未公开具体数值）。开发者在实际接入时应关注接口返回的限流错误码，必要时联系百炼技术支持获取配额详情。

## 选型建议

- **需要自由探索大场景** → `adventure`：支持位移和镜头控制，适合游戏化、漫游类应用。
- **需要按剧本/时间线推进叙事** → `directing`：支持时间线控制和文本指令注入，适合影视预览、交互式叙事。
- **需要与特定角色对话互动** → `acting`：聚焦角色人设演绎，适合虚拟角色陪伴、NPC 交互（需申请邀测资格）。

## 来源文档

- [happyoyster-1.0-adventure](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-adventure.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-adventure)
- [世界模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-world-model)
- [happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-acting)
- [happyoyster-1.0-directing](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-directing.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-directing)


