# agent development official application voicepica ccai beebot agent

客服对话 Agent 是百炼平台提供的 LLM 原生应用，基于伶鹊客服场景专属大模型，旨在帮助企业快速构建具备业务流程编排能力的智能客服机器人。该应用支持可视化流程技能配置、高频问答知识管理及多轮对话调试，并提供标准的 API 接口供开发者集成至自有业务系统。

## 核心功能与能力

### 1. Agent 构建与人设配置
开发者可通过控制台创建应用，并定义机器人的角色设定（姓名、职责）、限制条件及开场白。系统内置通用的人设编排模板，支持通过提示词优化功能自动完善人设内容。在知识库区域，可绑定流程技能和高频问答知识，实现标准化的对话服务逻辑。详见 [产品概述](../../raw/_short/product-overview-voicepica-beebot-agent-1c16370cdb3e121d.md)。

### 2. 可视化流程技能编排
提供拖拽式的业务流程编排能力，支持以下节点类型：
*   **回复节点**：支持固定回复和 Prompt 指令两种模式。
*   **判断节点**：用于分支逻辑控制。
*   **API 插件节点**：实现结构化信息收集及外部系统调用。
*   **参数收集节点**：引导用户补充必要信息。

流程编排完成后，需点击“测试”进行完整性检测。调试时支持“服务模拟”（使用 Mock 值返回）和“随路参数”传递，以便在 API 未就绪或需要透传用户上下文（如手机号）时进行验证。参见 [使用指南](../../raw/_short/guidelines-for-use-7d1ef3a3b76dcf95.md)。

### 3. 高频问答知识配置
针对用户高频率提问的问题，可维护独立的 FAQ 库。支持纯文本或富文本答案格式，并可设置生效时间。当文档检索难以回答特定问题时，可通过干预高频问答知识来确保回复的准确性。

## 关键参数与模型设置

在“更多设置”中，开发者可调整以下关键参数以优化对话效果：

| 参数项 | 说明 |
| :--- | :--- |
| **模型** | 当前仅内置 **伶鹊对话大模型**。 |
| **温度系数** | 控制生成内容的随机性，可根据业务需求调整。 |
| **上下文轮次** | 决定模型参考的历史对话长度。 |
| **回复语言** | 可选“与用户语言相同”、“仅中文”或“仅英文”。 |
| **安全策略** | 包含敏感词拦截及预设话术。默认兜底话术为：“您说的这个问题我不能回答，您可以尝试询问其他问题”。 |
| **异常处理** | 当服务超时或发生异常时，触发配置的兜底回复话术。 |

> **注意**：目前官方文档明确指出当前版本仅支持“伶鹊对话大模型”，若后续平台更新支持其他基座模型，请以控制台实际选项为准。

## API 集成方式

开发者可通过 OpenAPI 调用客服对话 Agent。主要接口为 `SseChat`，采用 RPC 签名机制。

### 请求示例
```http
POST /sse/bailian/chat HTTP/1.1
```

### 关键请求参数
*   **AppId** (必填): 应用 ID，需在控制台获取。
*   **Utterance** (必填): 用户输入的文本。
*   **WorkspaceId** (必填): 百炼业务空间唯一标识。
*   **SessionId** (选填): 会话 ID，用于保持上下文。
*   **VendorParam** (选填): JSON 格式的自定义参数集，用于透传业务数据（如用户标签、设备信息等）。
*   **Command** (选填): 特殊指令，如 `TIMEOUT` 触发超时话术，`GUIDEPOST` 触发异步服务。

### 响应结构
返回数据包含 `MessageBody`，其中 `Source` 字段标识答案来源：
*   `GPTQA_MODEL`: 大模型直接生成的答案。
*   `TASK_DRIVEN_DIALOGUE`: 来自流程技能的答案。
*   `NON_STRUCTURAL_KNOWLEDGE`: 来自 FAQ 知识库的答案。
*   `SYSTEM_ASK_CONFIG`: 系统兜底或敏感词拦截回复。

详细接口定义及 SDK 下载请查阅 [API概览](../../raw/_short/api-bailianchatbot-2024-11-05-overview-25e6e249fcb598a6.md) 及 [SseChat - 问答接口](../../raw/_short/api-bailianchatbot-2024-11-05-ssechat-380ec6ca1daf7cad.md)。

## 计费与权限管理

### 计费规则
*   **免费额度**：每个阿里云 UID 账号提供 **1000 次** 免费调用体验机会。
*   **付费标准**：超出免费额度后，按实际调用次数后付费。单次调用价格为 **0.015 元**。
*   **计费单位**：用户发起一次提问算作一次调用。仅开通服务不产生费用。

### RAM 授权
*   **主账号**：可直接开通使用。
*   **RAM 子账号**：需主账号授予 `AliyunBailianFullAccess` 权限，并在百炼控制台的权限管理页面添加该子账号。
*   **API 权限**：调用 `SseChat` 接口需授予 `bailianchatbot:SseChat` 操作权限。由于该产品不支持资源级授权，策略中的 `Resource` 必须设置为 `"*"`。

## 来源文档

- [产品概述](../../raw/_short/product-overview-voicepica-beebot-agent-1c16370cdb3e121d.md) · [官网](https://help.aliyun.com/zh/model-studio/product-overview-voicepica-beebot-agent)
- [官方应用-伶鹊CCAI-客服对话Agent](../../raw/application-user-guide/agent-development/application-gallery/official-application-voicepica-ccai-beebot-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-voicepica-ccai-beebot-agent)
- [计费说明（客服对话Agent）](../../raw/_short/billing-description-beebot-agent-79405cb47f6f314e.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-description-beebot-agent)
- [使用指南](../../raw/_short/guidelines-for-use-7d1ef3a3b76dcf95.md) · [官网](https://help.aliyun.com/zh/model-studio/guidelines-for-use)
- [API参考](../../raw/_short/api-reference-5-d1909aab710b5c45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-5)
- [API概览](../../raw/_short/api-bailianchatbot-2024-11-05-overview-25e6e249fcb598a6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-overview)
- [授权信息](../../raw/_short/api-bailianchatbot-2024-11-05-ram-50beb24b40704ce8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-ram)
- [API目录](../../raw/_short/api-bailianchatbot-2024-11-05-dir-d8f2c7abb4a27ef2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-dir)
- [SseChat - 问答接口](../../raw/_short/api-bailianchatbot-2024-11-05-ssechat-380ec6ca1daf7cad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianchatbot-2024-11-05-ssechat)


