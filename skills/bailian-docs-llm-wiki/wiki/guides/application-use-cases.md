# application [use cases](use-cases.md)

百炼平台提供多种开箱即用的应用集成方案，支持将大模型能力快速接入网站、企业微信、微信公众号和钉钉等渠道。核心流程为：创建百炼智能体应用 → 通过 AppFlow 或代码对接目标渠道 → 配置知识库实现私域问答（RAG）。此外，也支持基于本地知识库构建 RAG 应用，满足数据不出域的合规需求。

## 支持的集成渠道与架构

| 渠道 | 集成方式 | 是否需要编码 | 参考文档 |
|------|----------|-------------|----------|
| 网站 | AppFlow AI 助手 + HTML 嵌入脚本 | 仅需粘贴几行 JS | [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) |
| 企业微信 | AppFlow 连接流模板 | 无需编码 | [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) |
| 微信公众号 | AppFlow 连接流模板 | 无需编码 | [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) |
| 钉钉 | AppFlow 连接流模板 | 无需编码 | [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) |
| 本地部署 | Python + Gradio + 通义千问 API | 需要编码 | [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) |

所有渠道共享同一套百炼应用后端，区别仅在于前端接入层。AppFlow 负责消息路由和协议适配，开发者无需自行处理 Webhook 签名验证等细节。

## 关键参数与凭证

### 百炼侧必需凭证

- **应用 ID**：在百炼控制台「我的应用」页面的应用卡片上获取。
- **API Key**：在百炼控制台「API Key」页面创建，完整密钥仅在创建时显示一次。
- **业务空间标识（AgentKey）**：网站集成场景需在 AppFlow 参数配置中填写，确保智能体与 API Key 属于同一业务空间。

### 各渠道额外凭证

| 渠道 | 所需凭证 |
|------|----------|
| 企业微信 | 企业 ID、应用 AgentId、Secret；AppFlow 生成的 Token、EncodingAESKey、IP 白名单 |
| 微信公众号 | 公众号 AppID（通过微信扫码授权） |
| 钉钉 | 应用 Client ID、Client Secret；需开通 `Card.Streaming.Write` 和 `Card.Instance.Write` 权限 |

### 模型选择

- **新版智能体（Agent 2.0）**：默认使用「智能模式」（`AUTO`），平台自动平衡成本与效果；也可手动指定具体模型如千问-Plus。
- **旧版智能体**：教程中推荐千问-Plus，效果、速度、成本均衡。
- **本地 RAG 应用**：支持 qwen-max、qwen-plus、qwen3.5-flash 三个商业模型，可按需切换。

> **注意**：网站集成教程已迁移至新版智能体（Agent 2.0），而企业微信、微信公众号、钉钉的教程仍基于旧版智能体创建入口。两者的应用配置界面和知识库关联方式存在差异——新版通过「知识检索服务」间接关联知识库，旧版直接在应用配置中添加知识库。请根据实际使用的版本选择对应流程。

## 通用使用流程

### 第一步：创建并发布百炼应用

1. 进入百炼控制台创建智能体应用，设置应用名称。
2. 在规划/配置区域选择模型，编写系统提示词（Prompt）定义角色。
3. 在右侧对话框测试效果后，点击「发布」。
4. 记录应用 ID 和 API Key。

### 第二步：通过 AppFlow 对接渠道

以钉钉为例：

1. 在钉钉开放平台创建应用，获取 Client ID / Client Secret。
2. 使用 AppFlow 预置模板创建连接流，依次配置钉钉凭证和百炼凭证。
3. 填写百炼应用 ID，发布连接流并获取 WebhookUrl。
4. 在钉钉应用中配置机器人，消息接收模式选择 **HTTP 模式**，填入 WebhookUrl。
5. 发布钉钉应用版本，在群聊中添加机器人即可使用。

> **注意**：钉钉机器人的消息接收模式必须选择 HTTP 模式。AppFlow 当前不支持 Stream 模式，选择 Stream 会导致无法返回消息。

### 第三步：配置知识库（RAG）

**云端知识库（适用于 AppFlow 渠道集成）：**

1. 在百炼控制台上传文档至数据连接器（支持 pdf、docx、txt、md、pptx、xlsx 等格式，单文档最大 100MB 或 1000 页）。
2. 创建知识库，选择已上传的文档，等待解析完成（通常 1~6 分钟）。
3. 新版应用需额外创建并发布「知识检索服务」，再在应用中关联该服务；旧版应用直接在配置中添加知识库并设置调用方式为「必定调用」。
4. 重新发布应用。

**本地知识库（适用于本地 RAG 应用）：**

1. 下载示例代码包，安装依赖（Python 3.9~3.12）。
2. 将 API Key 配置到环境变量。
3. 通过 Gradio 界面上传文件并创建知识库，支持临时文件和持久化知识库两种模式。
4. 运行 `uvicorn main:app --port 7866` 启动服务。

详细的本地部署步骤参见 [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)。

## RAG 调优参数

本地 RAG 应用暴露了以下可调参数，云端应用的部分参数也可在控制台配置：

| 参数 | 作用 | 调优建议 |
|------|------|----------|
| 温度（temperature） | 控制生成随机性 | 客服场景建议偏低以保证一致性 |
| 最大回复长度 | 限制输出 token 数 | 按需调整，简短回答可降低此值 |
| 携带上下文轮数 | 历史对话参考轮数 | 设为 1 表示不参考历史 |
| 召回片段数（top_k） | 检索返回的相关文本段数量 | 增大可获取更多参考信息，但可能引入噪声 |
| 相似度阈值 | 过滤低相关性的召回片段 | 设为 0 表示不过滤；适当提高可减少无关信息 |

其他优化手段包括：自定义文档切分策略、更换嵌入模型、改写 `prompt_template` 中的提示词。

## 限制与注意事项

### 微信公众号认证限制

- **已认证公众号**：可使用客服消息接口主动回复，无严格时间限制。
- **未认证公众号**：只能使用被动回复消息功能，响应时间限制为 **5 秒**，超时将无法回复。两种情况对应不同的 AppFlow 模板，选错会导致无回复。

### 企业微信域名与 IP 限制

- 配置 API 接收消息时可能遇到「域名主体校验未通过」错误，需配置企业自有备案域名或通过 Nginx 代理转发。
- 企业可信 IP 不能跨企业复用，否则会被判定为第三方服务商导致接口不可用。解决方案是通过 ECS 或托管实例进行请求转发。

### 费用说明

> **注意**：网站集成文档明确指出 AppFlow AI 助手功能本身不收费，但底层资源（模型调用、知识库实例、函数计算 FC）按各自计费规则收取。而企业微信和钉钉的旧版教程声称「新用户免费额度可完全覆盖本教程所需资源消耗」，这一表述可能已过时——免费额度的适用范围和有效期以实际规则为准，不应据此认定全部资源免费。生产环境请务必评估实际用量成本。

### 本地 RAG 应用限制

- Python 版本要求：≥3.9 且 ≤3.12。
- 受 Embedding API 限流影响，不建议传入超过 100MB 的文件。
- 临时上传的文件在页面刷新后丢失；持久化知识库需通过「创建知识库」流程。
- 支持的文件类型：pdf、docx、txt、xlsx、csv（非结构化数据创建知识库时仅支持 pdf 和 docx）。

### 常见故障排查

| 现象 | 排查方向 |
|------|----------|
| 网站 AI 助手出现 `request error` | 检查 API Key 状态、确认智能体与 API Key 在同一业务空间、核实应用 ID |
| 网站 AI 助手出现 `Failed to stream content` | 检查前端请求地址是否替换为实际后端地址，确认悬浮挂件脚本来源正确 |
| 微信公众号对话无反应 | 查看 AppFlow 运行日志；常见原因：应用 ID 含空格、认证状态与模板不匹配、凭证配置错误 |
| 钉钉机器人无回复 | 确认消息接收模式为 HTTP 而非 Stream |

## 来源文档

- [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-website-in-10-minutes)
- [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-work-wechat)
- [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-wechat-in-10-minutes)
- [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-dingtalk)
- [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) · [官网](https://help.aliyun.com/zh/model-studio/build-rag-application-based-on-local-retrieval)


