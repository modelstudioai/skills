# application support

本页汇总阿里云百炼「应用支持」相关内容，覆盖 Agent 应用与知识库的常见问题、平台售后服务边界以及需遵守的服务协议。内容面向开发者，用于快速定位功能限制、关键参数配置和获取支持的正规渠道。入口索引见 [服务支持](../../raw/application-user-guide/application-support.md)。

## 支持的功能与能力

| 能力 | 说明 |
| --- | --- |
| 官方插件 | Python 代码解释器、计算器、图片生成、夸克搜索、生成二维码、GitHub 搜索；部分插件需申请通过后方可使用 |
| 自定义插件 / 函数 | 自定义 API 插件按协议传给大模型理解；函数调用时模型学习传入参数信息并返回完整结果 |
| 知识检索增强（RAG） | 多知识库**并行**检索，各自按用户配置执行，再按得分统一选取 topN |
| 数据管理 | 文档上传（pdf/doc/docx）、结构化数据导入，上传接口需传 MD5 校验完整性 |
| Agent vs Assistant API | Agent 侧重插件模型调整与上下文理解、由用户自行开发；Assistant API 提供封装类，便于调优 |

详细问答见 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。

> **注意**：FAQ 中「六款官方插件」为文档撰写时的快照，插件清单与申请策略可能随版本变化，实际以控制台插件中心为准。

## 关键参数

- **流式与增量输出**：默认流式输出为全量累积返回，若需增量返回需同时设置：
  ```python
  stream=True,              # 开启流式输出
  incremental_output=True   # 增量式流式输出
  ```
- **自定义插件 Header**：不支持自定义 header 透传，**仅支持 `authorization`**。若服务端未收到自定义 header，属预期行为。
- **上传接口 `MD5`**：必填，用于校验上传文件完整性。
- **文件后缀**：PDF 文件后缀必须为小写 `pdf`，否则报错 `140010`（上传文件仅支持 pdf/doc/docx）。
- **模型接口兼容性**：基于 Chat Completions API 的 Agent 工具，要求所接入模型本身支持该接口，不支持的模型无法直接接入。

## 使用方式

### 输出渲染
模型返回的 `**xxx**` 是 Markdown 加粗标记，需在前端解析 Markdown 后渲染，平台不做自动转换。

### 问题反馈与工单
1. RAG 回复不准确：点击回复下方的「问题反馈」按钮，勾选问题类型提交。
2. 需人工排查：**复制 RequestId**，通过阿里云工单提交。
3. 配额扩容（如单业务空间 10 万文档上限）：提交阿里云工单申请。

### 应用/小程序上架备案
1. 按「应用合规备案」流程完成备案。
2. 通过「大模型百炼合作协议备案自助申请助手」申请通义千问系列模型合作协议，并在审核列表查看进度。

### 获取售后支持
基础售后为 7×24 电话（95187/400）、智能在线与标准工单，覆盖产品功能与架构咨询、最佳实践、API 与官方 SDK 故障诊断、控制台问题、账号与计费合同咨询。更深度的支持（业务代码指导、定制化集成）需订购付费支持计划或联系商务经理。范围界定见 [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)。

## 限制与注意事项

**数据导入**
- 结构化数据表格中出现空行时，空行之后的数据不再识别；首行为空行会被判定为空文件（典型现象：100 条数据仅导入 20 条）。
- 单业务空间文档上限 10 万，超出需工单申请扩容。

**计费**
- 自定义插件服务本身暂不收费，但配置智能体 API 过程中涉及的 prompt 优化、应用调用、测试窗测试均会产生费用。

> **注意**：「自定义插件不收费」仅指插件服务本身，不等于整条链路免费；估算成本时须计入模型调用与 prompt 优化开销。

**第三方工具的支持边界**
- 可提供：确认百炼 API 与服务端可用状态、官方调用示例与 SDK 说明、核查服务端调用明细与计费记录、基本连通性测试建议（如 curl）。
- 不提供：第三方工具（Grok Build、Windsurf、Cline、OpenClaw 等）的安装/部署/配置/升级与运维、其内部实现排查、用户业务代码编写调试、本地网络与代理/VPN/防火墙问题排查、第三方工具 Token 统计与百炼计费差异的解释、其他云厂商或社区产品的配置运维。
- 第三方工具不构成阿里云的代理或联合服务主体，其陈述与行为由工具提供方负责。

**协议合规**
使用前需确认 [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md) 中的《阿里云百炼服务协议》《阿里云百炼体验功能特别说明》《开源模型协议条款说明》，其中体验功能与开源模型的条款可能与商用模型不同。

> **注意**：FAQ 页面末尾也内嵌了《阿里云百炼服务协议》链接，与「相关协议」页面存在重复维护；以「相关协议」页面列出的版本为准。

## 来源文档

- [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/application-faq)
- [服务支持](../../raw/application-user-guide/application-support.md) · [官网](https://help.aliyun.com/zh/model-studio/application-support)
- [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/application-after-sales-service-scope)
- [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/application-related-agreements)


