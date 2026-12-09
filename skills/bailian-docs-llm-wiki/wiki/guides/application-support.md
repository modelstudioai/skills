# application support

百炼平台的应用支持体系涵盖常见问题解答、售后服务范围说明及相关协议三大板块。开发者在使用 Agent 应用、知识库（RAG）、自定义插件等功能时遇到的问题，可通过官方 FAQ、工单系统及售后渠道获取帮助。本文汇总了关键技术要点与支持边界，便于开发者快速定位问题与资源。

## 支持的插件与功能

百炼应用中心目前提供六款官方插件：Python 代码解释器、计算器、图片生成、夸克搜索、生成二维码、GitHub 搜索。部分插件需申请通过后方可使用。此外，开发者可配置自定义 API 插件，系统会将插件参数信息传递给大模型进行理解和调用。

> **注意**：自定义插件服务本身暂不收费，但配置智能体 API 时涉及的 [prompt](prompt.md) 优化、应用调用及测试窗测试会产生费用。详见 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。

### RAG 知识检索增强

RAG 适用于问答系统、对话系统、文本摘要、客户服务等多个场景。多知识库检索采用**并行**方式，根据各知识库的用户配置分别检索，再按得分选取 TopN 结果。若测试中出现回复不准确的情况，可通过回复下方的反馈按钮提交问题，或复制 RequestId 通过阿里云工单反馈。

## 关键参数与使用方式

### 流式增量输出

默认情况下应用每次返回全量内容。如需增量式流式输出，需同时设置两个参数：

```python
stream = True              # 启用流式输出
incremental_output = True  # 增量式流式输出
```

### 自定义插件 Header 透传

调用自定义插件时，**不支持自定义 header 透传**，仅支持 `authorization` 字段。如果业务场景依赖其他 header 传递，需在架构层面做适配。

### Chat Completions API 兼容性

基于 Chat Completions API 的 Agent 工具要求所接入的模型必须支持该接口，不支持该接口的模型无法直接接入。

### 数据上传注意事项

- 上传 PDF 文件时，后缀必须为小写 `pdf`，否则触发错误码 `140010`。
- 每个业务空间最多上传 10 万个文档，超出需提交工单申请扩容。
- 上传接口的 MD5 参数用于校验文件完整性。
- 结构化数据导入时，空行会导致后续数据不被识别；首行为空则视为空文件。

更多技术细节参见 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)。

## 售后服务范围与限制

根据 [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)，基础售后提供 7×24 电话咨询（95187/400）、智能在线和标准工单支持，覆盖以下范围：

| 支持范围内 | 不在支持范围内 |
|---|---|
| 百炼模型服务功能与架构咨询 | 第三方工具（Windsurf、Cline 等）的安装部署与配置 |
| API 及官方 SDK 故障诊断 | 用户业务代码的编写与调试 |
| 控制台相关问题 | 用户本地环境（内网/代理/VPN/防火墙）导致的连通性问题 |
| 账号、财务、计费咨询 | 第三方工具内部 Token 统计与百炼计费数据的差异解释 |

对于第三方工具集成场景，阿里云仅提供方向性建议（如确认 API 可用状态、提供调用示例、协助核查计费记录、基本连通性测试建议），不承担第三方工具的运维责任。如需深度技术支持（业务代码指导、定制化集成方案），需联系商务经理沟通付费服务。

## 合规备案与协议

产品接入通义千问大模型后上架应用市场或小程序平台，需完成合规备案并申请合作协议。可通过百炼合作协议备案自助申请助手提交申请。

相关协议包括：
- 阿里云百炼服务协议
- 阿里云百炼体验功能特别说明
- 开源模型协议条款说明

完整协议列表见 [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md)。

## 来源文档

- [服务支持](../../raw/application-user-guide/application-support.md) · [官网](https://help.aliyun.com/zh/model-studio/application-support)
- [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/application-faq)
- [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/application-after-sales-service-scope)
- [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/application-related-agreements)


