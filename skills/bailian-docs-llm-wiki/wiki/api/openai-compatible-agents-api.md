# openai compatible agents api

百炼平台提供兼容 OpenAI 风格的 Agents API，用于以编程方式管理智能体（Agent）及其运行所需的会话、环境和凭据资源。该接口族按资源划分为多个独立端点，覆盖从认证、快速接入到具体资源操作的完整流程。本文汇总其接口索引与使用要点，便于开发者快速定位所需文档。

## 接口组成

根据 [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md) 的接口索引，整套 API 由以下部分组成：

| 模块 | 说明 |
| --- | --- |
| 概览 | 介绍 Agents API 的整体设计与适用范围 |
| 认证 | 说明调用接口所需的鉴权方式 |
| 快速开始 | 提供最小可用的接入示例 |
| Agents | 智能体资源的创建与管理 |
| Sessions | 会话资源，承载智能体的多轮交互上下文 |
| Environments | 运行环境资源，定义智能体的执行环境 |
| Vaults | 凭据保管库，用于安全存储敏感信息 |
| 错误码 | 统一的错误返回定义与排查参考 |

各资源接口相互独立又彼此关联：Agent 是核心实体，Session 维护交互状态，Environment 提供运行时配置，Vault 负责凭据托管。

## 关键概念

- **Agents**：智能体本体，是调用的主要对象。
- **Sessions**：会话，用于在多轮对话中保持上下文连续性。
- **Environments**：环境，描述智能体运行所依赖的配置与上下文。
- **Vaults**：凭据库，集中管理密钥等敏感数据，避免在请求中明文传递。

> **注意**：原始索引文档仅列出各子接口的入口链接，未包含具体的请求参数、字段定义和取值范围。开发时请以对应子文档（如 Agents、Sessions 等）中的实际参数说明为准，不要依据本汇总页推断字段细节。

## 使用方式

推荐的接入顺序如下：

1. **阅读概览与认证**：先通过 [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md) 中的「概览」了解整体模型，再按「认证」章节完成鉴权配置。
2. **跑通快速开始**：参照「快速开始」示例发起第一次调用，验证鉴权与网络连通性。
3. **按需操作资源**：根据业务需要调用 Agents、Sessions、Environments、Vaults 对应的资源接口。
4. **处理异常**：调用失败时对照「错误码」章节定位问题。

由于该 API 兼容 OpenAI 风格，已熟悉 OpenAI SDK 的开发者可较低成本迁移；但具体的 base URL、鉴权头和资源路径需以百炼文档为准。

## 限制与注意事项

- 本页为接口索引汇总，**不包含**完整的参数表、响应结构和速率限制等信息，这些内容分散在各子接口文档中。
- 涉及敏感凭据时，应优先使用 Vaults 管理，而非在代码或请求体中硬编码。
- 各资源之间存在依赖关系（如 Session 通常依附于某个 Agent），调用前请确认相关资源已正确创建。
- 若不同子文档对同一字段的描述存在出入，应以最新的资源接口文档为准，并结合 [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md) 索引核对版本。

## 来源文档

- [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api)



