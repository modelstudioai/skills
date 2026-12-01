# application [use cases](use-cases.md)

阿里云百炼平台支持将大模型能力快速集成到多种主流企业级通信与网站场景中，包括网站嵌入式AI助手、微信公众号智能客服、企业微信/钉钉机器人等。所有方案均基于统一的RAG应用架构，通过AppFlow实现零代码连接，开发者只需配置模型、凭证与知识库即可完成部署。

## 支持的模型/功能

- **核心模型**：默认推荐 `qwen-plus`（效果、速度、成本均衡），也支持 `qwen-max`（高精度）、`qwen3.5-flash`（低延迟）及 `AUTO` 智能模式 [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)。
- **RAG增强**：所有场景均支持知识库检索增强，可接入结构化/非结构化文档（PDF/DOCX/TXT/XLSX等），并支持自定义切分策略与相似度阈值控制 [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)。
- **多端适配**：提供Web悬浮挂件、微信公众号消息接口、企业微信/钉钉机器人HTTP Webhook三种交付形态，均支持卡片消息、流式响应与引用溯源展示 [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md)。

> **注意**：文档1中提及“新版智能体应用（Agent 2.0）”，而文档2、3、4均明确要求使用[**创建旧版智能体**](https://bailian-legacy.console.aliyun.com/...)链接。经比对，当前AppFlow连接流模板（如微信/企微/钉钉模板）仅兼容旧版Agent API契约，若创建新版Agent会导致连接失败。请务必按文档2/3/4指引使用旧版控制台创建应用。

## 关键参数

| 参数 | 说明 | 来源位置 |
|------|------|----------|
| `application_id` | 百炼应用唯一标识，在[应用管理](https://bailian.console.aliyun.com/#/app-center)页面复制 | 所有文档1.2节 |
| `api_key` | 百炼API密钥，创建后仅显示一次，需妥善保存 | 所有文档1.2节 |
| `agent_key`（业务空间ID） | 用于鉴权，必须与API Key所属业务空间一致，可在[业务空间管理](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)查看 | [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) 2.2节 |
| `webhook_url` | AppFlow生成的HTTP回调地址，用于企业微信/钉钉接收消息 | 文档3第3节、文档4第3节 |
| `token` & `encoding_aes_key` | 企业微信API接收消息必需的加解密凭证，由AppFlow生成并需手动填入 | [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) 4.1节 |

## 使用方式

1. **创建百炼应用**：在百炼控制台创建问答应用，选择模型、配置Prompt（如`你叫小助，可以帮助用户解答产品选购、使用等方面的问题。`），发布应用。
2. **获取凭证**：记录`application_id`和`api_key`；企业微信/钉钉还需获取对应平台凭证（企业ID/AgentId/Secret 或 Client ID/Client Secret）。
3. **配置AppFlow连接流**：
   - 选择预置模板（如微信公众号/企业微信/钉钉/网站集成）；
   - 在“账户授权”步骤分别导入百炼API Key和第三方平台凭证；
   - 在“执行动作”步骤填入`application_id`及其他平台特有参数（如微信AppID、钉钉Client ID）；
   - 发布连接流，获取`webhook_url`或悬浮挂件脚本。
4. **平台侧对接**：
   - 网站：将悬浮挂件脚本插入HTML `<head>` 或 `<body>` 底部；
   - 微信：在公众号后台配置服务器地址为`webhook_url`（认证号）或启用被动回复（未认证号）；
   - 企业微信/钉钉：在应用后台配置API接收地址或机器人HTTP模式URL为`webhook_url`。
5. **增强知识**：通过百炼控制台上传文档→创建知识库→发布知识检索服务→在应用配置页关联知识库。

## 限制和注意事项

- **免费额度**：新用户免费额度覆盖教程全部资源，但仅限指定模型（见[新用户免费额度](../../model-user-guide/test-1/new-free-quota.md)），超出后按token计费；函数计算FC部署示例网站、知识库实例运行等底层资源单独计费 [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)。
- **认证依赖**：微信公众号未认证时仅支持5秒内被动回复，超时即失败；认证后方可使用客服消息接口实现异步响应 [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md)。
- **可信IP与域名**：企业微信要求配置可信IP白名单，若使用AppFlow公网Webhook，需通过内网代理（ECS/Nginx）转发并添加代理机器IP；同时需解决“域名主体校验未通过”问题，推荐使用阿里云二级域名或计算巢Nginx代理 [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md)。
- **文件限制**：云端知识库单文档最大100MB或1000页；本地RAG应用建议单文件不超过100MB以避免Embedding API限流 [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)。
- **调试要点**：出现`request error`或`Failed to stream content`时，优先检查三项一致性：API Key状态、`application_id`准确性、`agent_key`（业务空间ID）与API Key是否同属一个业务空间 [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)。

## 来源文档

- [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)
- [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md)
- [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md)
- [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md)
- [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)


