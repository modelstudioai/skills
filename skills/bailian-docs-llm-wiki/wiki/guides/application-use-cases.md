# application use cases

百炼应用实践教程覆盖将大模型问答能力集成到网站、企业微信、微信公众号、钉钉等渠道的典型场景，以及基于本地知识库构建 RAG 应用的方案。核心模式是：创建百炼智能体应用 → 通过 AppFlow 连接流或前端脚本对接目标渠道 → 关联知识库实现私域问答。本文汇总各场景的关键配置、参数与限制，供开发者快速选型和落地。

## 支持的场景与集成方式

| 场景 | 集成方式 | 是否需要编码 | 详细教程 |
|---|---|---|---|
| 网站 AI 助手 | AppFlow AI 助手 + Web 悬浮挂件脚本 | 仅需在 HTML 中插入几行脚本 | [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) |
| 企业微信 AI 助手 | AppFlow 连接流（企业微信自建应用模板）+ API 接收消息 | 无需编码 | [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) |
| 微信公众号智能客服 | AppFlow 连接流（区分已认证/未认证公众号两套模板） | 无需编码 | [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) |
| 钉钉 AI 机器人 | AppFlow 连接流 + 钉钉机器人 HTTP 回调 | 无需编码 | [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) |
| 本地知识库 RAG 应用 | Python + LlamaIndex/Gradio，检索在本地、生成调用千问 API | 需要 Python 环境 | [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) |

完整教程列表见[实践教程](../../raw/application-user-guide/application-use-cases.md)。

## 通用流程与关键凭证

所有渠道集成方案共享同一套前置步骤：

1. **创建百炼智能体应用**：设置应用名称、选择模型、编写角色 Prompt（如"你叫小助，可以帮助用户解答产品选购、使用等方面的问题"），测试后**发布**。
2. **获取凭证**：
   - **应用 ID**：在"我的应用"页面应用卡片上复制。
   - **API Key**：在 API Key 页面创建，完整密钥仅在创建时显示一次，需立即保存。
3. **创建 AppFlow 连接流/AI 助手**：填入 API Key 建立连接凭证，在执行动作中填入应用 ID，发布后获取 WebhookUrl（网站场景为悬浮挂件部署脚本）。
4. **配置目标渠道回调**并测试。
5. **关联知识库**实现私域问答（RAG）。

各渠道额外需要的凭证：

| 渠道 | 额外凭证/配置 |
|---|---|
| 网站 | 业务空间标识（AgentKey），须与智能体、API Key 同属一个业务空间 |
| 企业微信 | 企业 ID、应用 AgentId、Secret；AppFlow 生成的 Token、EncodingAESKey、IP 白名单 |
| 微信公众号 | 公众号 AppID，扫码授权须使用**主管理员账号** |
| 钉钉 | Client ID、Client Secret；需开通 `Card.Streaming.Write` 和 `Card.Instance.Write` 权限 |

## 模型选择与关键参数

### 模型选择

- **新版智能体（Agent 2.0）**：默认**智能模式（`AUTO`）**，由平台自动平衡成本与效果；也可指定具体模型（如千问-Plus）。
- **旧版智能体教程**：统一推荐**千问-Plus**（效果、速度、成本均衡）。
- **本地 RAG 应用**：可选 qwen-max（性能优先）、qwen-plus（均衡）、qwen3.5-flash（速度与价格优先）。

> **注意**：各教程创建入口不一致——网站教程默认创建新版智能体（Agent 2.0），而企业微信、微信公众号、钉钉教程仍指向"创建旧版智能体"入口。新旧版本的知识库关联方式不同（见下文），实施时请以所用控制台版本的实际界面为准。

### 可调参数（以本地 RAG 应用为例）

**模型参数**：
- **温度**：控制生成随机性，越高越随机。
- **最大回复长度**：控制生成的最大 token 数。
- **携带上下文轮数**：设为 1 表示不参考历史对话。

**RAG 参数**：
- **召回片段数**：越大参考信息越多，但噪声也可能增加。
- **相似度阈值**：剔除低于阈值的召回片段；设为 0 表示不剔除。

其他优化手段：定制文档切分策略（非结构化数据默认使用 LlamaIndex 切分）、更换嵌入模型（默认百炼 embedding API，可切换本地 GTE 模型）、修改 `chat.py` 中的 `prompt_template`。

## 知识库配置（RAG）

**新版智能体（Agent 2.0）路径**：
1. 知识管理 → 创建知识库（类型选**文档搜索**，场景选**基础文档问答**），上传文件，等待解析（约 1~6 分钟）。
2. 知识服务 → 知识检索 → 创建检索服务，绑定知识库并**发布**。
3. 应用配置页 → 知识库 → 检索策略 → 关联已发布的检索服务，测试后重新发布应用。

**旧版智能体路径**：数据连接上传文件 → 创建标准版知识库 → 应用配置中打开知识库开关、添加知识库，调用方式选**必定调用**，可配置相似度阈值与权重，测试后发布。

> **注意**：关于费用，网站教程明确指出 AppFlow AI 助手功能本身免费，但模型调用、知识库实例运行、函数计算 FC 部署均可能产生费用，新用户免费额度不能覆盖全部资源；而企业微信/钉钉/公众号教程声称"新用户免费额度可以完全覆盖本教程所需资源消耗"甚至"整个过程仅需 0 元"。后者表述较早，可能未计入知识库实例等收费项，实际费用请以各云产品计费规则为准。

## 各渠道的限制与注意事项

### 网站
- 出现 `request error`：依次检查 API Key 状态、智能体与 API Key 是否同一业务空间（AgentKey）、应用 ID 是否正确。
- 出现 `Failed to stream content`：通常是前端请求地址未替换为实际后端地址，或悬浮挂件脚本非来自自己的 Web 集成页面。用浏览器 F12 检查网络请求排查。

### 企业微信
- **域名主体校验**：API 接收消息的 URL 域名备案主体须与企业主体相同或关联。可通过 AppFlow 域名管理绑定已备案二级域名（CNAME 解析），或使用计算巢/自有 Nginx 代理转发。
- **可信 IP**：一个 IP 只能用于一个企业，否则被判定为第三方服务商导致接口不可用；需通过 ECS 或托管实例做请求转发。

### 微信公众号
- **未认证订阅号**只能用被动回复，响应时限 **5 秒**，超时无法回复；已认证公众号可用客服消息接口，无此限制。两类公众号对应不同的 AppFlow 模板，选错会导致无回复。
- 开启服务器配置后自定义菜单会失效；已认证账号可通过 `menu/create` 接口重建菜单。
- 无回复时查看 AppFlow 运行日志，常见原因：应用 ID 配置错误（含前后空格）、认证状态与模板不匹配、凭证错误。

### 钉钉
- 创建应用需要组织的**开发者权限**。
- 机器人消息接收模式必须选 **HTTP 模式**，AppFlow 不支持 Stream 模式。
- 供组织内他人使用需发布应用版本并设置可见范围。
- 进阶：可在 AppFlow 中添加 SLS 日志节点记录对话日志；通过 AI 卡片模板展示引用文档来源或 DeepSeek 深度思考过程。

### 本地 RAG 应用
- Python 版本要求 **3.9 ~ 3.12**；启动命令 `uvicorn main:app --port 7866`。
- 临时文件支持 pdf/docx/txt/xlsx/csv，页面刷新后丢失；长期知识库的非结构化数据仅支持 pdf/docx，结构化数据支持 xlsx/csv。同时传入时优先参考临时文件。
- 受 embedding API 限流影响，不建议传入超过 **100 MB** 的文件。
- Windows 报 `DLL load failed while importing _cext` 时执行 `pip install msvc-runtime`。
- 可通过 Gradio 自动生成的 API 文档以 API 方式集成到业务系统。

## 上线前建议

- 组织业务人员参与人工评测，确认回答效果符合预期后再上线。
- 效果不佳时的改进方向：优化提示词、补充私有知识、调整文档切分策略、更换嵌入模型或调整召回参数。

## 来源文档

- [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-website-in-10-minutes)
- [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-work-wechat)
- [实践教程](../../raw/application-user-guide/application-use-cases.md) · [官网](https://help.aliyun.com/zh/model-studio/application-use-cases)
- [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-wechat-in-10-minutes)
- [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-dingtalk)
- [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) · [官网](https://help.aliyun.com/zh/model-studio/build-rag-application-based-on-local-retrieval)


