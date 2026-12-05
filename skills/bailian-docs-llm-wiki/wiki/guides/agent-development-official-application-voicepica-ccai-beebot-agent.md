# agent development official application voicepica ccai beebot agent

客服对话Agent（伶鹊CCAI Beebot Agent）是百炼应用广场中的官方 LLM 原生应用，基于伶鹊客服场景专属大模型（Qwen 系列训练），用于快速构建企业客服机器人。它提供人设编排、可视化流程技能、高频问答知识三大核心能力，并通过 `BailianChatBot` OpenAPI（SSE 流式问答接口）对外集成。本页汇总开通授权、配置要点、API 参数与计费限制，供开发者接入参考。

## 支持的模型与核心功能

内置模型为**伶鹊对话大模型**，不支持替换为其他模型，仅可调整温度系数与上下文轮次。详见 [产品概述](../../raw/_short/product-overview-voicepica-beebot-agent-1c16370cdb3e121d.md)。

| 能力 | 说明 |
| --- | --- |
| Agent 构建 | 角色设定（姓名、职责）、限制条件、机器人开场白；内置通用人设模板，支持"优化"按钮由模型改写人设 |
| 可视化流程技能 | 节点类型：回复、判断、API 插件、参数收集；开始节点通过意图分支路由；回复节点支持固定回复与 prompt 指令两种模式 |
| 高频问答知识（FAQ） | 问题 + 答案（纯文本/富文本，支持超链接）+ 相似问法 + 生效时间；支持批量导入；可用于干预文档难以回答的问题 |
| 更多设置 | 通识知识、回复语言（跟随用户 / 仅中文 / 仅英文）、安全拦截与预设话术、模型异常兜底话术 |

流程技能严格可控，机器人按编排路径服务，适合需要与外部业务系统二次集成的场景（API 插件节点 + 参数收集节点）。

## 开通与权限

1. 主账号：在[百炼应用广场 - 客服对话Agent](https://bailian.console.aliyun.com/#/app/app-market/beebot)右上角点击**免费开通**，或通过商品页 `commodityCode=sfm_beebot_public_cn`（region `cn-shanghai`）开通。
2. RAM 子账号：
   - 创建 RAM 用户并授予 `AliyunBailianFullAccess`（资源范围设为**账号级别**）；
   - 在百炼**权限管理**页面**添加用户**，类型选 **RAM 用户**，选中该子账号。
3. API 调用建议使用仅具备 API 访问权限的 RAM 用户 AccessKey，遵循最小权限原则。

RAM 侧 RamCode 为 `bailianchatbot`，**授权粒度为服务级**，不支持资源 ARN，策略中需写 `"Resource": "*"`；未定义产品级条件关键字。参见 [授权信息](../../raw/_short/api-bailianchatbot-2024-11-05-ram-50beb24b40704ce8.md)。

> **注意**：[授权信息](../../raw/_short/api-bailianchatbot-2024-11-05-ram-50beb24b40704ce8.md) 中操作（Action）表为空且声明"不支持对每个 API 单独授权"，但 [SseChat - 问答接口](../../raw/_short/api-bailianchatbot-2024-11-05-ssechat-380ec6ca1daf7cad.md) 明确列出了 `bailianchatbot:SseChat` 权限点。以接口文档为准，自定义策略可直接使用该 Action。

## 使用方式

### 控制台配置流程

按 [使用指南](../../raw/_short/guidelines-for-use-7d1ef3a3b76dcf95.md) 的步骤：

1. **创建应用**：填写应用名称与描述。
2. **配置人设 / 开场白**：可插入通用模板后编辑，再用"优化"生成。
3. **绑定知识库**：`知识库管理 > 流程` 或 `+绑定流程` 新建流程 → 编辑进入画布 → 开始节点后添加"分支"设置触发条件 → 按对话逻辑编排节点。编排完成后点击**测试**，系统自动做流程完整性检测，按错误提示修正。
4. **流程调试环境**：
   - *服务模拟*：API 插件直接返回 mock 值，适用于后端接口未就绪；
   - *随路参数*：随用户问题一并传入的外部参数（如呼入号码），可在 API 插件调用时引用。
5. **FAQ**：`知识库管理 > 高频问答` → 创建高频问答库 → 新增/导入条目 → 提交 → **绑定**到 Agent。
6. **验证与取代码**：右侧对话测试面板开启调试模式，可查看命中的流程技能、收集到的参数、答案来源；**API 界面**会同步当前调试配置，可直接复制调用代码。**调用量界面**查看 token 消耗。

### API 调用

OpenAPI 产品标识 `BailianChatBot / 2024-11-05`，采用 RPC 签名机制，官方提供多语言 SDK；也可在 OpenAPI Explorer 在线调试。自签名对接建议先联系技术支持（钉钉群 147535001692）。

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
| `VendorParam` | string | 否 | JSON 格式随路参数，支持单值、数组、`docLabels` 文档标签 |
| `Command` | string | 否 | `TIMEOUT` 触发对话工厂超时话术；`GUIDEPOST` 触发流程异步服务 |

外层响应字段：`RequestId`、`Data`、`Success`、`Message`、`Code`。SSE 流式数据体关键字段：

- `MessageBody.DirectMessageBody.SentenceList[].Content`：逐段输出内容，拼接即为完整答案；
- `ContentType`：`PLAIN_TEXT` / `RICH_TEXT`；
- `StreamEnd`：流是否结束，客户端据此终止读取；
- `SessionId`：回传的会话 ID，下一轮请求应带上以维持多轮上下文；
- `Source`：答案来源，取值 `SYSTEM_ASK_CONFIG`（大模型/系统话术）、`TASK_DRIVEN_DIALOGUE`（流程技能）、`NON_STRUCTURAL_KNOWLEDGE`（FAQ/知识，含 `AnswerReference.ItemList` 引用及 `ReferNumber`）；
- `HitSystemAskConfig`：如 `GPTQA_MODEL`（模型作答）、`NO_ANSWER`（兜底话术）。

## 计费

- 每个阿里云 UID 提供 **1000 次免费调用**，超出后按实际调用次数后付费，按日出账从账户余额扣除。
- **一次用户提问 = 一次调用**；伶鹊对话大模型 **0.015 元/次**。
- 仅开通不调用不产生费用。

## 限制与注意事项

- 模型固定为伶鹊对话大模型，无法切换基座模型；可调项仅温度系数与上下文轮次。
- `AppId` 只接受单个 ID，不支持批量应用调用。
- RAM 授权为服务级，无法按应用/资源做细粒度隔离。
- 多轮对话依赖 `SessionId` 透传；不传则无法保持上下文。
- 流程上线前必须通过完整性检测；调试阶段可用服务模拟避免真实 API 依赖。
- 安全策略命中敏感词时会替换为预设话术（默认："您说的这个问题我不能回答，您可以尝试询问其他问题"），服务超时/异常走兜底话术，客户端需识别 `NO_ANSWER` 场景。

> **注意**：计费按"调用次数"统计，而控制台**调用量界面**展示的是 token 消耗量，两者口径不同，不能用 token 数推算账单。

> **注意**：[API概览](../../raw/_short/api-bailianchatbot-2024-11-05-overview-25e6e249fcb598a6.md) 中产品名为"晓蜜客服对话Agent"，与控制台及其他文档使用的"伶鹊CCAI / 客服对话Agent"为同一产品的不同称谓，OpenAPI 命名空间统一为 `BailianChatBot`。

## 来源文档

- [官方应用-伶鹊CCAI-客服对话Agent](../../raw/application-user-guide/agent-development/application-gallery/official-application-voicepica-ccai-beebot-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-voicepica-ccai-beebot-agent)
- [产品概述](../../raw/_short/product-overview-voicepica-beebot-agent-1c16370cdb3e121d.md) · [官网](https://help.aliyun.com/zh/model-studio/product-overview-voicepica-beebot-agent)
- [计费说明（客服对话Agent）](../../raw/_short/billing-description-beebot-agent-79405cb47f6f314e.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-description-beebot-agent)
- [API参考](../../raw/_short/api-reference-5-d1909aab710b5c45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-5)
- [使用指南](../../raw/_short/guidelines-for-use-7d1ef3a3b76dcf95.md) · [官网](https://help.aliyun.com/zh/model-studio/guidelines-for-use)
- [授权信息](../../raw/_short/api-bailianchatbot-2024-11-05-ram-50beb24b40704ce8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-ram)
- [API概览](../../raw/_short/api-bailianchatbot-2024-11-05-overview-25e6e249fcb598a6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-overview)
- [API目录](../../raw/_short/api-bailianchatbot-2024-11-05-dir-d8f2c7abb4a27ef2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-dir)
- [SseChat - 问答接口](../../raw/_short/api-bailianchatbot-2024-11-05-ssechat-380ec6ca1daf7cad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-ssechat)


