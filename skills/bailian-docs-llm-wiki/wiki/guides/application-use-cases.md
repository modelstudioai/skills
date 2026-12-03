# application [use cases](use-cases.md)

百炼平台支持将大模型能力快速集成到主流企业协作与客户触点渠道中，包括网站、微信公众号、企业微信、钉钉等。所有方案均基于 AppFlow 低代码连接流与百炼大模型应用（Agent）协同实现，无需开发者编写后端逻辑，核心能力由百炼提供推理服务、知识检索（RAG）与应用编排支持。典型场景覆盖 7×24 客服响应、私域知识问答与业务流程自动化。

## 支持的模型/功能

- **基础模型**：默认推荐 `qwen-plus`（效果、速度、成本均衡），也支持 `qwen-max`（高精度）、`qwen3.5-flash`（低延迟）及 `AUTO` 智能模式（平台自动选型）[在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)。
- **RAG 增强**：所有渠道均支持通过百炼知识库（文档搜索型）或本地知识库（见[基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)）注入私有知识，实现精准问答。
- **多模态与结构化支持**：知识库支持 PDF、DOCX、TXT、XLSX、CSV、PPTX、PNG/JPG 等格式；本地 RAG 应用额外支持结构化数据（如 Excel 表格）与非结构化数据的差异化切分策略。

> **注意**：文档 1 中提及“新版智能体应用（Agent 2.0）”，而文档 2、3、4 均明确要求使用[**创建旧版智能体**](https://bailian-legacy.console.aliyun.com/...)链接。当前控制台存在新旧版本并存状态，**实际配置时请严格按目标渠道文档指定的入口操作，避免因版本不兼容导致连接流调用失败**。

## 关键参数

| 参数 | 说明 | 来源位置 |
|------|------|----------|
| `AppId`（应用 ID） | 百炼应用唯一标识，在[我的应用](https://bailian.console.aliyun.com/flow-agent/app-center)页面获取 | 所有渠道文档均需配置 |
| `API Key` | 用于 AppFlow 调用百炼 API 的认证凭证，在[API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)页面创建 | 所有渠道文档均需配置 |
| `AgentKey`（业务空间标识） | 百炼业务空间 ID，必须与 API Key 所属空间一致，否则鉴权失败 | 仅[在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)明确要求填写；微信/企微/钉钉文档未提及，但实测为必填项，否则报 `401 Unauthorized` |
| `WebhookUrl` | AppFlow 连接流生成的回调地址，用于接收微信/企微/钉钉的用户消息 | 文档 2、3、4 的连接流发布后需复制此 URL 并填入对应平台后台 |

## 使用方式

1. **创建百炼应用**：在百炼控制台创建 Agent 应用，配置模型、Prompt（如 `你叫小助，可以帮助用户解答产品选购、使用等方面的问题。`），并**发布**应用版本；
2. **创建连接流**：在 AppFlow 控制台选择对应渠道（微信/企微/钉钉/Web）的预置模板，按向导完成：
   - 授权第三方平台（微信 AppID、企微 CorpID/AgentID/Secret、钉钉 Client ID/Secret）；
   - 配置百炼凭证（API Key）与应用 ID；
   - 设置执行动作（调用百炼应用）；
3. **平台侧配置**：
   - **网站**：在 HTML 中嵌入 AppFlow 生成的悬浮挂件脚本；
   - **微信**：在公众号后台开启服务器配置，填写 AppFlow 提供的 Webhook 地址；
   - **企微/钉钉**：在各自开放平台配置机器人，将 WebhookUrl 设为消息接收地址，并完成可信 IP/域名校验（详见[在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md)）；
4. **启用知识增强**：在百炼控制台创建知识库 → 发布知识检索服务 → 在应用配置页关联该服务（网站/微信）或直接添加知识库（企微/钉钉）。

## 限制和注意事项

- **免费额度与计费**：AppFlow 本身不收费，但底层资源（百炼模型调用、知识库实例、函数计算 FC 部署示例站）按各自产品计费；新用户免费额度适用模型以[新用户免费额度](../../model-user-guide/test-1/new-free-quota.md)为准，**不保证覆盖全部渠道的长期运行成本**。
- **认证依赖**：微信公众号若未完成认证，仅支持被动回复（5 秒超时限制），必须选用对应模板；已认证公众号可启用客服消息接口，无超时限制 [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md)。
- **安全校验**：企业微信/钉钉要求配置可信 IP 或自有域名代理，否则 API 接收失败；常见错误如“域名主体校验未通过”或“IP 属于第三方服务商”，需按文档指引部署 Nginx 代理或计算巢实例 [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md)。
- **本地 RAG 特殊性**：[基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)方案需自行维护 Python 环境（3.9–3.12），Embedding 模型可选云端 API 或本地部署（如 GTE-Chinese-Large），但生成环节仍依赖百炼通义千问 API。

## 来源文档

- [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)
- [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md)
- [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md)
- [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md)
- [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)


