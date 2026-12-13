# agent development official application voicepica ccai beebot agent

客服对话 Agent（伶鹊 CCAI Beebot Agent）是百炼应用广场中的官方 LLM 原生应用，基于客服场景专属训练的「伶鹊对话大模型」，用于快速搭建企业客服机器人。它通过「人设 + 可视化流程技能 + 高频问答知识」三层配置控制对话行为，并通过 `BailianChatBot / 2024-11-05` 的 SSE 问答接口对外提供服务。本文汇总其能力边界、关键配置项、API 参数与计费/权限限制。

## 支持的模型与核心能力

| 能力 | 说明 |
| --- | --- |
| 内置模型 | 伶鹊对话大模型（基于 Qwen 针对客服咨询场景训练），不支持替换为其他模型 |
| Agent 构建 | 人设（角色/职责/限制条件）、机器人开场白、通用模板、人设「优化」 |
| 流程技能 | 可视化编排：回复、判断、API 插件、参数收集节点；开始节点后接意图分支 |
| 高频问答（FAQ） | 问题 + 相似问法 + 答案（纯文本/富文本）+ 生效时间，支持新增与批量导入 |
| 通用设置 | 温度系数、上下文轮次、通识知识、回复语言、安全拦截、异常兜底话术 |

能力与配置项的完整说明见 [产品概述](../../raw/_short/product-overview-voicepica-beebot-agent-1c16370cdb3e121d.md) 与 [使用指南](../../raw/_short/guidelines-for-use-7d1ef3a3b76dcf95.md)。

> **注意**：[产品概述](../../raw/_short/product-overview-voicepica-beebot-agent-1c16370cdb3e121d.md) 称模型为「伶鹊对话大模型」，而 [API概览](../../raw/_short/api-bailianchatbot-2024-11-05-overview-25e6e249fcb598a6.md) 中 OpenAPI 产品名为「晓蜜客服对话Agent / 2024-11-05」。两者指同一服务，SDK/签名请以 `BailianChatBot` 为准。

## 关键参数

### 控制台配置项

- **人设**：提示词形式定义角色、工作流、技能、限制要求；可插入通用模板后由模型「优化」。
- **回复语言**：`与用户语言相同` / `仅中文` / `仅英文`。
- **模型参数**：温度系数、上下文轮次（影响多轮记忆长度）。
- **安全**：命中输入/输出敏感词时返回「安全预设话术」，默认为「您说的这个问题我不能回答，您可以尝试询问其他问题」。
- **模型生成异常**：服务异常或超时时的兜底话术。
- **流程调试环境**：
  - `服务模拟`：API 插件直接返回 mock 值，适用于后端接口未就绪；
  - `随路参数`：随用户问题一并传入的外部参数（如呼入号码），可在 API 插件节点中引用。

### SseChat 请求参数

接口：`POST /sse/bailian/chat`（RPC 签名机制，V3）。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `AppId` | string | 是 | 应用 ID，控制台创建/查询，仅支持单个 ID，如 `chatbot-cn-dDmF3jcdVf` |
| `WorkspaceId` | string | 是 | 百炼业务空间标识，如 `llm-g7jspxljq8k909h3` |
| `Utterance` | string | 是 | 用户输入文本 |
| `SessionId` | string | 否 | 会话 ID，用于保持上下文；不传则不延续多轮 |
| `SenderId` / `SenderNick` | string | 否 | 访问者 ID / 昵称 |
| `VendorParam` | string | 否 | JSON 字符串形式的随路参数，如 `{"phone":123456789}`、`{"docLabels":"标签1,标签2"}` |
| `Command` | string | 否 | `TIMEOUT`（触发对话工厂超时话术）、`GUIDEPOST`（触发流程异步服务） |

### 响应结构要点

外层为 `RequestId` / `Data` / `Success` / `Message` / `Code`；SSE 流式内容在 `Data` 中，关键字段：

- `MessageBody.DirectMessageBody.SentenceList[].Content`：逐段输出文本，拼接即为完整答案；
- `ContentType`：`PLAIN_TEXT` / `RICH_TEXT`；
- `Source`：答案来源，`TASK_DRIVEN_DIALOGUE`（流程技能）、`NON_STRUCTURAL_KNOWLEDGE`（FAQ/知识，带 `AnswerReference.ItemList` 与 `ReferNumber` 引用）、`SYSTEM_ASK_CONFIG`（系统话术/大模型）；
- `HitSystemAskConfig`：如 `GPTQA_MODEL`（模型生成）、`NO_ANSWER`（无答案兜底）；
- `StreamEnd`：`true` 表示本次流式输出结束，客户端据此收敛拼接；
- `SessionId` / `MessageId` / `SequenceId`：会话与消息标识，回传 `SessionId` 可续接上下文。

完整参数与多来源响应示例见 [SseChat - 问答接口](../../raw/_short/api-bailianchatbot-2024-11-05-ssechat-380ec6ca1daf7cad.md)。

## 使用方式

### 1. 开通与授权

1. 主账号在百炼「应用广场 > 客服对话Agent」控制台右上角点击**免费开通**（开通本身不产生费用）。
2. RAM 子账号需主账号完成两步授权：
   - 在 RAM 控制台创建子账号，按**账号级别**授予 `AliyunBailianFullAccess`；
   - 在百炼「权限管理」页面**添加用户**，类型选 **RAM 用户**并选中该子账号。

### 2. 构建 Agent

创建应用（名称 + 描述）→ 配置人设与开场白 → 在「知识库」区域绑定流程技能与高频问答库 → 在「更多设置」中调整模型参数、语言与安全策略 → 右侧「对话测试」开启调试模式验证触发与应答。

### 3. 编排流程技能

`知识库管理 > 流程` 或 `+绑定流程` → 新建流程（名称/描述）→ 编辑进入画布 → 开始节点后添加**分支**定义意图触发条件 → 按对话逻辑串接参数收集、API 插件、回复节点。

- 回复节点支持**固定回复**与**prompt 指令**两种模式；
- 编排完成后必须点击**测试**，系统会做流程完整性检测，按错误提示修复后再绑定；
- 调试时点击「生成完成」可查看参数收集节点实际收集到的参数值。

### 4. 配置高频问答

`知识库管理 > 高频问答` → 创建高频问答库 → 新增/导入条目（问题、答案类型、答案、生效时间、相似问法）→ 提交后状态为「生效中」→ 点击**绑定**到 Agent → 在对话测试窗验证。FAQ 也可用于干预文档知识难以回答的问题。

### 5. API 集成

- 控制台「API」页面会同步当前调试信息，可直接复制代码调用；
- 推荐使用官方多语言 SDK（`BailianChatBot`，version `2024-11-05`），免去自签名；也可在 OpenAPI Explorer 中直接调试 `SseChat` 并生成示例代码；
- 自签名对接前建议先联系技术支持（钉钉群 147535001692）；
- AccessKey 应使用仅有 API 访问权限的 RAM 用户并按最小权限原则配置，避免使用主账号 AK。

## 计费

- 计费口径：**用户发起一次提问 = 一次调用**，超出免费额度的部分按实际调用次数后付费，按日出账从账户余额扣除；仅开通不调用不计费。
- 免费额度：每个阿里云 UID **1000 次**免费调用。
- 单价：伶鹊对话大模型 **0.015 元/次调用**。

详见 [计费说明（客服对话Agent）](../../raw/_short/billing-description-beebot-agent-79405cb47f6f314e.md)。

> **注意**：计费按「调用次数」结算，而控制台「调用量」界面展示的是 token 消耗量，二者口径不同，不能用 token 数推算账单。

## 限制与注意事项

- **模型不可替换**：仅内置伶鹊对话大模型，可调参数限于温度系数与上下文轮次。
- **单应用调用**：`AppId` 仅支持传单个 ID，多机器人需自行路由。
- **上下文依赖 SessionId**：不传或不复用 `SessionId` 将无法保持多轮上下文；实际记忆长度受「上下文轮次」限制。
- **流程强约束**：机器人严格遵循流程技能服务，流程未通过完整性检测会影响触发；上线前务必用「服务模拟」与真实 API 分别验证。
- **流式解析**：需按 `StreamEnd` 判定结束并拼接 `SentenceList`，同时根据 `Source` 区分流程答案、FAQ 引用与兜底话术。
- **RAM 授权粒度为服务级**：不支持资源级 ARN，策略中须写 `"Resource": "*"`；未定义产品级条件关键字。

> **注意**：[授权信息](../../raw/_short/api-bailianchatbot-2024-11-05-ram-50beb24b40704ce8.md) 声明「不支持对每个 API 单独授权，只提供服务级通用操作」且 Action 表为「暂无数据」，但 [SseChat - 问答接口](../../raw/_short/api-bailianchatbot-2024-11-05-ssechat-380ec6ca1daf7cad.md) 明确列出了 `bailianchatbot:SseChat`（资源类型「全部资源」）。编写自定义策略时建议以 API 文档中的 Action 为准，并实测验证。

> **注意**：控制台开通链接指向 `regionId=cn-shanghai`，而权限管理入口为 `cn-beijing`。跨地域操作时请确认所在业务空间（`WorkspaceId`）与地域一致，避免出现应用不可见或调用失败。

> **注意**：`Command=GUIDEPOST` 依赖「异步服务使用手册」中描述的流程异步服务能力，当前文档集合未包含该手册，接入前需向技术支持确认可用性。

## 来源文档

- [官方应用-伶鹊CCAI-客服对话Agent](../../raw/application-user-guide/agent-development/application-gallery/official-application-voicepica-ccai-beebot-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-voicepica-ccai-beebot-agent)
- [产品概述](../../raw/_short/product-overview-voicepica-beebot-agent-1c16370cdb3e121d.md) · [官网](https://help.aliyun.com/zh/model-studio/product-overview-voicepica-beebot-agent)
- [计费说明（客服对话Agent）](../../raw/_short/billing-description-beebot-agent-79405cb47f6f314e.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-description-beebot-agent)
- [使用指南](../../raw/_short/guidelines-for-use-7d1ef3a3b76dcf95.md) · [官网](https://help.aliyun.com/zh/model-studio/guidelines-for-use)
- [API参考](../../raw/_short/api-reference-5-d1909aab710b5c45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-5)
- [API概览](../../raw/_short/api-bailianchatbot-2024-11-05-overview-25e6e249fcb598a6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-overview)
- [授权信息](../../raw/_short/api-bailianchatbot-2024-11-05-ram-50beb24b40704ce8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-ram)
- [SseChat - 问答接口](../../raw/_short/api-bailianchatbot-2024-11-05-ssechat-380ec6ca1daf7cad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-ssechat)
- [API目录](../../raw/_short/api-bailianchatbot-2024-11-05-dir-d8f2c7abb4a27ef2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-dir)


