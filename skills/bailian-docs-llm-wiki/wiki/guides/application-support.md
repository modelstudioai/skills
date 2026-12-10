# application support

本页汇总百炼应用（Agent / 智能体、知识库 RAG）相关的服务支持信息，包括官方插件与接口能力、常见调用参数、数据管理约束，以及售后支持的边界。内容整理自 [服务支持](../../raw/application-user-guide/application-support.md) 目录下的常见问题、相关协议与售后范围说明三类文档，面向已完成应用搭建、进入联调与上线阶段的开发者。

## 支持的能力与功能

### 官方插件

系统内置六款插件：Python 代码解释器、计算器、图片生成、夸克搜索、生成二维码、GitHub 搜索。其中部分插件需提交申请并通过审核后才能使用。

> **注意**：插件清单来自 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) 的文档快照，实际可用插件以控制台插件市场为准。

### 自定义插件与函数

- 自定义 API 插件的参数会按协议传给大模型，由模型理解并决定调用；函数调用时模型会学习传入的参数信息并返回完整结果。
- 自定义插件服务本身暂不收费，但配置智能体 API 过程中涉及的 **[prompt](prompt.md) 优化、应用调用、测试窗测试**会产生模型调用费用。
- 调用自定义插件时**不支持透传自定义 header，仅支持 `authorization`**。

### Agent 与 Assistant API

Agent 侧可自行调整插件模型、基于上下文理解进行开发；Assistant API 提供更封装的类与调优能力。二者定位不同，按集成方式选择。

### 知识库 RAG

- 多知识库检索为**并行**执行，按各知识库的用户配置分别检索，再按得分统一选取 topN。
- 典型场景：问答/对话系统、文本摘要、知识图谱构建与推理、教育培训、客服、内容创作、智能搜索与推荐。

## 关键参数

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `stream=True` | 应用/模型调用 | 开启流式输出 |
| `incremental_output=True` | 应用/模型调用 | 增量式流式输出；不设置时每次返回的是在前一次基础上的全量内容 |
| `MD5` | 上传文件接口（必填） | 校验上传文件的完整性 |
| `authorization` | 自定义插件请求 header | 唯一支持透传的 header 字段 |

Markdown 渲染：模型输出中的 `**xxx**` 是 Markdown 加粗标记，需在前端解析 Markdown 后渲染，平台不做自动转换。

## 使用方式

### 问题反馈与工单

1. RAG 测试中回复不准确时，点击回复下方的**问题反馈**按钮，勾选问题类型并提交。
2. 或**复制 RequestId**，通过阿里云工单提交，便于定位单次调用链路。

### 数据导入排查

- 报错 `上传文件仅支持 pdf/doc/docx 文件，错误码：140010`：若文件确为 PDF，检查后缀是否为**小写 `pdf`**。
- 结构化数据导入条数少于源文件：检查表格中是否存在**空行**，空行之后的数据不会被识别；首行为空行会被判定为空文件。

### 上线备案与协议

- 应用/小程序上架前，参考「应用合规备案」文档完成备案。
- 通过「大模型百炼合作协议备案自助申请助手」申请通义千问系列模型合作协议，提交后在审核列表查看进度。
- 适用协议见 [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md)：阿里云百炼服务协议、阿里云百炼体验功能特别说明、开源模型协议条款说明。

## 限制与注意事项

### 配额与接口约束

- 每个业务空间最多上传 **10 万个文档**，超出需提交阿里云工单申请扩容。
- **不支持 Chat Completions API 的模型，不能直接接入基于该接口的 Agent 工具**；工具通过 Chat Completions API 调用模型时，模型必须支持该接口。

### 售后支持范围

依据 [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)，在服务期限内提供 7×24 电话（95187 / 400）、智能在线与标准工单支持，覆盖：

- 模型服务与产品功能、架构咨询；使用与配置最佳实践；
- 百炼 API 与官方 SDK 的故障诊断；控制台相关问题；
- 阿里云账号、财务、合同与计费咨询。

**不在支持范围内**（第三方工具如 Grok Build、Windsurf、Cline、OpenClaw 等）：

- 第三方工具的安装、部署、配置、升级、补丁与日常运维；
- 第三方工具的功能、交互逻辑与内部实现排查；
- 用户业务代码的编写、调试与实现；
- 用户本地环境（内网、代理、VPN、防火墙、操作系统）导致的连通性/兼容性问题；
- 第三方工具显示的 Token 数、费用预估与阿里云计费数据的差异解释；
- 其他云厂商或社区产品的配置运维、基于百炼原生能力之上的第三方自建业务支持。

对接第三方工具时，官方可提供的**方向性建议**限于：确认 API 与服务端可用状态、提供官方调用示例与 SDK 说明、协助核查服务端调用明细与计费记录、基本连通性测试建议（如 curl 测试服务地址可达性）。

> **注意**：第三方工具不构成阿里云的代理或联合服务主体。问题若经排查确认来源于非阿里云侧（用户系统、外部服务、网络、账号权限、非标集成等），官方仅提供方向性建议并引导联系对应服务方。深度技术支持（业务代码指导、定制化集成）需通过商务经理订购付费增值服务或支持计划。

## 来源文档

- [服务支持](../../raw/application-user-guide/application-support.md) · [官网](https://help.aliyun.com/zh/model-studio/application-support)
- [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/application-faq)
- [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/application-related-agreements)
- [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/application-after-sales-service-scope)


