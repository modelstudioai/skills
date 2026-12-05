# application use cases

百炼应用实践教程覆盖将大模型问答能力接入常见业务渠道的典型场景：网站悬浮助手、企业微信自建应用、微信公众号客服、钉钉群机器人，以及基于本地知识库的 RAG 应用。这些方案的共同结构是「百炼智能体应用（可选挂载知识库）+ AppFlow 连接流 / 本地服务 + 渠道侧配置」，多数渠道集成无需编写代码。本页汇总各场景的通用步骤、关键参数与已知限制，便于开发者选型和排错。

## 支持的场景与实现方式

| 场景 | 集成方式 | 是否需要编码 | 参考文档 |
| --- | --- | --- | --- |
| 网站 AI 助手 | AppFlow「AI 助手」→ Web 页面集成 → 悬浮挂件脚本 | 仅需粘贴几行 HTML | [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) |
| 企业微信自建应用 | AppFlow 预置模板「企业微信自建应用大模型自动回复」+ API 接收消息 | 否 | [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) |
| 微信公众号（订阅号） | AppFlow 模板，按是否完成微信认证分为两套流程 | 否 | [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) |
| 钉钉机器人 | AppFlow 模板 + 钉钉应用机器人（HTTP 模式） | 否 | [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) |
| 本地知识库 RAG | Python + LlamaIndex/LangChain + Gradio，检索在本地、生成调用千问 API | 是 | [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) |

完整清单见 [实践教程](../../raw/application-user-guide/application-use-cases.md)。

## 通用前置步骤

所有渠道类方案的前两步一致：

1. **创建并发布百炼应用**：填写应用名称，选择模型（默认智能模式 `AUTO`，或指定 `千问-Plus` 等），可在提示词中设定角色，例如：

   ```text
   你叫小助，可以帮助用户解答产品选购、使用等方面的问题。
   ```

   在右侧对话框验证效果后单击**发布**。未发布的应用无法通过 API 调用。

2. **获取凭证**：在「我的应用」卡片复制**应用 ID**；在 API Key 页面创建并保存 **API Key**（完整密钥仅在创建时显示一次）。AppFlow 侧还需填写**业务空间标识（AgentKey）**，即百炼业务空间 ID。

> **注意**：各教程使用的应用版本不一致。[在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) 已迁移到新版智能体（Agent 2.0），知识库需先创建**知识检索服务**并发布，再在应用的「知识库 → 检索策略」中关联；而企业微信、微信公众号、钉钉三篇仍指向**旧版智能体创建入口**（`bailian-legacy.console.aliyun.com`），直接在应用中打开知识库开关并添加知识库。按新版控制台操作时不要照搬旧版截图路径。

## 关键参数

### 渠道侧凭证

| 渠道 | 必填参数 | 获取位置 |
| --- | --- | --- |
| 网站 | 悬浮挂件部署脚本（匿名登录方式） | AppFlow AI 助手 → Web 页面集成 → 登录配置 |
| 企业微信 | 企业 ID、应用 AgentId、Secret；回填 Token、EncodingAESKey、WebhookUrl、IP 白名单 | 企业微信管理后台 + AppFlow 凭证/连接流 |
| 微信公众号 | AppID（扫码授权，须用主管理员账号）、百炼 API Key、应用 ID | 公众号后台「设置与开发 → 开发接口管理」 |
| 钉钉 | Client ID、Client Secret、WebhookUrl、卡片模板类型 | 钉钉开放平台「凭证与基础信息」 |

### 模型与 RAG 参数（本地 RAG 示例可调）

- **模型选择**：qwen-max（效果优先）、qwen-plus（均衡）、flash 系列（速度与成本优先）。
- **温度**：控制生成随机性。
- **最大回复长度**：限制输出 token 数。
- **携带上下文轮数**：设为 1 表示不参考历史对话。
- **召回片段数**：越大参考信息越多，噪声也越多。
- **相似度阈值**：剔除低于阈值的召回片段，0 表示不剔除。

云端应用侧对应可配置项包括文件处理方式（全文引用 / 切片检索 / 自定义处理）、知识调用方式（如「必定调用」）、单文档相似度阈值与权重。

> **注意**：本地 RAG 文档中的模型名写作 `qwen3.5-flash`，与百炼在售模型命名不一致，实际取值请以控制台模型列表为准。

## 使用方式要点

- **网站**：可用官方 `index.html` 模板本地预览，或用函数计算 FC 一键部署带临时域名的示例站点；把悬浮挂件脚本粘贴到 HTML 注释指定位置即可，脚本支持图标拖拽开关。
- **企业微信**：AppFlow 生成的 WebhookUrl 填入「设置 API 接收」的 URL，Token/EncodingAESKey 一并回填，并把 AppFlow 给出的 IP 加入「企业可信 IP」。
- **微信公众号**：已认证号走客服消息接口；未认证号只能用被动回复，响应必须在 **5 秒**内返回，因此两套 AppFlow 模板不可混用。
- **钉钉**：需开通 `Card.Streaming.Write` 与 `Card.Instance.Write` 权限；机器人**消息接收模式必须选 HTTP**，Stream 模式无法返回消息；应用需创建版本并发布后其他成员才可见。进阶用法包括接入 SLS 记录对话日志、导入 AI 卡片模板展示引用文档来源、在卡片中渲染 DeepSeek 思考过程（`{{Node2.reasoning}}` / `{{Node2.text}}`）。
- **本地 RAG**：Python 3.9–3.12，`pip install -r requirements.txt` 后 `uvicorn main:app --port 7866`；支持临时文件上传（刷新即失效）与持久化知识库两种方式，同时存在时优先使用临时文件；可通过 Gradio 自动生成的 API 文档集成到业务系统。

## 限制与注意事项

- **计费**：AppFlow 的 AI 助手功能本身不收费，但模型调用、知识库实例运行、函数计算部署均按各自产品规则计费。

  > **注意**：企业微信、微信公众号、钉钉三篇仍写有「新用户免费额度可完全覆盖本教程消耗」「整个过程仅需 0 元」，而网站教程已明确修正为「不能据此认定全部资源免费」。评估成本时以后者及实际计费规则为准。

- **知识库文件限制**：云端支持 pdf/doc/docx/txt/md/ppt/pptx/图片/xls/xlsx 等，单文档 ≤100 MB 或 1000 页，单图片 ≤20 MB，单次最多 200 个文件；解析通常耗时 1–6 分钟。本地 RAG 非结构化数据仅支持 pdf、docx，结构化数据支持 xlsx、csv，受 Embedding API 限流影响不建议传入超过 100 MB 的文件。
- **企业微信域名主体校验**：若提示「域名主体校验未通过」，需使用与企业备案主体一致的自有域名——已在阿里云备案的可添加二级域名并 CNAME 到 AppFlow 记录值；否则通过计算巢 Nginx 代理或自有 Nginx/ECS 转发，并同步更新可信 IP。
- **可信 IP 冲突**：同一 IP 被多个企业微信企业使用会被判定为第三方服务商，导致通讯录/身份校验接口不可用，需用独占 ECS 或托管实例转发。
- **公众号自定义菜单**：开启服务器配置后原有自定义菜单会失效；未认证号无法二者兼得，已认证号需通过 `menu/create` 接口重建菜单。

## 常见故障排查

| 现象 | 排查方向 |
| --- | --- |
| 网站对话 `request error` | API Key 是否有效；智能体与 API Key 是否在同一业务空间（AgentKey）；应用 ID 是否正确 |
| `Failed to stream content` | 前端请求地址仍是示例默认值（如 `/chat`）；挂件脚本是否来自自己的 Web 集成页面；用 F12 查看实际请求 |
| 公众号无回复 | 查看 AppFlow 运行日志详情；应用 ID 含空格或填错；认证状态与所选模板不匹配；凭证配置错误。注意「运行一次」不含输入内容，报错属正常 |
| 钉钉无回复 | 消息接收模式误选 Stream；卡片权限未开通；应用版本未发布 |

上线前建议组织业务人员参与人工评测，效果不达预期时依次尝试优化提示词、补充私有知识、调整文档切分策略与嵌入模型。

## 来源文档

- [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-website-in-10-minutes)
- [实践教程](../../raw/application-user-guide/application-use-cases.md) · [官网](https://help.aliyun.com/zh/model-studio/application-use-cases)
- [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-work-wechat)
- [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-wechat-in-10-minutes)
- [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-dingtalk)
- [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) · [官网](https://help.aliyun.com/zh/model-studio/build-rag-application-based-on-local-retrieval)



