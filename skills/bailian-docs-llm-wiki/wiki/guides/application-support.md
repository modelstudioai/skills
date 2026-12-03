# application [support](support.md)

`application support` 指百炼平台为开发者构建和运行 AI 应用（如 Agent、RAG 应用、插件集成应用等）所提供的全链路技术支持能力，涵盖模型调用、插件管理、知识库增强、[流式输出](../concepts/streaming-output.md)、API 配置及售后响应机制。其核心目标是保障应用在开发、测试、上线与运维各阶段的稳定性与可调试性。支持范围明确区分平台原生能力与第三方依赖边界，开发者需重点关注参数约束、协议限制及问题归因路径。

## 支持的模型/功能

- **Agent 能力**：支持通过插件扩展智能体行为，当前官方提供六类插件：Python 代码解释器、计算器、图片生成、夸克搜索、生成二维码、GitHub 搜索；部分插件需申请开通 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。
- **RAG（知识检索增强）**：支持多知识库并行检索，按配置策略打分后选取 topN 结果注入上下文，适用于问答系统、客服对话、教育辅助等场景 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。
- **流式与增量输出**：支持 `stream=True` 启用流式响应；进一步设置 `incremental_output=True` 可启用增量式[流式输出](../concepts/streaming-output.md)（即每次返回新 token，而非累积重发）[Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。
- **自定义插件**：支持开发者注册 HTTP API 插件，模型可理解其参数定义并生成调用请求；但**仅支持透传 `Authorization` header，不支持其他自定义 header**（如 `X-Api-Key` 等）。

> **注意**：文档 1 中第 10 条明确“不支持自定义 header，仅支持 authorization”，而部分社区示例或旧版 SDK 文档曾暗示更宽松的 header 透传能力，该能力已下线，请以本条为准。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `stream` | bool | 否 | 设为 `True` 启用[流式输出](../concepts/streaming-output.md)（逐 token 返回） |
| `incremental_output` | bool | 否 | 仅当 `stream=True` 时有效；设为 `True` 启用增量式流式（避免重复返回历史 tokens） |
| `MD5` | string | 是（文件上传接口） | 用于校验上传文件完整性，必须与实际文件内容一致 |
| `authorization` | string | 是（插件调用） | 插件服务端唯一支持透传的 header，格式为 `Bearer <token>` |

## 使用方式

- **插件调用**：在 Agent 配置中声明插件 schema（OpenAPI 3.0 格式），平台自动注入模型上下文；调用时由模型生成符合 schema 的 JSON 请求体，平台转发至插件 endpoint。
- **RAG 应用调试**：若检索结果不准确，可通过控制台回复框下方的「问题反馈」按钮提交，或复制 `RequestId` 提交工单 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。
- **文件上传**：仅支持 `.pdf`（小写后缀）、`.doc`、`.docx`；结构化数据导入需确保无空行（首行为空将被识别为无效文件）。
- **合规备案**：上架应用市场或小程序前，须完成[应用合规备案](../../model-user-guide/security-and-compliance/compliance-and-launch-filing-guide-for-ai-apps-powered-by-the-tongyi-model.md)及通义千问合作协议申请。

## 限制和注意事项

- **插件限制**：自定义插件不支持除 `Authorization` 外的任何 header 透传；插件响应超时默认为 30 秒，不可配置。
- **知识库容量**：单业务空间最多支持 10 万个文档；超限时需提交工单申请扩容。
- **售后边界**：
  - ✅ 支持：百炼 API/SDK 故障诊断、控制台操作咨询、计费明细核查、连通性基础测试（如 `curl` 测试服务地址）。
  - ❌ 不支持：第三方工具（如 Cursor、Windsurf）的安装配置与排障、用户本地网络/代理/防火墙问题、业务代码编写与调试、非百炼服务的第三方 API 集成问题。
- **协议约束**：使用百炼服务须遵守《阿里云百炼服务协议》及《阿里云百炼体验功能特别说明》，后者对免费试用功能有额外条款约束 [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md)。

> **注意**：文档 3 明确指出“第三方工具不构成我们的代理、受托或联合服务主体”，所有外部工具的运维责任归属用户或其提供方；阿里云仅对百炼服务端（API、计费、控制台）本身负责。

## 来源文档

- [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)
- [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md)
- [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)


