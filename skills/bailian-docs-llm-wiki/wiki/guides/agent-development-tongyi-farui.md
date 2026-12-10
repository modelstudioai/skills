# agent development tongyi farui

通义法睿是以千问为基座、经法律行业数据与知识专门训练的法律行业大模型产品，在百炼「应用广场 / Agent 开发」下以独立 OpenAPI 产品（`FaRui/2024-06-28`）对外提供法律咨询、案例检索、法规检索、合同审查与合同抽取等能力。其接口采用 ROA 签名风格，多数生成类接口以 SSE 流式返回，调用需具备阿里云百炼工作空间权限并开通法睿后付费服务。本文面向开发者，汇总接口清单、关键参数、调用流程、计费与已知限制。

## 能力与接口概览

产品层面定义的服务场景见 [通义法睿](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui.md)：法律咨询、案例检索、法律法规检索、文本阅读、文书生成、合同审查（支持自定义审查规则）。

当前 OpenAPI 已开放的接口（详见 [API概览](../../raw/_short/api-farui-2024-06-28-overview-d39a6123d7feb702.md)）：

| 分类 | API | 请求路径（POST） | 返回形式 |
| --- | --- | --- | --- |
| 法律咨询 | `RunLegalAdviceConsultation` | `/{workspaceId}/farui/legalAdvice/consult` | SSE 流式 |
| 合同审查 | `CreateTextFile` | `/{WorkspaceId}/data/textFile` | JSON |
| 合同审查 | `RunContractRuleGeneration` | `/{workspaceId}/farui/contract/rule/genarate` | SSE 增量 |
| 合同审查 | `RunContractResultGeneration` | `/{workspaceId}/farui/contract/result/genarate` | SSE 增量 |
| 搜索服务 | `RunSearchLawQuery` | `/{workspaceId}/farui/search/law/query` | JSON（分页） |
| 搜索服务 | `RunSearchCaseFullText` | `/{workspaceId}/farui/search/case/fulltext` | JSON（分页） |
| 合同抽取 | `RunContractExtract` | `/{workspaceId}/pop/contract/extraction` | JSON |

> **注意**：路径中的 `genarate` 为线上实际拼写（非 `generate`），自签名或手写 HTTP 请求时必须原样使用，否则 404。

> **注意**：产品介绍中的「文本阅读」「文书生成」在 `FaRui/2024-06-28` 的 API 目录中暂无对应 OpenAPI，仅有产品侧描述；集成时请以 [API目录](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/api-reference/api-farui-2024-06-28-dir.md) 为准，不要按产品文案假设接口存在。

## 接入准备

1. **开通服务**：所有接口均要求开通法睿商品的按量后付费服务（开通本身免费，仅调用产生费用）。
2. **身份凭证**：准备 AccessKey / AccessKeySecret。建议使用仅具备 API 访问权限的 RAM 用户，并按最小权限原则配置策略，避免主账号 AK 泄露。
3. **工作空间权限**：调用需具备百炼平台工作空间（`workspaceId`，形如 `llm-9w5y60lseff0jiqm`）权限，该 ID 作为路径参数传入。
4. **服务接入点**：目前仅公开华北 2（北京）一个地域，公网地址 `farui.cn-beijing.aliyuncs.com`，未提供 VPC 接入地址（见 [服务接入点](../../raw/_short/api-farui-2024-06-28-endpoint-1f8185e3f350dda3.md)）。
5. **SDK / 调试**：优先使用官方多语言 SDK（ROA 签名已封装）；也可在 OpenAPI Explorer 中直接调试并生成示例代码。自签名成本高（官方估计约 5 个工作日），不建议自行实现。

> **注意**：`RunContractExtract` 的 `regionId` 示例值为 `cn-hangzhou`，而服务接入点仅列出 `cn-beijing`。该字段为可选业务参数，实际请求仍应发往 `farui.cn-beijing.aliyuncs.com`；跨地域调用前请先验证。

## 关键参数

### 通用参数

| 参数 | 说明 |
| --- | --- |
| `workspaceId` | 百炼工作空间 ID，路径参数 |
| `appId` | 应用 ID，枚举值固定为 `farui` |
| `stream` | 是否流式输出，生成类接口通常置 `true` |
| `assistant.type` / `assistant.version` | 智能体类型与版本，如 `legal_advice_consult`、`contract_examime`（原文拼写）/ `1.0.0` |
| `thread.messages[]` | 上下文消息，`role` 取 `user` / `assistant` / `system`，`content` 为文本 |

### 法律咨询（RunLegalAdviceConsultation）

- `extra.deepThink`（boolean）：开启深度思考；`extra.onlineSearch`（boolean）：开启联网检索。**不传 `extra` 时保持旧版返回结构**。
- 返回：
  - 非深度思考链路：`ResponseMarkdown` 为答案正文，配合 `Round`、`Status`。
  - 深度思考链路：`contents` 为 JSON 字符串数组，按 `contentType` 区分 `deepThink`（思考过程）、`text`（回答）、`referenceList`（引用，含 `caseList` 案例、`lawList` 法规、`searchList` 网络资料，后者需打开联网开关）。
  - `Usage.InputTokens` / `OutputTokens` 为 token 用量（注意：计费按次，不按 token）。

参数与返回字段详见 [RunLegalAdviceConsultation - 法律咨询](../../raw/_short/api-farui-2024-06-28-runlegaladviceconsultation-327b91e6b1a55929.md)。

### 合同审查

**CreateTextFile**（[原文](../../raw/_short/api-farui-2024-06-28-createtextfile-a9c9a2221dac788c.md)）

- `TextFileName`（带后缀，如 `测试文件.docx`）、`TextFileUrl`（可下载 URL）。**本地文件直传需使用 SDK 的 `CreateFileAdvanceRequest`**。
- `ClientToken`：幂等键，仅支持 ASCII；不传则用 RequestId 兜底（重试场景建议显式传入）。
- `ContractId`：合同比对场景使用。首次上传返回 `ContractId`，第二次上传标准文档时回传该值。
- 返回 `Data.TextFileId`，供后续规则/结果生成使用。文件解析异步且有排队机制，队列长时需等待解析完成再调用下游接口。

**RunContractRuleGeneration**

- `assistant.metaData.fileId`：上一步的文件 ID。
- `assistant.metaData.position`：审查立场，`0`=中立、`1`=甲方、`2`=乙方。
- 返回 `Output.ruleTaskId` 与增量 `rules[]`（`riskLevel` high/medium/low、`ruleSequence`、`ruleTag`、`ruleTitle`）。
- `Usage.input` 为文档页数，`Usage.unit` 固定 `page`。

**RunContractResultGeneration**（[原文](../../raw/_short/api-farui-2024-06-28-runcontractresultgeneration-92c4ff736dce7460.md)）

- 同样传 `fileId`、`position`；**`rules`、`ruleTaskId`、`customRuleConfig.customRules` 三者至少提供其一**，全部省略无法生成结果。
- 自定义规则项：`ruleTitle`、`ruleDesc`、`riskLevel`。
- 返回 `Output.result`：`examineBrief`（概述）、`examineResult`（结论）、`resultTaskId`，以及 `subRisks[]`：`originalContent`（合同原文）、`resultContent`（修改后文本）、`resultType`（需修改/需删除/需新增/通过）、`riskBrief`、`riskClause`、`riskExplain`。
- `standardOriginalContent` **仅在合同比对模式下有值**。

### 检索类接口

| 参数 | 法规检索 RunSearchLawQuery | 案例检索 RunSearchCaseFullText |
| --- | --- | --- |
| `query` | 必填，待查询问题 | 必填，待查询问题 |
| `queryKeywords[]` | 可选关键词 | 可选关键词 |
| `pageParam.pageSize` | 默认 10，**最大 50** | 默认 10，**最大 200** |
| `filterCondition` | `lawName` | `caseTitle`、`caseNo`、`referLevel`（其他/参考/指导性，默认「其他」） |
| `sortKeyAndDirection` | 支持 `similarity`、`releaseYearMonthDate`（asc/desc） | 支持 `trialYearMonthDate`（asc/desc） |

- 法规结果 `lawDomain` 含 `lawId`、`lawItemId`、`lawName`、`lawOrder`、`lawSourceContent`、`potencyLevel`（效力级别）、`timeliness`（时效性，可能为「已废止/失效」）、`abolitionBasis` / `invalidBasis` / `modifyBasis`。**业务侧务必校验时效性，避免引用已废止法条**。
- 案例结果 `caseDomain` 含案号、案由、争议焦点（`disputeFocus`、`disputeFocusTag`）、核心事实 `keyfacts`、本院认为 `courtThink`、裁判结果 `verdict`、审理法院 `trialCourt`、`similarity` 相似度等，可用于类案相关性展示。

> **注意**：[RunSearchLawQuery - 法规检索](../../raw/_short/api-farui-2024-06-28-runsearchlawquery-b37e8e210b80874b.md) 的「接口说明」写有“响应结果以流式（SSE）返回”，但其返回参数与示例均为一次性分页 JSON（`data.lawResult`、`totalCount`）。以返回结构为准按普通 JSON 解析，SSE 描述疑为模板残留。

### 合同抽取（RunContractExtract）

- `fileOssUrl`：**必填**，公网可访问的文件 OSS 链接（示例为 PDF）。
- `fieldsToExtract[]`：`extractItem`（字段名）、`option[]`（固定枚举值）、`desc`（字段描述，用于约束抽取语义）。
- 返回 `data.contractText`（合同全文）与 `data.extractResult[]`，每项含 `value[].data`（抽取值）与 `value[].originalText`（原文定位），便于回溯校验。

## 典型调用流程：合同审查

```text
1. CreateTextFile(TextFileName, TextFileUrl)      -> TextFileId [, ContractId]
   （等待文件解析完成，存在排队）
2. RunContractRuleGeneration(fileId, position)    -> ruleTaskId + rules[]（SSE 增量）
   （可选：人工增删规则，或改用 customRuleConfig.customRules）
3. RunContractResultGeneration(fileId, position,
      ruleTaskId | rules | customRules)           -> result + subRisks[]（SSE 增量）
```

合同比对模式：第一次上传待审合同拿到 `ContractId` → 第二次上传标准文档时带上同一 `ContractId` → 审查结果中的 `standardOriginalContent` 给出标准文本对照。

## 计费

按量后付费（开通免费，仅实际调用计费，按小时计费、月初结算上月用量），依据 [通义法睿计费说明](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/billing-for-tongyi-farui-1.md)：

| 应用 | 单价 | 免费额度 |
| --- | --- | --- |
| 合同审查 | 4 元/页 | 100 页 |
| 法律咨询 | 0.7 元/次 | 100 次（与案例/法规检索共享该档描述） |
| 案例检索 | 0.8 元/次 | 同上 |
| 法规检索 | 0.3 元/次 | 同上 |

- 页折算规则：每页约 1000 字，超过 1000 字但不足 1500 字按 1 页计算。合同审查接口的 `Usage.input` + `unit=page` 可用于对账。
- 另有预付费包年包月版本（合同审查：体验/基础/标准/专业/旗舰；法律研究：体验/基础/专业/旗舰），按版本赠送额度，可购买增购包（合同审查 500 元/10 份；法律研究 100 元/200 次）。**增购包生效期依附主版本，主版本到期或续费后加油包不可用**。

> **注意**：后付费价目表仅覆盖合同审查、法律咨询、案例检索、法规检索四项，未列出 `RunContractExtract`（合同抽取）与 `CreateTextFile` 的单价；预付费的「法律研究」套餐与 OpenAPI 的应用划分也不完全对应。涉及合同抽取的成本核算请先与商务/技术支持确认。

## 限制与注意事项

- **地域限制**：仅 `cn-beijing` 公网接入，无 VPC 地址；对网络隔离有要求的场景需提前评估。
- **权限**：需百炼工作空间权限 + 法睿后付费开通；当前各 API 均“暂无授权信息透出”，无法用细粒度 RAM Action 做接口级授权，建议在业务侧做访问控制。
- **必填标注不一致**：多数接口把 `workspaceId` 标为“否”，但它是路径参数，实际必须提供；`RunContractResultGeneration` 明确标为“是”。同理 `appId`、`stream` 虽标可选，建议显式传 `farui` 与 `true`。
- **异步解析**：`CreateTextFile` 返回成功不代表解析完成，立即调用规则生成可能失败或结果不完整，需实现轮询/重试与退避。
- **流式解析**：SSE 为增量返回，`rules[]`、`subRisks[]` 需按序号（`ruleSequence`）聚合去重，不要按整包覆盖。
- **深度思考兼容性**：法律咨询不传 `extra` 走旧结构（`ResponseMarkdown`），传 `extra.deepThink=true` 后答案在 `contents` 中，客户端需兼容两套解析逻辑；`searchList` 依赖 `onlineSearch=true`。
- **分页上限**：法规检索 `pageSize` ≤ 50，案例检索 ≤ 200，超限行为未在文档中定义，建议客户端做钳制。
- **结果可靠性**：法规带时效性字段（可能已废止/失效），案例相似度为参考值；生成式审查结论与文书建议应由法律专业人员复核后再对外使用。
- **自签名**：ROA 自签名复杂度高，官方建议通过 SDK 或钉钉服务群（147535001692）获取指导。

## 版本变更

依据 [版本说明](../../raw/_short/api-farui-2024-06-28-changeset-a9b08d66d68f45b0.md)：

| 时间 | 变更 |
| --- | --- |
| 2025-12-13 | 新增 `RunContractExtract`（合同抽取）OpenAPI |
| 2025-11-13 | `CreateTextFile` 入参与返回结构变更；`RunContractResultGeneration` 返回结构变更 |

> **注意**：`CreateTextFile` 与 `RunContractResultGeneration` 在 2025-11-13 发生过结构变更，使用旧版 SDK 或硬编码 JSON 解析的集成需回归验证；升级 SDK 后请重新核对 `Data.ContractId`、`subRisks` 等字段类型（文档示例中 `ContractId` 在参数表为 string、在示例 JSON 中为数字，解析时建议做宽松处理）。

## 来源文档

- [通义法睿](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-farui)
- [通义法睿计费说明](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/billing-for-tongyi-farui-1.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-for-tongyi-farui-1)
- [API概览](../../raw/_short/api-farui-2024-06-28-overview-d39a6123d7feb702.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-overview)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference)
- [服务接入点](../../raw/_short/api-farui-2024-06-28-endpoint-1f8185e3f350dda3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-endpoint)
- [API目录](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/api-reference/api-farui-2024-06-28-dir.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir)
- [法律咨询](../../raw/_short/api-farui-2024-06-28-dir-legal-advice-4037ae689d6c4518.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-legal-advice)
- [RunLegalAdviceConsultation - 法律咨询](../../raw/_short/api-farui-2024-06-28-runlegaladviceconsultation-327b91e6b1a55929.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runlegaladviceconsultation)
- [合同审查](../../raw/_short/api-farui-2024-06-28-dir-contract-review-c0d55af4009beceb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-contract-review)
- [CreateTextFile - 上传合同审查文件](../../raw/_short/api-farui-2024-06-28-createtextfile-a9c9a2221dac788c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-createtextfile)
- [搜索服务](../../raw/_short/api-farui-2024-06-28-dir-search-services-97c797dac5cb5a84.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-search-services)
- [RunContractRuleGeneration - 生成合同审查规则](../../raw/_short/api-farui-2024-06-28-runcontractrulegeneration-22c0a99af7786d5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractrulegeneration)
- [RunContractResultGeneration](../../raw/_short/api-farui-2024-06-28-runcontractresultgeneration-92c4ff736dce7460.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractresultgeneration)
- [RunSearchCaseFullText - 案例检索](../../raw/_short/api-farui-2024-06-28-runsearchcasefulltext-827ee74679ff24fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runsearchcasefulltext)
- [RunSearchLawQuery - 法规检索](../../raw/_short/api-farui-2024-06-28-runsearchlawquery-b37e8e210b80874b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runsearchlawquery)
- [合同抽取](../../raw/_short/api-farui-2024-06-28-dir-contract-extraction-19a9c6675774c324.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-contract-extraction)
- [RunContractExtract](../../raw/_short/api-farui-2024-06-28-runcontractextract-9e69183201fa901b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractextract)
- [版本说明](../../raw/_short/api-farui-2024-06-28-changeset-a9b08d66d68f45b0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-changeset)


