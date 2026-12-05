# agent development tongyi farui

通义法睿是阿里云百炼平台提供的法律行业大模型应用，以千问为基座经法律数据专门训练，通过 OpenAPI（产品代号 `FaRui/2024-06-28`）对外提供法律咨询、合同审查、法规/案例检索和合同抽取等能力。开发者可通过 SDK 或自签名方式接入，所有接口均需百炼工作空间权限，多数生成类接口以 SSE 流式返回结果。

## 功能与 API 一览

根据[通义法睿](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui.md)产品介绍，其核心场景包括法律咨询、案例检索、法律法规检索、文本阅读、文书生成和合同审查。当前已开放的 OpenAPI 如下（详见 [API概览](../../raw/_short/api-farui-2024-06-28-overview-d39a6123d7feb702.md)）：

| 模块 | API | 请求路径 | 说明 |
| --- | --- | --- | --- |
| 法律咨询 | RunLegalAdviceConsultation | `POST /{workspaceId}/farui/legalAdvice/consult` | 法律问题解答，支持深度思考与联网检索 |
| 合同审查 | CreateTextFile | `POST /{WorkspaceId}/data/textFile` | 上传合同文件并解析，返回 TextFileId |
| 合同审查 | RunContractRuleGeneration | `POST /{workspaceId}/farui/contract/rule/genarate` | 按审查立场智能生成审查规则（SSE） |
| 合同审查 | RunContractResultGeneration | `POST /{workspaceId}/farui/contract/result/genarate` | 基于规则生成审查结果与修改建议（SSE） |
| 搜索服务 | RunSearchLawQuery | `POST /{workspaceId}/farui/search/law/query` | 法规法条语义检索 |
| 搜索服务 | RunSearchCaseFullText | `POST /{workspaceId}/farui/search/case/fulltext` | 裁判文书类案检索 |
| 合同抽取 | RunContractExtract | `POST /{workspaceId}/pop/contract/extraction` | 按指定字段从合同中抽取信息 |

> **注意**：产品介绍中提到的"文本阅读""文书生成"能力在 API 目录中暂无对应接口；合同抽取（RunContractExtract）为 2025-12-13 新增接口（见[版本说明](../../raw/_short/api-farui-2024-06-28-changeset-a9b08d66d68f45b0.md)），早期文档可能未收录。

## 接入准备

1. **开通服务**：调用前需开通法睿后付费服务（开通本身免费，按实际调用计费）。
2. **AccessKey**：使用阿里云账号或 RAM 用户的 AccessKey/AccessSecret 鉴权。官方建议创建仅有 API 访问权限的 RAM 用户并按最小权限原则配置策略，避免主账号 AK 泄露风险。
3. **工作空间**：所有接口路径中包含 `workspaceId`（百炼工作空间 ID，如 `llm-9w5y60lseff0jiqm`），调用账号需具备该工作空间权限。
4. **SDK 与签名**：OpenAPI 采用 ROA 签名风格，推荐直接使用官方多语言 SDK；自签名对接复杂度高（官方估计约 5 个工作日），建议通过服务钉钉群（147535001692）获取指导。也可在 OpenAPI Explorer 中在线调试并自动生成示例代码。

**服务接入点**（见[服务接入点](../../raw/_short/api-farui-2024-06-28-endpoint-1f8185e3f350dda3.md)）：

| 地域 | 地域 ID | 公网接入地址 |
| --- | --- | --- |
| 华北2（北京） | cn-beijing | farui.cn-beijing.aliyuncs.com |

目前仅提供北京地域公网接入，无 VPC 接入地址。

> **注意**：RunContractExtract 的请求参数中 `regionId` 示例值为 `cn-hangzhou`，与服务接入点文档仅列出 `cn-beijing` 不一致，接入时请以实际开通地域为准并向技术支持确认。

## 关键参数说明

### 通用参数

- `appId`：固定为 `farui`。
- `stream`：是否流式输出，生成类接口（法律咨询、规则/结果生成、法规检索）响应以 SSE 增量返回。
- `assistant.type`：智能体类型，法律咨询为 `legal_advice_consult`，合同审查为 `contract_examime`（原文拼写如此）。
- `thread.messages`：对话上下文数组，每条含 `content` 与 `role`（`user`/`assistant`/`system`）。

### 法律咨询（RunLegalAdviceConsultation）

详见 [RunLegalAdviceConsultation - 法律咨询](../../raw/_short/api-farui-2024-06-28-runlegaladviceconsultation-327b91e6b1a55929.md)。

- `extra.deepThink`：开启深度思考。开启后回答通过 `contents` 字段返回，按 `contentType` 区分：`deepThink`（思考过程）、`text`（回答正文）、引用部分（`caseList` 案例 / `lawList` 法规 / `searchList` 网络资料）。
- `extra.onlineSearch`：开启联网检索，需与深度思考配合，检索结果出现在 `searchList` 中。
- 不传 `extra` 时走原有链路，回答在 `ResponseMarkdown` 字段返回。
- 返回中的 `Usage.InputTokens` / `OutputTokens` 为 Token 用量（注意：计费按次而非按 Token）。

### 合同审查流程

标准调用链：**CreateTextFile → RunContractRuleGeneration → RunContractResultGeneration**。

1. **上传文件**（[CreateTextFile](../../raw/_short/api-farui-2024-06-28-createtextfile-a9c9a2221dac788c.md)）：传 `TextFileUrl`（文件下载 URL）或直接用 SDK 的 `CreateFileAdvanceRequest` 上传本地文件；返回 `TextFileId`。文件解析有排队机制，队列长时需等待。支持 `ClientToken` 幂等；合同比对场景下第二次上传标准文档时传入首次返回的 `ContractId`。
2. **生成规则**：传 `metaData.fileId` 与 `position`（审查立场：`0`=中立、`1`=甲方、`2`=乙方），SSE 增量返回规则列表（`riskLevel`：high/medium/low、`ruleSequence`、`ruleTag`、`ruleTitle`）及 `ruleTaskId`。
3. **生成结果**：传 `fileId`、`position`，以及规则来源——`rules`、`ruleTaskId`、`customRuleConfig.customRules` **三者至少提供其一**，否则无法生成结果。自定义规则可指定 `ruleTitle`、`ruleDesc`、`riskLevel`。返回内容包含审查结论（`examineResult`）、风险子项（`subRisks`：原文 `originalContent`、修改建议 `resultContent`、建议类型 `resultType`：需修改/需删除/需新增/通过）；合同比对模式下额外返回 `standardOriginalContent`。

### 检索接口

- **法规检索**（RunSearchLawQuery）：`query` 必填；可选 `queryKeywords`、`filterCondition.lawName`；分页默认 10 条，**最大 50**；支持按相似度、发布日期排序。返回法条正文、效力级别、时效性（注意筛选"已废止/失效"条目）等。
- **案例检索**（RunSearchCaseFullText）：`query` 与 `pageParam` 必填；分页默认 10 条，**最高 200**；可按裁判日期 `trialYearMonthDate` 排序；过滤条件支持 `caseTitle`、`caseNo`、`referLevel`（其他/参考/指导性，默认"其他"）。返回争议焦点、核心事实、裁判理由、相似度等结构化字段。

### 合同抽取（RunContractExtract）

- `fileOssUrl` 必填，须为**公网可访问**的文件 OSS 链接。
- `fieldsToExtract`：字段数组，每项含 `extractItem`（字段名）、`option`（固定枚举值）、`desc`（字段描述）。
- 返回 `contractText`（合同全文）与 `extractResult`（每个字段的抽取值 `data` 及对应原文 `originalText`）。

## 计费要点

依据[通义法睿计费说明](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/billing-for-tongyi-farui-1.md)，API 调用走**按量后付费**，仅开通不产生费用：

| 应用 | 单价 | 免费额度 |
| --- | --- | --- |
| 合同审查 | 4 元/页 | 100 页 |
| 法律咨询 | 0.7 元/次 | 100 次（三项共享） |
| 案例检索 | 0.8 元/次 | 同上 |
| 法规检索 | 0.3 元/次 | 同上 |

- 页数换算：每页约 1000 字，超过 1000 字但不足 1500 字按 1 页计。合同审查接口的 `Usage.input`（unit=page）即计费页数。
- 按小时计费、每月初结算上月用量；账户余额不足会收到短信/邮件提醒。
- 另有面向控制台产品的预付费包年包月版本（合同审查体验版免费 3 份/月，企业版 1,000～80,000 元/月不等；法律研究 100～6,000 元/月），与 API 按量计费为不同商品，勿混淆。

> **注意**：计费文档的按量后付费表中未列出"合同抽取"的价格，而该接口文档要求了解收费方式后使用，接入前请向官方确认其计费规则。

## 限制与注意事项

- **地域限制**：目前仅北京地域提供接入点。
- **权限**：当前各 API 均"暂无授权信息透出"，无法针对单个 API 做细粒度 RAM 授权，AK 管理需谨慎。
- **异步解析**：CreateTextFile 上传后解析非即时完成，后续规则生成前应确认文件解析就绪。
- **规则依赖**：RunContractResultGeneration 必须携带规则（三选一），直接省略会失败。
- **接口变更**：2025-11-13 CreateTextFile 入参与返回结构、RunContractResultGeneration 返回结构均有变更，旧版集成需对照[版本说明](../../raw/_short/api-farui-2024-06-28-changeset-a9b08d66d68f45b0.md)升级。
- **路径拼写**：规则/结果生成路径中的 `genarate` 为服务端实际拼写（非 `generate`），照抄即可，不要"纠正"。
- **结果可靠性**：法规检索结果可能包含已废止/失效法条，务必校验 `timeliness` 字段；模型输出仅供辅助参考，正式法律意见需人工复核。

## 来源文档

- [通义法睿](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-farui)
- [通义法睿计费说明](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/billing-for-tongyi-farui-1.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-for-tongyi-farui-1)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference)
- [服务接入点](../../raw/_short/api-farui-2024-06-28-endpoint-1f8185e3f350dda3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-endpoint)
- [API概览](../../raw/_short/api-farui-2024-06-28-overview-d39a6123d7feb702.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-overview)
- [RunLegalAdviceConsultation - 法律咨询](../../raw/_short/api-farui-2024-06-28-runlegaladviceconsultation-327b91e6b1a55929.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runlegaladviceconsultation)
- [API目录](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/api-reference/api-farui-2024-06-28-dir.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir)
- [法律咨询](../../raw/_short/api-farui-2024-06-28-dir-legal-advice-4037ae689d6c4518.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-legal-advice)
- [CreateTextFile - 上传合同审查文件](../../raw/_short/api-farui-2024-06-28-createtextfile-a9c9a2221dac788c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-createtextfile)
- [合同审查](../../raw/_short/api-farui-2024-06-28-dir-contract-review-c0d55af4009beceb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-contract-review)
- [RunContractRuleGeneration - 生成合同审查规则](../../raw/_short/api-farui-2024-06-28-runcontractrulegeneration-22c0a99af7786d5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractrulegeneration)
- [RunContractResultGeneration](../../raw/_short/api-farui-2024-06-28-runcontractresultgeneration-92c4ff736dce7460.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractresultgeneration)
- [搜索服务](../../raw/_short/api-farui-2024-06-28-dir-search-services-97c797dac5cb5a84.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-search-services)
- [RunSearchCaseFullText - 案例检索](../../raw/_short/api-farui-2024-06-28-runsearchcasefulltext-827ee74679ff24fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runsearchcasefulltext)
- [RunSearchLawQuery - 法规检索](../../raw/_short/api-farui-2024-06-28-runsearchlawquery-b37e8e210b80874b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runsearchlawquery)
- [合同抽取](../../raw/_short/api-farui-2024-06-28-dir-contract-extraction-19a9c6675774c324.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-contract-extraction)
- [版本说明](../../raw/_short/api-farui-2024-06-28-changeset-a9b08d66d68f45b0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-changeset)
- [RunContractExtract](../../raw/_short/api-farui-2024-06-28-runcontractextract-9e69183201fa901b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractextract)


