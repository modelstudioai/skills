# application use cases

百炼平台支持通过低代码或无代码方式，将大模型能力快速集成至网站、企业微信、微信公众号及钉钉等主流业务场景。开发者可结合 RAG（检索增强生成）技术接入私有知识库，构建具备专业问答能力的 AI 助手或智能客服，实现全天候自动化响应与精准知识服务。

## 核心应用场景与集成方式

百炼提供了多种预置模板和连接流方案，覆盖以下主要场景：

1.  **Web 端 AI 助手**：通过 AppFlow 创建 AI 助手并获取悬浮挂件部署脚本，仅需在 HTML 中插入少量代码即可嵌入网站 [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)。
2.  **企业即时通讯集成**：
    *   **企业微信**：利用 AppFlow 连接流关联百炼应用与企业微信自建应用，配置 API 接收消息后即可实现群聊或单聊问答 [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md)。
    *   **钉钉**：创建钉钉应用并授予卡片消息权限，通过 HTTP 模式配置机器人消息接收地址，实现群内 @机器人 交互 [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md)。
3.  **微信公众号智能客服**：基于 AppFlow 模板区分“已认证”与“未认证”公众号场景，分别使用客服接口或被动回复功能实现自动应答 [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md)。
4.  **本地化 RAG 应用**：对于需要灵活控制文档切分、嵌入模型选择或数据隐私要求高的场景，可下载示例代码包，在本地运行 Python 环境，仅调用云端通义千问 API 进行生成 [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)。

## 关键配置参数

无论采用哪种集成方式，核心流程均包含以下关键凭证与参数的配置：

*   **应用 ID (App ID)**：在百炼控制台“我的应用”页面获取，用于标识具体的智能体应用。
*   **API Key**：在百炼控制台“密钥管理”页面创建，用于鉴权调用大模型推理服务。注意完整密钥仅在创建时显示一次，需妥善保存 [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)。
*   **业务空间标识 (AgentKey)**：在新版智能体应用中，需在 AppFlow 参数配置中填写百炼业务空间 ID，确保智能体与 API Key 处于同一业务空间，否则会导致鉴权失败。
*   **WebhookUrl**：由 AppFlow 连接流生成，需填入第三方平台（如企业微信、钉钉）的“接收消息”配置中，作为回调地址。

> **注意**：不同集成渠道对网络和安全配置有特定要求。例如，企业微信集成时若域名主体校验未通过，需配置备案主体一致的二级域名或使用 Nginx 代理；钉钉集成时，AppFlow 目前仅支持 HTTP 模式的消息接收，选择 Stream 模式将无法返回消息 [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md)。

## 知识库与 RAG 优化

为了提升 AI 助手回答私有领域问题的准确性，建议开启知识检索增强（RAG）功能：

1.  **数据上传**：支持 PDF、DOCX、TXT、MD、PPTX、图片及 Excel/CSV 等格式。单文档最大 100MB 或 1000 页，最多上传 200 个文件 [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md)。
2.  **向量存储**：默认使用百炼内置向量存储，若需集中管理多个应用的向量数据，可选择 ADB-PG。
3.  **引用策略**：在应用配置中绑定知识库后，可设置调用方式为“必定调用”，并调整相似度阈值和权重以优化检索效果。
4.  **本地 RAG 调优**：若使用本地构建方案，可通过修改 `chat.py` 中的温度参数、最大回复长度、召回片段数以及自定义 Prompt 模板来精细控制生成效果 [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)。

## 限制与注意事项

*   **计费说明**：虽然部分教程提及免费额度，但实际费用取决于模型调用量、知识库实例运行费及底层资源（如函数计算 FC）。新用户免费额度的适用范围和有效期以官方最新规则为准，不能认定所有相关资源均免费 [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)。
*   **微信公众号限制**：未认证的订阅号只能使用“被动回复消息”功能，该功能限制响应时间为 5 秒，超时无法回复；已认证账号可使用客服接口，无此严格限制 [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md)。
*   **解析耗时**：上传文档后，系统需要进行解析、切片和向量化处理，通常耗时 1~6 分钟，期间知识库状态为“处理中”，需等待状态变为“已就绪”后方可测试 [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md)。
*   **版本差异**：部分旧版教程可能指向“旧版智能体”创建入口，而新版教程推荐使用“Agent 2.0”。建议优先使用新版控制台功能，以获得更好的兼容性和特性支持 [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)。

## 来源文档

- [实践教程](../../raw/application-user-guide/application-use-cases.md) · [官网](https://help.aliyun.com/zh/model-studio/application-use-cases)
- [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-work-wechat)
- [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-website-in-10-minutes)
- [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-wechat-in-10-minutes)
- [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) · [官网](https://help.aliyun.com/zh/model-studio/build-rag-application-based-on-local-retrieval)
- [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-dingtalk)


