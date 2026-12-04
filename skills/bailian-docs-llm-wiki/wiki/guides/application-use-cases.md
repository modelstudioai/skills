# application [use cases](use-cases.md)

百炼平台提供多种开箱即用的应用集成方案，支持将大模型能力快速接入网站、微信公众号、企业微信和钉钉等渠道。核心流程为：创建百炼智能体应用 → 通过 AppFlow 连接目标渠道 → 配置知识库实现 RAG 问答。此外，也支持基于本地知识库构建独立的 RAG 应用，满足数据不出域的私域问答需求。

## 支持的集成渠道与架构

| 渠道 | 连接方式 | 是否需要编码 | 参考文档 |
|------|----------|-------------|----------|
| 网站（Web） | AppFlow AI 助手 + 悬浮挂件脚本 | 仅需粘贴几行 HTML | [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) |
| 微信公众号 | AppFlow 连接流模板 | 无需编码 | [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) |
| 企业微信 | AppFlow 连接流 + Webhook | 无需编码 | [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) |
| 钉钉 | AppFlow 连接流 + HTTP 机器人 | 无需编码 | [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) |
| 本地部署 | Python + Gradio + 通义千问 API | 需要 Python 环境 | [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) |

所有渠道集成的通用架构为：**用户消息 → 渠道平台 → AppFlow 连接流 → 百炼智能体应用（含 RAG）→ 回复**。

## 关键参数与凭证

### 百炼侧必需凭证

- **应用 ID**：在百炼控制台「我的应用」页面获取，用于标识调用哪个智能体。
- **API Key**：在百炼控制台「API Key」页面创建，完整密钥仅在创建时显示一次。
- **业务空间标识（AgentKey）**：AppFlow 配置时需填写，确保智能体与 API Key 在同一业务空间，否则鉴权失败。

### 各渠道额外凭证

| 渠道 | 所需凭证 |
|------|----------|
| 微信公众号 | AppID（公众号后台获取），需主管理员扫码授权 |
| 企业微信 | 企业 ID、应用 AgentId、Secret；还需保存 Token、EncodingAESKey、IP 白名单 |
| 钉钉 | Client ID、Client Secret；需开通 `Card.Streaming.Write` 和 `Card.Instance.Write` 权限 |

### 模型选择

- **新版智能体（Agent 2.0）**：默认使用「智能模式」（`AUTO`），平台自动平衡成本与效果；也可手动指定模型如千问-Plus。
- **旧版智能体**：教程中推荐千问-Plus（效果、速度、成本均衡）。
- **本地 RAG 应用**：支持 qwen-max、qwen-plus、qwen3.5-flash 三个商业模型。

> **注意**：网站集成教程已迁移至新版智能体（Agent 2.0），而微信公众号、企业微信、钉钉的教程仍基于旧版智能体创建入口。新版应用通过「知识检索服务」关联知识库，旧版应用直接在应用配置中添加知识库文档并设置调用方式为「必定调用」。两种版本的知识库配置流程不同，请根据实际使用的应用版本操作。

## 使用方式

### 渠道集成通用步骤

1. **创建百炼应用**：选择模型、设置提示词（如角色人设）、发布应用。
2. **获取凭证**：记录应用 ID 和 API Key。
3. **创建 AppFlow 连接流**：使用对应渠道的预置模板，配置账户授权和执行动作（填入应用 ID）。
4. **配置渠道侧**：将 AppFlow 生成的 WebhookUrl 或部署脚本配置到目标渠道。
5. **添加知识库**（可选）：上传文档 → 创建知识库 → 在应用中关联知识库 → 重新发布。

### 本地 RAG 应用搭建

```bash
# 解压示例项目后安装依赖（Python 3.9–3.12）
pip install -r requirements.txt

# 配置 API Key 到环境变量后启动
uvicorn main:app --port 7866
```

访问 `http://127.0.0.1:7866` 进入 Gradio 界面，支持临时文件上传问答和持久化知识库两种模式。可通过界面下方的「通过 API 使用」获取自动生成的 API 文档，集成到业务系统。

### 可调优的 RAG 参数

| 参数 | 作用 |
|------|------|
| 召回片段数 | 控制检索返回的相关文本段数量，值越大参考信息越多但噪声也可能增加 |
| 相似度阈值 | 剔除低于该值的召回片段，设为 0 表示不剔除 |
| 温度参数 | 控制生成随机性，值越高越随机 |
| 最大回复长度 | 控制生成的最多 token 数 |
| 携带上下文轮数 | 控制参考历史对话的轮数，设为 1 则不参考历史 |

## 限制和注意事项

### 微信公众号

- **未认证公众号**只能使用被动回复消息功能，响应时间限制为 **5 秒**，超时无法回复。已认证公众号可使用客服消息接口异步回复，无此限制。
- 开启服务器配置后，自定义菜单会被关闭。已认证账号需通过 API 重新创建菜单。

### 企业微信

- 配置 API 接收消息时可能遇到「域名主体校验未通过」，需配置企业自有备案域名或使用 Nginx 代理转发。
- 可信 IP 仅能用于一个企业，多企业共用会被判定为服务商导致接口不可用，需通过 ECS 代理解决。

### 钉钉

- 消息接收模式**必须选择 HTTP 模式**，AppFlow 不支持 Stream 模式，选错会导致无法返回消息。
- 创建钉钉应用需要开发者权限，需联系组织管理员开通。

### 本地 RAG 应用

- Python 版本要求 ≥ 3.9 且 ≤ 3.12。
- 受 Embedding 模型 API 限流影响，不建议传入超过 100 MB 的文件。
- 支持的文件类型：pdf、docx、txt、xlsx、csv（临时文件）；持久化知识库的非结构化数据暂支持 pdf 与 docx。

### 费用说明

> **注意**：网站集成教程明确指出 AppFlow AI 助手功能本身不收费，但底层资源（模型调用、知识库实例、函数计算）按各自计费规则收取。微信公众号和企业微信教程中提到「免费试用额度内无需额外费用」，但这仅限于新用户免费额度覆盖范围，额度耗尽后将正常计费。请以实际使用的模型和资源为准评估成本。

## 来源文档

- [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)
- [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md)
- [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md)
- [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)
- [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md)


