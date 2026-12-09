# application use cases

百炼平台提供多种应用集成场景的实践教程，涵盖网站 AI 助手、企业微信/钉钉机器人、微信公众号智能客服以及本地 RAG 应用。这些方案均基于百炼大模型应用 + AppFlow（或本地代码）实现，开发者可根据业务渠道选择合适的集成路径，快速将大模型能力嵌入现有系统。

---

## 支持的集成渠道与方案概览

| 渠道 | 核心组件 | 是否需要编码 | 参考文档 |
|------|----------|-------------|---------|
| 网站悬浮挂件 | 百炼应用 + AppFlow AI 助手 + HTML 嵌入脚本 | 仅需粘贴几行 JS | [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) |
| 企业微信 | 百炼应用 + AppFlow 连接流 + 企业微信自建应用 | 无需编码 | [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) |
| 钉钉群机器人 | 百炼应用 + AppFlow 连接流 + 钉钉应用 | 无需编码 | [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) |
| 微信公众号 | 百炼应用 + AppFlow 连接流 | 无需编码 | [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) |
| 本地 RAG 应用 | 本地向量检索 + 百炼通义千问 API | Python 开发 | [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) |

所有方案的通用流程为：**创建百炼应用 → 获取 API Key 和应用 ID → 通过 AppFlow 或代码对接目标渠道 → （可选）配置知识库实现 RAG**。

---

## 关键参数与凭证

### 百炼侧

- **应用 ID**：在百炼控制台「我的应用」页面的应用卡片上获取。
- **API Key**：在百炼控制台「API Key」页面创建，完整密钥仅在创建时显示一次。
- **业务空间标识（AgentKey）**：AppFlow 网站集成场景中需要填写，可在百炼控制台「业务空间管理」页面查看。智能体与 API Key 必须属于同一业务空间，否则鉴权失败。

### 模型选择

> **注意**：网站 AI 助手教程已迁移至新版智能体（Agent 2.0），默认使用**智能模式（AUTO）**由平台自动选择模型；而企业微信、钉钉、微信公众号教程仍基于旧版智能体，手动指定 `千问-Plus`。本地 RAG 应用支持 `qwen-max`、`qwen-plus`、`qwen3.5-flash` 三个模型。新建应用时请确认控制台版本，避免混淆。

### 各渠道特有凭证

| 渠道 | 所需凭证 |
|------|---------|
| 企业微信 | 企业 ID、应用 AgentId、Secret；AppFlow 生成的 Token、EncodingAESKey、IP 白名单 |
| 钉钉 | Client ID、Client Secret；需开通 `Card.Streaming.Write` 和 `Card.Instance.Write` 权限 |
| 微信公众号 | AppID；需公众号主管理员扫码授权 |

---

## 使用方式

### 1. 网站嵌入（AppFlow AI 助手）

1. 创建百炼智能体应用并发布。
2. 在 AppFlow 控制台创建 AI 助手，类型选「智能体 Agent」，导入百炼模型并填入 API Key、应用 ID、AgentKey。
3. 创建 Web 页面集成，自定义外观后获取悬浮挂件部署脚本。
4. 将脚本粘贴到网站 HTML 文件中即可生效。

示例网站可通过函数计算 FC 一键部署模板快速搭建，也可下载静态 HTML 文件本地预览。

### 2. 企业微信 / 钉钉 / 微信公众号（AppFlow 连接流）

三者流程一致：

1. 在对应平台创建应用/机器人，获取凭证。
2. 使用 AppFlow 预置模板创建连接流，依次配置渠道凭证和百炼 API Key + 应用 ID。
3. 发布连接流，获取 WebhookUrl。
4. 在渠道后台配置消息接收地址为 WebhookUrl。

**钉钉特别注意**：消息接收模式必须选择 **HTTP 模式**，AppFlow 不支持 Stream 模式。

**微信公众号特别注意**：已认证公众号可使用客服消息接口（无超时限制）；未认证公众号只能使用被动回复（5 秒超时），需选择对应的 AppFlow 模板。

### 3. 本地 RAG 应用

```bash
# Python 3.9–3.12
pip install -r requirements.txt
# 配置环境变量 DASHSCOPE_API_KEY
uvicorn main:app --port 7866
```

访问 `http://127.0.0.1:7866` 进入 Gradio 界面，支持临时文件上传和持久化知识库两种模式。可通过 Gradio 自动生成的 API 文档进行程序化调用。

---

## 知识库配置（RAG 增强）

所有渠道方案均支持通过知识库让 AI 回答私域问题。

> **注意**：新版智能体（Agent 2.0）的知识库使用方式与旧版不同。新版需要先创建「知识检索服务」并发布，再在应用的「检索策略」中关联该服务；旧版直接在应用配置中打开知识库开关并添加知识库即可。请根据实际使用的控制台版本操作。

### 云端知识库（适用于 AppFlow 方案）

1. 在百炼控制台「知识管理」创建知识库，上传文档（支持 pdf/docx/txt/md/pptx/xlsx 等，单文档最大 100MB 或 1000 页）。
2. 等待解析完成（通常 1–6 分钟）。
3. 在应用配置中关联知识库，测试后发布。

### 本地知识库

- 非结构化数据支持 pdf、docx；结构化数据支持 xlsx、csv。
- 默认使用百炼 Embedding API，也可切换为本地模型（如 GTE-large）。
- 受 Embedding API 限流影响，不建议传入超过 100MB 的文件。

---

## 可调参数（本地 RAG 应用）

| 参数 | 说明 |
|------|------|
| 温度（temperature） | 控制生成随机性，值越高越随机 |
| 最大回复长度 | 控制输出 token 上限 |
| 携带上下文轮数 | 历史对话参考轮数，设为 1 则不参考历史 |
| 召回片段数 | 检索返回的文本段数量 |
| 相似度阈值 | 过滤低相关度片段，0 表示不过滤 |

优化方向：调整切分策略、更换嵌入模型、改写 `chat.py` 中的 `prompt_template`。

---

## 限制与注意事项

1. **计费**：AppFlow AI 助手功能本身免费，但底层资源（模型调用、知识库实例、函数计算）按各自产品计费规则收费。新用户免费额度有适用模型和有效期限制，不能认定全部资源免费。
2. **企业微信域名校验**：WebhookUrl 默认域名可能无法通过企业微信的域名主体校验，需配置企业自有备案域名或通过 Nginx 代理转发。
3. **企业微信可信 IP**：同一 IP 不能用于多个企业，否则被判定为第三方服务商。解决方案是使用 ECS 或托管实例做请求转发。
4. **微信公众号菜单冲突**：开启服务器配置后自定义菜单会失效，已认证账号需通过 API 重新创建菜单。
5. **本地 RAG 环境要求**：Python 3.9–3.12；Windows 可能需要额外安装 `msvc-runtime` 和 Visual C++ Redistributable。
6. **上线前评测**：建议组织业务人员参与人工评测，确认回答效果符合预期后再正式上线。

## 来源文档

- [实践教程](../../raw/application-user-guide/application-use-cases.md) · [官网](https://help.aliyun.com/zh/model-studio/application-use-cases)
- [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-website-in-10-minutes)
- [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-work-wechat)
- [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-dingtalk)
- [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-wechat-in-10-minutes)
- [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) · [官网](https://help.aliyun.com/zh/model-studio/build-rag-application-based-on-local-retrieval)


