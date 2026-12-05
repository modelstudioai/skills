# agent development official application voicepica ccai beebot agent

客服对话Agent（伶鹊CCAI）是百炼应用广场提供的官方 LLM 原生应用，基于 Qwen 系列训练的客服场景专属大模型「伶鹊对话大模型」，用于快速构建企业客服机器人。开发者可通过控制台配置人设、绑定可视化流程技能与高频问答知识，并通过 `SseChat` SSE 接口集成到自有业务系统。本文汇总开通授权、Agent 配置、流程编排、API 参数与计费限制等开发要点，详细目录见 [官方应用-伶鹊CCAI-客服对话Agent](../../raw/application-user-guide/agent-development/application-gallery/official-application-voicepica-ccai-beebot-agent.md)。

## 支持的模型与核心能力

| 能力 | 说明 |
| --- | --- |
| 内置模型 | 伶鹊对话大模型（基于 Qwen，客服咨询服务场景专属训练），不支持替换为其他模型 |
| Agent 构建 | 人设模板 + 提示词编排、机器人开场白、知识库绑定、模型参数调配 |
| 流程技能 | 可视化画布编排：回复、判断、API 插件、参数收集节点；支持意图分支与外部系统集成 |
| 高频问答（FAQ） | 维护高频问题及答案，支持纯文本/富文本、相似问法、生效时间，可干预文档难以回答的问题 |
| 通用设置 | 通识知识、回复语言、安全拦截与预设话术、模型异常兜底话术 |

产品定位与能力边界参见 [产品概述](../../raw/_short/product-overview-voicepica-beebot-agent-1c16370cdb3e121d.md)。

## 开通与权限

1. **主账号**：在[百炼-应用广场-客服对话Agent](https://bailian.console.aliyun.com/#/app/app-market/beebot)右上角点击「免费开通」，或通过商品开通页（`commodityCode=sfm_beebot_public_cn`，`regionId=cn-shanghai`）开通。仅开通不产生费用。
2. **RAM 子账号**：需主账号完成两步授权：
   - 创建 RAM 用户并授予 `AliyunBailianFullAccess`（资源范围设为账号级别）；
   - 在百炼「权限管理」页面添加该 RAM 用户。
3. **API 调用凭证**：使用 RAM 用户的 AccessKey，按最小权限原则配置策略。产品 RamCode 为 `bailianchatbot`，授权粒度为**服务级**，`Resource` 只能写 `"*"`，无产品级条件关键字。详见 [授权信息](../../raw/_short/api-bailianchatbot-2024-11-05-ram-50beb24b40704ce8.md)。

> **注意**：[授权信息](../../raw/_short/api-bailianchatbot-2024-11-05-ram-50beb24b40704ce8.md) 中的 Action 表为空（"暂无数据"），而 [SseChat - 问答接口](../../raw/_short/api-bailianchatbot-2024-11-05-ssechat-380ec6ca1daf7cad.md) 明确列出 `bailianchatbot:SseChat`（访问级别 none）。自定义策略时以接口文档中的 Action 为准。

## Agent 配置要点

完整操作步骤见 [使用指南](../../raw/_short/guidelines-for-use-7d1ef3a3b76dcf95.md)。

- **创建应用**：填写应用名称与描述，创建后获得 `AppId`（形如 `chatbot-cn-dDmF3jcdVf`）。
- **人设**：通过提示词定义角色、职责、工作流、技能与限制条件；可插入通用模板，编辑后点击「优化」由模型改写。
- **机器人开场白**：对话框打开时的首条消息。
- **知识库**：绑定流程技能与高频问答库，一个 Agent 可绑定多个。
- **更多设置**：
  - 模型参数：**温度系数**、**上下文轮次**；
  - 回复语言：与用户语言相同 / 仅中文 / 仅英文；
  - 安全：命中输入或输出敏感词时自动替换为敏感词话术，默认话术为「您说的这个问题我不能回答，您可以尝试询问其他问题」；
  - 模型生成异常：系统异常或服务超时时的兜底回复。
- **调用量界面**：查看 token 消耗量。
- **API 界面**：调试信息会同步到 API 示例代码，可直接复制调用。

### 流程技能编排

1. 「知识库管理 > 流程」或「+绑定流程」→ 新建流程 → 填写名称、描述 → 编辑进入画布。
2. 在开始节点后添加**分支**，设置进入后继分支的触发条件（如意图匹配）。
3. 按对话逻辑串联节点：
   - **回复节点**：固定回复 / prompt 指令两种模式；
   - **参数收集节点**：结构化追问收集参数（如「请问您想查询哪个城市的天气呢？」）；
   - **API 插件节点**：调用外部系统，可使用随路参数；
   - **判断节点**：条件路由。
4. 编排完成后点击「测试」，系统自动做流程完整性检测，按错误提示修正后再发布。

**调试环境设置**：

- **服务模拟**：API 插件直接返回 mock 值，适用于外部接口尚未就绪；
- **随路参数**：随用户提问一并传入的外部参数（如呼入号码），供后续 API 插件使用，对应 API 的 `VendorParam`。

调试时点击「生成完成」可查看输出内容与已收集的具体参数。

### 高频问答知识

创建高频问答库 → 编辑 → 「新增高频问答」或「导入高频问答」，填写问题、答案类型（纯文本/富文本）、答案、生效时间（如永久生效）、相似问法 → 提交 → 绑定到 Agent。答案支持超链接等富文本格式，命中后响应中会带答案来源引用。

## API 使用方式

OpenAPI 产品标识 `BailianChatBot / 2024-11-05`，采用 RPC 签名机制，提供多语言预置 SDK；可在 OpenAPI Explorer 中直接调试并生成示例代码。接入准备见 [API概览](../../raw/_short/api-bailianchatbot-2024-11-05-overview-25e6e249fcb598a6.md)，当前 [API目录](../../raw/_short/api-bailianchatbot-2024-11-05-dir-d8f2c7abb4a27ef2.md) 仅包含一个问答接口。

### SseChat 请求

```text
POST /sse/bailian/chat HTTP/1.1
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `AppId` | string | 是 | 应用 ID，控制台创建/查询，仅支持单个 ID |
| `Utterance` | string | 是 | 用户输入文本 |
| `WorkspaceId` | string | 是 | 百炼业务空间标识，如 `llm-g7jspxljq8k909h3` |
| `SessionId` | string | 否 | 会话 ID，用于保持上下文 |
| `SenderId` | string | 否 | 访问者 ID，识别当前会话中的用户 |
| `SenderNick` | string | 否 | 访问者昵称 |
| `VendorParam` | string | 否 | JSON 字符串形式的随路参数，如 `{"phone":123456789}`、`{"name":["a","b","c"]}`、`{"docLabels":"标签1,标签2"}` |
| `Command` | string | 否 | 指令：`TIMEOUT` 触发对话工厂超时话术；`GUIDEPOST` 触发流程异步服务 |

### 响应结构

外层字段：`RequestId`、`Data`、`Success`、`Message`、`Code`。SSE 流式数据体关键字段：

- `MessageBody.DirectMessageBody.SentenceList[].Content`：答案分段内容，逐段拼接即为完整回复；
- `ContentType`：`PLAIN_TEXT` / `RICH_TEXT`；
- `AnswerReference.ItemList`：答案来源引用（含 `DataSource`、`DocName`、`Number`），`SentenceList[].ReferNumber` 与之对应；
- `Source`：答案来源类型
  - `TASK_DRIVEN_DIALOGUE`：流程技能驱动；
  - `NON_STRUCTURAL_KNOWLEDGE`：知识库/FAQ；
  - `SYSTEM_ASK_CONFIG`：系统话术，配合 `HitSystemAskConfig`（如 `GPTQA_MODEL` 表示大模型生成、`NO_ANSWER` 表示未命中兜底）；
- `StreamEnd`：`true` 表示本次流式输出结束；
- `SessionId`、`MessageId`、`SequenceId`：会话与消息标识，多轮对话需回传 `SessionId`。

> **注意**：接口文档「返回参数」表中 `Code` 标注为 string，而正常返回示例中为数字 `200`；同时外层 `Data` 字段仅注明"详见返回参数补充说明"，实际 SSE 数据体结构以「示例说明」章节为准。解析时建议对 `Code` 做兼容处理。

## 计费

- 每个阿里云 UID 账号提供 **1000 次免费调用**体验额度；
- 超出后按实际调用次数后付费，**0.015 元/次**（伶鹊对话大模型），按日生成账单从账户余额扣除；
- **一次用户提问计为一次调用**，仅开通服务不计费。

详见 [计费说明（客服对话Agent）](../../raw/_short/billing-description-beebot-agent-79405cb47f6f314e.md)。

> **注意**：控制台「调用量」界面展示的是 token 消耗量，但计费口径为**调用次数**而非 token，两者不可混用做成本估算。

## 限制与注意事项

- **模型不可更换**：仅内置伶鹊对话大模型，可调参数限于温度系数与上下文轮次。
- **AppId 单值**：`AppId` 不支持批量传入，多 Agent 需分别调用。
- **授权粒度粗**：不支持资源级 ARN 授权与单 API 独立授权体系，`Resource` 必须为 `*`；生产环境务必使用 RAM 用户 AccessKey，避免主账号 AK 泄露。
- **流程必须通过完整性检测**：未通过「测试」校验的流程存在触发异常风险；外部 API 未就绪时先用服务模拟（mock）联调。
- **敏感词与兜底优先**：命中安全策略或系统异常时返回预设话术，业务侧应识别 `HitSystemAskConfig=NO_ANSWER` 等状态做转人工等降级处理。
- **自签名接入**：如需自定义签名对接，官方建议先联系技术支持（钉钉群 147535001692），优先使用预置 SDK。
- **命名差异**：文档中「伶鹊CCAI」「晓蜜客服对话Agent」指同一产品线，OpenAPI 命名空间统一为 `BailianChatBot`。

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


