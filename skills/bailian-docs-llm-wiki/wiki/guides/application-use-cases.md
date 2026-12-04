# application [use cases](use-cases.md)

百炼平台支持将大模型应用快速集成到多种终端渠道，包括网站、企业微信、微信公众号和钉钉，也支持基于本地知识库构建独立的 RAG 应用。核心流程为：创建百炼智能体应用 → 通过 AppFlow 或代码对接目标渠道 → 配置知识库实现私域问答。本文汇总各场景的关键步骤、参数配置与注意事项。

---

## 支持的集成渠道与架构

| 渠道 | 集成方式 | 是否需要编码 | 参考文档 |
|------|---------|-------------|---------|
| 网站 | AppFlow AI 助手 + HTML 嵌入脚本 | 仅需粘贴几行 JS | [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) |
| 企业微信 | AppFlow 连接流 + Webhook | 无需编码 | [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) |
| 微信公众号 | AppFlow 连接流（区分已认证/未认证） | 无需编码 | [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) |
| 钉钉 | AppFlow 连接流 + HTTP 机器人 | 无需编码 | [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) |
| 本地 RAG | Python + Gradio + 通义千问 API | 需要 Python 环境 | [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) |

所有渠道共享同一套百炼应用后端，区别仅在于前端接入层。AppFlow 作为无代码中间件负责消息路由与协议转换。

---

## 通用前置步骤：创建百炼应用并获取凭证

无论选择哪个渠道，都需要先完成以下操作：

1. **创建智能体应用**：在百炼控制台创建应用，选择模型（如 `qwen-plus`），设置系统提示词（Prompt）。
2. **发布应用**：在右侧对话区验证效果后点击「发布」。
3. **获取凭证**：
   - **应用 ID**：在「我的应用」页面的应用卡片上复制。
   - **API Key**：在「API Key」页面创建，完整密钥仅在创建时显示一次。

> **注意**：网站集成教程已迁移至新版智能体（Agent 2.0），默认使用「智能模式」（`AUTO`）自动选择模型；而企业微信、微信公众号、钉钉的教程仍引导用户创建旧版智能体并手动指定 `千问-Plus`。如果你希望统一使用新版应用，请在创建时确认入口版本，新版应用的知识库关联方式有所不同（需通过「知识检索服务」而非直接绑定知识库）。

---

## 关键参数说明

### 模型与应用参数

| 参数 | 说明 | 适用场景 |
|------|------|---------|
| 模型选择 | `qwen-max`（效果最优）、`qwen-plus`（均衡）、`qwen-flash`（速度快/成本低） | 所有渠道 |
| 温度（Temperature） | 控制生成随机性，值越高越随机 | 本地 RAG / 应用配置 |
| 最大回复长度 | 控制输出 token 上限 | 本地 RAG / 应用配置 |
| 携带上下文轮数 | 历史对话参考轮数，设为 1 则不参考历史 | 本地 RAG |

### RAG 检索参数

| 参数 | 说明 |
|------|------|
| 召回片段数 | 检索返回的相关文本段数量，越大参考信息越多但噪声也越多 |
| 相似度阈值 | 剔除低于该值的召回片段，设为 0 表示不剔除 |
| 调用方式 | 「必定调用」强制每次都检索知识库；也可设为按需调用 |

### AppFlow 连接凭证

各渠道需要的凭证不同：

- **网站**：百炼 API Key + 应用 ID + 业务空间标识（AgentKey）
- **企业微信**：企业 ID + 应用 AgentId + Secret + 百炼 API Key + 应用 ID
- **微信公众号**：公众号 AppID（扫码授权）+ 百炼 API Key + 应用 ID
- **钉钉**：Client ID + Client Secret + 百炼 API Key + 应用 ID

---

## 各渠道集成要点

### 网站嵌入

通过 AppFlow 创建 AI 助手，配置 Web 页面集成后获取悬浮挂件部署脚本，粘贴到 HTML 文件即可。支持自定义字体颜色、背景、头像、预置问题等 UI 元素。详见 [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)。

**常见报错排查**：
- `request error`：检查 API Key 状态、确认智能体与 API Key 在同一业务空间、核实应用 ID。
- `Failed to stream content`：检查前端请求地址是否替换为实际后端地址，确保脚本来自自己的 AI 助手集成页面。

### 企业微信

使用 AppFlow 预置模板「企业微信自建应用大模型自动回复」创建连接流，获取 WebhookUrl 后在企业微信后台配置 API 接收消息。需额外配置企业可信 IP。

**域名主体校验问题**：企业微信要求回调域名备案主体与企业一致。解决方案：
- 域名已在阿里云备案 → 在 AppFlow 添加二级域名并配置 CNAME 解析
- 域名未在阿里云备案 → 通过计算巢一键部署 Nginx 代理或使用自有 Nginx 转发

### 微信公众号

根据公众号是否完成微信认证选择不同 AppFlow 模板：
- **已认证**：使用客服消息接口回复，无响应时间限制
- **未认证**：使用被动回复消息，响应必须在 **5 秒内**完成，超时将无法回复

> **注意**：开启服务器配置后，公众号原有的自定义菜单会失效。已认证账号可通过微信 API 重新创建菜单；未认证账号无法同时使用服务器配置和自定义菜单。

### 钉钉

在钉钉开放平台创建应用，授予 `Card.Streaming.Write` 和 `Card.Instance.Write` 权限，通过 AppFlow 模板创建连接流。机器人消息接收模式**必须选择 HTTP 模式**（Stream 模式不支持）。

**扩展能力**：
- 记录对话日志：在 AppFlow 中添加 SLS 日志服务节点
- 展示引用文档来源：导入专用钉钉卡片模板并使用对应 AppFlow 工作流
- 展示 DeepSeek 思考过程：在发送 AI 卡片阶段插入 `{{Node2.reasoning}}` 变量

### 本地 RAG 应用

适用于需要将知识库部署在本地、灵活控制文档切分与嵌入模型的场景。技术栈为 Python（3.9–3.12）+ LlamaIndex + Gradio + 通义千问 API。

```bash
pip install -r requirements.txt
uvicorn main:app --port 7866
```

支持两种知识输入方式：
- **临时文件上传**：在对话界面直接上传（pdf/docx/txt/xlsx/csv），刷新后丢失
- **持久化知识库**：通过「上传数据 → 创建知识库」流程，数据存储在本地 `VectorStore` 目录

可选使用本地嵌入模型（如 GTE-large），取消 `requirements.txt` 中相关注释并修改 `chat.py` 配置即可。详见 [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)。

---

## 知识库配置（云端）

云端渠道（网站/企业微信/微信公众号/钉钉）共享相同的知识库配置流程：

1. 在百炼控制台「知识管理」创建知识库，类型选「文档搜索」
2. 上传文档（支持 pdf/doc/docx/txt/md/pptx/xlsx/图片等，单文档最大 100MB 或 1000 页）
3. 等待解析完成（通常 1–6 分钟）
4. 在应用配置中关联知识库，设置调用方式为「必定调用」，发布应用

> **注意**：新版智能体（Agent 2.0）需要先创建并发布「知识检索服务」，再在应用中通过「检索策略」关联该服务；旧版智能体直接在应用配置中添加知识库即可。两种路径不可混用。

---

## 限制与注意事项

1. **费用**：AppFlow AI 助手功能本身不收费，但底层资源（模型调用、知识库实例、函数计算等）按各自计费规则收取。新用户免费额度有适用模型和有效期限制，不能认定全部资源免费。
2. **微信公众号未认证限制**：被动回复必须在 5 秒内返回，复杂 RAG 查询可能超时。建议完成微信认证以使用客服消息接口。
3. **钉钉消息模式**：仅支持 HTTP 模式，选择 Stream 模式会导致无法返回消息。
4. **企业微信可信 IP**：同一 IP 不能用于多个企业，否则被判定为第三方服务商导致接口不可用。需通过 ECS 或 Nginx 代理解决。
5. **本地 RAG 文件大小**：受 Embedding API 限流影响，不建议传入超过 100MB 的文件。
6. **API Key 安全**：完整密钥仅在创建时显示一次，请立即保存。智能体与 API Key 必须属于同一业务空间。
7. **上线前评测**：建议组织业务人员参与人工评测，确认回答效果符合预期后再正式上线。可通过优化提示词、补充知识、调整切分策略持续改进。

## 来源文档

- [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md)
- [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md)
- [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md)
- [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md)
- [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)


