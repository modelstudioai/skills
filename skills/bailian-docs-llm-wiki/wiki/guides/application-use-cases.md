# application [use cases](use-cases.md)

百炼应用（Application）的实践教程集合，覆盖两类典型落地场景：将已发布的应用接入外部对话渠道（网站、企业微信、微信公众号、钉钉），以及基于本地知识库构建 RAG 应用。本页汇总 [实践教程](../../raw/application-user-guide/application-use-cases.md) 中的场景入口、通用接入路径与需要注意的边界条件，便于开发者按需跳转到对应实现文档。

## 场景总览

| 场景 | 类型 | 集成目标 | 教程 |
| --- | --- | --- | --- |
| 网站 AI 助手 | 渠道集成 | 自有 Web 页面（前端嵌入） | [在网站上增加一个AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-website-in-10-minutes.md) |
| 企业微信 AI 助手 | 渠道集成 | 企业微信自建应用 / 回调服务 | [在企业微信集成AI助手](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-work-wechat.md) |
| 微信公众号智能客服 | 渠道集成 | 公众号消息回调 | [10分钟实现微信公众号智能客服](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-wechat-in-10-minutes.md) |
| 钉钉 AI 机器人 | 渠道集成 | 钉钉群机器人 / 企业内部机器人 | [在钉钉创建AI机器人](../../raw/application-user-guide/application-use-cases/add-an-ai-assistant-to-your-dingtalk.md) |
| 本地知识库 RAG | 能力构建 | 应用 + 检索增强 | [基于本地知识库构建RAG应用](../../raw/application-user-guide/application-use-cases/build-rag-application-based-on-local-retrieval.md) |

上述五个入口即 [实践教程](../../raw/application-user-guide/application-use-cases.md) 的全部内容，其他渠道（如 App、小程序、飞书等）未在该目录中列出。

## 支持的能力与集成模式

- **渠道集成模式**：应用先在百炼侧创建并发布，外部渠道通过应用调用接口或官方嵌入组件消费能力。四个渠道教程（网站、企业微信、公众号、钉钉）属于同一模式，差异集中在**鉴权方式**与**消息回调协议**上。
- **知识增强模式**：RAG 教程属于应用构建阶段的能力配置，产物仍是一个可被上述任意渠道调用的应用，因此两类场景可组合使用（先做 RAG，再接渠道）。
- **同步 / 异步差异**：网站嵌入通常为流式或同步返回；企业微信、公众号、钉钉依赖平台回调，需考虑平台侧的响应超时与被动回复限制，通常采用「先应答、后异步推送」的实现。

## 使用方式（通用路径）

1. **创建并发布应用**：在百炼控制台完成应用编排（模型、Prompt、知识库、插件），获取应用标识与调用凭证。
2. **选择目标渠道**：按上表跳转到对应教程，完成渠道侧配置（可信域名、回调 URL、Token/EncodingAESKey、机器人 Webhook 等）。
3. **实现消息适配层**：将渠道消息格式转换为应用调用入参，再将应用输出转换回渠道消息格式。
4. **联调与验证**：验证多轮会话保持、超时重试、异常兜底话术。

> **注意**：[实践教程](../../raw/application-user-guide/application-use-cases.md) 本身是目录页，不包含代码示例、接口签名与参数表。具体的请求体字段、SDK 版本、回调校验实现必须查阅对应子教程，不要以本页的通用路径替代实际文档。

## 关键参数与前置条件

各场景在接入前通常需要准备以下信息（具体字段名与取值范围以子教程为准）：

| 类别 | 需要准备的内容 | 涉及场景 |
| --- | --- | --- |
| 百炼侧凭证 | API Key、应用 ID（Agent Key）、业务空间 / Workspace | 全部 |
| 会话控制 | session_id 或等价的会话标识、多轮上下文策略 | 全部 |
| 渠道鉴权 | 企业微信 CorpID/Secret、公众号 AppID/AppSecret、钉钉 ClientID/Secret 或 Webhook | 渠道集成类 |
| 回调配置 | 回调 URL、Token、EncodingAESKey、消息加解密模式 | 企业微信 / 公众号 / 钉钉 |
| 检索配置 | 知识库 ID、文档切分与召回参数、引用返回开关 | 本地知识库 RAG |

> **注意**：上表为跨场景归纳的准备清单，并非原文给出的参数定义。原文未声明任何参数的默认值、取值上限或必填性，落地时请以子教程及对应 API 参考为准。

## 限制和注意事项

- **公网可达性**：企业微信、公众号、钉钉均要求回调地址公网可访问且能通过平台校验；本地开发需借助内网穿透或部署到可访问环境。
- **响应超时**：IM 与公众号平台对被动回复有秒级超时约束，长文本生成或 RAG 检索链路容易超时，建议异步化处理并做去重（同一消息可能重复投递）。
- **前端凭证安全**：网站嵌入场景中，切勿把百炼 API Key 直接写在前端代码里，应通过自有后端代理调用。
- **知识库时效性**：本地知识库 RAG 的效果依赖文档更新与重建索引，文档变更后需确认索引已同步，否则回答会引用旧内容。
- **文档覆盖范围**：目录仅包含上述 5 篇教程，未覆盖计费、限流、并发配额与合规审核等主题，这些内容需查阅平台其他文档。

> **注意**：教程标题中的「10 分钟」为原文表述（见 [实践教程](../../raw/application-user-guide/application-use-cases.md)），仅为预期上手时长的示意，实际耗时取决于渠道资质审核（如公众号认证、企业微信可信域名备案）等外部流程，不应作为工期估算依据。

## 来源文档

- [实践教程](../../raw/application-user-guide/application-use-cases.md)


