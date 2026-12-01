# application [support](support.md)

阿里云百炼平台的应用支持体系面向开发者提供覆盖模型调用、Agent构建、知识库集成及售后响应的全链路技术保障。其核心聚焦于平台原生能力（如Assistant API、RAG、插件机制）的正确使用与问题排查，同时明确划定了阿里云责任边界——仅保障百炼服务端（API、控制台、计费系统等）的稳定性与可用性。第三方工具、用户本地环境或业务代码层的问题不在标准支持范围内，需按协议约定协同处理。

## 支持的模型/功能

- **Agent 与 Assistant API**：支持基于通义千问系列大模型构建智能体应用，提供六款官方插件（Python解释器、计算器、图片生成、夸克搜索、二维码生成、GitHub搜索），其中部分需申请开通；自定义插件能力已开放，但仅支持 `authorization` header 透传，其他自定义 header 不被接受 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。
- **知识检索增强（RAG）**：支持多知识库并行检索，按配置策略打分后选取 topN 结果；适用于问答、客服、教育、内容创作等场景，但模型回复不准确时需通过工单提交 `RequestId` 进行问题反馈 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。
- **流式与增量输出**：可通过 `stream=True` 启用流式响应，进一步设置 `incremental_output=True` 实现增量式[流式输出](../concepts/streaming-output.md)，避免全量重传。

## 关键参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `stream` | bool | 控制是否启用[流式输出](../concepts/streaming-output.md)（默认 `False`） |
| `incremental_output` | bool | 仅在 `stream=True` 时生效，启用后返回增量 token（默认 `False`） |
| `MD5` | string | 文件上传接口必填，用于校验文件完整性 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) |
| `authorization` | string | 唯一支持透传至自定义插件服务端的 HTTP Header，其余 header 将被过滤 |

> **注意**：文档 3 中“自定义插件能力暂时不收费”与文档 2 中“付费版售后增值服务（包括支持计划等）”存在适用范围混淆——前者指插件功能本身无额外调用费，后者指深度技术支持需单独订购；二者不矛盾，但需区分“功能使用费”与“人工服务费”。

## 使用方式

- **问题上报**：RAG 测试中模型回复不准确时，优先点击回复下方“问题反馈”按钮；若需技术介入，务必复制 `RequestId` 并通过[标准工单](https://workorder.console.aliyun.com)提交；
- **文件上传**：PDF 文件后缀必须为小写 `pdf`，否则触发错误码 `140010`；结构化数据导入前需清理空行，否则后续行将被忽略；
- **备案与合作**：接入通义千问模型上架小程序或应用市场，须完成[应用合规备案](../../model-user-guide/security-and-compliance/compliance-and-launch-filing-guide-for-ai-apps-powered-by-the-tongyi-model.md)并使用[合作协议备案自助申请助手](https://smartservice.console.aliyun.com/service/self-service-center/search?id=28023&mode=toolPage&trackFrom=topic-llm2&showDrawer=true)提交审核。

## 限制和注意事项

- **第三方工具支持边界**：阿里云仅对第三方工具接入百炼 API 提供方向性建议（如连通性测试、SDK 示例、调用明细核查），**不支持**其安装部署、配置升级、内部故障排查、本地网络/代理/防火墙问题诊断，亦不解释其与百炼计费数据的差异 [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)。
- **责任隔离声明**：第三方工具（如 Cursor、Windsurf 等）不构成阿里云代理或联合服务主体，其任何陈述、行为及运行问题均由用户及工具提供方自行负责；阿里云仅保障自身服务端（API、控制台、计量计费）的可用性与一致性 [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)。
- **法律协议约束**：所有使用均须遵守《[阿里云百炼服务协议](https://terms.alicdn.com/legal-agreement/terms/common_platform_service/20230728213935489/20230728213935489.html?spm=5176.28197581.0.0.16e829a4HTC9FE)》《[阿里云百炼体验功能特别说明](https://terms.alicdn.com/legal-agreement/terms/common_platform_service/20260716114753386/20260716114753386.html)》及[开源模型协议条款](https://help.aliyun.com/zh/model-studio/open-source-model-terms) [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md)。

## 来源文档

- [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md)
- [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)
- [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)


