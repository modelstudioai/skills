# agent development tongyi farui

通义法睿是基于千问大模型专门训练的法律行业智能体，提供法律咨询、合同审查、法规与案例检索及合同抽取等核心能力。开发者可通过阿里云百炼平台调用其 OpenAPI（版本 `FaRui/2024-06-28`），支持流式响应（SSE）和深度思考模式，适用于构建法律垂直领域的 AI 应用。

## 核心功能与 API 概览

通义法睿主要包含以下四大类功能模块，所有接口均采用 ROA 签名风格，需通过阿里云 AccessKey 进行鉴权 [API概览](../../raw/_short/api-farui-2024-06-28-overview-d39a6123d7feb702.md)。

### 1. 法律咨询
*   **接口**: `RunLegalAdviceConsultation`
*   **功能**: 解答法律问题、推理法律适用、生成建议。
*   **特性**: 支持多轮对话上下文（`thread.messages`），可开启 `deepThink`（深度思考）和 `onlineSearch`（联网检索）。返回结果包含回答文本、引用案例、法规及网络资料 [RunLegalAdviceConsultation - 法律咨询](../../raw/_short/api-farui-2024-06-28-runlegaladviceconsultation-327b91e6b1a55929.md)。

### 2. 合同审查
合同审查是一个异步或分步流程，通常包含上传文件、生成规则、生成结果三个步骤：
*   **上传文件**: `CreateTextFile`。支持 `.docx`, `.pdf` 等格式，系统自动解析并返回 `TextFileId`。注意文件解析存在排队机制 [CreateTextFile - 上传合同审查文件](../../raw/_short/api-farui-2024-06-28-createtextfile-a9c9a2221dac788c.md)。
*   **生成规则**: `RunContractRuleGeneration`。传入 `fileId` 和 `position`（立场），返回风险等级、规则标题等。
*   **生成结果**: `RunContractResultGeneration`。传入 `fileId`、`position` 以及上一步生成的 `rules` 或自定义规则，返回具体的修改建议和风险项 [RunContractResultGeneration](../../raw/_short/api-farui-2024-06-28-runcontractresultgeneration-92c4ff736dce7460.md)。

### 3. 搜索服务
*   **法规检索**: `RunSearchLawQuery`。根据自然语言问题检索相关法律法规，支持分页和筛选条件（如法规名称、效力级别）。
*   **案例检索**: `RunSearchCaseFullText`。根据案情描述检索相似裁判文书，支持按裁判日期排序及过滤案例类型（指导性、参考性等） [RunSearchCaseFullText - 案例检索](../../raw/_short/api-farui-2024-06-28-runsearchcasefulltext-827ee74679ff24fc.md)。

### 4. 合同抽取
*   **接口**: `RunContractExtract`
*   **功能**: 从合同文件中提取指定字段（如合同编号、金额、主体名称等）。
*   **输入**: 需提供公网可访问的 OSS 链接 (`fileOssUrl`) 和待抽取字段列表 (`fieldsToExtract`) [RunContractExtract](../../raw/_short/api-farui-2024-06-28-runcontractextract-9e69183201fa901b.md)。

## 关键参数说明

在调用上述 API 时，以下参数对业务逻辑至关重要：

| 参数名 | 类型 | 说明 | 常见值/备注 |
| :--- | :--- | :--- | :--- |
| `workspaceId` | string | 百炼平台工作空间 ID | 必填路径参数，用于隔离不同租户资源 |
| `appId` | string | 应用 ID | 固定为 `farui` |
| `stream` | boolean | 是否[流式输出](../concepts/streaming-output.md) | 建议设为 `true`，以 SSE 方式接收增量数据 |
| `position` | string | 审查立场 | `0`: 中立, `1`: 甲方, `2`: 乙方 (仅合同审查相关接口) |
| `deepThink` | boolean | 深度思考开关 | 开启后返回更详细的推理过程，但耗时可能增加 |
| `onlineSearch` | boolean | 联网检索开关 | 开启后可获取最新法律法规或案例信息 |
| `fileId` | string | 文件 ID | 由 `CreateTextFile` 返回，后续审查步骤必须携带 |

> **注意**：部分文档中 `workspaceId` 在请求参数表中标记为非必填，但在实际 API 调用语法（如 `POST /{workspaceId}/...`）中它是路径参数，因此**必须提供**。请以最新的 API 调试工具为准。

## 使用方式与 SDK

1.  **准备阶段**：
    *   开通通义法睿服务（预付费或按量后付费）。
    *   获取阿里云 AccessKey 和 AccessSecret。
    *   创建 RAM 用户并配置最小权限策略，避免直接使用主账号 AK [API概览](../../raw/_short/api-farui-2024-06-28-overview-d39a6123d7feb702.md)。

2.  **调用方式**：
    *   **SDK 调用**：推荐使用官方提供的 Java、Python、Go 等多语言 SDK，简化签名计算。
    *   **OpenAPI Explorer**：可在控制台直接调试接口并生成代码示例。
    *   **自签名**：若 SDK 不满足需求，需自行实现 ROA 签名机制，复杂度较高，建议联系技术支持。

3.  **地域接入点**：
    *   目前主要支持华北2（北京）地域，公网接入地址为 `farui.cn-beijing.aliyuncs.com` [服务接入点](../../raw/_short/api-farui-2024-06-28-endpoint-1f8185e3f350dda3.md)。

## 计费与限制

通义法睿支持两种计费模式，开发者需根据业务场景选择：

### 1. 按量后付费
*   **特点**：开通免费，按实际调用量计费。适合流量波动大或测试阶段。
*   **价格参考**：
    *   合同审查：约 4 元/页（每页约 1000 字）。
    *   法律咨询：约 0.7 元/次。
    *   案例/法规检索：约 0.3-0.8 元/次。
*   **免费额度**：开通后通常赠送少量免费额度（如 100 页/次） [通义法睿计费说明](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/billing-for-tongyi-farui-1.md)。

### 2. 预付费包年包月
*   **特点**：购买特定版本套餐，包含固定额度的审查份数或研究次数。适合企业级稳定用量。
*   **版本差异**：体验版免费但额度极低；基础版至旗舰版价格和额度逐级递增，高级版本支持更多并发和功能定制。
*   **加油包**：额度用尽后可购买增购包，但需注意加油包有效期受限于主版本有效期 [通义法睿计费说明](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/billing-for-tongyi-farui-1.md)。

> **注意**：计费规则可能会随产品迭代调整，具体单价请以阿里云官网最新发布的[计费说明](https://help.aliyun.com/zh/model-studio/user-guide/billing-for-tongyi-farui-1)为准。此外，合同审查的文件解析有排队机制，高并发场景下需预留处理时间。

## 来源文档

- [通义法睿计费说明](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/billing-for-tongyi-farui-1.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-for-tongyi-farui-1)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference)
- [API概览](../../raw/_short/api-farui-2024-06-28-overview-d39a6123d7feb702.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-overview)
- [服务接入点](../../raw/_short/api-farui-2024-06-28-endpoint-1f8185e3f350dda3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-endpoint)
- [API目录](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/api-reference/api-farui-2024-06-28-dir.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir)
- [法律咨询](../../raw/_short/api-farui-2024-06-28-dir-legal-advice-4037ae689d6c4518.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-legal-advice)
- [RunLegalAdviceConsultation - 法律咨询](../../raw/_short/api-farui-2024-06-28-runlegaladviceconsultation-327b91e6b1a55929.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runlegaladviceconsultation)
- [合同审查](../../raw/_short/api-farui-2024-06-28-dir-contract-review-c0d55af4009beceb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-contract-review)
- [CreateTextFile - 上传合同审查文件](../../raw/_short/api-farui-2024-06-28-createtextfile-a9c9a2221dac788c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-createtextfile)
- [RunContractRuleGeneration - 生成合同审查规则](../../raw/_short/api-farui-2024-06-28-runcontractrulegeneration-22c0a99af7786d5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractrulegeneration)
- [通义法睿](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-farui)
- [RunSearchLawQuery - 法规检索](../../raw/_short/api-farui-2024-06-28-runsearchlawquery-b37e8e210b80874b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runsearchlawquery)
- [RunSearchCaseFullText - 案例检索](../../raw/_short/api-farui-2024-06-28-runsearchcasefulltext-827ee74679ff24fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runsearchcasefulltext)
- [搜索服务](../../raw/_short/api-farui-2024-06-28-dir-search-services-97c797dac5cb5a84.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-search-services)
- [合同抽取](../../raw/_short/api-farui-2024-06-28-dir-contract-extraction-19a9c6675774c324.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-contract-extraction)
- [版本说明](../../raw/_short/api-farui-2024-06-28-changeset-a9b08d66d68f45b0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-changeset)
- [RunContractExtract](../../raw/_short/api-farui-2024-06-28-runcontractextract-9e69183201fa901b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractextract)
- [RunContractResultGeneration](../../raw/_short/api-farui-2024-06-28-runcontractresultgeneration-92c4ff736dce7460.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractresultgeneration)


