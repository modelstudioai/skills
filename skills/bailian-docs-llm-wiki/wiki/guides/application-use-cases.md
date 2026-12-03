# application [use cases](use-cases.md)

百炼平台支持多种企业级 AI 应用场景，核心围绕“大模型能力 + 私有知识增强（RAG）”构建可落地的智能服务。典型用例包括在网站、微信公众号、企业微信、钉钉等主流渠道快速集成 AI 助手，覆盖客户咨询、内部支持、私域运营等高频需求。所有方案均基于统一的百炼应用底座，通过 AppFlow 实现零代码连接与编排。

## 支持的模型/功能

- **基础模型层**：支持 `qwen-max`、`qwen-plus`、`qwen3.5-flash` 等通义千问系列商业模型，以及 `AUTO` 智能模式（平台自动选型）。模型选择直接影响响应质量、延迟与成本，推荐新手使用 `qwen-plus` 作为平衡起点 [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)。
- **RAG 增强能力**：所有用例均支持知识库接入，包括文档搜索、结构化数据问答等场景。知识库类型支持标准版（默认）和向量存储可选 ADB-PG，适用于多应用共享向量数据的集中管理需求 [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md)。
- **本地 RAG 扩展**：除云端知识库外，还提供本地部署方案，允许用户在自有环境中执行文档切分、嵌入向量化，并调用百炼 API 完成生成，适用于对数据主权或切分策略有强定制需求的场景 [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)。

> **注意**：文档 1 中提及“默认创建新版智能体应用（Agent 2.0）”，而文档 2、3、4 均明确要求使用[**创建旧版智能体**](https://bailian-legacy.console.aliyun.com/...)链接。该差异表明：网站嵌入场景已全面升级至 Agent 2.0，而微信、企微、钉钉等连接流场景当前仍依赖旧版 Agent 兼容性。开发者应根据目标渠道选择对应控制台入口。

## 关键参数

| 参数 | 说明 | 取值建议 |
|------|------|----------|
| `应用ID`（App ID） | 百炼应用唯一标识，在应用配置页或[我的应用](https://bailian.console.aliyun.com/flow-agent/app-center)页面获取 | 必填，需与 API Key 同属一个业务空间 |
| `API Key` | 用于调用百炼模型 API 的认证凭证，仅创建时显示一次 | 必填，需在 AppFlow 中配置为连接凭证 |
| `AgentKey`（业务空间标识） | 百炼业务空间 ID，位于[业务空间管理](https://bailian.console.aliyun.com/cn-beijing/settings/workspace) | 仅网站嵌入场景（文档 1）显式要求；微信/企微/钉钉场景未提及，但鉴权失败时需排查此项 |
| `召回片段数` / `相似度阈值` | RAG 检索阶段关键参数，控制知识检索精度与上下文长度 | 默认值通常可用；高精度问答建议调低相似度阈值（如 0.6~0.8），并减少召回数（如 3~5） |
| `温度（temperature）` / `最大输出长度` | 生成阶段参数，影响回答多样性与详略程度 | 温度建议 0.1~0.5（客服场景需确定性），最大长度按业务需求设置（如 512~2048） |

## 使用方式

1. **创建百炼应用**：在百炼控制台创建问答类应用，配置模型、提示词（如 `你叫小助，帮助解答产品选购问题`），并发布版本。
2. **获取凭证**：复制应用 ID 和 API Key（必要时补充 `AgentKey`）。
3. **配置连接流**：
   - 网站嵌入：在 AppFlow 创建 **AI助手 → Web页面集成**，粘贴悬浮挂件脚本；
   - 微信/企微/钉钉：在 AppFlow 使用对应模板（如[企业微信自建应用大模型自动回复](https://appflow.console.aliyun.com/vendor/cn-hangzhou/flow/fastTemplate/tl-qiyeweixinself0813shzoa?from=solution)），完成三方平台授权与百炼凭证绑定；
   - 本地 RAG：下载 `local_rag.zip`，配置 Python 环境与 API Key，运行 `uvicorn main:app --port 7866` 启动服务。
4. **接入知识库（可选）**：上传文档至百炼知识库或本地 `File/` 目录，创建知识检索服务或知识库实例，并在应用配置中关联。

## 限制和注意事项

- **跨平台兼容性**：微信公众号若未完成认证，仅支持被动回复（5秒超时限制），必须选用对应模板；已认证公众号可启用客户消息接口实现异步响应 [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md)。
- **可信 IP 与域名**：企业微信/钉钉要求配置可信 IP 或备案域名。若使用 AppFlow Webhook，需通过内网代理（ECS/Nginx）或计算巢 Nginx 实例转发请求，并将代理 IP 加入可信列表，否则触发安全拦截。
- **文件限制**：云端知识库单文档上限 100MB 或 1000 页；本地 RAG 推荐单文件 ≤100MB，避免 Embedding API 限流导致创建失败。
- **调试与日志**：生产环境上线前，必须进行人工评测（[应用评测](../agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md)），并可通过 AppFlow 添加 SLS 日志节点记录对话流，便于效果分析与归因。

## 来源文档

- [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)
- [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md)
- [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md)
- [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md)
- [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)


