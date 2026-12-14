# agent development ai quan miao development document

AI 全妙（Quan Miao）是百炼平台提供的一套面向智能体开发的解决方案，旨在通过标准化的 API 接口和最佳实践指导开发者快速构建基于大模型的 Agent 应用。该文档体系涵盖了从基础 API 调用到复杂场景落地的完整开发链路，重点支持妙笔（Miaobi）与妙策（Miaoce）等核心组件的集成与应用。

### 核心功能与支持模块

根据 [开发文档](../../raw/_short/ai-quan-miao-development-document-47071b171a91b488.md) 的结构划分，AI 全妙主要包含以下三个关键部分：

1.  **API 参考**：提供详细的接口定义、请求参数及响应格式说明，是开发者进行底层集成的基础依据。
2.  **最佳实践**：针对“妙笔”和“妙策”等具体子产品，提供了典型场景下的代码示例和工作流配置建议，帮助开发者规避常见陷阱。
3.  **更多资源**：包含扩展功能、高级配置或相关生态工具的补充说明。

### 使用方式与关键参数

开发者在接入 AI 全妙时，应首先查阅 [API参考](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/ai-quan-miao-development-document.md/amb-api-reference.md) 以获取准确的 Endpoint 地址和鉴权方式。在实际业务逻辑中，需重点关注模型选择、温度系数（Temperature）、最大 Token 数等关键参数的配置，以确保生成内容的质量与成本平衡。

对于希望快速验证想法的团队，建议直接参考 [最佳实践](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/ai-quan-miao-development-document.md/miaobi-and-miaoce-best-practices.md) 中的案例。这些案例通常已经封装好了复杂的 Prompt 工程和上下文管理逻辑，开发者只需替换具体的业务数据即可运行。

### 限制与注意事项

> **注意**：原始文档仅列出了目录结构，未包含具体的技术参数值或版本兼容性矩阵。开发者在实施前务必访问链接中的最新在线文档，因为 API 字段和推荐参数可能会随模型迭代而频繁变更。此外，“更多”板块可能包含非标准接口的实验性功能，生产环境使用前需评估稳定性。

请确保您的应用符合百炼平台的安全合规要求，特别是在处理用户隐私数据时，需遵循 [更多](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/ai-quan-miao-development-document.md/quanmiao-more.md) 中提及的数据脱敏与权限管理规范。

## 来源文档

- [开发文档](../../raw/_short/ai-quan-miao-development-document-47071b171a91b488.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-quan-miao-development-document)


