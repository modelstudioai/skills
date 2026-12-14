# application use cases

百炼平台支持通过低代码或 API 方式将大模型能力集成至网站、钉钉、企业微信及微信公众号等主流业务场景，实现智能客服与问答助手。开发者可结合知识库（RAG）技术增强模型对私有数据的理解能力，并通过 AppFlow 等服务快速完成多端接入与配置。

## 核心应用场景与集成方式

### 1. 网站 AI 助手
适用于需要全天候响应客户咨询的企业官网。通过 **AppFlow** 创建 AI 助手并关联百炼应用，只需在 HTML 中嵌入几行代码即可实现悬浮挂件式交互 [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)。
*   **关键步骤**：创建百炼应用 -> 获取 API Key 与应用 ID -> 在 AppFlow 中配置模型连接 -> 生成 Web 集成脚本 -> 嵌入网站。
*   **注意事项**：若出现 `request error`，需检查 API Key 有效性、智能体与 API Key 是否在同一业务空间，以及应用 ID 是否正确。

### 2. 即时通讯工具集成
针对企业内部协作或外部客户服务，支持无缝对接钉钉、企业微信和微信公众号。这些场景通常无需编写前端代码，主要依赖 **AppFlow** 的预置模板进行连接流配置。

*   **钉钉机器人**：需在钉钉开放平台创建应用并获取 Client ID/Secret，授予卡片消息权限，通过 AppFlow 模板建立连接流，并将 Webhook URL 配置到钉钉机器人的 HTTP 接收模式 [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md)。
    *   > **注意**：钉钉机器人目前仅支持 **HTTP 模式** 接收消息，选择 Stream 模式会导致无法返回消息。
*   **企业微信助手**：流程类似钉钉，但需额外处理“域名主体校验”问题。若域名未备案或主体不一致，需通过 AppFlow 的内网代理功能（如部署 Nginx 或使用计算巢实例）来配置可信 IP 和域名 [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md)。
*   **微信公众号客服**：分为已认证和未认证两种情况。已认证公众号可使用客服接口主动回复；未认证公众号仅支持被动回复，且响应时间限制为 5 秒 [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md)。

### 3. 本地化 RAG 应用构建
对于数据敏感或需要灵活控制文档切分策略的场景，可采用“本地检索 + 云端生成”架构。检索环节在本地执行，生成环节调用通义千问 API [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)。
*   **环境要求**：Python 3.9 - 3.12，需安装特定依赖包。
*   **优势**：避免大文件上传失败，支持自定义 Embedding 模型（如使用 ModelScope 本地模型）。

## 关键参数与配置建议

在所有场景中，提升回答准确率的核心在于 **知识库（RAG）** 的配置与 **提示词（Prompt）** 优化。

| 配置项 | 建议值/说明 | 适用场景 |
| :--- | :--- | :--- |
| **模型选择** | 默认推荐 `AUTO` 或 `千问-Plus`。`qwen-max` 性能最佳但成本高，`qwen-flash` 速度快成本低。 | 所有场景 |
| **温度 (Temperature)** | 客服场景建议较低值（如 0.1-0.3）以保证回答稳定性；创意场景可适当调高。 | 本地 RAG / API 调用 |
| **召回片段数** | 控制参考文本段数量。值越大信息越全但噪音可能增加；值越小更精准。 | 本地 RAG |
| **相似度阈值** | 剔除低相关性片段。设为 0 表示不剔除。 | 本地 RAG |
| **上下文轮数** | 控制参考历史对话的长度。设为 1 表示不参考历史。 | 本地 RAG |

> **注意**：不同文档对模型选择的描述存在差异。[实践教程](../../raw/application-user-guide/application-use-cases.md) 中的子文档部分仍引用旧版控制台链接或默认模型，而最新指南推荐使用新版智能体应用（Agent 2.0）及 `AUTO` 模式以平衡成本与效果。请以具体集成场景的最新文档为准。

## 限制与注意事项

1.  **计费说明**：虽然部分教程提及“新用户免费额度”，但实际使用中涉及百炼模型调用费、知识库运行费及函数计算（FC）费用。请根据各云产品计费规则评估成本 [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)。
2.  **文件解析延迟**：上传文档至知识库后，系统需进行解析、切片和向量化，通常耗时 1-6 分钟，期间不可用于检索。
3.  **文件大小限制**：
    *   云端知识库：单文档最大 100MB 或 1000 页，单图片最大 20MB。
    *   本地 RAG：受限于 Embedding API 限流，不建议传入超过 100MB 的文件 [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)。
4.  **安全与权限**：
    *   企业微信集成时，若报错“IP属于第三方服务商”，需确保使用的 IP 未被其他企业复用，或通过 ECS/Nginx 代理解决可信 IP 问题。
    *   微信公众号授权必须使用主管理员账号扫码，否则会导致授权失败。
5.  **评测与优化**：正式上线前，强烈建议组织业务人员进行人工评测，并通过优化提示词、调整文档切分策略来改进效果 [实践教程](../../raw/application-user-guide/application-use-cases.md)。

## 来源文档

- [实践教程](../../raw/application-user-guide/application-use-cases.md) · [官网](https://help.aliyun.com/zh/model-studio/application-use-cases)
- [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-website-in-10-minutes)
- [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-dingtalk)
- [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-work-wechat)
- [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-wechat-in-10-minutes)
- [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) · [官网](https://help.aliyun.com/zh/model-studio/build-rag-application-based-on-local-retrieval)


