# agent development official application voicepica ccai beebot agent

客服对话 Agent（伶鹊 CCAI / Beebot Agent）是百炼应用广场提供的官方 LLM 原生应用，基于 Qwen 训练的客服场景专属「伶鹊对话大模型」，用于快速构建企业客服机器人。它把**人设提示词 + 可视化流程技能 + 高频问答知识（FAQ）**组合成一个可调试、可通过 OpenAPI 集成的对话服务。本文汇总开通授权、配置项、`SseChat` 接口参数与计费限制，供开发者集成时参考。

## 1. 能力与模型

| 维度 | 说明 |
| --- | --- |
| 内置模型 | **伶鹊对话大模型**（客服场景专属训练，不可替换为其他模型） |
| 可调模型参数 | 温度系数、上下文轮次 |
| 对话能力 | 人设编排模板、业务对话流程（流程技能）、高频问答知识、通识知识 |
| 流程节点 | 回复、判断、API 插件、参数收集；开始节点后可加分支设置触发条件 |
| 回复节点模式 | 固定回复 / prompt 指令 |
| 外部集成 | API 插件调用外部系统；随路参数（如呼入号码）透传给插件 |
| 安全与兜底 | 敏感词拦截、安全预设话术、模型异常/超时兜底话术 |

产品定位与能力清单见 [产品概述](../../raw/_short/product-overview-voicepica-beebot-agent-1c16370cdb3e121d.md)。

> **注意**：[使用指南](../../raw/_short/guidelines-for-use-7d1ef3a3b76dcf95.md) 的「调用量界面」描述为查看 token 消耗量，而 [计费说明（客服对话Agent）](../../raw/_short/billing-description-beebot-agent-79405cb47f6f314e.md) 明确按**调用次数**计费（一次用户提问 = 一次调用）。token 用量仅作观测指标，不要据此估算账单。

## 2. 开通与权限准备

1. **主账号**：在 [阿里云百炼-应用广场-客服对话Agent](https://bailian.console.aliyun.com/#/app/app-market/beebot) 右上角点击「免费开通」，或直接使用商品码 `sfm_beebot_public_cn`（region `cn-shanghai`）的开通页。仅开通不产生费用。
2. **RAM 子账号**：需主账号完成两步授权，缺一不可：
   - RAM 控制台创建子账号并授予 `AliyunBailianFullAccess`（资源范围选「账号级别」）；
   - 百炼「权限管理」页面 → 添加用户 → 类型选「RAM 用户」→ 选中该子账号 → 确定。
3. **API 调用凭证**：为 RAM 用户单独创建 AccessKey，遵循最小权限原则，禁止使用主账号 AK。

RAM 侧细节：RamCode 为 `bailianchatbot`，**授权粒度为服务级**，不支持资源级 ARN，策略中必须写 `"Resource": "*"`；未定义产品级条件关键字。已知 Action 为 `bailianchatbot:SseChat`（详见 [授权信息](../../raw/_short/api-bailianchatbot-2024-11-05-ram-50beb24b40704ce8.md)）。

> **注意**：授权信息文档的「操作（Action）」表格显示「暂无数据」，但 SseChat 接口文档已列出 `bailianchatbot:SseChat`。以接口文档为准；自定义策略建议先用 `bailianchatbot:*` + `Resource: "*"` 验证连通性，再收敛。

## 3. 控制台使用方式

### 3.1 创建与配置 Agent

创建应用只需填写**应用名称**和**应用描述**。配置面板核心项：

- **人设**：提示词方式定义角色、职责、工作流、技能、限制条件；可插入通用模板，编辑后点「优化」由模型改写。
- **机器人开场白**：会话首条机器人消息。
- **知识库**：绑定流程技能与高频问答知识库（可绑定多个）。
- **更多设置**：
  - 模型：温度系数、上下文轮次；
  - 回复语言：`与用户语言相同` / `仅中文` / `仅英文`；
  - 安全：命中输入或输出敏感词时替换为安全预设话术，默认「您说的这个问题我不能回答，您可以尝试询问其他问题」；
  - 模型生成异常：异常或超时时的兜底话术。
- **对话测试**：右侧面板可开启调试模式，实时查看命中的流程技能、答案来源与收集到的参数。
- **API 界面**：控制台调试信息会同步到 API 示例代码，可直接复制调用。

### 3.2 流程技能编排

路径：`知识库管理 > 流程` 或 `+绑定流程` → 新建流程（填名称、描述）→ 编辑进入画布 → 开始节点后添加分支设置触发条件 → 按对话逻辑串联回复/判断/参数收集/API 插件节点。

典型「查天气」流程：开始 → 意图分支 → 参数收集（追问城市）→ API 插件 → 机器人回复。

调试环境两个开关：

- **服务模拟**：API 插件直接返回 mock 值，适用于后端接口尚未就绪；
- **随路参数**：模拟用户提问时携带的外部参数，供 API 插件消费。

编排完成后必须点「测试」，系统会做流程完整性检测，按错误提示修复后再上线。

### 3.3 高频问答知识（FAQ）

路径：`知识库管理 > 高频问答` 或 `+绑定高频问答` → 创建高频问答库 → 编辑 → 新增/导入。单条 FAQ 字段：**问题、答案类型（纯文本 / 富文本）、答案、生效时间（如永久生效）、相似问法**。提交后状态为「生效中」，绑定到 Agent 即可在对话测试中命中，答案支持超链接等富文本格式，并展示答案来源引用。FAQ 也可用于干预文档知识难以回答的问题。

完整操作步骤见 [使用指南](../../raw/_short/guidelines-for-use-7d1ef3a3b76dcf95.md)。

## 4. API 集成

### 4.1 接入方式

- 产品标识：`BailianChatBot / 2024-11-05`（文档中亦称「晓蜜客服对话Agent」），采用 **RPC 签名机制**（V3 请求结构与签名）。
- 推荐直接使用官方多语言 SDK，避免自行实现签名；可在 OpenAPI Explorer 在线调试 `SseChat` 并自动生成 SDK 示例代码。
- 自签名等特殊场景可联系技术支持钉钉群 `147535001692`。

概览见 [API概览](../../raw/_short/api-bailianchatbot-2024-11-05-overview-25e6e249fcb598a6.md)。当前 API 目录仅有一个接口：`SseChat`。

### 4.2 SseChat 请求

```text
POST /sse/bailian/chat HTTP/1.1
```

| 参数 | 类型 | 必填 | 说明 | 示例 |
| --- | --- | --- | --- | --- |
| `AppId` | string | 是 | 应用 ID，控制台创建/查询，**仅支持单个 ID** | `chatbot-cn-dDmF3jcdVf` |
| `WorkspaceId` | string | 是 | 百炼业务空间唯一标识 | `llm-g7jspxljq8k909h3` |
| `Utterance` | string | 是 | 访问者本轮输入 | `你有什么技能？` |
| `SessionId` | string | 否 | 会话 ID，用于保持上下文 | `15e04f27-acd7-...` |
| `SenderId` | string | 否 | 访问者 ID，识别会话中的用户 | `uid129312098593` |
| `SenderNick` | string | 否 | 访问者昵称 | `张三` |
| `VendorParam` | string | 否 | JSON 字符串形式的随路参数，透传到各对话引擎 | `{"phone":123456789}`、`{"name":["a","b"]}`、`{"docLabels":"标签1,标签2"}` |
| `Command` | string | 否 | 指令：`TIMEOUT` 触发对话工厂超时话术；`GUIDEPOST` 触发流程异步服务 | `TIMEOUT` |

要点：
- 多轮上下文靠 `SessionId` 维持，首轮可不传，后续沿用响应中返回的 `SessionId`；
- `VendorParam` 必须是**序列化后的 JSON 字符串**，不是对象；
- `docLabels` 可用于限定文档标签范围。

### 4.3 响应结构

外层字段：`RequestId`、`Data`（any，实际业务载荷）、`Success`、`Message`、`Code`。

`Data` 中的 SSE 消息体关键字段：

| 字段 | 说明 |
| --- | --- |
| `MessageBody.Type` | 如 `Direct` |
| `MessageBody.DirectMessageBody.ContentType` | `PLAIN_TEXT` / `RICH_TEXT` |
| `SentenceList[].Content` | 大模型输出按段落切分，逐段拼接即为完整答案 |
| `SentenceList[].ReferNumber` | 指向 `AnswerReference.ItemList[].Number` 的引用编号 |
| `AnswerReference.ItemList[]` | 引用来源，含 `Title`、`Content`、`DataSource`（如 `FAQ_DIRECT`）、`ReferenceExt.DocName` |
| `HitSystemAskConfig` | 命中的系统话术类型，如 `GPTQA_MODEL`、`NO_ANSWER` |
| `Source` | 答案来源通道，见下表 |
| `StreamEnd` | 流式结束标志，`true` 表示本轮输出完毕 |
| `MessageId` / `SequenceId` / `SessionId` | 消息、序号与会话标识 |

`Source` 取值语义：

| Source | 含义 |
| --- | --- |
| `SYSTEM_ASK_CONFIG` | 系统话术/大模型直答（配合 `HitSystemAskConfig` 判断是否为 `NO_ANSWER` 兜底） |
| `TASK_DRIVEN_DIALOGUE` | 命中流程技能（对话工厂）产生的回复 |
| `NON_STRUCTURAL_KNOWLEDGE` | 命中知识（含 FAQ），带 `AnswerReference` 引用 |

流式消费示例（伪代码）：

```python
buffer = []
for event in sse_stream(resp):          # POST /sse/bailian/chat
    body = event["MessageBody"]["DirectMessageBody"]
    for s in body.get("SentenceList", []):
        buffer.append(s["Content"])
    if event.get("StreamEnd"):
        break
answer = "".join(buffer)
session_id = event["SessionId"]         # 下一轮复用
```

完整参数与多组响应示例见 [SseChat - 问答接口](../../raw/_short/api-bailianchatbot-2024-11-05-ssechat-380ec6ca1daf7cad.md)。错误码参见 [错误中心](https://api.aliyun.com/document/BailianChatBot/2024-11-05/errorCode)。

> **注意**：SseChat 文档的「正常返回示例」把 `Data` 写成字符串 `"详见返回参数补充说明"`，且 `Code` 为数字 `200`，而返回参数表定义 `Code` 为 string。实际解析请以 SSE 消息体示例为准，并对 `Code` 做宽松类型处理。

## 5. 计费

- 每个阿里云 UID 提供 **1000 次免费调用**体验额度。
- 超出后按实际调用次数后付费：**伶鹊对话大模型 0.015 元/次调用**。
- 计数口径：**用户发起一次提问算一次调用**（与输出 token 数、SSE 分片数无关）。
- 仅开通不调用不计费；按日生成账单，从阿里云账户余额扣除。

## 6. 限制与注意事项

- **模型不可选**：仅内置伶鹊对话大模型，只能调温度系数与上下文轮次，不能切换到通用 Qwen 或其他模型。
- **单应用调用**：`AppId` 仅支持传单个 ID，多机器人场景需自行路由。
- **权限粒度粗**：`bailianchatbot` 只支持服务级授权，无法按应用/资源做隔离，多租户隔离需在业务侧实现。
- **流程必须过检**：流程编排后未通过「测试」的完整性检测不要上线；后端未就绪时用「服务模拟」mock，切勿把 mock 配置带到生产。
- **兜底链路要配全**：安全预设话术 + 模型异常兜底话术都要显式配置；客户端还应识别 `HitSystemAskConfig=NO_ANSWER` 做业务侧降级。
- **超时控制**：需要主动触发超时话术时使用 `Command=TIMEOUT`；异步流程使用 `Command=GUIDEPOST`（依赖异步服务配置）。
- **富文本渲染**：`ContentType=RICH_TEXT` 时内容可能含超链接等标记，前端需按富文本安全渲染，避免 XSS。
- **命名不一致**：同一产品在不同文档中分别称为「伶鹊CCAI 客服对话Agent」「晓蜜客服对话Agent」「BailianChatBot」，检索 API/SDK 时统一使用 `BailianChatBot` + 版本 `2024-11-05`。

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


