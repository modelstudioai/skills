# get started with models model list world model

百炼世界模型（World Model）是一类以多模态输入（文本 / 图像）生成可交互世界场景、并以视频流形式实时输出的模型。当前模型列表收录 HappyOyster 系列的三个模型：`happyoyster-1.0-adventure`（探索）、`happyoyster-1.0-directing`（导演）、`happyoyster-1.0-acting`（角色演绎），三者的推理服务供应商均为阿里云百炼。本页汇总它们的能力差异、地域可用性、计费项与限制，便于选型和成本估算。

## 支持的模型与能力

模型清单见 [世界模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model.md)。

| 模型 | 定位 | 输入 / 输出模态 | 实时交互 | 衍生世界创建 | 时间线控制 |
| --- | --- | --- | --- | --- | --- |
| `happyoyster-1.0-adventure` | 开放式世界探索，通过位移与镜头控制进行沉浸式无边探索 | Text / Image → Video | 支持 | 支持 | **不支持** |
| `happyoyster-1.0-directing` | 开放式世界沉浸演绎，任意时刻用文本驱动世界实时演绎生成 | Text / Image → Video | 支持 | 支持 | 支持 |
| `happyoyster-1.0-acting` | 角色演绎，生成指定人设风格的角色与场景，用文本驱动角色实时互动 | Text / Image → Video（文档未列能力表） | 支持（描述） | 文档未列 | 文档未列 |

选型建议：

- 只需要「走进去看」的自由探索（位移 + 镜头）→ adventure。
- 需要在运行过程中用文本持续改变世界剧情、且需要时间线控制 → directing。
- 需要固定人设的角色对话 / 演绎 → acting。

> **注意**：[happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md) 目前处于**邀测阶段**，需申请开通后才能调用；其文档未提供「模型能力」表，上表中该行的能力项由模型简介推断，接入前请以控制台或商务对接确认为准。

## 地域可用性

| 模型 | 华北2（北京） | 新加坡（部署范围：国际） | 美国·弗吉尼亚（部署范围：全球） |
| --- | --- | --- | --- |
| `happyoyster-1.0-adventure` | ✅ | ✅ | ✅ |
| `happyoyster-1.0-directing` | ❌ | ✅ | ✅ |
| `happyoyster-1.0-acting` | ❌（邀测） | ✅ | ✅ |

> **注意**：只有 adventure 在华北2（北京）提供能力与价格；directing / acting 的文档仅列出新加坡与美国（弗吉尼亚）。若业务必须部署在中国内地地域，当前只能选择 adventure。

## 关键参数与计费项

世界模型的计费不是按 token，而是按「世界创建次数 + 指令注入次数 + 世界体验时长（按分辨率）」计量。

| 计费项 | 含义 | 单位 | 涉及模型 |
| --- | --- | --- | --- |
| 世界创建 | 由文本 / 图像初始化一个世界 | 每次 | 全部 |
| 世界创建（无参考图 / 有参考图） | directing 区分是否传入参考图，价格差异极大 | 每次 | directing |
| 指令注入 | 运行中注入文本指令驱动世界 / 角色演绎 | 每次 | directing、acting |
| 世界体验（480P / 720P） | 实时视频输出时长 | 每秒 | 全部（adventure 仅列 480P） |

### 华北2（北京）· adventure

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 世界创建 | 0.05 | 每次 |
| 世界体验（480P） | 0.2 | 每秒 |

### 新加坡（国际）

| 计费项 | adventure | directing | acting |
| --- | --- | --- | --- |
| 世界创建 | 0.056146398 / 次 | — | 0.056146398 / 次 |
| 世界创建（无参考图） | — | 2.269918662 / 次 | — |
| 世界创建（有参考图） | — | 0.056146398 / 次 | — |
| 指令注入 | — | 0.112292796 / 次 | 0.056146398 / 次 |
| 世界体验（480P） | 0.224586 / 秒 | 0.393025 / 秒 | 0.224586 / 秒 |
| 世界体验（720P） | — | 0.625631 / 秒 | 0.336878 / 秒 |

### 美国·弗吉尼亚（全球）

| 计费项 | adventure | directing | acting |
| --- | --- | --- | --- |
| 世界创建 | 0.05 / 次 | — | 0.05 / 次 |
| 世界创建（无参考图） | — | 2 / 次 | — |
| 世界创建（有参考图） | — | 0.05 / 次 | — |
| 指令注入 | — | 0.1 / 次 | 0.05 / 次 |
| 世界体验（480P） | 0.2 / 秒 | 0.35 / 秒 | 0.2 / 秒 |
| 世界体验（720P） | — | 0.55 / 秒 | 0.3 / 秒 |

成本要点：

- **体验时长是主要成本**。以 directing 美国地域 720P 为例，0.55 元/秒 ≈ 33 元/分钟，长会话需做时长上限与超时自动断开。
- **directing 尽量传参考图**：无参考图创建 2 元/次 vs 有参考图 0.05 元/次，相差 40 倍。
- 上表为**原价**，不含限时优惠；实际折扣以[百炼控制台模型广场](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/all)为准。

> **注意**：国际 / 全球地域的价格在原文中同样以「元」标注（如新加坡 480P 为 0.224586 元/秒），并非美元；这些数值是人民币基准价按汇率换算的结果，做预算时不要按 USD 解读。

## 使用方式

三篇模型文档均为「模型卡」性质，只描述能力、价格与限流，**未包含 API 端点、请求体字段与 SDK 示例**。可确认的调用生命周期（由计费项推导）为：

1. **世界创建**：提交文本 [prompt](prompt.md)，可选提交参考图（directing 强烈建议带图），获得一个可交互世界会话。
2. **世界体验**：以视频流方式消费输出，按秒计费；adventure 在此阶段通过位移与镜头控制交互，directing / acting 支持 720P 输出。
3. **指令注入**（directing / acting）：在体验过程中的任意时刻注入文本指令，驱动世界剧情或角色行为；directing 还支持时间线控制。
4. **衍生世界创建**：三个模型的能力表（adventure / directing）均标注支持，可基于已有世界派生新世界。

具体接口定义、鉴权方式与流式协议请查阅百炼「世界模型」API 参考及控制台模型详情页，不要按通用文本生成 / 视频生成接口的参数直接套用。

## 限制与注意事项

- **上下文长度未公布**：三个模型的「最大输入长度 / 最大输出长度 / 上下文长度」在原文中均为 `—`，无法据此约束 [prompt](prompt.md) 长度，建议自行做输入截断与重试。
- **RPM 未公布**：三个模型在所有地域的 RPM 均为 `—`。高并发场景需先与百炼确认配额，并实现退避重试。
- **adventure 不支持时间线控制**，且价格表仅列出 480P；若需要 720P 或时间线编排，请改用 directing / acting。
- **acting 为邀测模型**，能力表缺失、无北京地域，生产接入前需确认可用性与 SLA。
- **地域与部署范围**：新加坡为「国际」、美国（弗吉尼亚）为「全球」，跨境调用需评估网络时延——世界模型是实时交互场景，时延对体验影响远大于离线生成任务。

> **注意**：adventure 的新加坡 / 美国能力表未列出「时间线控制」行，而北京表明确标注「不支持」。应理解为该模型整体不支持时间线控制，而非国际地域额外具备该能力。

## 参考模型卡

- [happyoyster-1.0-adventure](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-adventure.md)：探索型世界模型，唯一覆盖华北2（北京）的模型。
- [happyoyster-1.0-directing](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-directing.md)：导演型世界模型，支持时间线控制与 720P，区分有 / 无参考图创建价格。

## 来源文档

- [happyoyster-1.0-adventure](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-adventure.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-adventure)
- [世界模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-world-model)
- [happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-acting)
- [happyoyster-1.0-directing](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-directing.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-directing)


