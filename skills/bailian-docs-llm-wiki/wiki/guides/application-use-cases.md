# application [use cases](use-cases.md)

百炼平台支持多种企业级 AI 应用场景，核心围绕“大模型能力 + 私有知识增强（RAG）”构建可落地的智能服务。典型用例包括在网站、微信公众号、企业微信、钉钉等主流渠道快速集成 AI 助手，覆盖客户咨询、内部支持、私域运营等高频需求。所有方案均基于统一的百炼应用底座，通过 AppFlow 实现零代码连接与编排。

## 支持的模型/功能

- **基础模型**：默认推荐 `千问-Plus`（效果、速度、成本均衡），也支持 `qwen-max`（高精度）、`qwen3.5-flash`（低延迟）及 `AUTO` 智能模式（平台自动选型）[在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)。
- **RAG 增强**：所有用例均支持关联知识库，实现私有文档问答。知识库类型包括标准文档搜索、结构化/非结构化数据集，支持 ADB-PG 向量存储以集中管理多应用向量数据 [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md)。
- **本地 RAG 可选**：如需完全控制文档切分与嵌入模型，可部署本地 RAG 应用，检索环节在本地执行，生成环节调用百炼通义千问 API [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)。

> **注意**：文档 1 与文档 2–4 在“创建应用”步骤中存在模型创建路径矛盾。文档 1 明确要求使用新版智能体（Agent 2.0）控制台（`https://bailian.console.aliyun.com/.../assistant?immediatelyCreate=true`），而文档 2、3、4 均指向旧版智能体入口（`https://bailian-legacy.console.aliyun.com/...`）。当前生产环境已全面切换至 Agent 2.0，旧版入口仅作兼容，**请开发者优先使用新版控制台创建应用**。

## 关键参数

| 参数 | 说明 | 取值建议 |
|------|------|----------|
| **模型选择** | 决定推理质量与响应速度 | 新手用 `AUTO`；业务敏感场景选 `qwen-plus`；需极致性能选 `qwen-max`；高并发轻量场景选 `qwen3.5-flash` |
| **温度（temperature）** | 控制输出随机性 | 默认 `0.5`；需确定性回复设为 `0.1`；创意生成可设 `0.8` |
| **最大输出长度（max_tokens）** | 限制响应 token 数 | 默认 `2048`；简短问答可设 `512`；长文档摘要建议 `4096` |
| **召回片段数（top_k）** | RAG 检索返回的文本段数量 | 默认 `3`；复杂问题可增至 `5`；简单问答可降至 `1` |
| **相似度阈值（similarity_threshold）** | 过滤低相关检索结果 | 默认 `0.3`；严格匹配可设 `0.6`；宽松召回可设 `0.1` |

## 使用方式

1. **创建百炼应用**：在百炼控制台创建大模型问答应用，配置提示词（如 `你叫小助，帮助解答产品选购问题`），发布后获取 **应用 ID** 和 **API Key**。
2. **配置知识库（可选但推荐）**：上传 PDF/DOCX/TXT 等文件 → 创建知识库 → 发布知识检索服务 → 在应用配置页关联该服务。
3. **通过 AppFlow 集成目标渠道**：
   - **网站**：在 AppFlow 创建 AI 助手 → 导入百炼应用 → 配置 Web 页面集成 → 复制悬浮挂件脚本插入 HTML。
   - **微信公众号**：使用 AppFlow 微信模板 → 授权公众号凭证 → 绑定百炼应用 ID/API Key → 发布连接流。
   - **企业微信/钉钉**：创建对应平台应用 → 获取 Client ID/Secret 或 AgentID/Secret → 在 AppFlow 模板中配置凭证与 Webhook → 发布后在平台侧启用机器人。
4. **验证与调优**：在目标渠道发起对话测试；若效果不佳，参考 [应用评测](../agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md) 进行人工评估，并优化提示词或知识库。

## 限制和注意事项

- **凭证隔离**：百炼 API Key、应用 ID、业务空间标识（`AgentKey`）三者必须属于同一业务空间，否则鉴权失败 [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)。
- **微信认证限制**：未认证公众号仅支持被动回复（5秒超时限制），认证后方可使用客服消息接口实现异步响应 [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md)。
- **企业微信/钉钉可信 IP**：配置 API 接收时需将 AppFlow 提供的 IP 白名单添加至平台后台，否则消息无法送达；若报错“IP 属于第三方服务商”，需启用 AppFlow 内网代理并使用自有 ECS 或托管实例转发 [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md)。
- **文件限制**：云端知识库单文档 ≤100MB 或 1000 页；本地 RAG 应用不建议上传 >100MB 文件，以防 Embedding API 限流超时 [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)。
- **费用说明**：AppFlow 本身不收费，但关联的百炼模型调用、知识库实例、函数计算（FC）等资源按各自计费规则收取，新用户免费额度适用范围以实际规则为准 [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)。

## 来源文档

- [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)
- [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md)
- [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md)
- [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md)
- [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)


