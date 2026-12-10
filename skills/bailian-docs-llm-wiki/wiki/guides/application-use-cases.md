# application use cases

百炼应用实践教程覆盖将大模型问答能力接入常见业务渠道的典型场景：网站悬浮 AI 助手、企业微信自建应用、微信公众号智能客服、钉钉群机器人，以及基于本地知识库的 RAG 应用。除本地 RAG 外，其余场景均通过 AppFlow 以零代码方式把百炼应用与目标渠道打通，再挂载知识库实现私域问答。完整清单见 [实践教程](../../raw/application-user-guide/application-use-cases.md)。

## 支持的场景与集成方式

| 场景 | 集成方式 | 关键前置条件 |
| --- | --- | --- |
| 网站 AI 助手 | AppFlow「AI 助手」+ Web 页面集成（悬浮挂件脚本） | 可编辑网站 HTML；可选函数计算 FC 部署示例站 |
| 企业微信 AI 助手 | AppFlow 连接流模板 + 企业微信自建应用 | 企业 ID、AgentId、Secret；可信 IP / 域名校验 |
| 微信公众号智能客服 | AppFlow 连接流模板（区分已认证/未认证两套模板） | 公众号 AppID；主管理员扫码授权 |
| 钉钉 AI 机器人 | AppFlow 连接流模板 + 钉钉应用机器人 | 开发者权限；Client ID / Client Secret；卡片消息权限 |
| 本地知识库 RAG | Python + LlamaIndex/LangChain + Gradio，调用千问 API | Python 3.9–3.12；API Key 环境变量 |

各场景通用流程一致：**创建并发布百炼应用 → 获取应用 ID 与 API Key → 在 AppFlow 建立凭证与连接流 → 配置渠道回调 → 挂载知识库**。

> **注意**：[在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) 已迁移到新版智能体（Agent 2.0），默认使用「智能模式（AUTO）」选模型，并通过**知识检索服务**关联知识库；而企业微信、微信公众号、钉钉三篇仍指向「创建旧版智能体」入口，直接在应用配置页开关知识库。新旧控制台的应用 ID、知识库引用路径不通用，按对应文档的控制台版本操作。

## 关键参数

**百炼侧**

- `应用 ID`：在「我的应用 / 应用管理」应用卡片复制，填入 AppFlow 执行动作步骤。前后空格会导致调用失败。
- `API Key`：仅创建时完整展示一次，需立即保存。
- `业务空间标识（AgentKey）`：Web 页面集成必填，取自百炼业务空间管理页。**智能体与 API Key 必须属于同一业务空间**，否则鉴权失败。
- `站点选择`：国内公共云保持「公共云国内站」。
- 提示词：在规划/Prompt 区域设定角色与回答风格（如要求简短回答）。

**渠道侧**

- 企业微信：企业 ID、AgentId、Secret；AppFlow 生成的 `Token`、`EncodingAESKey`、`WebhookUrl`、IP 白名单需分别回填到「API 接收消息」和「企业可信 IP」。
- 微信公众号：AppID + 主管理员扫码授权，AppFlow 自动完成服务器配置。
- 钉钉：Client ID / Client Secret；需开通 `Card.Streaming.Write`、`Card.Instance.Write`；机器人**消息接收模式必须为 HTTP 模式**，Stream 模式无法返回消息。

**RAG 与模型参数**（本地 RAG 场景可调，云端应用有对应项）

- 模型：`qwen-max`（效果优先）、`qwen-plus`（均衡）、flash 系列（速度与成本优先）。
- 温度、最大回复长度、携带上下文轮数（设为 1 表示不参考历史对话）。
- 召回片段数、相似度阈值（0 表示不剔除召回片段）。
- 知识库调用方式可设为「必定调用」，并配置文件处理方式（全文引用 / 切片检索 / 自定义处理）、权重。

> **注意**：[基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) 中列出的 `qwen3.5-flash` 与其他文档使用的「千问 Flash」命名不一致，实际可用模型请以控制台模型列表为准。

## 使用方式

### 渠道集成（零代码）

1. 创建百炼应用，设置提示词，右侧对话框验证后**发布**。未发布的应用无法被 API 调用。
2. 复制应用 ID，创建并保存 API Key。
3. 在 AppFlow 选择对应场景模板（企业微信自建应用自动回复 / 公众号已认证或未认证 / 钉钉机器人），依次添加渠道凭证与百炼凭证，填入应用 ID，发布连接流并保存 `WebhookUrl`。
4. 回到渠道后台配置回调：企业微信填 URL/Token/EncodingAESKey 并配置可信 IP；钉钉填 HTTP 消息接收地址并发布应用版本；公众号由授权自动配置。
5. 网站场景无需连接流，改为在「AI 助手 → 集成 → Web 页面集成」中配置样式，复制**匿名方式**下的悬浮挂件部署脚本，粘贴到 HTML 指定位置后重新部署。

### 挂载私有知识

上传文档 → 创建知识库（文档搜索 / 基础文档问答）→ 等待解析就绪（通常 1–6 分钟）→ 在应用中引用 → 测试后重新发布。新版 Agent 2.0 需额外**创建并发布知识检索服务**，再在应用的检索策略中关联。

### 本地 RAG

解压示例工程，`pip install -r requirements.txt`，将 API Key 配置到环境变量，`uvicorn main:app --port 7866` 启动后访问 `http://127.0.0.1:7866`。支持临时文件上传（刷新即失效）与持久化知识库两种方式，二者同时存在时优先使用临时文件。可通过 Gradio 的「通过 API 使用」获取接口文档接入自有业务。嵌入模型默认调用百炼 API，也可切换为本地 ModelScope GTE 模型（需取消 `chat.py`、`create_kb.py` 中相关注释）。

## 限制和注意事项

- **计费**：AppFlow AI 助手功能本身不收费，但模型调用、知识库实例运行、函数计算部署均按各自产品规则计费。
  > **注意**：企业微信、钉钉、公众号三篇称「新用户免费额度可完全覆盖本教程消耗」「仅需 0 元」，而网站篇明确说明免费额度的适用模型与有效期以实际规则为准，不能据此认定全部资源免费。以后者为准做成本评估。
- **公众号响应时限**：未认证公众号只能使用被动回复，响应窗口 5 秒，超时无法回复；已认证公众号可用客服消息接口异步回复。选错模板会导致无回复。
- **公众号菜单冲突**：开启服务器配置后原有自定义菜单会关闭；未认证账号无法同时启用两者，已认证账号需通过 `menu/create` 接口重建菜单。
- **企业微信域名与 IP**：域名主体校验不通过时需绑定已备案的企业自有二级域名（CNAME 指向 AppFlow）或用 Nginx/ECS 代理转发；同一可信 IP 用于多个企业会被判定为第三方服务商，导致通讯录等接口不可用。
- **文件限制**：云端知识库单文档 ≤100 MB 或 1000 页、单图片 ≤20 MB、单次最多 200 个文件；本地 RAG 受 Embedding API 限流影响，不建议传入超过 100 MB 的文件，非结构化持久化数据仅支持 pdf/docx，临时文件支持 pdf/docx/txt/xlsx/csv。
- **数据存储地域**：企业微信篇提到导入文件「将被存储到新加坡区域」，与国内站部署描述存在出入，涉及数据合规时请向控制台确认实际存储地域。
- **上线前评测**：建议组织业务人员参与人工评测，效果不达预期时优先优化提示词、补充知识、调整切分策略。

### 常见故障排查

| 现象 | 排查方向 |
| --- | --- |
| 网站对话 `request error` | API Key 状态、AgentKey 与智能体是否同业务空间、应用 ID 是否正确 |
| `Failed to stream content` | 前端请求地址仍是示例默认值（如 `/chat`）；挂件脚本非本人生成；用 F12 查看实际请求地址 |
| 公众号无回复 | AppFlow 运行日志定位失败步骤；应用 ID 含空格；认证状态与模板不匹配；凭证错误。「运行一次」不含输入内容，报错属正常 |
| 钉钉机器人无响应 | 消息接收模式误选 Stream；未发布应用版本；卡片权限未开通 |

进阶配置可参考 [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) 中的 SLS 日志节点记录对话、引用文档来源卡片模板，以及展示 DeepSeek 思考过程（`{{Node2.reasoning}}` / `{{Node2.text}}`）的做法。

## 来源文档

- [实践教程](../../raw/application-user-guide/application-use-cases.md) · [官网](https://help.aliyun.com/zh/model-studio/application-use-cases)
- [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-website-in-10-minutes)
- [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-work-wechat)
- [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-wechat-in-10-minutes)
- [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-dingtalk)
- [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) · [官网](https://help.aliyun.com/zh/model-studio/build-rag-application-based-on-local-retrieval)


