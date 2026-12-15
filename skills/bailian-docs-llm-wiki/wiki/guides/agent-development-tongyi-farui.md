# agent development tongyi farui

通义法睿是基于千问基座专门训练的法律行业大模型产品，提供法律咨询、合同审查、案例与法规检索及文书生成等核心能力。开发者可通过阿里云百炼平台调用其 OpenAPI 服务，支持流式响应（SSE）及深度思考模式，适用于构建智能法律助手或自动化合规系统。

## 核心功能与 API 概览

通义法睿主要包含四大类应用场景，每类场景对应特定的 API 接口：

1.  **法律咨询**：解答法律问题、推理法律适用。
    *   接口：`RunLegalAdviceConsultation`
2.  **合同审查**：上传文件、生成审查规则、输出审查结果。
    *   接口：`CreateTextFile`（上传）、`RunContractRuleGeneration`（生成规则）、`RunContractResultGeneration`（生成结果）
3.  **搜索服务**：基于语义理解的法规与案例检索。
    *   接口：`RunSearchLawQuery`（法规）、`RunSearchCaseFullText`（案例）
4.  **合同抽取**：从合同中提取指定字段信息。
    *   接口：`RunContractExtract`

详细的功能描述与应用场景可参考 [通义法睿产品介绍](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui.md)。

## 关键参数说明

### 通用请求参数
所有 API 调用均需通过 ROA 签名风格进行认证，并需准备 AccessKey。部分接口支持以下通用参数：
*   `workspaceId` (string): 阿里云百炼平台工作空间 ID，必填项之一，用于隔离不同业务空间的数据。
*   `appId` (string): 应用 ID，通常固定为 `farui`。
*   `stream` (boolean): 是否启用流式返回。多数高级功能（如咨询、规则生成）默认或推荐开启 SSE 流式传输以提升用户体验。

### 特定功能参数
*   **法律咨询 (`RunLegalAdviceConsultation`)**:
    *   `thread.messages`: 包含对话上下文，角色分为 `user`, `assistant`, `system`。
    *   `extra.deepThink`: 布尔值，开启后返回深度思考过程及引用来源（案例、法规、网络资料）。
    *   `extra.onlineSearch`: 布尔值，开启联网检索以获取最新信息。
    *   具体参数结构详见 [RunLegalAdviceConsultation - 法律咨询](../../raw/_short/api-farui-2024-06-28-runlegaladviceconsultation-327b91e6b1a55929.md)。

*   **合同审查流程**:
    1.  **上传文件**: 调用 `CreateTextFile`，传入 `TextFileUrl` 或使用 SDK 直接上传，获取 `TextFileId`。注意文件解析存在排队机制。
    2.  **生成规则**: 调用 `RunContractRuleGeneration`，传入 `fileId` 和 `position`（立场：0=中立, 1=甲方, 2=乙方），获取 `ruleTaskId` 和生成的 `rules`。
    3.  **生成结果**: 调用 `RunContractResultGeneration`，传入 `fileId`、`position` 以及上一步生成的 `rules` 或 `ruleTaskId`，获取最终审查结论和风险项。
    *   完整流程参考 [合同审查](../../raw/_short/api-farui-2024-06-28-dir-contract-review-c0d55af4009beceb.md)。

*   **搜索服务**:
    *   `query`: 自然语言查询语句。
    *   `filterCondition`: 支持按法规名称、案号、法院层级等精确过滤。
    *   `pageParam`: 控制分页，法规检索最大页大小通常为 50，案例检索可达 200。

## 使用方式与接入点

### 1. SDK 调用（推荐）
官方提供了 Java、Python 等多语言预置 SDK，封装了复杂的签名逻辑。开发者可直接下载 SDK 并通过 `AccessKey` 初始化客户端进行调用。若需自签名对接，建议加入技术支持钉钉群获取指导，因为手动实现 ROA 签名较为复杂。

### 2. HTTP API 调用
若不使用 SDK，需自行构造 HTTP 请求。
*   **协议**: HTTPS
*   **方法**: POST
*   **路径示例**:
    *   咨询: `POST /{workspaceId}/farui/legalAdvice/consult`
    *   法规检索: `POST /{workspaceId}/farui/search/law/query`
    *   合同抽取: `POST /{workspaceId}/pop/contract/extraction`
*   **接入地址**: 目前主要支持华北2（北京）地域，公网接入地址为 `farui.cn-beijing.aliyuncs.com`。更多地域信息请查阅 [服务接入点](../../raw/_short/api-farui-2024-06-28-endpoint-1f8185e3f350dda3.md)。

### 3. 调试工具
建议使用阿里云 OpenAPI Explorer 进行在线调试，它会自动生成代码示例并处理签名计算，便于快速验证接口连通性。

## 限制与注意事项

### 计费模式
通义法睿支持两种计费方式，开发者需根据业务量选择：
1.  **按量后付费**: 开通免费，按实际调用次数或页数扣费。例如法律咨询 0.7 元/次，合同审查 4 元/页。新用户通常有少量免费额度（如 100 次或 100 页）。
2.  **预付费包年包月**: 适合高频使用企业，提供不同档位的额度包（体验版至旗舰版）。
*   详细价格表及免费额度说明见 [通义法睿计费说明](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/billing-for-tongyi-farui-1.md)。

> **注意**：合同审查的“页”定义约为 1000 字，超过 1000 字但不足 1500 字仍按 1 页计算。加油包（增购包）必须在主版本有效期内使用，主版本到期后加油包不可用。

### 安全与权限
*   **RAM 用户**: 强烈建议创建仅具备 API 访问权限的 RAM 用户并配置最小权限策略，避免直接使用阿里云主账号 AccessKey，以防泄露导致全资源风险。
*   **工作空间隔离**: 所有 API 调用必须携带正确的 `workspaceId`，确保数据在指定的百炼工作空间内隔离和处理。

### 版本变更
API 接口可能会随时间更新。例如，`CreateTextFile` 和 `RunContractResultGeneration` 在 2025-11-13 有过入参和返回结构的变更，`RunContractExtract` 于 2025-12-13 新增。集成前请务必检查最新的 [版本说明](../../raw/_short/api-farui-2024-06-28-changeset-a9b08d66d68f45b0.md) 以确保兼容性。

## 来源文档

- [通义法睿](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-farui)
- [API概览](../../raw/_short/api-farui-2024-06-28-overview-d39a6123d7feb702.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-overview)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference)
- [API目录](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/api-reference/api-farui-2024-06-28-dir.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir)
- [法律咨询](../../raw/_short/api-farui-2024-06-28-dir-legal-advice-4037ae689d6c4518.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-legal-advice)
- [RunLegalAdviceConsultation - 法律咨询](../../raw/_short/api-farui-2024-06-28-runlegaladviceconsultation-327b91e6b1a55929.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runlegaladviceconsultation)
- [合同审查](../../raw/_short/api-farui-2024-06-28-dir-contract-review-c0d55af4009beceb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-contract-review)
- [CreateTextFile - 上传合同审查文件](../../raw/_short/api-farui-2024-06-28-createtextfile-a9c9a2221dac788c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-createtextfile)
- [RunContractResultGeneration](../../raw/_short/api-farui-2024-06-28-runcontractresultgeneration-92c4ff736dce7460.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractresultgeneration)
- [搜索服务](../../raw/_short/api-farui-2024-06-28-dir-search-services-97c797dac5cb5a84.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-search-services)
- [RunSearchLawQuery - 法规检索](../../raw/_short/api-farui-2024-06-28-runsearchlawquery-b37e8e210b80874b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runsearchlawquery)
- [RunSearchCaseFullText - 案例检索](../../raw/_short/api-farui-2024-06-28-runsearchcasefulltext-827ee74679ff24fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runsearchcasefulltext)
- [合同抽取](../../raw/_short/api-farui-2024-06-28-dir-contract-extraction-19a9c6675774c324.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-contract-extraction)
- [RunContractExtract](../../raw/_short/api-farui-2024-06-28-runcontractextract-9e69183201fa901b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractextract)
- [版本说明](../../raw/_short/api-farui-2024-06-28-changeset-a9b08d66d68f45b0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-changeset)
- [RunContractRuleGeneration - 生成合同审查规则](../../raw/_short/api-farui-2024-06-28-runcontractrulegeneration-22c0a99af7786d5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractrulegeneration)
- [通义法睿计费说明](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/billing-for-tongyi-farui-1.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-for-tongyi-farui-1)
- [服务接入点](../../raw/_short/api-farui-2024-06-28-endpoint-1f8185e3f350dda3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-endpoint)


