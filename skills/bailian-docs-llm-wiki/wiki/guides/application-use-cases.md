# application use cases

百炼应用实践教程覆盖将大模型问答能力落地到具体业务渠道的常见场景：网站悬浮助手、微信公众号客服、企业微信自建应用、钉钉群机器人，以及基于本地知识库的 RAG 应用。除本地 RAG 方案外，其余场景均遵循同一套模式——先在百炼创建并发布智能体应用，再通过 AppFlow 无代码连接流把应用接入目标渠道，最后挂载知识库补齐私域知识。本页汇总各场景的关键配置项、通用步骤与已知限制，便于开发者快速选型和排障。

## 场景总览

完整教程列表见 [实践教程](../../raw/application-user-guide/application-use-cases.md)。

| 场景 | 接入方式 | 是否需要编码 | 关键凭证 |
| --- | --- | --- | --- |
| 网站 AI 助手 | AppFlow「AI 助手」+ Web 页面集成脚本 | 仅需粘贴一段 JS | API Key、应用 ID、AgentKey（业务空间 ID） |
| 微信公众号客服 | AppFlow 连接流模板（区分已认证/未认证） | 否 | 公众号 AppID + 扫码授权、API Key、应用 ID |
| 企业微信 AI 助手 | AppFlow 连接流 + API 接收消息 | 否 | 企业 ID、AgentId、Secret、Token、EncodingAESKey、WebhookUrl |
| 钉钉 AI 机器人 | AppFlow 连接流 + HTTP 模式机器人 | 否 | Client ID、Client Secret、API Key、应用 ID、WebhookUrl |
| 本地知识库 RAG | Python + Gradio + 通义千问 API | 是 | API Key（环境变量） |

## 支持的模型与功能

- **智能体版本**：网站教程默认创建新版智能体（Agent 2.0），规划区域默认为**智能模式（`AUTO`）**，由平台自动平衡成本与效果，也可手动指定 `千问-Plus` 等模型；公众号、企业微信、钉钉三篇教程仍使用旧版智能体入口并固定选择 `千问-Plus`。
- **本地 RAG 生成模型**：可选 `qwen-max`、`qwen-plus`、`qwen3.5-flash`，分别偏向效果、均衡、速度与成本。
- **嵌入模型**：本地 RAG 默认调用百炼 Embedding API，也可切换为本地部署的 ModelScope 模型（示例为 `iic/nlp_gte_sentence-embedding_chinese-large`）。
- **知识库形态**：云端方案支持标准版知识库（向量存储可选 ADB-PG 以集中管理多应用向量数据）；新版智能体需通过**知识检索服务**间接关联知识库。
- **扩展能力**：钉钉场景可通过 AppFlow 追加 SLS 日志节点记录对话、导入 AI 卡片模板展示引用文档来源、在卡片中渲染 DeepSeek 的 `reasoning` 字段展示思考过程。

> **注意**：新旧版智能体的知识库挂载路径不一致。[在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) 描述的是「创建知识库 → 创建并发布知识检索服务 → 应用内关联检索服务」；而 [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md)、公众号与企业微信教程描述的是旧版「数据连接上传文件 → 创建标准版知识库 → 应用内直接添加知识库并设为必定调用」。按你实际使用的应用版本选择对应流程，不要混用。

## 关键参数

### 百炼侧

| 参数 | 说明 |
| --- | --- |
| 应用 ID | 在「我的应用 / 应用管理」应用卡片复制，填入 AppFlow 执行动作 |
| API Key | 创建时仅完整显示一次，需立即保存 |
| AgentKey（业务空间标识） | 网站集成必填，须与智能体、API Key 属于同一业务空间 |
| 站点选择 | 网站集成保持「公共云国内站」 |
| 提示词 | 在规划/应用配置区设置角色人设，如「你叫小助……请总是给出简短的回答」 |

### 渠道侧

- **微信公众号**：已认证可用客服消息接口异步回复；未认证只能用被动回复，响应必须在 **5 秒**内完成，超时无法回复。授权必须使用公众号**主管理员**微信扫码。
- **企业微信**：需配置 API 接收消息的 URL（WebhookUrl）、Token、EncodingAESKey，并把 AppFlow 提供的 IP 加入企业可信 IP。
- **钉钉**：消息接收模式必须选 **HTTP 模式**（AppFlow 不支持 Stream 模式）；需开通 `Card.Streaming.Write` 与 `Card.Instance.Write` 权限；创建应用需要组织授予的开发者权限；供他人使用前需发布应用版本。

### 本地 RAG 可调参数

- 模型参数：模型选择、温度、最大回复长度、携带上下文轮数（设为 1 表示不参考历史对话）。
- 检索参数：召回片段数、相似度阈值（为 0 时不做剔除）。
- 其他优化手段：自定义切分策略（非结构化数据默认使用 LlamaIndex 切分）、更换嵌入模型、改写 `chat.py` 中的 `prompt_template`。

详见 [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md)。

## 使用方式

### 通用四步（渠道集成类场景）

1. **创建并发布百炼应用**：填写应用名称 → 选择模型/智能模式 → 设置提示词 → 右侧对话框验证 → 发布。
2. **获取凭证**：复制应用 ID，创建并保存 API Key。
3. **建立连接**：
   - 网站：AppFlow → 模型服务 → AI 助手 → 类型选「智能体 Agent」→ 导入模型（阿里云百炼）→ 新建凭证填 API Key → 参数配置填应用 ID 与 AgentKey → 创建 Web 页面集成 → 在「登录配置 → 匿名方式」复制悬浮挂件部署脚本，粘贴进 HTML。示例站点可下载 `index.html` 本地预览，或用函数计算 FC 模板一键部署获得临时域名。
   - 公众号/企业微信/钉钉：使用对应 AppFlow 预置模板 → 完成渠道账户授权与百炼凭证授权 → 执行动作填应用 ID → 发布连接流 → 按渠道要求回填 Webhook/Token/IP 白名单。
4. **挂载私有知识**：上传业务文档 → 建库（解析通常 1~6 分钟）→ 在应用中引用 → 重新发布应用。

### 本地 RAG 三步

```bash
# Python 3.9 ~ 3.12
pip install -r requirements.txt
# 将 API Key 配置到环境变量后启动
uvicorn main:app --port 7866
```

访问 `http://127.0.0.1:7866` 进入 Gradio 界面。知识文件有两种传入方式：对话框上传**临时性文件**（刷新即失效，支持 pdf/docx/txt/xlsx/csv），或「上传数据 → 创建知识库」持久化（非结构化支持 pdf/docx，结构化支持 xlsx/csv）。两者同时存在时优先参考临时文件。界面底部「通过 API 使用」可获得 Gradio 自动生成的 API 文档用于业务集成。

## 限制与注意事项

### 计费口径

> **注意**：各教程对费用的表述不一致。网站教程明确说明「AppFlow AI 助手功能本身不收费，但底层资源可能产生费用」，包括模型调用、知识库实例运行、函数计算 FC 部署费用，并强调不能据新用户免费额度认定全部资源免费；而公众号、企业微信、钉钉教程仍写有「整个过程仅需 0 元」「免费额度可完全覆盖本教程消耗」等旧表述。以网站教程的口径为准，实际成本按所用模型与云产品计费规则核算。

### 文件与容量

- 云端知识库导入：支持 pdf/doc/docx/txt/md/ppt/pptx/图片/xls/xlsx 等，单文档最大 100 MB 或 1000 页，单图片最大 20 MB，单次最多 200 个文件。
- 本地 RAG：受 Embedding API 限流影响，不建议传入超过 100 MB 的文件，否则建库耗时过长。
- 文档解析通常需要 1~6 分钟，状态变为「已就绪」后才可检索。

### 常见故障排查

| 现象 | 排查方向 |
| --- | --- |
| 网站对话 `request error` | ① API Key 是否有效；② 智能体与 API Key 是否在同一业务空间（AgentKey）；③ 应用 ID 是否正确 |
| 网站对话 `Failed to stream content` | 前端请求地址未替换为真实后端地址；确认悬浮挂件脚本来自自己的 Web 集成页面；用 F12 查看网络请求 |
| 公众号无回复 | 查看 AppFlow 运行日志详情；常见原因为应用 ID 含空格/填错、未认证公众号误用已认证工作流、公众号凭证错误。注意「运行一次」不含消息输入，报错属正常 |
| 公众号自定义菜单失效 | 开启服务器配置后菜单冲突关闭；已认证账号需改用 `menu/create` 接口配置菜单 |
| 企业微信「域名主体校验未通过」 | 需使用备案主体一致的自有域名：阿里云备案域名可在 AppFlow 域名管理添加二级域名并配 CNAME；否则启用内网代理（计算巢 Nginx 或自有 Nginx/ECS/托管实例）转发到 WebhookUrl |
| 企业微信「IP 属于第三方服务商」 | 同一可信 IP 不能跨企业复用，需通过自有 ECS 或托管实例做请求转发，并把代理机 IP 加入可信 IP |
| 钉钉机器人不回复 | 检查是否误选 Stream 模式，必须为 HTTP 模式 |
| Windows 启动报 `DLL load failed while importing _cext` | 额外执行 `pip install msvc-runtime`；使用本地嵌入模型还需安装 VC++ Redistributable |

### 上线前建议

正式对外前组织业务人员参与人工评测，确认回答效果符合预期；不达预期时依次尝试优化提示词、补充私有知识、调整文档切分策略与检索参数。更多渠道细节参见 [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) 与 [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md)。

## 来源文档

- [实践教程](../../raw/application-user-guide/application-use-cases.md) · [官网](https://help.aliyun.com/zh/model-studio/application-use-cases)
- [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-website-in-10-minutes)
- [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-wechat-in-10-minutes)
- [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-work-wechat)
- [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-dingtalk)
- [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) · [官网](https://help.aliyun.com/zh/model-studio/build-rag-application-based-on-local-retrieval)



