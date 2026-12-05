# application support

百炼平台的应用支持体系涵盖常见问题解答、服务协议和售后技术支持三个维度。开发者在使用 Agent 应用、知识库（RAG）、自定义插件等功能时遇到的问题，可通过官方 FAQ、工单系统和 7×24 售后渠道获取帮助。本页汇总了关键技术限制、常见问题的解决方案以及售后服务的边界说明。

## 支持的插件与功能

百炼应用中心目前提供六款官方插件：Python 代码解释器、计算器、图片生成、夸克搜索、生成二维码、GitHub 搜索。部分插件需申请通过后方可使用。自定义插件服务本身暂不收费，但涉及 prompt 优化、应用调用及测试窗测试时会产生费用。详见 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。

**关键能力说明：**

- **自定义 API 插件**：遵循协议传给大模型进行理解；函数参数由大模型学习后返回完整结果。
- **RAG 检索增强**：多知识库并行检索，按得分选取 topN 结果。适用于问答系统、对话系统、文本摘要、客户服务等场景。
- **流式增量输出**：设置 `stream=True` 和 `incremental_output=True` 实现增量式流式回复，避免每次全量返回。

## 关键参数与接口限制

| 项目 | 说明 |
|------|------|
| 自定义插件 Header 透传 | 不支持自定义 header，仅支持 `authorization` |
| Chat Completions API 兼容性 | 不支持该接口的模型无法接入基于此接口的 Agent 工具 |
| 文件上传格式 | 仅支持 pdf/doc/docx，PDF 后缀必须为小写 `pdf`（错误码 140010） |
| 业务空间文档上限 | 每个业务空间最多 10 万个文档，超出需提交工单申请扩容 |
| 上传文件 MD5 参数 | 必填，用于验证文件完整性 |
| 结构化数据导入 | 表格中存在空行时，空行之后的数据不会被识别；首行为空则视为空文件 |

> **注意**：[Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) 中关于 Agent 与 Assistant API 区别的描述较为模糊（"调整插件模型、基于上下文的理解"），实际开发中建议以最新 API 文档为准，Assistant API 提供更丰富的类封装便于调优，而 Agent 侧重用户自主开发灵活性。

## 售后服务范围

根据 [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)，基础售后支持包括：

**覆盖范围（7×24）：**
- 百炼模型服务与产品功能、架构咨询
- API 及官方 SDK 故障诊断
- 管理控制台相关问题
- 账号、财务、合同及计费问题

**第三方工具对接的支持边界：**

| 提供方向性建议 | 不在支持范围内 |
|---------------|---------------|
| 确认百炼 API 接口可用状态 | 第三方工具（Windsurf、Cline 等）的安装部署配置 |
| 官方 API 调用示例及 SDK 说明 | 用户业务代码编写与调试 |
| 核查服务端调用明细和计费记录 | 用户本地环境（内网/代理/VPN/防火墙）问题排查 |
| 基本连通性测试建议（curl 等） | 第三方工具内部 Token 统计与百炼计费差异解释 |

如需深度技术支持（业务代码指导、定制化集成方案），需联系商务经理沟通付费增值服务。

## 应用合规备案

产品接入通义千问大模型后上架应用市场或小程序平台，需完成两步：
1. 按照应用合规备案指南进行备案
2. 通过「大模型百炼合作协议备案自助申请助手」申请通义千问系列模型合作协议

## 相关协议

使用前请查阅 [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md) 页面，包含：
- 阿里云百炼服务协议
- 阿里云百炼体验功能特别说明
- 开源模型协议条款说明

## 问题反馈方式

当 RAG 应用回复不准确时，可通过以下方式反馈：
1. 点击模型回复下方的问题反馈按钮，勾选问题类型并提交
2. 复制 RequestId，通过阿里云工单提交

## 来源文档

- [服务支持](../../raw/application-user-guide/application-support.md) · [官网](https://help.aliyun.com/zh/model-studio/application-support)
- [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/application-faq)
- [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/application-related-agreements)
- [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/application-after-sales-service-scope)


