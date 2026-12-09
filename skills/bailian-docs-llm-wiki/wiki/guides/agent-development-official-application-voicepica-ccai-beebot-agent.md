# agent development official application voicepica ccai beebot agent

客服对话Agent（伶鹊CCAI Beebot Agent）是百炼应用广场提供的官方 LLM 原生应用，基于伶鹊客服场景专属大模型（Qwen 底座），面向企业开发者快速构建带业务流程编排的客服机器人。它提供人设配置、可视化流程技能、高频问答知识三类核心能力，并通过 `BailianChatBot / 2024-11-05` OpenAPI 的 SSE 接口对外集成。本页汇总开通授权、配置要点、API 参数与计费限制，便于开发者直接对接。

## 支持的模型与功能

| 能力 | 说明 |
| --- | --- |
| 内置模型 | **伶鹊对话大模型**（客服场景专属训练，不可替换为其他模型），可调温度系数与上下文轮次 |
| Agent 构建 | 人设（角色/职责/限制条件）、机器人开场白、通用模板插入与人设「优化」 |
| 流程技能 | 可视化编排：回复、判断、API 插件、参数收集节点；回复节点支持固定回复与 [prompt](prompt.md) 指令两种模式 |
| 高频问答知识 | FAQ 库，答案类型支持纯文本/富文本，可设生效时间与相似问法，用于干预文档难以回答的问题 |
| 更多设置 | 通识知识、回复语言（跟随用户 / 仅中文 / 仅英文）、安全拦截与预设话术、模型异常兜底话术 |

产品定位与能力清单见 [产品概述](../../raw/_short/product-overview-voicepica-beebot-agent-1c16370cdb3e121d.md)，完整配置步骤见 [使用指南](../../raw/_short/guidelines-for-use-7d1ef3a3b76dcf95.md)。

## 开通与权限准备

1. **主账号**：在[百炼应用广场 - 客服对话Agent](https://bailian.console.aliyun.com/#/app/app-market/beebot)右上角点击「免费开通」，或通过商品页 `commodityCode=sfm_beebot_public_cn`（regionId `cn-shanghai`）开通。仅开通不产生费用。
2. **RAM 子账号**：需主账号完成两步授权——
   - RAM 控制台创建子账号并授予 `AliyunBailianFullAccess`（资源范围设为账号级别）；
   - 百炼「权限管理」页面添加该 RAM 用户。
3. **API 调用凭证**：使用 RAM 用户的 AccessKey，遵循最小权限原则。OpenAPI 采用 RPC 签名机制（v3），推荐直接使用官方多语言 SDK；自签名场景建议先联系技术支持（钉钉群 147535001692）。详见 [API概览](../../raw/_short/api-bailianchatbot-2024-11-05-overview-25e6e249fcb598a6.md)。

RAM 侧 RamCode 为 `bailianchatbot`，**仅支持服务级授权**，不支持资源 ARN，策略中须写 `"Resource": "*"`；未定义产品级条件关键字。参见 [授权信息](../../raw/_short/api-bailianchatbot-2024-11-05-ram-50beb24b40704ce8.md)。

> **注意**：[授权信息](../../raw/_short/api-bailianchatbot-2024-11-05-ram-50beb24b40704ce8.md) 中的 Action 表为空（「暂无数据」），而 SseChat 接口文档明确列出 `bailianchatbot:SseChat`（访问级别 none、全部资源）。编写自定义策略时以接口文档中的 Action 为准，或直接使用 `AliyunBailianFullAccess`。

## 使用方式

### 控制台构建流程

1. 创建应用：填写应用名称与描述。
2. 配置人设、开场白，绑定知识库（流程技能 + 高频问答）。
3. 新建流程：`知识库管理 > 流程` → 新建 → 编辑进入画布 → 开始节点后添加意图分支 → 按对话逻辑编排节点。编排完成后点击**测试**触发流程完整性检测，按错误提示修正。
4. 流程调试环境：
   - **服务模拟**：API 插件返回 mock 值，适用于外部接口未就绪；
   - **随路参数**：随用户问题传入的外部参数（如呼入号码），可在 API 插件中引用。
5. 右侧对话测试面板开启调试模式，可查看命中的流程技能、收集到的参数与答案来源。
6. 「调用量」页查看 token 消耗；「API」页复制同步后的调用代码。

### API 调用（SseChat）

```http
POST /sse/bailian/chat HTTP/1.1
```

请求参数（详见 [SseChat - 问答接口](../../raw/_short/api-bailianchatbot-2024-11-05-ssechat-380ec6ca1daf7cad.md)）：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `AppId` | string | 是 | 应用 ID，控制台创建/查询，仅支持单个 ID，如 `chatbot-cn-dDmF3jcdVf` |
| `WorkspaceId` | string | 是 | 百炼业务空间标识，如 `llm-g7jspxljq8k909h3` |
| `Utterance` | string | 是 | 用户输入文本 |
| `SessionId` | string | 否 | 会话 ID，用于保持上下文 |
| `SenderId` / `SenderNick` | string | 否 | 访问者 ID / 昵称 |
| `VendorParam` | string | 否 | JSON 字符串形式的随路参数，支持单值、数组、`docLabels` 文档标签 |
| `Command` | string | 否 | `TIMEOUT` 触发超时话术；`GUIDEPOST` 触发流程异步服务 |

外层响应字段为 `RequestId`、`Data`、`Success`、`Message`、`Code`；SSE 流式数据体关键字段：

- `MessageBody.DirectMessageBody.SentenceList[].Content`：答案分段内容，逐段拼接即为完整回复；
- `ContentType`：`PLAIN_TEXT` / `RICH_TEXT`；
- `Source`：答案来源，`TASK_DRIVEN_DIALOGUE`（流程技能）、`NON_STRUCTURAL_KNOWLEDGE`（FAQ/知识，含 `AnswerReference.ItemList` 引用）、`SYSTEM_ASK_CONFIG`（系统话术，`HitSystemAskConfig` 可为 `GPTQA_MODEL`、`NO_ANSWER`）；
- `StreamEnd`：`true` 表示本次回答流结束；`SessionId` 需在后续请求中回传以延续会话。

可在 [OpenAPI Explorer](https://api.aliyun.com/api/BailianChatBot/2024-11-05/SseChat) 在线调试并生成 SDK 示例代码。

## 计费

- 每个阿里云 UID 提供 **1000 次免费调用**，超出后按实际调用次数后付费，按日出账从账户余额扣除。
- **一次用户提问 = 一次调用**；伶鹊对话大模型单价 **0.015 元/次**。

规则原文见 [计费说明（客服对话Agent）](../../raw/_short/billing-description-beebot-agent-79405cb47f6f314e.md)。

> **注意**：计费口径为「调用次数」，而控制台「调用量」页展示的是 token 消耗量，两者不等价，不能用 token 数推算账单；对账请以调用次数为准。

## 限制与注意事项

- **模型不可更换**：仅内置伶鹊对话大模型，可调参数限于温度系数与上下文轮次。
- **AppId 单值**：一次请求只能指定一个应用，多机器人需自行路由。
- **授权粒度粗**：服务级授权、`Resource` 必须为 `*`，无法按应用或 API 做细粒度隔离；生产环境务必使用 RAM 用户 AccessKey，避免主账号 AK 泄露。
- **流程必须通过完整性检测**后再发布，否则可能出现分支不可达或参数缺失。
- **安全与兜底**：命中敏感词时使用预设话术（默认「您说的这个问题我不能回答，您可以尝试询问其他问题」）；服务异常/超时走兜底话术，客户端应识别 `HitSystemAskConfig=NO_ANSWER` 等状态做降级处理。
- **回复语言**为全局设置，选择「仅中文/仅英文」会覆盖用户提问语言。
- **命名差异**：OpenAPI 产品名为「晓蜜客服对话Agent / BailianChatBot」，控制台与产品文档称「伶鹊CCAI 客服对话Agent」，指同一服务；检索 SDK/错误码时使用 `BailianChatBot` 与版本 `2024-11-05`。
- 入口目录页 [官方应用-伶鹊CCAI-客服对话Agent](../../raw/application-user-guide/agent-development/application-gallery/official-application-voicepica-ccai-beebot-agent.md) 与 [API参考](../../raw/_short/api-reference-5-d1909aab710b5c45.md) 仅为导航，具体参数以子文档为准。

## 来源文档

- [官方应用-伶鹊CCAI-客服对话Agent](../../raw/application-user-guide/agent-development/application-gallery/official-application-voicepica-ccai-beebot-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-voicepica-ccai-beebot-agent)
- [产品概述](../../raw/_short/product-overview-voicepica-beebot-agent-1c16370cdb3e121d.md) · [官网](https://help.aliyun.com/zh/model-studio/product-overview-voicepica-beebot-agent)
- [计费说明（客服对话Agent）](../../raw/_short/billing-description-beebot-agent-79405cb47f6f314e.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-description-beebot-agent)
- [使用指南](../../raw/_short/guidelines-for-use-7d1ef3a3b76dcf95.md) · [官网](https://help.aliyun.com/zh/model-studio/guidelines-for-use)
- [API概览](../../raw/_short/api-bailianchatbot-2024-11-05-overview-25e6e249fcb598a6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-overview)
- [API参考](../../raw/_short/api-reference-5-d1909aab710b5c45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-5)
- [授权信息](../../raw/_short/api-bailianchatbot-2024-11-05-ram-50beb24b40704ce8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-ram)
- [API目录](../../raw/_short/api-bailianchatbot-2024-11-05-dir-d8f2c7abb4a27ef2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-dir)
- [SseChat - 问答接口](../../raw/_short/api-bailianchatbot-2024-11-05-ssechat-380ec6ca1daf7cad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-ssechat)


