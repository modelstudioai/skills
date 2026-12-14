# application support

阿里云百炼平台为应用开发者提供全方位的技术支持，涵盖常见问题解答、服务条款协议及详细的售后服务范围界定。本文档旨在帮助开发者快速定位应用开发中的技术瓶颈，明确官方支持的边界与责任划分，确保业务平稳运行。

## 核心功能与常见问题

在应用开发与调试过程中，开发者常涉及插件使用、RAG 检索优化及 API 调用等场景。根据 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md)，目前系统官方提供 Python 代码解释器、计算器、图片生成等六款基础插件，部分高级插件需申请开通。对于自定义插件或函数，Assistant API 能够遵循协议理解参数并返回结果，但需注意不支持通过模型透传自定义 Header（仅支持 `authorization`）。

针对 RAG 检索增强应用，若出现回复不准确的情况，建议通过前端反馈按钮提交问题或复制 RequestId 提交工单。此外，若需实现增量式[流式输出](../concepts/streaming-output.md)，需在调用时设置 `stream=True` 和 `incremental_output=True`。关于数据管理，上传文件时请确保后缀格式正确（如小写 pdf），且结构化数据导入时需避免空行导致的数据截断。

## 关键限制与注意事项

> **注意**：并非所有模型都支持基于 Chat Completions API 的 Agent 工具接入。如果目标模型不支持该接口，则无法直接接入相关工具，请在选型阶段确认模型兼容性。

在应用上架合规方面，若产品接入了通义千问大模型并计划上架至应用市场或小程序平台，必须完成备案流程。具体操作请参考 [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) 中指引的“应用合规备案”文档，并通过自助申请助手获取合作协议。同时，每个业务空间默认最多上传 10 万个文档，超出限额需提交工单申请扩容。

## 售后服务与支持范围

阿里云百炼提供 7×24 小时的电话、在线及工单支持，服务范围包括模型服务咨询、API/SDK 故障诊断、控制台问题及账号财务咨询等。详细的服务权益标准可查阅 [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md)。

需要特别明确的是，售后支持主要针对阿里云百炼平台自身的服务端架构、API 接口及计量计费系统。对于第三方工具（如 Grok Build、Windsurf 等）的安装配置、内部逻辑排查、用户本地环境导致的连通性问题以及业务代码编写，阿里云仅提供方向性建议，不承担专业运维责任。若问题根源在于非阿里云侧，官方将协助初步排查并引导联系相应服务主体。

## 法律与协议

在使用百炼平台前，请务必阅读并同意相关法律条款。主要协议包括《阿里云百炼服务协议》、《阿里云百炼体验功能特别说明》以及《开源模型协议条款说明》，具体内容可在 [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md) 页面查阅。

## 来源文档

- [Agent 应用与知识库常见问题](../../raw/application-user-guide/application-support/application-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/application-faq)
- [服务支持](../../raw/application-user-guide/application-support.md) · [官网](https://help.aliyun.com/zh/model-studio/application-support)
- [相关协议](../../raw/application-user-guide/application-support/application-related-agreements.md) · [官网](https://help.aliyun.com/zh/model-studio/application-related-agreements)
- [阿里云百炼平台售后服务范围说明](../../raw/application-user-guide/application-support/application-after-sales-service-scope.md) · [官网](https://help.aliyun.com/zh/model-studio/application-after-sales-service-scope)


