# application [support](support.md)

本页汇总阿里云百炼应用开发过程中的支持资源，包括常见问题解答、服务协议和售后服务范围。开发者可在此快速定位应用中心、数据管理、合规备案等方面的已知问题与解决方案，并了解平台提供的技术支持边界。

## 支持的插件与功能

百炼应用中心目前提供六款官方插件：Python 代码解释器、计算器、图片生成、夸克搜索、生成二维码、GitHub 搜索。部分插件需申请通过后方可使用。自定义插件服务本身暂不收费，但涉及 prompt 优化、应用调用及测试窗测试时会产生费用。

关于 Agent 与 Assistant API 的区别：Agent 侧重插件模型调整和上下文理解，用户可自行开发；Assistant API 提供各类封装，方便调优。自定义 API 插件遵循协议传给大模型进行理解，函数参数由大模型学习后返回完整结果。

更多细节参见 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。

## 关键参数与配置

### [流式输出](../concepts/streaming-output.md)

应用回复默认为全量模式。如需增量式[流式输出](../concepts/streaming-output.md)，设置以下参数：

```python
stream = True              # 启用流式输出
incremental_output = True  # 增量式流式输出
```

### RAG 检索行为

多知识库检索采用**并行**方式，根据每个知识库的用户配置分别检索，再按得分选取 topN 结果。若 RAG 应用测试中出现回复不准确的情况，可通过回复下方的问题反馈按钮提交，或复制 RequestId 通过阿里云工单反馈。

### 自定义插件 Header 透传

调用自定义插件时**不支持自定义 header**，仅支持 `authorization`。即使前端显示已透传 header，服务端实际不会接收非 authorization 的自定义头。

### Markdown 渲染

模型输出中的 `**xxxxx**` 为 Markdown 加粗标识，需在前端渲染时解析 Markdown 语法并做对应展示。

## 数据管理注意事项

| 场景 | 说明 |
|------|------|
| 文件上传格式 | 仅支持 pdf/doc/docx，PDF 文件后缀必须为小写 `pdf`（错误码 140010） |
| 文档数量上限 | 每个业务空间最多 10 万个文档，超出需提交工单申请扩容 |
| MD5 参数 | 上传接口必填，用于验证文件完整性 |
| 结构化数据导入丢失 | 表格中存在空行时，空行之后的数据不会被识别；首行为空则视为空文件 |

详细问答参见 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) 的数据管理章节。

## 合规备案

产品接入通义千问大模型后上架应用市场或小程序平台，需完成以下步骤：

1. 参考应用合规备案指南进行备案。
2. 通过「大模型百炼合作协议备案自助申请助手」申请通义千问系列模型的合作协议，提交后可在审核列表查看进度。

## 相关协议

使用前请阅读以下协议条款：

- **阿里云百炼服务协议** — 平台基础服务条款
- **阿里云百炼体验功能特别说明** — 体验/公测功能的额外约定
- **开源模型协议条款说明** — 开源模型的许可与使用限制

完整链接见 [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md)。

## 售后服务范围

### 基础支持（7×24）

在服务期限内，通过官网、电话（95187/400）、智能在线和标准工单提供支持，覆盖：

- 模型服务与产品功能、架构咨询
- 使用与配置最佳实践
- API 及官方 SDK 故障诊断
- 控制台相关问题
- 账号、财务、合同及计费咨询

### 第三方工具对接的支持边界

> **注意**：平台对第三方工具（如 Grok Build、Windsurf、Cline、OpenClaw 等）仅提供方向性建议，不承担其运维责任。

**支持范围内：**
- 确认百炼 API 接口及服务端可用状态
- 官方 API 调用示例及 SDK 使用说明
- 核查服务端调用明细和计费记录
- 基本连通性测试建议（如 curl 测试）

**不在支持范围内：**
- 第三方工具的安装、部署、配置、升级及日常使用指导
- 用户业务代码的编写、调试与实现
- 用户本地环境（内网、代理、VPN、防火墙等）导致的问题排查
- 第三方工具内部 Token 统计与阿里云计费数据的差异解释
- 基于百炼原生能力之上的第三方自建业务支持

如需更深度的技术支持（业务代码编写指导、定制化集成方案等），建议联系阿里云商务经理沟通定制化服务方案。付费售后增值服务（支持计划等）需在阿里云官网订购后生效。

完整说明参见 [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)。

## 来源文档

- [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)
- [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md)
- [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)


