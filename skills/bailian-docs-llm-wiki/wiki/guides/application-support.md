# application [support](support.md)

application [support](support.md) 是阿里云百炼平台面向开发者提供的应用层能力支撑体系，涵盖 Agent 构建、RAG 知识增强、插件集成、[流式输出](../concepts/streaming-output.md)等核心功能，并配套明确的售后支持范围与合规协议要求。开发者需结合服务协议、FAQ 和售后说明三类文档协同使用，确保功能调用合规、问题定位高效、技术支持边界清晰。

## 支持的模型/功能

- **Agent 能力**：支持六款官方插件（Python 代码解释器、计算器、图片生成、夸克搜索、生成二维码、GitHub 搜索），其中部分需申请开通；自定义插件能力已开放，但仅支持 `authorization` header 透传，不支持其他自定义 header [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。
- **RAG（知识检索增强）**：支持多知识库并行检索，按配置策略打分后选取 topN 结果；适用于问答系统、客户服务、教育、内容创作等场景 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。
- **流式与增量输出**：通过 `stream=True` 启用流式响应，`incremental_output=True` 实现真正增量式输出（非全量重发），适用于前端实时渲染场景。

> **注意**：文档 2 中第 4 条称 “Agent 和 Assistant API 的最大区别是用户可自行开发插件模型”，但未明确定义“插件模型”是否指自研模型接入；而文档 3 明确限定百炼售后支持范围仅限于百炼平台自身服务端（API/SDK/控制台），**不包含用户侧自研模型或第三方框架的部署与调优支持** [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)。实际开发中，自定义模型需自行保障兼容性与稳定性。

## 关键参数

| 参数名 | 类型 | 说明 |
|--------|------|------|
| `stream` | bool | 启用[流式输出](../concepts/streaming-output.md)（逐 token 返回） |
| `incremental_output` | bool | 启用增量式[流式输出](../concepts/streaming-output.md)（仅返回新增内容，避免重复） |
| `MD5`（上传接口） | string | 文件完整性校验，必填；上传 PDF 时后缀必须为小写 `pdf` [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) |

## 使用方式

- **插件调用**：自定义插件需按协议定义函数签名与参数描述，由大模型解析后自动构造调用请求；参数理解依赖 [prompt](prompt.md) 中的结构化描述。
- **RAG 配置**：在应用编辑页绑定知识库，设置检索权重、topK、重排序策略；测试时若结果不准，可通过界面反馈按钮提交问题，或复制 `RequestId` 提交工单。
- **文件管理**：单业务空间上限 10 万文档，超限时需提交工单申请扩容；结构化数据导入失败常因空行导致（含首行为空即判为空文件）。

## 限制和注意事项

- **协议约束**：所有应用须遵守 [阿里云百炼服务协议](../../raw/application-user-guide/application-support/application-related-agreements.md) 及 [开源模型协议条款说明](../../raw/application-user-guide/application-support/application-related-agreements.md)，上架应用市场或小程序前须完成[应用合规备案](../../model-user-guide/security-and-compliance/compliance-and-launch-filing-guide-for-ai-apps-powered-by-the-tongyi-model.md)。
- **售后边界**：百炼仅对自身服务端（API 可用性、SDK 报错、控制台异常、计费明细）提供 7×24 工单/电话支持；**不支持第三方工具（如 Cursor、OpenClaw）、本地网络环境（代理/防火墙）、业务代码逻辑、或非百炼托管的模型服务问题排查** [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)。
- **安全限制**：自定义插件调用禁止透传除 `Authorization` 外的任何 HTTP Header；知识库上传仅接受 `.pdf`（小写）、`.doc`、`.docx` 格式。

## 来源文档

- [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md)
- [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)
- [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)


