# agent development official application voicepica ccai beebot agent

客服对话 Agent（伶鹊 CCAI / Beebot Agent）是百炼应用广场中的官方 LLM 原生应用，用于快速搭建企业客服机器人。它内置伶鹊客服场景专属对话大模型，通过「人设 + 可视化流程技能 + 高频问答知识（FAQ）」三层配置组织业务逻辑，并通过 `BailianChatBot` 的 SSE 问答接口对外提供服务。本文汇总其能力边界、配置参数、API 调用方式、计费与已知限制。

## 支持的能力与模型

| 能力 | 说明 |
| --- | --- |
| 对话模型 | 内置**伶鹊对话大模型**（基于 Qwen，针对客服咨询场景专属训练），不支持替换为其他模型 |
| Agent 构建 | 人设（角色/职责/限制）、机器人开场白、知识库绑定、更多设置 |
| 流程技能 | 可视化编排业务对话流程，支持回复、判断（分支）、API 插件、参数收集节点 |
| 高频问答知识 | FAQ 库，支持纯文本/富文本答案、相似问法、生效时间，可对文档难以回答的问题做干预 |
| 对外接口 | OpenAPI `BailianChatBot / 2024-11-05`，SSE 流式问答 |

能力全景与产品定位见 [产品概述](../../raw/_short/product-overview-voicepica-beebot-agent-1c16370cdb3e121d.md)。

## 开通与权限准备

1. **主账号**：在百炼控制台「应用广场 > 客服对话 Agent」右上角点击**免费开通**（商品码 `sfm_beebot_public_cn`）。仅开通不产生费用。
2. **RAM 子账号**：需主账号完成两步授权：
   - 在 RAM 控制台创建子账号，按**账号级别**资源范围授予 `AliyunBailianFullAccess`；
   - 在百炼「权限管理」页面**添加用户**，类型选 **RAM 用户**，选中该子账号。
3. **API 调用凭证**：为 RAM 用户创建 AccessKey，避免使用主账号 AK。

API 侧的 RAM 信息（详见 [授权信息](../../raw/_short/api-bailianchatbot-2024-11-05-ram-50beb24b40704ce8.md)）：

- RamCode：`bailianchatbot`，授权粒度为**服务级**；
- 不支持资源级授权，策略中必须写 `"Resource": "*"`；
- 未定义产品级条件关键字，仅可使用通用条件关键字；
- 已知 Action：`bailianchatbot:SseChat`（全部资源，无关联操作）。

> **注意**：[授权信息](../../raw/_short/api-bailianchatbot-2024-11-05-ram-50beb24b40704ce8.md) 的「操作（Action）」表为空（暂无数据），而 [SseChat - 问答接口](../../raw/_short/api-bailianchatbot-2024-11-05-ssechat-380ec6ca1daf7cad.md) 明确列出了 `bailianchatbot:SseChat`。编写自定义策略时以接口文档中的 Action 为准。

> **注意**：产品概述要求授予 `AliyunBailianFullAccess`（账号级全权限），而 [API概览](../../raw/_short/api-bailianchatbot-2024-11-05-overview-25e6e249fcb598a6.md) 建议按最小权限原则（PoLP）配置策略。控制台配置场景与纯 API 调用场景应区别对待：仅做 API 集成时，可只授予 `bailianchatbot:SseChat`。

## 关键配置参数

配置项集中在 Agent 配置页，具体操作见 [使用指南](../../raw/_short/guidelines-for-use-7d1ef3a3b76dcf95.md)。

| 配置项 | 取值 / 说明 |
| --- | --- |
| 人设 | 提示词方式定义角色、工作流、技能、限制；可插入通用模板，支持「优化」由模型改写 |
| 机器人开场白 | 打开对话框时机器人主动发出的首句 |
| 知识库 | 绑定流程技能与高频问答库（可多个） |
| 模型参数 | 温度系数、上下文轮次（模型本身固定为伶鹊对话大模型） |
| 回复语言 | 与用户语言相同 / 仅中文 / 仅英文 |
| 安全拦截 | 输入或输出命中「答案敏感词」时自动回复敏感词话术 |
| 安全预设话术 | 默认：「您说的这个问题我不能回答，您可以尝试询问其他问题」 |
| 模型生成异常 | 服务异常或超时时的兜底话术 |

### 流程技能编排要点

- 入口：**知识库管理 > 流程** 或 **+绑定流程** → 新建流程（填名称、描述）→ 编辑进入画布。
- 在**开始**节点后添加**分支**，设置进入各后继分支的触发条件（如意图 1 / 意图 2）。
- 节点类型：回复（固定回复 / [prompt](prompt.md) 指令两种模式）、判断、API 插件、参数收集。参数收集与 API 插件用于结构化信息收集与外部系统二次集成。
- 编排完成后点击**测试**，系统自动做**流程完整性检测**，未通过需按错误提示修复。
- 调试环境设置：
  - **服务模拟**：API 插件直接返回 mock 值，适用于后端接口未就绪；
  - **随路参数**：随用户问题一并传入的外部参数（如呼入号码），可在 API 插件调用时引用，对应 API 的 `VendorParam`。

### 高频问答知识要点

创建高频问答库 → 编辑 → **新增/导入高频问答**，填写问题、答案类型（纯文本 / 富文本，富文本支持超链接）、答案、生效时间（如永久生效）、相似问法 → 提交 → 回到 Agent 配置页**绑定**该库。命中后对话测试会展示答案来源引用。

## API 使用方式

- 产品标识：`晓蜜客服对话Agent / 2024-11-05`（BailianChatBot），采用 **RPC 签名机制**（V3 请求结构与签名）。
- 推荐使用官方多语言 SDK 或 OpenAPI Explorer 在线调试并生成示例代码，避免手写签名；确需自签名时建议先联系技术支持（钉钉群 147535001692）。
- 控制台「API 界面」会同步当前 Agent 的调试信息，可直接复制调用代码。

### 请求

```http
POST /sse/bailian/chat HTTP/1.1
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `AppId` | string | 是 | 应用 ID，控制台创建/查询，**仅支持单个 ID**，如 `chatbot-cn-dDmF3jcdVf` |
| `Utterance` | string | 是 | 访问者输入文本 |
| `WorkspaceId` | string | 是 | 百炼业务空间标识，如 `llm-g7jspxljq8k909h3` |
| `SessionId` | string | 否 | 会话 ID，用于保持上下文 |
| `SenderId` | string | 否 | 访问者 ID |
| `SenderNick` | string | 否 | 访问者昵称 |
| `VendorParam` | string | 否 | JSON 字符串形式的随路参数，支持单值 `{"phone":123456789}`、数组 `{"name":["a","b","c"]}`、文档标签 `{"docLabels":"标签1,标签2"}` |
| `Command` | string | 否 | 指令：`TIMEOUT` 触发对话工厂超时话术；`GUIDEPOST` 触发流程异步服务 |

### 响应

外层字段：`RequestId`、`Data`（any，承载 SSE 消息体）、`Success`、`Message`、`Code`。

SSE 消息体关键字段：

- `MessageBody.DirectMessageBody.SentenceList[].Content`：模型输出，按列表逐段拼接为完整答案；
- `ContentType`：`PLAIN_TEXT` / `RICH_TEXT`；
- `StreamEnd`：`false` 表示流未结束，`true` 表示本轮结束；
- `SessionId`、`MessageId`、`SequenceId`：会话与消息标识，续聊时回传 `SessionId`；
- `Source`：答案来源，用于区分链路：

| Source | 含义 | 特征字段 |
| --- | --- | --- |
| `SYSTEM_ASK_CONFIG` | 系统话术/模型直答 | `HitSystemAskConfig`，如 `GPTQA_MODEL`（模型生成）、`NO_ANSWER`（未学会兜底） |
| `TASK_DRIVEN_DIALOGUE` | 流程技能命中 | `MessageBody.Commands`、`Ext.EXTERNAL_FLAGS` |
| `NON_STRUCTURAL_KNOWLEDGE` | 知识/FAQ 命中 | `AnswerReference.ItemList[]`（含 `DataSource=FAQ_DIRECT`、`DocName`、`Number`），`SentenceList[].ReferNumber` 指向引用编号 |

完整参数与多来源返回示例见 [SseChat - 问答接口](../../raw/_short/api-bailianchatbot-2024-11-05-ssechat-380ec6ca1daf7cad.md)。

> **注意**：接口文档的返回参数表将 `Code` 标为 string（示例 `"200"`）、`Success` 示例写作 `True`，但正常返回示例中为数字 `200` 与小写 `true`。客户端解析时应做兼容处理，不要强依赖类型与大小写。

## 计费

- 每个阿里云 UID 提供 **1000 次免费调用**体验额度；
- 超出后按**实际调用次数**后付费，**0.015 元/次调用**（伶鹊对话大模型）；
- **一次用户提问 = 一次调用**；仅开通不计费，按日生成账单从账户余额扣除。

详见 [计费说明（客服对话Agent）](../../raw/_short/billing-description-beebot-agent-79405cb47f6f314e.md)。

> **注意**：使用指南提到控制台「调用量界面」可查看 token 消耗量，但计费口径是**调用次数**而非 token。token 统计仅用于观测，不能作为账单核对依据。

## 限制与注意事项

- **模型不可选**：仅内置伶鹊对话大模型，可调参数限于温度系数与上下文轮次。
- **单应用调用**：`AppId` 只接受单个 ID，多机器人需在业务侧路由。
- **授权粒度粗**：服务级授权、`Resource` 只能为 `*`，无法按应用/资源做隔离，需在业务层自行做租户与权限控制。
- **流程必须通过完整性检测**才能正常触发；上线前用调试模式验证分支命中与参数收集结果。
- **后端未就绪时**用「服务模拟」mock API 插件返回，避免联调阻塞；上线前务必关闭。
- **兜底链路**：安全敏感词话术、`NO_ANSWER` 话术、模型生成异常话术、`Command=TIMEOUT` 超时话术是四条不同的兜底路径，客户端应统一按 `SentenceList` 渲染而非按 `Source` 硬编码文案。
- **上下文保持**依赖 `SessionId`，首轮可不传，后续需回传响应中的 `SessionId`；`SenderId` 用于区分同一会话中的用户身份。
- **AK 安全**：使用仅具备 API 访问权限的 RAM 用户 AK，禁止在客户端硬编码主账号 AK。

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


