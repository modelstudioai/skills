# application support

阿里云百炼平台为应用开发者提供全面的技术支持体系，涵盖常见问题解答、服务协议规范及售后服务范围界定。本文档旨在帮助开发者快速定位应用开发中的技术疑问，明确平台能力边界，并了解在遇到复杂集成或第三方工具问题时的支持策略与责任划分。

## 核心功能与常见问题

在应用中心与知识库的使用过程中，开发者常涉及插件调用、RAG 检索优化及流式输出配置等场景。根据 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) 的说明：

*   **插件支持**：目前官方提供 Python 代码解释器、计算器、图片生成、夸克搜索、生成二维码及 GitHub 搜索六款插件。部分高级插件需申请开通。自定义插件服务暂不收费，但涉及 Prompt 优化及应用测试窗调用时会产生费用。
*   **RAG 检索机制**：知识检索增强（RAG）采用并行检索模式，系统根据各知识库配置进行检索后，依据得分选取 Top N 结果。若出现回复不准确，可通过前端反馈按钮提交问题，或复制 RequestId 通过工单寻求技术支持。
*   **流式输出配置**：若需实现增量式流式输出，需在调用参数中设置 `stream=True` 和 `incremental_output=True`。默认情况下，模型可能返回全量回复。
*   **Markdown 渲染**：AI 输出的 `**text**` 格式为 Markdown 加粗标识，需在前端解析 MD 语法以实现正确显示。
*   **接口兼容性限制**：基于 Chat Completions API 的 Agent 工具仅支持兼容该接口的模型。此外，调用自定义插件时不支持透传自定义 Header，仅支持 `authorization` 字段。

> **注意**：关于 Assistant API 与 Agent 的区别，文档指出 Assistant API 提供更多类库以便调优，而 Agent 允许用户自行开发插件模型及上下文理解逻辑。开发者应根据业务复杂度选择合适的应用形态。

## 数据管理与上传规范

在数据管理环节，文件上传与结构化数据处理存在特定约束，详见 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)：

*   **文件格式要求**：上传 PDF 文件时，后缀必须为小写 `pdf`，否则可能报错“上传文件仅支持 pdf/doc/docx 文件”（错误码 140010）。
*   **容量限制**：每个业务空间最多支持上传 10 万个文档。若超出限制，需提交阿里云工单申请扩容。
*   **完整性校验**：上传接口必填的 MD5 参数用于验证文件完整性。
*   **空行处理**：导入结构化数据时，若表格中存在空行，后续数据将不被识别；若首行为空，则视为空文件。请确保数据清洗后再上传。

## 合规备案与服务协议

接入通义千问大模型的应用若需上架至应用市场或小程序平台，必须完成合规备案。具体流程请参考 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) 中的指引，并通过自助申请助手获取合作协议。

此外，使用百炼平台需遵守相关协议，包括《阿里云百炼服务协议》、《阿里云百炼体验功能特别说明》及《开源模型协议条款说明》，详情可见 [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md)。

## 售后服务范围与支持边界

阿里云百炼提供 7×24 小时的基础售后支持，包括电话咨询、智能在线及标准工单。支持范围主要覆盖模型服务咨询、API/SDK 故障诊断、控制台问题及账号财务咨询。对于付费增值服务（如支持计划），需单独订购生效。

针对涉及第三方工具（如 Grok Build, Windsurf, Cline 等）的集成场景，[阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md) 明确了支持边界：

*   **支持内容**：确认 API 可用性、提供官方 SDK 示例、核查服务端调用明细及基本连通性测试建议。
*   **不支持内容**：第三方工具的安装部署、内部逻辑排查、用户业务代码调试、本地环境（内网/代理/防火墙）导致的连通性问题，以及第三方工具显示的 Token/费用与阿里云计费数据的差异解释。
*   **责任划分**：阿里云仅负责百炼平台自身的运营维护。第三方工具的运行维护由用户及工具提供方负责。若问题源于非阿里云侧，阿里云仅提供方向性建议并引导联系相应服务主体。

## 来源文档

- [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/application-faq)
- [服务支持](../../raw/application-user-guide/application-support.md) · [官网](https://help.aliyun.com/zh/model-studio/application-support)
- [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/application-related-agreements)
- [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/application-after-sales-service-scope)


