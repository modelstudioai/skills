# application [support](support.md)

application [support](support.md) 是阿里云百炼平台面向开发者提供的应用层能力支撑体系，涵盖 Agent 构建、RAG 知识增强、插件集成、[流式输出](../concepts/streaming.md)控制等核心功能，并配套明确的售后支持边界与合规协议要求。开发者需结合服务协议约束、技术参数配置及平台限制开展集成开发。相关能力均以 API/SDK 形式提供，不包含前端渲染或业务逻辑实现。

## 支持的模型/功能

- **Agent 能力**：支持基于 Assistant API 构建智能体，内置六款官方插件（Python 代码解释器、计算器、图片生成、夸克搜索、生成二维码、GitHub 搜索），其中部分需申请开通；自定义插件能力已开放，但仅支持 `authorization` header 透传，[不支持其他自定义 header](../../raw/application-user-guide/application-support/application-faq.md)。
- **RAG 知识检索增强**：支持多知识库并行检索，按配置策略打分后取 topN 结果融合生成；适用于问答系统、客户服务、教育培训等场景，详见 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。
- **协议与合规**：所有应用需遵守 [阿里云百炼服务协议](../../raw/application-user-guide/application-support/application-related-agreements.md) 及 [开源模型协议条款说明](../../raw/application-user-guide/application-support/application-related-agreements.md)，上架小程序或应用市场前须完成备案与合作协议申请。

> **注意**：文档 2 中“Agent 和 Assistant API 的最大区别”描述为“调整插件模型、基于上下文的理解，用户可以自己去开发”，该表述模糊且易引发歧义；实际差异在于 Assistant API 提供标准化类封装（如 `Assistant`, `Thread`, `Message`）与生命周期管理，而 Agent 更强调可编程编排能力。建议以 [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md) 中对 API/SDK 的支持范围为准，避免将平台能力与用户侧开发责任混淆。

## 关键参数

- `stream=True`：启用[流式输出](../concepts/streaming.md)（逐 token 返回）；
- `incremental_output=True`：启用增量式[流式输出](../concepts/streaming.md)（仅返回新增内容，非全量重发）；
- 文件上传必填 `MD5`：用于校验文件完整性，见 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)；
- RAG 检索结果数由 `top_k` 控制，默认值依知识库配置而定，非全局固定。

## 使用方式

- 插件调用：通过 `tools` 字段声明插件能力，模型自动选择并构造参数；自定义插件需提供 OpenAPI Spec（v3.0+）并完成鉴权配置；
- RAG 应用：在控制台创建知识库 → 上传 PDF/DOC/DOCX（注意后缀必须小写 `.pdf`）→ 绑定至应用 → 在推理请求中启用 `retrieval`；
- 错误排查：RAG 回复不准确时，可通过回复下方“问题反馈”按钮提交，或复制 `RequestId` 提交工单；
- 增量渲染：前端需解析模型输出中的 Markdown 语法（如 `**text**` → `<strong>text</strong>`），[AI 输出后包含\*\*xxxxx\*\*，如何给他变成加粗显示？](../../raw/application-user-guide/application-support/application-faq.md) 已明确说明。

## 限制和注意事项

- **文件限制**：单业务空间最多上传 10 万个文档；PDF 文件后缀必须为小写 `pdf`，否则报错 `140010`；
- **结构化数据导入**：表格中存在空行将导致后续数据被截断，首行为空则视为无效文件；
- **第三方集成边界**：阿里云百炼仅保障自身服务端可用性、API 接口规范与计费准确性；不支持第三方工具（如 Cursor、Windsurf）的安装部署、本地环境（代理/防火墙/VPN）、业务代码调试等，详见 [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)；
- **Header 限制**：调用自定义插件时，仅允许透传 `Authorization`，其他 header 将被丢弃；
- **收费提示**：自定义插件本身免费，但使用 [prompt](prompt.md) 优化、应用调用测试窗等功能将产生费用。

## 来源文档

- [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md)
- [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)
- [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)


