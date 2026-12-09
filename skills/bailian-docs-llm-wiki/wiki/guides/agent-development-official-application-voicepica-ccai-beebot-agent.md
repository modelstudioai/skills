# agent development official application voicepica ccai beebot agent

客服对话 Agent（伶鹊 CCAI / Beebot Agent）是百炼应用广场提供的官方 LLM 原生应用，基于 Qwen 训练的客服场景专属模型「伶鹊对话大模型」，用于快速构建企业客服机器人。开发者可通过控制台配置人设、绑定可视化流程技能与高频问答知识库，再通过 `BailianChatBot` OpenAPI（SSE 流式接口）集成到自有业务系统。本文汇总开通授权、Agent 配置、流程编排、API 调用与计费的关键信息。

## 支持的模型与核心能力

| 能力 | 说明 |
| --- | --- |
| 内置模型 | **伶鹊对话大模型**（基于 Qwen 的客服场景专属训练模型），不可替换为其他模型 |
| Agent 构建 | 人设模板、角色设定/限制条件、机器人开场白、知识库绑定 |
| 流程技能 | 可视化编排：回复、判断、API 插件、参数收集节点；支持意图分支 |
| 高频问答（FAQ） | 纯文本/富文本答案、相似问法、生效时间、批量导入 |
| 通用设置 | 温度系数、上下文轮次、通识知识、回复语言、安全拦截、异常兜底话术 |

产品定位与能力清单见 [产品概述](../../raw/_short/product-overview-voicepica-beebot-agent-1c16370cdb3e121d.md)。

> **注意**：[API概览](../../raw/_short/api-bailianchatbot-2024-11-05-overview-25e6e249fcb598a6.md) 中该产品被称为「晓蜜客服对话Agent / 2024-11-05」，而控制台与其他文档统一使用「伶鹊 CCAI / 客服对话 Agent」。二者指向同一 OpenAPI 产品码 `BailianChatBot`，命名差异属历史遗留，以 API 版本 `2024-11-05` 为准。

## 开通与权限准备

1. **主账号**：在 [阿里云百炼-应用广场-客服对话Agent](https://bailian.console.aliyun.com/#/app/app-market/beebot) 右上角点击「免费开通」，或直接使用商品开通地址（`commodityCode=sfm_beebot_public_cn`）。仅开通不产生费用。
2. **RAM 子账号**：需主账号完成两步授权：
   - RAM 控制台创建子账号并授予 `AliyunBailianFullAccess`（资源范围设为**账号级别**）；
   - 百炼「权限管理」页面 → 添加用户 → 类型选 **RAM 用户** → 选择该子账号。
3. **API 调用凭证**：为 RAM 用户单独创建 AccessKey，按最小权限原则配置策略，避免使用主账号 AK。

服务级 RAM 代码为 `bailianchatbot`，**不支持资源级授权**，策略中必须写 `"Resource": "*"`；也未定义产品级条件关键字。详见 [授权信息](../../raw/_short/api-bailianchatbot-2024-11-05-ram-50beb24b40704ce8.md)。

> **注意**：授权信息页的「操作（Action）」表格显示"暂无数据"，但 SseChat 接口文档明确列出了 `bailianchatbot:SseChat` 这一权限点。编写自定义策略时请以接口文档中的 Action 为准，或直接使用 `bailianchatbot:*`。

## Agent 配置要点

### 人设与开场白
- 通过提示词定义角色、职责、工作流、技能与限制条件；可插入通用模板，编辑后点击**优化**由模型改写人设。
- 开场白为用户进入对话框时机器人主动发出的首条消息。

### 更多设置（关键参数）
- **模型参数**：温度系数、上下文轮次（影响多轮记忆长度与 token 消耗）。
- **回复语言**：`与用户语言相同` / `仅中文` / `仅英文`。
- **安全**：命中输入或输出敏感词时自动替换为安全预设话术，默认值为"您说的这个问题我不能回答，您可以尝试询问其他问题"。
- **模型生成异常**：服务超时或异常时的兜底话术。

### 知识库
- **流程技能**：处理需要多轮参数收集或外部系统调用的业务场景。
- **高频问答**：处理固定问答，也可用于干预文档难以回答的问题。

完整操作步骤参见 [使用指南](../../raw/_short/guidelines-for-use-7d1ef3a3b76dcf95.md)。

## 可视化流程技能编排

典型结构：`开始` → `意图分支` → （可选）`参数收集` → `API 插件` → `机器人回复`。

- **回复节点**支持两种模式：固定回复、[prompt](prompt.md) 指令。
- **参数收集节点**用于结构化追问缺失参数（如"请问您想查询哪个城市的天气呢？"）。
- **API 插件节点**用于与外部系统二次集成。

调试环境两个开关：
- **服务模拟**：API 插件直接返回 mock 值，适用于后端接口尚未就绪。
- **随路参数**：随用户提问一并传入的外部参数（如来电号码），可在后续 API 插件中引用；对应 API 侧的 `VendorParam`。

> **注意**：流程编排完成后必须点击**测试**触发完整性检测，存在错误的流程无法正常发布运行。

## API 调用

### 接口概览

| 项 | 值 |
| --- | --- |
| 产品 / 版本 | `BailianChatBot` / `2024-11-05` |
| 签名机制 | RPC（V3 签名） |
| 请求语法 | `POST /sse/bailian/chat` |
| 接口 | `SseChat`（SSE 流式问答） |
| RAM Action | `bailianchatbot:SseChat` |
| 调试 | [OpenAPI Explorer](https://api.aliyun.com/api/BailianChatBot/2024-11-05/SseChat) |

推荐直接使用官方多语言 SDK，无需自行实现签名；确需自签名时建议先联系技术支持（钉钉群 147535001692）。

### 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `AppId` | string | 是 | 应用 ID，控制台创建/查询，仅支持单个 ID，如 `chatbot-cn-dDmF3jcdVf` |
| `WorkspaceId` | string | 是 | 百炼业务空间标识，如 `llm-g7jspxljq8k909h3` |
| `Utterance` | string | 是 | 用户输入文本 |
| `SessionId` | string | 否 | 会话 ID，用于保持上下文；不传则无法延续多轮 |
| `SenderId` | string | 否 | 访问者 ID，用于区分同一会话中的用户 |
| `SenderNick` | string | 否 | 访问者昵称 |
| `VendorParam` | string | 否 | JSON 字符串形式的随路参数，如 `{"phone":123456789}`、`{"name":["a","b"]}`、`{"docLabels":"标签1,标签2"}` |
| `Command` | string | 否 | 指令：`TIMEOUT` 触发对话工厂超时话术；`GUIDEPOST` 触发流程异步服务 |

字段定义与响应结构详见 [SseChat - 问答接口](../../raw/_short/api-bailianchatbot-2024-11-05-ssechat-380ec6ca1daf7cad.md)。

### 响应解析

外层为 `RequestId` / `Data` / `Success` / `Message` / `Code`；`Data` 中每个 SSE 事件的关键字段：

- `StreamEnd`：`false` 表示流未结束，`true` 为最后一帧。
- `SessionId`：回传的会话 ID，下一轮请求应带上以维持上下文。
- `MessageBody.DirectMessageBody.SentenceList[].Content`：答案分片，按顺序拼接即为完整回复。
- `ContentType`：`PLAIN_TEXT` 或 `RICH_TEXT`。
- `Source`：答案来源，用于区分链路：

| Source | 含义 |
| --- | --- |
| `SYSTEM_ASK_CONFIG` + `HitSystemAskConfig=GPTQA_MODEL` | 大模型生成 |
| `SYSTEM_ASK_CONFIG` + `HitSystemAskConfig=NO_ANSWER` | 无答案兜底话术 |
| `TASK_DRIVEN_DIALOGUE` | 流程技能命中 |
| `NON_STRUCTURAL_KNOWLEDGE` | 知识/FAQ 命中，含 `AnswerReference.ItemList` 引用信息，`SentenceList[].ReferNumber` 与之对应 |

> **注意**：文档「正常返回示例」中 `Code` 为数字 `200`，而返回参数表将其定义为 `string` 类型。客户端解析时建议做宽松处理（数字/字符串均兼容），不要强类型断言。

## 计费

- 计费单位：**一次用户提问 = 一次调用**（非 token 计费）。
- 每个阿里云 UID 提供 **1000 次免费调用**额度。
- 超出后按量后付费：**伶鹊对话大模型 0.015 元/次调用**，按日出账从账户余额扣除。
- 仅开通服务不调用不产生费用。

控制台的「调用量」页面展示的是 token 消耗量，可用于评估上下文长度，但**账单以调用次数为准**，两者口径不同，勿混用。规则原文见 [计费说明（客服对话Agent）](../../raw/_short/billing-description-beebot-agent-79405cb47f6f314e.md)。

## 限制与注意事项

- **模型不可更换**：仅内置伶鹊对话大模型，可调参数限于温度系数与上下文轮次。
- **AppId 单值**：一次请求只能指定一个应用，多机器人场景需在业务侧路由。
- **上下文依赖 SessionId**：跨请求不传 `SessionId` 会丢失多轮状态与已收集参数。
- **授权粒度为服务级**：无法按应用/资源做 RAM 隔离，多租户隔离需在业务层实现。
- **AK 安全**：禁止在客户端硬编码 AccessKey，SSE 调用应由服务端代理转发。
- **敏感词与兜底**：安全拦截和异常兜底会覆盖模型输出，联调时若收到固定话术，先检查 `HitSystemAskConfig` 与安全配置而非模型效果。
- **流程上线前必测**：未通过完整性检测的流程会影响线上应答。

## 来源文档

- [官方应用-伶鹊CCAI-客服对话Agent](../../raw/application-user-guide/agent-development/application-gallery/official-application-voicepica-ccai-beebot-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-voicepica-ccai-beebot-agent)
- [产品概述](../../raw/_short/product-overview-voicepica-beebot-agent-1c16370cdb3e121d.md) · [官网](https://help.aliyun.com/zh/model-studio/product-overview-voicepica-beebot-agent)
- [使用指南](../../raw/_short/guidelines-for-use-7d1ef3a3b76dcf95.md) · [官网](https://help.aliyun.com/zh/model-studio/guidelines-for-use)
- [计费说明（客服对话Agent）](../../raw/_short/billing-description-beebot-agent-79405cb47f6f314e.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-description-beebot-agent)
- [API参考](../../raw/_short/api-reference-5-d1909aab710b5c45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-5)
- [API目录](../../raw/_short/api-bailianchatbot-2024-11-05-dir-d8f2c7abb4a27ef2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-dir)
- [API概览](../../raw/_short/api-bailianchatbot-2024-11-05-overview-25e6e249fcb598a6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-overview)
- [授权信息](../../raw/_short/api-bailianchatbot-2024-11-05-ram-50beb24b40704ce8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-ram)
- [SseChat - 问答接口](../../raw/_short/api-bailianchatbot-2024-11-05-ssechat-380ec6ca1daf7cad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-ssechat)


