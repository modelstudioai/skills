# application support

百炼平台的应用支持体系涵盖常见问题解答、服务协议和售后技术支持三个方面。开发者在使用 Agent 应用、知识库（RAG）、插件及数据管理等功能时，可通过本文快速定位常见问题的解决方案，并了解平台的服务边界与支持范围。

## 支持的插件与功能

百炼应用中心目前提供六款官方插件：Python 代码解释器、计算器、图片生成、夸克搜索、生成二维码、GitHub 搜索。部分插件需申请通过后方可使用。自定义插件服务本身暂不收费，但涉及 prompt 优化、应用调用及测试窗测试时会产生费用。

关于 RAG（知识检索增强），多知识库检索采用**并行**方式，根据各知识库的用户配置分别检索后按得分选取 topN。详见 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。

> **注意**：不支持 Chat Completions API 的模型无法直接接入基于该接口的 Agent 工具，选型时需确认模型兼容性。

## 关键参数与使用方式

### 流式增量输出

默认情况下应用回复为全量输出。如需增量式流式输出，设置以下参数：

```python
stream = True              # 启用流式输出
incremental_output = True  # 增量式流式输出
```

### 自定义插件 Header 透传

调用自定义插件时，**不支持自定义 header 透传**，仅支持 `authorization`。如有鉴权需求，请通过 authorization header 传递。

### Markdown 渲染

模型输出中的 `**text**` 为 Markdown 加粗语法，需在前端解析 Markdown 并做对应渲染，平台不会自动转换为富文本。

## 数据管理限制

| 约束项 | 说明 |
|--------|------|
| 文件格式 | 仅支持 pdf/doc/docx，PDF 后缀必须小写 |
| 文档数量上限 | 每个业务空间最多 10 万个文档，超出需提交工单申请扩容 |
| MD5 校验 | 上传接口必填，用于验证文件完整性 |
| 结构化数据空行 | 遇到空行后停止识别后续数据；首行为空则视为空文件 |

更多细节参见 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) 中的数据管理章节。

## 售后服务范围

根据 [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)，基础售后提供 7×24 电话（95187/400）、智能在线和标准工单支持，覆盖：

- 模型服务功能与架构咨询
- API 及官方 SDK 故障诊断
- 控制台相关问题
- 账号、财务与计费问题

**不在支持范围内的场景：**

- 第三方工具（如 Windsurf、Cline 等）的安装、部署、配置与运维
- 用户业务代码的编写与调试
- 用户本地环境（内网、代理、VPN、防火墙等）导致的连通性问题
- 第三方工具内部 Token 统计与阿里云计费数据的差异解释

> **注意**：第三方工具不构成阿里云的代理或联合服务主体，其运行维护由用户及工具提供方负责。平台仅对百炼服务端（API 接口、计量计费、控制台功能）承担运维责任。

## 协议与合规

使用百炼服务需遵守相关协议，包括阿里云百炼服务协议、体验功能特别说明及开源模型协议条款。完整列表见 [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md)。

若产品需上架应用市场或小程序平台，须完成应用合规备案并通过自助申请助手获取通义千问系列模型的合作协议。

## 来源文档

- [服务支持](../../raw/application-user-guide/application-support.md) · [官网](https://help.aliyun.com/zh/model-studio/application-support)
- [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/application-faq)
- [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/application-related-agreements)
- [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/application-after-sales-service-scope)


