# application [support](support.md)

`application support` 指百炼平台为开发者构建和运行 AI 应用（如 Agent、RAG 应用、插件集成应用等）所提供的全链路技术支持能力，涵盖模型调用、插件管理、知识库检索、[流式输出](../concepts/streaming.md)、API 配置及售后响应机制。其核心目标是保障应用在开发、测试、上线及运维各阶段的稳定性与可调试性。支持范围明确区分平台原生能力与第三方依赖边界，开发者需重点关注参数约束与服务协议条款。

## 支持的模型/功能

- **Agent 能力**：支持六类官方插件：Python 代码解释器、计算器、图片生成、夸克搜索、生成二维码、GitHub 搜索；其中部分插件需申请开通 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。
- **RAG 检索增强**：支持多知识库并行检索，按配置策略（如相似度得分）聚合 topN 结果后交由大模型生成；适用于问答系统、客服对话、教育内容生成等场景 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。
- **[流式输出](../concepts/streaming.md)**：支持两种模式：`stream=True`（全量流式）与 `incremental_output=True`（增量式流式），后者可避免重复渲染历史内容。
- **协议与合规**：应用上架前须完成[应用合规备案](../../model-user-guide/security-and-compliance/compliance-and-launch-filing-guide-for-ai-apps-powered-by-the-tongyi-model.md)，并申请通义千问合作协议；相关法律依据见 [阿里云百炼服务协议](../../raw/application-user-guide/application-support/application-related-agreements.md)。

> **注意**：文档 1 中第 4 条称 “Assistant API 可提供各种类，方便调优”，但未定义“类”具体指代（SDK 类？抽象接口类？），且当前百炼 SDK 文档中无对应 `Assistant` 类型封装；该表述易引发歧义，建议以 [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md) 中明确的 API/SDK 支持范围为准，即仅保障标准 RESTful 接口与官方 SDK 的可用性与基础调用指导。

## 关键参数

| 参数 | 类型 | 说明 | 约束 |
|------|------|------|------|
| `stream` | bool | 启用流式响应（逐 token 返回） | 必须显式设为 `True` 才生效 |
| `incremental_output` | bool | 启用增量式[流式输出](../concepts/streaming.md)（仅返回新增 token） | 仅在 `stream=True` 时有效；前端需自行维护上下文状态 |
| `MD5` | string | 文件上传校验值 | 必填，用于验证文件完整性；上传 PDF 时后缀必须为小写 `pdf` [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) |
| `authorization` | header | 插件调用唯一支持的请求头 | 不支持透传自定义 header，仅 `Authorization` 字段被服务端识别 |

## 使用方式

- **插件调用**：通过 `functions` 字段注册插件 schema，模型自动解析参数并生成 `function_call` 请求；插件服务端需遵循 OpenAI 兼容协议接收 payload。
- **RAG 测试优化**：若检索结果不准确，可通过控制台问题反馈按钮提交，或复制 `RequestId` 提交工单；不建议依赖前端渲染修复语义错误。
- **文件导入**：结构化数据（如 Excel）导入失败常见原因为存在空行——产品策略将首空行视为文件终止标志，后续数据被丢弃。
- **售后接入**：7×24 小时支持渠道包括电话（95187）、智能在线、标准工单；工单适用范围严格限定于百炼平台自身功能、API、SDK、控制台及账号/计费问题 [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)。

## 限制和注意事项

- **插件 header 限制**：自定义插件调用时，仅 `Authorization` header 被透传至目标服务端；其他 header（如 `X-User-ID`、`X-Tenant`）会被过滤，不可用于身份或上下文传递。
- **知识库容量上限**：单业务空间最多上传 10 万个文档；超限时需提交工单申请扩容，不支持自助调整。
- **第三方工具免责**：阿里云不提供 Cursor、Windsurf、OpenClaw 等第三方 AI 工具的安装、配置、故障排查服务；仅可协助确认百炼 API 可达性与调用日志 [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)。
- **收费边界**：自定义插件本身免费，但使用智能体 API 进行 prompt 优化、应用调用测试、测试窗调试等操作将产生计费；详情参见计费文档。

## 来源文档

- [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)
- [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md)
- [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)


