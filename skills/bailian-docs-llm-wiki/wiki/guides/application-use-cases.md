# application use cases

百炼应用实践教程覆盖两类落地方式：一是把百炼智能体应用通过 AppFlow 无代码接入网站、企业微信、微信公众号、钉钉等渠道，构建 7x24 小时问答助手；二是在本地部署检索环节、仅调用云端大模型生成能力的 RAG 应用。所有渠道方案的骨架一致：创建并发布百炼应用 → 获取应用 ID 与 API Key → 建立渠道连接 → 挂载知识库做检索增强。完整清单见 [实践教程](../../raw/application-user-guide/application-use-cases.md)。

## 方案对照

| 场景 | 接入方式 | 关键凭证 | 参考文档 |
| --- | --- | --- | --- |
| 网站悬浮 AI 助手 | AppFlow「AI 助手」+ Web 页面集成脚本 | 百炼 API Key、应用 ID、业务空间 ID（AgentKey） | [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) |
| 企业微信自建应用 | AppFlow 连接流 + API 接收消息 | 企业 ID、AgentId、Secret、Token、EncodingAESKey、WebhookUrl | [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) |
| 微信公众号（订阅号） | AppFlow 连接流（认证/未认证两套模板） | 公众号 AppID（扫码授权）、百炼 API Key、应用 ID | [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) |
| 钉钉群机器人 | AppFlow 连接流 + 钉钉机器人 HTTP 回调 | Client ID、Client Secret、WebhookUrl | [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) |
| 本地知识库 RAG | 本地 Python + Gradio/FastAPI，云端生成 | 百炼 API Key（环境变量） | [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) |

## 通用流程

1. **创建并发布应用**：在百炼控制台创建智能体应用，选择模型、编写角色 Prompt（如「你叫小助，可以帮助用户解答产品选购、使用等方面的问题」），右侧对话框验证后单击**发布**。未发布的应用无法被 API 调用。
2. **获取凭证**：在「我的应用」卡片复制应用 ID；在 API Key 页面创建密钥。完整 API Key 仅在创建时显示一次，需立即保存。
3. **建立连接**：AppFlow 中选择对应模板，分别配置渠道凭证与百炼凭证，在「执行动作」步骤填入应用 ID，发布连接流。
4. **挂载知识库**：上传文档 → 创建知识库 → 在应用中引用 → 重新发布应用。文档解析通常耗时 1~6 分钟。
5. **上线前评测**：组织业务人员参与人工评测；效果不佳时依次优化提示词、补充知识、调整切分策略。

> **注意**：各教程使用的应用版本不一致。网站教程已默认新版智能体（Agent 2.0），模型默认**智能模式（`AUTO`）**，知识库需先创建并发布**知识检索服务**，再在应用的「知识库 > 检索策略」中关联；企业微信、公众号、钉钉三篇仍指向**旧版智能体创建入口**，直接在应用配置中打开知识库开关并添加知识库。按新版控制台操作时，不要照搬旧版的知识库关联步骤。

## 关键参数

**模型与生成参数**

- 模型：渠道教程统一推荐 `千问-Plus`（效果、速度、成本均衡）；本地 RAG 示例提供 qwen-max / qwen-plus / flash 档位可选。
- 温度：控制生成随机性。
- 最大回复长度：控制生成 token 上限。
- 携带上下文轮数：设为 1 表示不参考历史对话。

**检索参数**

- 召回片段数：越大参考信息越多，噪声也越多。
- 相似度阈值：剔除低于阈值的片段，取 0 表示不剔除。
- 调用方式：旧版应用可设为**必定调用**；文档处理支持全文引用、切片检索、自定义处理，并可配置权重。
- 向量存储：需集中管理多应用向量数据时可选 ADB-PG。

**渠道参数**

- 网站：AppFlow 参数配置需填应用 ID、站点（公共云国内站）、业务空间标识 AgentKey；Web 集成可自定义配色、尺寸、头像、预置问题、图标拖拽，登录方式可选匿名。
- 钉钉：消息接收模式必须为 **HTTP 模式**，AppFlow 不支持 Stream 模式；需开通 `Card.Streaming.Write` 与 `Card.Instance.Write` 权限。
- 企业微信：需配置 API 接收消息（URL/Token/EncodingAESKey）与企业可信 IP。

## 本地 RAG 应用

检索在本地执行，生成调用百炼通义千问 API，适合需要自定义切分策略、自选嵌入模型或文档体积过大的场景。

```bash
pip install -r requirements.txt          # Python 3.9 ~ 3.12
uvicorn main:app --port 7866             # 访问 http://127.0.0.1:7866
```

- 目录约定：`File/Structured`（结构化数据）、`File/Unstructured`（非结构化数据）、`VectorStore`（知识库）。
- 知识文件两种传入方式：对话框临时上传（pdf/docx/txt/xlsx/csv，刷新后丢失）与创建持久化知识库；两者同时存在时优先参考临时文件。
- 嵌入模型默认走百炼 API，可切换为本地 ModelScope GTE 模型（取消 `chat.py`、`create_kb.py` 中相关注释）。
- 提示词在 `chat.py` 的 `prompt_template` 中修改；通过 Gradio 页面底部「通过 API 使用」获取接口文档并集成。
- Windows 报 `DLL load failed while importing _cext` 时执行 `pip install msvc-runtime`。

## 限制与注意事项

- **公众号回复超时**：未完成微信认证的公众号只能用被动回复，响应必须在 **5 秒**内完成，超时无法回复；已认证公众号可用客服消息接口。必须按认证状态选择对应的 AppFlow 模板。
- **公众号菜单冲突**：开启服务器配置后原有自定义菜单会失效；未认证账号无法同时启用两者，已认证账号需通过 `menu/create` 接口重建菜单。
- **企业微信域名与 IP**：域名主体校验不通过时，需使用企业自有备案域名（阿里云备案可加二级域名 CNAME 到 AppFlow；否则用计算巢或自有 Nginx 转发）。同一可信 IP 只能服务一个企业，多企业复用会被判定为第三方服务商而拒绝。
- **钉钉权限**：创建应用需要组织授予的开发者权限；供他人使用前必须创建并发布应用版本。
- **文件大小**：企业微信教程给出的上传限制为单文档 100 MB / 1000 页、单图片 20 MB、单次最多 200 个文件；本地 RAG 受嵌入模型 API 限流影响，不建议传入超过 100 MB 的文件。
- **知识库解析延迟**：上传后需等待解析、切片、向量化完成（1~6 分钟），状态就绪后才可检索。

> **注意**：计费口径在各文档中不一致。企业微信、钉钉、公众号教程称「新用户免费额度可完全覆盖本教程消耗」「整个过程 0 元」，而网站教程明确指出 AppFlow AI 助手本身不收费，但底层百炼模型调用、知识库实例运行、函数计算 FC 部署均按各自产品计费，免费额度的适用模型与有效期以实际规则为准。做成本估算时以网站教程的口径为准。

> **注意**：本地 RAG 文档中列出的模型名 `qwen3.5-flash` 与其他文档使用的「千问 Flash」命名不一致，实际调用请以百炼模型列表中的正式模型 ID 为准。

## 常见故障排查

| 现象 | 排查方向 |
| --- | --- |
| 网站对话 `request error` | 依次核对 API Key 状态、智能体与 API Key 是否同一业务空间（AgentKey）、应用 ID 是否正确 |
| 网站 `Failed to stream content` | 前端请求地址仍为示例默认值（如 `/chat`）；挂件脚本非本人生成；用 F12 查看实际请求地址 |
| 公众号无回复 | 查看 AppFlow 运行日志详情；常见原因为应用 ID 含空格或填错、认证状态与模板不匹配、公众号凭证错误。控制台「运行一次」不含输入内容，报错属正常 |
| 钉钉机器人无返回 | 消息接收模式误选 Stream，需改为 HTTP |

扩展能力：钉钉方案可在 AppFlow 中追加 SLS 日志节点记录对话日志（需开启 Logstore 索引），可通过 AI 卡片模板展示引用文档来源，也可在卡片中渲染 DeepSeek 的思考过程（`{{Node2.reasoning}}` 与 `{{Node2.text}}`）。

## 来源文档

- [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-website-in-10-minutes)
- [在企业微信中集成一个 AI 助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-work-wechat)
- [实践教程](../../raw/application-user-guide/application-use-cases.md) · [官网](https://help.aliyun.com/zh/model-studio/application-use-cases)
- [10分钟让微信公众号成为智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-wechat-in-10-minutes)
- [在钉钉上增加一个AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) · [官网](https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-dingtalk)
- [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) · [官网](https://help.aliyun.com/zh/model-studio/build-rag-application-based-on-local-retrieval)


