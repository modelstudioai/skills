# application use cases

百炼应用（智能体 / RAG 应用）创建并发布后，可通过 AppFlow 无代码集成到网站、企业微信、微信公众号、钉钉等渠道，也可通过本地检索 + 云端生成的方式自建 RAG 服务。本页汇总各场景的集成路径、所需凭证、关键参数与已知限制，便于开发者选型和排错。完整教程索引见 [实践教程](../../raw/application-user-guide/application-use-cases.md)。

## 场景总览

| 场景 | 集成方式 | 需要的关键信息 | 参考文档 |
| --- | --- | --- | --- |
| 网站悬浮 AI 助手 | AppFlow「AI 助手」→ Web 页面集成，前端插入挂件脚本 | 应用 ID、API Key、业务空间 ID（AgentKey） | [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) |
| 企业微信自建应用 | AppFlow 模板「企业微信自建应用大模型自动回复」 | 企业 ID、AgentId、Secret、应用 ID、API Key、WebhookUrl、Token、EncodingAESKey、可信 IP | [在企業微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) |
| 微信公众号（订阅号）智能客服 | AppFlow 模板，按「已认证 / 未认证」分两套模板 | 公众号 AppID（扫码授权）、应用 ID、API Key | [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) |
| 钉钉群机器人 | AppFlow 模板 + 钉钉机器人 HTTP 回调 | Client ID、Client Secret、应用 ID、API Key、WebhookUrl | [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) |
| 本地知识库 RAG | 本地 Python 服务（Gradio + FastAPI/uvicorn），检索在本地、生成调用百炼 API | API Key（环境变量）、本地向量库 | [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) |

## 支持的模型与功能

**应用侧模型**

- 新版智能体（Agent 2.0）默认使用**智能模式（`AUTO`）**，由平台自动平衡成本与效果；也可在「规划」区域指定具体模型（如 `千问-Plus`），或点击「更多模型」选择其他模型。
- 旧版智能体教程统一使用 `千问-Plus`（效果、速度、成本介于 Max 与 Flash 之间）。
- 本地 RAG 示例支持 `qwen-max`、`qwen-plus`、`qwen3.5-flash` 三个商业模型；嵌入模型默认调用百炼 embedding API，可切换为本地 ModelScope 模型（示例：`iic/nlp_gte_sentence-embedding_chinese-large`）。

**知识库（RAG）**

- 新版应用：创建知识库（类型「文档搜索」/ 场景「基础文档问答」）→ 创建并**发布知识检索服务** → 在应用「知识库 > 检索策略」中关联该服务 → 重新发布应用。
- 旧版应用：数据连接上传文件 → 创建标准版知识库 → 在应用配置中打开知识库开关并添加知识库（调用方式可选「必定调用」）→ 发布。向量存储可选 ADB-PG 以便多应用集中管理。
- 旧版应用支持「全文引用 / 切片检索 / 自定义处理」三种文件处理方式，并可对单篇文档设置相似度阈值与权重。

**渠道扩展能力**

- 钉钉：可在 AppFlow 中追加 SLS 日志节点记录对话日志；可导入 AI 卡片模板展示引用文档来源；可在「发送 AI 卡片」节点中输出 `{{Node2.reasoning}}` 展示 DeepSeek 思考过程。
- 网站：Web 集成支持字体/背景色、嵌入界面尺寸、头像、预置问题等可视化配置，支持匿名登录方式与图标拖拽。
- 本地 RAG：Gradio 页面底部「通过 API 使用」可获得自动生成的 API 文档，用于业务集成。

## 关键参数

**应用与鉴权**

| 参数 | 说明 |
| --- | --- |
| 应用 ID | 在「我的应用 / 应用管理」的应用卡片上复制；填写时注意不要带前后空格 |
| API Key | 在百炼 API Key 页面创建，**完整密钥仅创建时显示一次**；须与应用处于同一业务空间 |
| 业务空间标识 AgentKey | AppFlow 参数配置项，填百炼业务空间 ID（业务空间管理页面查看） |
| 站点选择 | 保持「公共云国内站」 |
| 提示词 | 在「规划」/Prompt 区域设置角色，例如「你叫小助，可以帮助用户解答产品选购、使用等方面的问题。」；渠道场景建议追加「请总是给出简短的回答」 |

**本地 RAG 可调参数**

- 模型参数：模型选择、温度（随机性）、最大回复长度（生成 token 上限）、携带上下文轮数（设为 1 表示不参考历史对话）。
- RAG 参数：召回片段数（越大参考信息越多但噪声也越多）、相似度阈值（过滤低相似度片段，为 0 表示不过滤）。
- 其他优化点：自定义切分策略（非结构化数据默认使用 LlamaIndex 策略）、更换嵌入模型、修改 `chat.py` 中的 `prompt_template`。

## 使用方式

### 通用流程（AppFlow 渠道集成）

1. 创建并发布百炼应用，记录应用 ID 与 API Key。
2. 在渠道开放平台创建应用，获取该渠道凭证（见场景总览表）。
3. 用对应的 AppFlow 模板创建连接流：分别添加渠道凭证与百炼凭证 → 在「执行动作」填写应用 ID → 填写连接流基本信息 → 复制 WebhookUrl → **发布**。
4. 回到渠道后台配置消息接收（Webhook / Token / EncodingAESKey / 可信 IP 等），并发布渠道应用版本。
5. 在渠道内实际对话验证；再补充知识库并重新发布百炼应用。

### 网站嵌入

1. AppFlow 控制台 → 模型服务 > AI 助手 → 创建 AI 助手，类型选「智能体 Agent」。
2. 「导入模型」选择阿里云百炼 → 新建凭证填 API Key → 参数配置填应用 ID 与 AgentKey → 保存。
3. 「集成 > web 页面集成」创建集成并配置样式，提交。
4. 在集成页底部「登录配置」选择**匿名方式**，复制**悬浮挂件部署脚本**，粘贴到 HTML 中（示例模板可直接本地打开，或用函数计算 FC 一键部署获得临时访问域名）。

### 本地 RAG

```bash
# Python 3.9 ~ 3.12
pip install -r requirements.txt
# 将百炼 API Key 配置到环境变量后启动
uvicorn main:app --port 7866
# 访问 http://127.0.0.1:7866
```

知识文件有两种传入方式：对话框上传**临时文件**（刷新页面即丢失，支持 pdf/docx/txt/xlsx/csv），或「上传数据 → 创建知识库」长期保存（非结构化仅支持 pdf/docx，结构化支持 xlsx/csv）。两者同时存在时**优先参考临时文件**。

## 限制和注意事项

> **注意**：各教程使用的应用版本不一致。[在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) 已基于**新版 Agent 2.0** 验证，知识库需通过「知识检索服务」关联；而企业微信、微信公众号、钉钉三篇教程仍指向**旧版智能体创建入口**并直接关联知识库。按新版控制台操作时，请勿照搬旧版教程的知识库步骤。

> **注意**：关于费用，各文档口径不一致。企业微信 / 钉钉 / 公众号教程称「新用户免费额度可以完全覆盖本教程所需资源」「整个过程仅需 0 元」；而网站教程明确说明 AppFlow 的 AI 助手功能本身不收费，但**百炼模型调用、知识库实例运行、函数计算 FC 部署**等底层资源均按各自计费规则收费，免费额度的适用模型与有效期以实际规则为准。请以网站教程的口径为准做成本评估。

> **注意**：模型名称在不同文档中不统一（`千问Flash` 与 `qwen3.5-flash`），且旧版教程中的控制台链接（`?tab=app#/app-center`、`bailian-legacy...`）与新版控制台路径（`/flow-agent/app-center`、`/rag/...`）并存，实际以控制台当前入口为准。

**渠道限制**

- **微信公众号**：未认证公众号只能使用被动回复，**响应超时 5 秒**即无法回复，必须选用「未认证」对应的 AppFlow 模板；已认证公众号可用客服消息接口。开启服务器配置后自定义菜单会被关闭，未认证账号无法二者兼得，已认证账号需通过 `menu/create` 接口重建菜单。扫码授权必须使用公众号**主管理员**账号。
- **企业微信**：需配置 API 接收消息（URL/Token/EncodingAESKey）与企业可信 IP；同一可信 IP 只能服务一个企业，否则被判定为第三方服务商导致接口不可用，需通过 ECS / 托管实例 / 计算巢 Nginx 代理转发。域名主体校验不通过时，需使用企业自有备案域名（AppFlow 域名管理 + CNAME）或自有 Nginx 转发。
- **钉钉**：创建应用需组织授予开发者权限；必须开通 `Card.Streaming.Write` 与 `Card.Instance.Write`；消息接收模式**只能选 HTTP 模式**，Stream 模式无法返回消息；供他人使用前需创建并发布应用版本。
- **知识库上传**：单文档最大 100 MB 或 1000 页，单图片最大 20 MB，单次最多 200 个文件；解析通常耗时 1~6 分钟。企业微信教程中提到「文件将被存储到新加坡区域」，与其使用的 cn-beijing 控制台入口不一致，涉及数据合规时请以控制台实际提示为准。
- **本地 RAG**：Python 版本需在 3.9~3.12 之间；受 embedding API 限流影响，不建议传入超过 100 MB 的文件；Windows 缺少 VC++ 运行库时需安装 Redistributable，报 `DLL load failed while importing _cext` 时执行 `pip install msvc-runtime`。

**上线前建议**：组织业务人员参与人工评测，未达预期时通过优化提示词、补充私有知识、调整文档切分策略改进。

## 常见问题排查

| 现象 | 排查方向 |
| --- | --- |
| 网站对话 `request error` | ① API Key 是否有效；② 智能体与 API Key 是否同一业务空间（AgentKey）；③ 应用 ID 是否正确 |
| 网站对话 `Failed to stream content` | 前端请求地址仍是示例默认值（如 `/chat`）未替换；挂件脚本非来自自己的 Web 集成页面；用 F12 查看实际请求地址 |
| 公众号无回复 | 查看 AppFlow 连接流「运行日志 > 详情」；常见原因为应用 ID 错误/含空格、认证状态与模板不匹配、公众号凭证错误。注意「运行一次」不含输入内容，报错属正常 |
| 钉钉机器人无回复 | 确认消息接收模式为 HTTP、Webhook 地址正确、卡片权限已开通、应用版本已发布 |
| 企业微信配置报错 | 域名主体校验 → 配置自有域名或代理；可信 IP 报「属于第三方服务商」→ 改用 ECS/托管实例转发并更新白名单 |

## 来源文档

- [实践教程](../../raw/application-user-guide/application-use-cases.md) · [官网](https://help.aliyun.com/zh/model-studio/application-use-cases)
- [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-website-in-10-minutes)
- [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-work-wechat)
- [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-wechat-in-10-minutes)
- [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-dingtalk)
- [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) · [官网](https://help.aliyun.com/zh/model-studio/build-rag-application-based-on-local-retrieval)


