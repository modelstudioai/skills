# application [use cases](use-cases.md)

阿里云百炼平台支持将大模型能力快速集成到主流企业通讯与业务平台中，实现开箱即用的 AI 助手、智能客服与知识问答服务。所有方案均基于 AppFlow 低代码连接流与百炼 RAG 应用构建，无需自行部署模型或向量数据库，开发者只需配置凭证、Webhook 和知识库即可完成端到端交付。

## 支持的模型/功能

- **核心模型**：默认推荐 `千问-Plus`（平衡效果、速度与成本），也支持 `qwen-max`、`qwen3.5-flash` 等商业模型；[在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)明确说明新版智能体应用支持 `AUTO` 智能模式自动选型。
- **RAG 增强**：所有场景均支持知识检索增强（RAG），通过上传 `.pdf`、`.docx`、`.txt`、`.xlsx` 等格式文档（单文件 ≤100 MB）构建私有知识库；[基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)进一步支持结构化/非结构化数据分离管理与自定义切分策略。
- **多模态扩展**：企业微信、钉钉等方案支持卡片消息（含引用文档展示、思考过程渲染），需配合特定模板与工作流使用；详见[在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md)中“如何展示回答引用的文档”章节。

> **注意**：文档 1、2、4 均要求使用“旧版智能体”创建入口（`bailian-legacy.console.aliyun.com`），而文档 3 明确要求使用新版智能体（`bailian.console.aliyun.com/flow-agent/...`），且新版已移除“应用配置”页面，改用“规划”区域配置模型与提示词。实际开发应以新版控制台为准，旧版入口仅作兼容性保留。

## 关键参数

| 参数 | 说明 | 来源位置 |
|------|------|----------|
| `应用ID` | 百炼应用唯一标识，用于 API 调用与连接流绑定 | [应用管理](https://bailian.console.aliyun.com/flow-agent/app-center)（新版）或 `?tab=app#/app-center`（旧版） |
| `API Key` | 百炼服务调用凭证，需在连接流中配置为凭证 | [API Key 页面](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)（新版）或 `?tab=app#/api-key`（旧版） |
| `AgentKey`（业务空间 ID） | 新版智能体必需参数，用于校验 API Key 与应用归属同一业务空间 | [业务空间管理](https://bailian.console.aliyun.com/cn-beijing/settings/workspace) |
| `WebhookUrl` | AppFlow 生成的 HTTP 回调地址，需填入企业微信/钉钉/公众号后台 | AppFlow 连接流发布后复制 |
| `相似度阈值` / `召回片段数` | 控制 RAG 检索精度与范围，影响回答相关性 | 应用配置页“知识库”区域（旧版）或“检索策略”面板（新版） |

## 使用方式

1. **创建百炼应用**：选择模型（如 `千问-Plus`）、设置 Prompt（如 `你叫小助，可以帮助用户解答产品选购、使用等方面的问题`），发布应用；
2. **准备知识库（可选但推荐）**：上传文档 → 创建知识库 → 发布知识检索服务（新版）或直接关联（旧版）；
3. **配置连接流**：
   - 企业微信：使用 [企业微信自建应用大模型自动回复模板](https://appflow.console.aliyun.com/vendor/cn-hangzhou/flow/fastTemplate/tl-qiyeweixinself0813shzoa)，配置企业 ID/AgentId/Secret + 百炼 API Key；
   - 微信公众号：根据认证状态选择对应模板（已认证/未认证），配置 AppID + 百炼 API Key；
   - 钉钉：使用 [钉钉机器人模板](https://appflow.console.aliyun.com/vendor/cn-hangzhou/flow/fastTemplate/tl-cd3233c4582285f4de63)，配置 Client ID/Client Secret + 百炼 API Key；
   - 网站嵌入：在 AppFlow **AI助手 > Web页面集成** 中生成悬浮挂件脚本，插入 HTML 即可；
4. **平台侧配置**：将 `WebhookUrl` 及 [Token](../concepts/token.md)/EncodingAESKey（企业微信）、可信 IP（企业微信/钉钉）等填入对应平台后台；
5. **验证与迭代**：通过平台内聊天测试，结合 [应用评测](../agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md) 优化 Prompt 或知识库。

## 限制和注意事项

- **免费额度适用性**：文档 1 和文档 4 声称“新用户免费额度可完全覆盖”，但文档 3 明确指出“AppFlow 的 AI 助手功能本身不收费，但底层资源（模型调用、知识库实例、FC）按各自计费规则收取”，实际费用取决于模型选择与调用量，不可默认全免费。
- **认证依赖**：微信公众号未认证时仅支持被动回复（5 秒超时限制），必须使用专用模板；企业微信/钉钉无此限制，但需确保管理员权限开通。
- **网络与安全**：企业微信/钉钉要求配置可信 IP，若使用 AppFlow 默认域名可能触发“IP 属于第三方服务商”报错；此时需启用 [内网代理](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md#cc72915644bm4) 或自建 Nginx 转发。
- **本地 RAG 差异**：文档 5 提供的本地 RAG 方案（`local_rag.zip`）完全脱离百炼控制台，需自行维护 Python 环境、Embedding 模型及向量存储，适用于对数据主权与切分逻辑有强定制需求的场景，与前述 SaaS 化方案属不同技术路径。

## 来源文档

- [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md)
- [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md)
- [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)
- [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md)
- [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)


