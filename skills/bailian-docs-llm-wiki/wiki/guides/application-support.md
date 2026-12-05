# application support

百炼平台的应用支持体系涵盖常见问题解答、服务协议和售后服务三个维度。开发者在使用 Agent 应用、知识库（RAG）、自定义插件等功能时遇到的问题，可通过官方 FAQ、工单系统和 7×24 售后渠道获取帮助。本页汇总了关键技术要点和服务边界，便于快速定位问题。

## 支持的模型与功能

### 内置插件

平台当前提供六款官方插件：Python 代码解释器、计算器、图片生成、夸克搜索、生成二维码、GitHub 搜索。部分插件需申请通过后方可使用。详见 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。

### 自定义插件与函数

- 自定义 API 插件遵循协议传给大模型进行理解；函数调用时大模型会学习传入的参数信息并返回完整结果。
- 自定义插件服务本身暂不收费，但涉及 prompt 优化、应用调用及测试窗测试时会产生费用。
- **不支持自定义 header 透传**，仅支持 `authorization`。

### RAG 知识检索增强

- 多知识库检索为**并行**执行，根据各知识库配置分别检索后按得分选取 topN。
- 回复不准确时，可点击回复下方的问题反馈按钮提交，或复制 RequestId 通过阿里云工单反馈。

### 模型接口兼容性

不支持 Chat Completions API 的模型**无法直接接入**基于该接口的 Agent 工具。选择模型时需确认其支持 Chat Completions API。

## 关键参数

| 参数 | 说明 |
|------|------|
| `stream=True` | 启用流式输出 |
| `incremental_output=True` | 增量式流式输出（避免每次全量回复） |
| MD5（上传文件接口必填） | 用于验证上传文件的完整性 |

> **注意**：默认情况下应用回复为全量模式（每次包含前一次内容）。如需增量输出，必须同时设置 `stream=True` 和 `incremental_output=True`。

## 数据管理注意事项

- **文件格式**：仅支持 pdf/doc/docx，PDF 文件后缀必须为小写 `pdf`，否则报错码 `140010`。
- **文档数量上限**：每个业务空间最多 10 万个文档，超出需提交工单申请扩容。
- **结构化数据空行问题**：表格中出现空行后，后续数据将不被识别；首行为空行则视为空文件。导入前务必清理空行。

更多细节参见 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) 中的数据管理章节。

## 售后服务范围

根据 [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)，基础售后（7×24）覆盖：

- 模型服务与产品功能咨询
- API 及官方 SDK 故障诊断
- 控制台相关问题
- 账号、财务、计费咨询

**不在支持范围内的事项：**

- 第三方工具（如 Windsurf、Cline 等）的安装、部署、配置及运维
- 用户业务代码的编写与调试
- 用户本地环境（内网、代理、VPN、防火墙等）导致的连通性问题
- 第三方工具显示的 Token/费用统计与阿里云计费数据的差异解释

如需深度技术支持（业务代码指导、定制化集成方案），需联系商务经理沟通付费增值服务。

## 合规备案

产品接入通义千问大模型后上架应用市场或小程序平台，需完成两步：

1. 按照应用合规备案指引完成备案流程。
2. 通过「大模型百炼合作协议备案自助申请助手」申请通义千问系列模型的合作协议。

## 相关协议

使用前请阅读以下协议条款：

- 阿里云百炼服务协议
- 阿里云百炼体验功能特别说明
- 开源模型协议条款说明

完整列表见 [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md)。

## 来源文档

- [服务支持](../../raw/application-user-guide/application-support.md) · [官网](https://help.aliyun.com/zh/model-studio/application-support)
- [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/application-faq)
- [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/application-related-agreements)
- [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/application-after-sales-service-scope)


