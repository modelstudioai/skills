# agent development official application voicepica ccai beebot agent

客服对话 Agent 是百炼平台提供的 LLM 原生应用，基于伶鹊客服场景专属大模型，帮助企业快速构建具备业务流程编排能力的智能客服机器人。该应用支持可视化流程技能配置、高频问答知识管理及多轮对话调试，并提供标准的 OpenAPI 接口供开发者集成。

## 核心功能与能力

### 1. Agent 构建与人设配置
开发者可通过控制台创建应用，定义机器人的角色设定（姓名、职责）、限制条件及开场白。系统内置通用的人设编排模板，并支持通过“优化”按钮利用模型自动完善人设提示词。在知识库区域，可绑定流程技能和高频问答知识，实现标准化的对话服务。详见 [使用指南](../../raw/_short/guidelines-for-use-7d1ef3a3b76dcf95.md)。

### 2. 可视化流程技能编排
提供拖拽式的业务流程编排能力，支持以下节点类型：
*   **回复节点**：支持固定回复和 Prompt 指令两种模式。
*   **判断节点**：用于逻辑分支控制。
*   **参数收集节点**：结构化收集用户信息，支持追问机制。
*   **API 插件节点**：调用外部系统接口，实现二次集成。

流程编排完成后，需点击“测试”进行完整性检测，确保逻辑闭环。

### 3. 高频问答知识 (FAQ)
针对用户高频率提问的问题，可维护对应的标准答案。支持纯文本或富文本格式，并可设置生效时间。此功能可用于干预文档中难以回答的问题，提升特定场景下的应答准确率。

### 4. 更多设置与安全策略
*   **模型参数**：当前内置“伶鹊对话大模型”，支持调整温度系数和上下文轮次。
*   **回复语言**：可选“与用户语言相同”、“仅中文”或“仅英文”。
*   **安全拦截**：当输入或输出命中敏感词时，自动触发预设的安全话术（默认：“您说的这个问题我不能回答...”）。
*   **兜底策略**：配置模型生成异常或服务超时时的默认回复。

## API 集成参考

客服对话 Agent 提供 RPC 风格的 OpenAPI，主要接口为 `SseChat`（问答接口）。

### 关键请求参数
| 参数名 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `AppId` | string | 是 | 应用 ID，需在控制台获取。 |
| `WorkspaceId` | string | 是 | 百炼业务空间唯一标识。 |
| `Utterance` | string | 是 | 用户输入的文本内容。 |
| `SessionId` | string | 否 | 会话 ID，用于保持上下文。若为空则开启新会话。 |
| `VendorParam` | string | 否 | JSON 格式的随路参数，用于传递自定义数据（如手机号、标签等）至对话引擎。 |
| `Command` | string | 否 | 特殊指令，如 `TIMEOUT`（触发超时话术）或 `GUIDEPOST`（触发异步服务）。 |

### 响应结构说明
返回数据包含 `MessageBody`，其中 `Source` 字段标识答案来源：
*   `SYSTEM_ASK_CONFIG`: 来自大模型生成的答案或兜底回复。
*   `TASK_DRIVEN_DIALOGUE`: 来自流程技能节点的执行结果。
*   `NON_STRUCTURAL_KNOWLEDGE`: 来自高频问答库的匹配结果。

具体接口定义及签名方式请参考 [API概览](../../raw/_short/api-bailianchatbot-2024-11-05-overview-25e6e249fcb598a6.md)。

## 计费说明

*   **免费额度**：每个阿里云 UID 账号提供 **1000 次** 免费调用体验机会。
*   **后付费规则**：超出免费额度后，按实际调用次数计费。单次提问算作一次调用。
*   **单价**：伶鹊对话大模型价格为 **0.015 元/次**。
*   **注意**：仅开通服务不产生费用，费用以实际调用为准。详见 [计费说明（客服对话Agent）](../../raw/_short/billing-description-beebot-agent-79405cb47f6f314e.md)。

## 前置操作与权限管理

### 主账号
直接访问百炼控制台的应用广场，点击“免费开通”即可使用。

### RAM 子账号
若使用 RAM 子账号，主账号需完成以下授权步骤：
1.  在 RAM 控制台为子账号添加权限策略 `AliyunBailianFullAccess`。
2.  在百炼控制台的“权限管理”页面，将子账号添加为成员。

> **注意**：
> 关于 API 调用的权限粒度，[授权信息](../../raw/_short/api-bailianchatbot-2024-11-05-ram-50beb24b40704ce8.md) 文档指出该产品目前不支持对具体资源 ARN 进行细粒度授权，RAM 策略中的 `Resource` 必须指定为 `"*"`。此外，虽然产品概述中提到基于 Qwen 模型训练，但在具体配置界面中明确显示内置模型名称为“伶鹊对话大模型”，开发者在引用模型名称时应以控制台实际显示为准。

## 来源文档

- [官方应用-伶鹊CCAI-客服对话Agent](../../raw/application-user-guide/agent-development/application-gallery/official-application-voicepica-ccai-beebot-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-voicepica-ccai-beebot-agent)
- [产品概述](../../raw/_short/product-overview-voicepica-beebot-agent-1c16370cdb3e121d.md) · [官网](https://help.aliyun.com/zh/model-studio/product-overview-voicepica-beebot-agent)
- [计费说明（客服对话Agent）](../../raw/_short/billing-description-beebot-agent-79405cb47f6f314e.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-description-beebot-agent)
- [使用指南](../../raw/_short/guidelines-for-use-7d1ef3a3b76dcf95.md) · [官网](https://help.aliyun.com/zh/model-studio/guidelines-for-use)
- [API参考](../../raw/_short/api-reference-5-d1909aab710b5c45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-5)
- [API概览](../../raw/_short/api-bailianchatbot-2024-11-05-overview-25e6e249fcb598a6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-overview)
- [SseChat - 问答接口](../../raw/_short/api-bailianchatbot-2024-11-05-ssechat-380ec6ca1daf7cad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-ssechat)
- [授权信息](../../raw/_short/api-bailianchatbot-2024-11-05-ram-50beb24b40704ce8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-ram)
- [API目录](../../raw/_short/api-bailianchatbot-2024-11-05-dir-d8f2c7abb4a27ef2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-dir)


