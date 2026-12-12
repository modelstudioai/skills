# agent development official application voicepica ccai beebot agent

客服对话 Agent（伶鹊 CCAI / BeeBot Agent）是百炼应用广场中的官方 LLM 原生应用，基于伶鹊客服场景专属大模型（Qwen 系列训练），用于快速构建企业客服机器人。它通过「人设 + 可视化流程技能 + 高频问答知识」三层配置实现可控的客服对话，并提供 `BailianChatBot 2024-11-05` OpenAPI（SSE 流式问答）供业务系统集成。本页汇总其能力、关键参数、接入方式与限制。

## 1. 支持的模型与核心能力

| 能力 | 说明 |
| --- | --- |
| 内置模型 | 伶鹊对话大模型（不可替换，仅可调温度系数、上下文轮次） |
| Agent 构建 | 人设（角色/职责/限制条件）、机器人开场白、知识库绑定、更多设置 |
| 流程技能 | 可视化编排：回复、判断、API 插件、参数收集节点；开始节点后接意图分支 |
| 高频问答（FAQ） | 问题 + 答案（纯文本/富文本）+ 相似问法 + 生效时间，支持导入 |
| 调试 | 对话测试面板、调试模式、服务模拟（API mock）、随路参数 |
| 集成 | RPC 风格 OpenAPI + 多语言 SDK，SSE 流式返回 |

详见 [产品概述](../../raw/_short/product-overview-voicepica-beebot-agent-1c16370cdb3e121d.md)。回复节点支持「固定回复」和「prompt 指令」两种模式；参数收集与 API 插件节点用于结构化信息收集及外部系统二次集成。

## 2. 开通与权限准备

1. 主账号：在[应用广场-客服对话Agent](https://bailian.console.aliyun.com/#/app/app-market/beebot)控制台右上角点击**免费开通**（商品码 `sfm_beebot_public_cn`）。仅开通不产生费用。
2. RAM 子账号：
   - 创建 RAM 用户，授予 `AliyunBailianFullAccess`（资源范围：账号级别）；
   - 在百炼**权限管理**页面**添加用户**，类型选 **RAM 用户**，选中该子账号。
3. API 调用建议单独创建仅具备 API 访问权限的 RAM 用户并配置 AccessKey，遵循最小权限原则；RamCode 为 `bailianchatbot`，授权粒度为**服务级**，`Resource` 只能写 `"*"`，无产品级条件关键字。参见 [授权信息](../../raw/_short/api-bailianchatbot-2024-11-05-ram-50beb24b40704ce8.md)。

> **注意**：[授权信息](../../raw/_short/api-bailianchatbot-2024-11-05-ram-50beb24b40704ce8.md) 中「操作（Action）」表为「暂无数据」，而 [SseChat - 问答接口](../../raw/_short/api-bailianchatbot-2024-11-05-ssechat-380ec6ca1daf7cad.md) 明确列出 `bailianchatbot:SseChat`（全部资源）。编写自定义策略时以接口文档中的 Action 为准。

## 3. Agent 构建与关键参数

创建应用时填写**应用名称**与**应用描述**，随后在配置页面完成以下设置（详见 [使用指南](../../raw/_short/guidelines-for-use-7d1ef3a3b76dcf95.md)）：

- **人设**：提示词方式定义角色、工作流、技能、限制要求；可插入通用模板，编辑后点击**优化**由模型改写。
- **机器人开场白**：对话窗打开时的首句。
- **知识库**：绑定流程技能与高频问答库。
- **更多设置**：
  - 模型：温度系数、上下文轮次；
  - 回复语言：与用户语言相同 / 仅中文 / 仅英文；
  - 安全：安全拦截（命中答案敏感词时输出敏感词话术）、安全预设话术（默认「您说的这个问题我不能回答，您可以尝试询问其他问题」）；
  - 模型生成异常：异常或超时时的兜底话术。
- **调用量界面**：查看消耗量；**API 界面**：调试信息同步为可复制的调用代码。

### 3.1 流程技能编排

1. **知识库管理 > 流程** 或 **+绑定流程** → **新建流程**（填名称、描述）→ **编辑**进入画布。
2. 在**开始**节点后添加**分支**，设置进入各后继分支的意图条件。
3. 按对话逻辑串联回复 / 判断 / 参数收集 / API 插件节点。例如「查天气」：意图 1 直接调用插件后回复；意图 2 先经参数收集追问城市再调用插件。
4. 编排完成后点击**测试**，系统自动做流程完整性检测，按错误提示修正。
5. 调试环境设置：
   - **服务模拟**：API 插件直接返回 mock 值，适用于后端接口未就绪；
   - **随路参数**：随用户问题一并传入的外部参数（如呼入号码），可在 API 插件调用时使用。
6. 对话调试中点击**生成完成**可查看输出内容与参数收集结果。

### 3.2 高频问答知识

**知识库管理 > 高频问答** → **创建高频问答库** → **编辑** → **新增/导入高频问答**，填写问题、答案类型（纯文本/富文本，支持超链接）、答案、生效时间（如永久生效）、相似问法后**提交**；回到 Agent 配置点击**绑定**，在对话测试窗验证答案与来源引用。FAQ 也可用于干预文档难以回答的问题。

## 4. API 使用方式

- 产品/版本：`BailianChatBot / 2024-11-05`，RPC 签名机制（V3），提供多语言预置 SDK；可在 OpenAPI Explorer 直接调试并生成示例代码。自签名对接建议先联系技术支持（钉钉群 147535001692）。见 [API概览](../../raw/_short/api-bailianchatbot-2024-11-05-overview-25e6e249fcb598a6.md)。
- 目前 API 目录仅含一个接口：`SseChat`。

### 4.1 SseChat 请求

```text
POST /sse/bailian/chat HTTP/1.1
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AppId | string | 是 | 应用 ID，控制台创建/查询，仅支持单个 ID，如 `chatbot-cn-dDmF3jcdVf` |
| WorkspaceId | string | 是 | 百炼业务空间标识，如 `llm-g7jspxljq8k909h3` |
| Utterance | string | 是 | 访问者输入文本 |
| SessionId | string | 否 | 会话 ID，用于保持上下文 |
| SenderId / SenderNick | string | 否 | 访问者 ID / 昵称 |
| VendorParam | string | 否 | JSON 字符串形式的随路参数，如 `{"phone":123456789}`、`{"name":["a","b"]}`、`{"docLabels":"标签1,标签2"}` |
| Command | string | 否 | `TIMEOUT`：触发对话工厂超时话术；`GUIDEPOST`：触发流程异步服务 |

### 4.2 响应结构

外层字段：`RequestId`、`Data`、`Success`、`Message`、`Code`。SSE 流式数据体关键字段：

- `MessageBody.DirectMessageBody.SentenceList[].Content`：按段落拼接即为完整答案；
- `ContentType`：`PLAIN_TEXT` / `RICH_TEXT`；
- `StreamEnd`：流是否结束（`false` 表示后续还有分片）；
- `SessionId`、`MessageId`、`SequenceId`：会话与消息标识，续聊时回传 `SessionId`；
- `Source`：答案来源，用于区分链路：
  - `SYSTEM_ASK_CONFIG`：系统话术/大模型直答，配合 `HitSystemAskConfig`（如 `GPTQA_MODEL`、`NO_ANSWER` 兜底）；
  - `TASK_DRIVEN_DIALOGUE`：流程技能命中；
  - `NON_STRUCTURAL_KNOWLEDGE`：知识问答，`AnswerReference.ItemList` 给出引用（`DataSource=FAQ_DIRECT`、`DocName`、`Number`），正文用 `ReferNumber` 关联。

完整参数与多来源返回示例见 [SseChat - 问答接口](../../raw/_short/api-bailianchatbot-2024-11-05-ssechat-380ec6ca1daf7cad.md)。

> **注意**：接口文档「返回参数」表将 `Code` 标为 string，而正常返回示例中为数字 `200`；解析时建议做兼容处理。此外流式分片示例（`MessageBody`/`StreamEnd`）与外层 `RequestId`/`Data` 结构不同，需按 SSE 事件体而非普通 JSON 响应解析。

## 5. 计费

- 每个阿里云 UID 提供 **1000 次免费调用**，用完后按实际调用次数后付费，按日出账并从账户余额扣除。
- **一次用户提问 = 一次调用**；伶鹊对话大模型 **0.015 元/次调用**。
- 仅开通服务不计费。详见 [计费说明（客服对话Agent）](../../raw/_short/billing-description-beebot-agent-79405cb47f6f314e.md)。

> **注意**：计费口径为「调用次数」，而 [使用指南](../../raw/_short/guidelines-for-use-7d1ef3a3b76dcf95.md) 的「调用量界面」描述为查看 token 消耗量。两者口径不一致，成本核算请以计费说明的按次计费为准，token 统计仅作观测参考。

## 6. 限制与注意事项

- **模型固定**：仅内置伶鹊对话大模型，不支持切换其他模型；可调项限于温度系数与上下文轮次。
- **AppId 单值**：`SseChat` 的 `AppId` 仅支持传单个 ID，多机器人需分别调用。
- **授权粒度**：服务级授权，`Resource` 必须为 `*`，不支持资源级 ARN 与产品级条件关键字。
- **流程必须校验**：编排后未通过完整性检测的流程不可用；上线前用服务模拟 + 随路参数完成调试。
- **上下文保持**：不传 `SessionId` 则无法延续多轮上下文；`VendorParam` 必须是合法 JSON 字符串。
- **安全与兜底**：敏感词拦截、安全预设话术、模型异常兜底话术会覆盖正常答案，测试时注意区分 `HitSystemAskConfig=NO_ANSWER` 等系统话术。
- **命名与地域不一致**：文档中产品名在「伶鹊 CCAI / 客服对话 Agent」与 OpenAPI 中的「晓蜜客服对话Agent」之间混用；开通链接 `regionId=cn-shanghai`，而权限管理控制台链接指向 `cn-beijing`。

> **注意**：上述命名与地域差异属文档遗留信息，实际以控制台当前入口和 `BailianChatBot 2024-11-05` 版本为准；跨地域调用前确认业务空间（WorkspaceId）与开通地域一致。

## 来源文档

- [官方应用-伶鹊CCAI-客服对话Agent](../../raw/application-user-guide/agent-development/application-gallery/official-application-voicepica-ccai-beebot-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-voicepica-ccai-beebot-agent)
- [产品概述](../../raw/_short/product-overview-voicepica-beebot-agent-1c16370cdb3e121d.md) · [官网](https://help.aliyun.com/zh/model-studio/product-overview-voicepica-beebot-agent)
- [计费说明（客服对话Agent）](../../raw/_short/billing-description-beebot-agent-79405cb47f6f314e.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-description-beebot-agent)
- [API参考](../../raw/_short/api-reference-5-d1909aab710b5c45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-5)
- [使用指南](../../raw/_short/guidelines-for-use-7d1ef3a3b76dcf95.md) · [官网](https://help.aliyun.com/zh/model-studio/guidelines-for-use)
- [API概览](../../raw/_short/api-bailianchatbot-2024-11-05-overview-25e6e249fcb598a6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-overview)
- [API目录](../../raw/_short/api-bailianchatbot-2024-11-05-dir-d8f2c7abb4a27ef2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-dir)
- [授权信息](../../raw/_short/api-bailianchatbot-2024-11-05-ram-50beb24b40704ce8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-ram)
- [SseChat - 问答接口](../../raw/_short/api-bailianchatbot-2024-11-05-ssechat-380ec6ca1daf7cad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-ssechat)


