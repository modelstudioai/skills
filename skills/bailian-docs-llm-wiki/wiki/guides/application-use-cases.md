# application [use cases](use-cases.md)

阿里云百炼平台支持将大模型能力快速集成到主流企业通讯与协作平台（如微信公众号、企业微信、钉钉）及自有网站中，构建面向终端用户的智能问答助手。所有方案均基于 RAG（[检索增强生成](../concepts/rag.md)）架构，通过低代码/无代码方式完成端到端配置，核心流程统一为：创建百炼应用 → 获取 API 凭证 → 关联目标平台（AppFlow 连接流或前端嵌入）→ 配置私有知识库。开发者可复用同一套知识库与应用逻辑，适配多渠道部署。

## 支持的模型/功能

- **基础模型**：默认推荐 `千问-Plus`，兼顾效果、速度与成本；亦支持 `qwen-max`（高精度）、`qwen3.5-flash`（低延迟）等商业模型，具体选型需结合场景权衡 [原文标题](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md)。
- **RAG 增强**：所有用例均依赖知识库实现私域问答。云端知识库支持 PDF/DOCX/TXT/XLSX/CSV/PPTX/图片等格式（单文件 ≤100MB），自动完成解析、切片、向量化与索引构建；本地 RAG 方案则提供文档切分策略、嵌入模型（如 GTE-Chinese-Large）及检索参数（召回数、相似度阈值）的完全控制 [原文标题](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)。
- **交互形式**：
  - 微信公众号：被动回复（5秒超时限制）或客服消息接口（需认证）；
  - 企业微信/钉钉：支持群聊/私聊机器人，钉钉需配置 HTTP 模式 Webhook（Stream 模式不兼容）[原文标题](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md)；
  - 网站：通过悬浮挂件脚本嵌入，支持自定义 UI（颜色、头像、预置问题）。

> **注意**：文档 1 与文档 2 在“创建智能体应用”入口上存在矛盾。文档 1 引导使用旧版控制台（`bailian-legacy.console.aliyun.com`），而文档 2 明确说明新版控制台（`bailian.console.aliyun.com/flow-agent/app-center`）为当前默认且已验证，旧版入口仅作为备选。开发者应优先采用新版路径。

## 关键参数

| 参数 | 说明 | 取值建议 |
|------|------|----------|
| **模型温度（temperature）** | 控制生成随机性 | 0.1–0.6（客服场景推荐低值以保证稳定性） |
| **最大输出长度（max_tokens）** | 限制响应 token 数量 | 512–2048（平衡信息量与成本） |
| **召回片段数（top_k）** | RAG 检索返回的最相关段落数 | 3–5（过多引入噪声，过少信息不足） |
| **相似度阈值（similarity_threshold）** | 过滤低相关检索结果 | 0.3–0.7（依据知识库质量动态调整） |
| **携带上下文轮数（history_rounds）** | 模型参考的历史对话轮次 | 1–3（避免上下文膨胀导致幻觉） |

## 使用方式

1. **创建百炼应用**  
   - 访问新版控制台 `https://bailian.console.aliyun.com/flow-agent/app-center/assistant?immediatelyCreate=true` 创建智能体应用；
   - 在“规划”区域设置角色 Prompt（如 `你叫小助，帮助解答产品选购问题`），模型选择 `千问-Plus`；
   - 发布前务必在右侧调试区验证基础问答能力。

2. **获取凭证**  
   - 应用 ID：在 `应用管理` 页面应用卡片上复制；
   - API Key：在 `https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key` 创建并保存（仅显示一次）；
   - **业务空间标识（AgentKey）**：新版应用必需，需与 API Key 同属一个业务空间，否则鉴权失败 [原文标题](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)。

3. **平台集成**  
   - **微信公众号/企业微信/钉钉**：使用 AppFlow 预置模板（如 `tl-kdjfhj1kg123jsj5439fj2`），按向导配置微信 AppID/企业微信 AgentID/钉钉 Client ID + 百炼 API Key + 应用 ID；
   - **网站**：在 AppFlow `AI助手 > Web页面集成` 中生成悬浮挂件脚本，插入 HTML `<body>` 底部。

4. **配置知识库**  
   - 上传文件至 `数据连接` 或 `知识管理 > 创建知识库`；
   - 新版应用需创建并发布 `知识检索服务`，再在应用配置页 `知识库` 区域关联该服务；
   - 旧版应用直接在应用配置页 `文档` 区域添加知识库并设为 `必定调用`。

## 限制和注意事项

- **认证依赖**：微信公众号未认证仅支持被动回复（5秒响应时限），认证后方可使用客服消息接口；企业微信/钉钉需完成应用创建与权限开通（如钉钉需开通 `Card.Streaming.Write` 权限）。
- **网络与安全**：企业微信配置可信 IP 时，若报错“IP 属于第三方服务商”，必须通过 ECS/Nginx 代理转发请求，并将代理机器 IP 加入可信列表 [原文标题](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md)。
- **文件限制**：云端知识库单文件 ≤100MB 或 1000 页，支持格式详见各平台文档；本地 RAG 方案无此限制，但需自行管理计算资源。
- **调试排查**：  
  - 对话无响应：检查 AppFlow 执行日志，确认百炼应用 ID、API Key、AgentKey 是否匹配；  
  - `request error`：验证 API Key 状态及是否与应用同属一业务空间；  
  - `Failed to stream content`：确认前端脚本来自当前 AI 助手 Web 集成页，非示例代码。

## 来源文档

- [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md)
- [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)
- [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)
- [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md)
- [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md)


