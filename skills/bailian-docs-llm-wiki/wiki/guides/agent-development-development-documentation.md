# agent development development documentation

本文档旨在为开发者提供百炼平台 Agent 开发的核心指引，涵盖从最佳实践到 API 调用的完整技术路径。通过参考官方提供的结构化文档资源，开发者可以快速掌握轻量级应用系列的构建规范与接口细节。

### 核心内容概览

在百炼平台的 Agent 开发体系中，主要包含两类关键的技术支持模块：

1.  **最佳实践 (Best Practices)**
    该部分详细阐述了如何高效构建和优化 Agent 应用。它提供了经过验证的开发模式、架构建议以及常见问题的解决方案，帮助开发者避免重复造轮子，提升开发效率。具体的实施策略和案例可查阅 [开发文档](../../raw/_short/development-documentation-05f9ea0ad8bd2014.md) 中链接的 `light-application-best-practices.md` 文件。

2.  **API 参考 (API Reference)**
    对于需要深度集成或自定义逻辑的场景，API 参考文档列出了所有可用的接口端点、请求参数、响应格式及错误码。这是进行程序化调用和后端集成的基础依据。相关接口定义可在 [开发文档](../../raw/_short/development-documentation-05f9ea0ad8bd2014.md) 指向的 `api-reference-1.md` 中找到。

### 使用方式与建议

*   **入门阶段**：建议首先阅读最佳实践部分，理解平台推荐的应用结构和数据流设计。
*   **集成阶段**：在确定技术方案后，严格对照 API 参考文档中的参数说明进行代码编写，确保请求体的正确性。
*   **调试阶段**：利用 API 文档中提供的示例请求和响应结构进行单元测试，快速定位集成问题。

> **注意**：原始文档仅提供了目录索引，未直接展示具体参数值或模型列表。开发者需点击链接进入子文档获取最新的模型支持情况（如 Qwen 系列具体版本）及详细的参数约束。若发现子文档内容与当前控制台界面不一致，请以最新发布的 API 参考文档为准。

## 来源文档

- [开发文档](../../raw/_short/development-documentation-05f9ea0ad8bd2014.md) · [官网](https://help.aliyun.com/zh/model-studio/development-documentation)


