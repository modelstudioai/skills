# agent development tongyi farui

通义法睿（FaRui）是百炼平台应用广场中的法律行业大模型应用，以千问为基座、经法律数据精调并结合 RAG 与法律 Agent 技术构建。开发者可通过 `FaRui/2024-06-28` OpenAPI 调用法律咨询、合同审查、法规/案例检索、合同抽取等能力，多数接口以 SSE 流式返回结果。本页汇总接入方式、接口清单、关键参数与计费限制。

## 能力范围

根据 [通义法睿](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui.md)，产品覆盖六类场景：

| 场景 | 说明 |
| --- | --- |
| 法律咨询 | 解释法条、给出解决方案与程序指引，婚姻家事、民间借贷等案由做过增强训练 |
| 案例检索 | 裁判文书库类案检索，输出争议焦点/核心事实的相关性分析 |
| 法律法规检索 | 基于法条语义理解的精准/模糊检索 |
| 文本阅读 | 梳理法律实体关系、事件时间脉络 |
| 文书生成 | 模板 + 要素驱动，输入可为案情描述或前置文书 |
| 合同审查 | 条款合规性、业务逻辑、潜在风险审查，支持自定义规则 |

> **注意**：产品介绍中列出的「文本阅读」「文书生成」在 [API概览](../../raw/_short/api-farui-2024-06-28-overview-d39a6123d7feb702.md) 中没有对应的公开 OpenAPI；而 API 侧新增的「合同抽取」（`RunContractExtract`，2025-12-13 上线）未出现在产品功能表中。以 API 目录为准判断可编程调用的能力边界。

## 接入准备

- **签名风格**：ROA。官方提供多语言 SDK，建议直接使用；自签名复杂度高（官方估计约 5 个工作日），可加服务钉钉群 147535001692 获取指导。
- **鉴权**：AccessKey / AccessKeySecret。建议使用仅具备 API 访问权限的 RAM 用户，按最小权限原则配置策略，避免主账号 AK 泄露。
- **服务开通**：需开通法睿后付费商品（开通本身免费，按实际调用计费）。
- **工作空间**：所有接口路径都带 `workspaceId`（百炼工作空间 ID，形如 `llm-9w5y60lseff0jiqm`），调用账号需具备该工作空间权限。
- **接入点**：见 [服务接入点](../../raw/_short/api-farui-2024-06-28-endpoint-1f8185e3f350dda3.md)，当前仅华北2（北京）`cn-beijing`，公网地址 `farui.cn-beijing.aliyuncs.com`，未提供 VPC 接入地址。

> **注意**：`RunContractExtract` 的请求体中有 `regionId` 字段且示例值为 `cn-hangzhou`，与服务接入点文档只列出 `cn-beijing` 不一致。实际请求应以接入点表中的地域为准，`regionId` 语义建议向技术支持确认。

## 接口清单

| 分类 | API | 请求路径 | 返回方式 |
| --- | --- | --- | --- |
| 法律咨询 | `RunLegalAdviceConsultation` | `POST /{workspaceId}/farui/legalAdvice/consult` | SSE |
| 合同审查 | `CreateTextFile` | `POST /{WorkspaceId}/data/textFile` | 同步 JSON |
| 合同审查 | `RunContractRuleGeneration` | `POST /{workspaceId}/farui/contract/rule/genarate` | SSE |
| 合同审查 | `RunContractResultGeneration` | `POST /{workspaceId}/farui/contract/result/genarate` | SSE |
| 搜索 | `RunSearchLawQuery` | `POST /{workspaceId}/farui/search/law/query` | SSE |
| 搜索 | `RunSearchCaseFullText` | `POST /{workspaceId}/farui/search/case/fulltext` | 分页 JSON |
| 合同抽取 | `RunContractExtract` | `POST /{workspaceId}/pop/contract/extraction` | 同步 JSON |

> **注意**：合同审查两个接口的路径末段在原始文档中拼写为 `genarate`（非 `generate`）。这是服务端实际路径，请勿"纠正"，否则请求会 404。

### 法律咨询

详见 [RunLegalAdviceConsultation - 法律咨询](../../raw/_short/api-farui-2024-06-28-runlegaladviceconsultation-327b91e6b1a55929.md)。

关键参数：

- `appId`：固定 `farui`；`stream`：是否流式。
- `assistant.type`：`legal_advice_consult`；`assistant.version`：如 `1.0.0`；`assistant.metaData` 可放自定义 Meta。
- `thread.messages[]`：多轮上下文，`role` 取 `user` / `assistant` / `system`，`content` 为问题文本。
- `extra.deepThink`：开启深度思考；`extra.onlineSearch`：开启联网检索。不传 `extra` 时保持旧版返回结构。

返回结构随 `deepThink` 分叉：

- 未开启：读 `ResponseMarkdown`，配合 `Round`、`Status`。
- 开启：读 `contents`，按 `contentType` 区分 `deepThink`（思考过程）、`text`（回答）、`referenceList`（引用，含 `caseList` 案例、`lawList` 法规、`searchList` 网络资料，后者需 `onlineSearch=true`）。
- `Usage.InputTokens` / `OutputTokens` 给出 token 用量。

### 合同审查（三步流程）

1. **上传文件** — [CreateTextFile](../../raw/_short/api-farui-2024-06-28-createtextfile-a9c9a2221dac788c.md)：传 `TextFileName`（带后缀）+ `TextFileUrl`（可下载地址），返回 `Data.TextFileId`。本地文件直传请用 SDK 的 `CreateFileAdvanceRequest`。`ClientToken` 用于幂等（仅 ASCII）。解析异步且有排队机制，队列长时需等待解析完成再进入下一步。
   - 合同比对场景：首次上传返回 `ContractId`，第二次上传标准文档时带上该 `ContractId`。
2. **生成规则** — `RunContractRuleGeneration`：传 `metaData.fileId` 与 `metaData.position`（`0` 中立 / `1` 甲方 / `2` 乙方），`assistant.type=contract_examime`。SSE 增量返回 `Output.rules[]`（`ruleSequence`、`ruleTag`、`ruleTitle`、`riskLevel` ∈ high/medium/low）及 `Output.ruleTaskId`。
3. **生成结果** — [RunContractResultGeneration](../../raw/_short/api-farui-2024-06-28-runcontractresultgeneration-92c4ff736dce7460.md)：除 `fileId`、`position` 外，**`rules`、`ruleTaskId`、`customRuleConfig.customRules` 三者至少提供其一**，全部省略无法生成结果。自定义规则项含 `ruleTitle`、`ruleDesc`、`riskLevel`。
   - 返回 `Output.result`：`examineBrief` 概述、`examineResult` 结论、`subRisks[]` 风险子项（`originalContent` 原文、`resultContent` 建议修改文本、`resultType` ∈ 需修改/需删除/需新增/通过、`riskBrief`、`riskClause`、`riskExplain`）。
   - 合同比对模式下额外返回 `standardOriginalContent`（标准文档对应原文）。

### 检索服务

- **法规检索** `RunSearchLawQuery`：`query` 必填；可选 `queryKeywords[]`、`filterCondition.lawName`、`pageParam`（`pageSize` 默认 10，**最大 50**）、`sortKeyAndDirection`（`similarity`、`releaseYearMonthDate`，asc/desc）。返回 `lawResult[].lawDomain`，含 `lawName`、`lawOrder`、`lawSourceContent`、`timeliness`（时效性）、`potencyLevel`（效力级别）、`issuingOrgan`、`abolitionBasis` / `invalidBasis` / `modifyBasis` 等。
- **案例检索** `RunSearchCaseFullText`：`query` 与 `pageParam` 必填；`pageSize` 默认 10，**最大 200**；排序字段 `trialYearMonthDate`；过滤条件支持 `caseTitle`、`caseNo`、`referLevel`（其他/参考/指导性，默认"其他"即普通案例）。返回 `caseResult[].caseDomain`，含案号、案由、争议焦点、核心事实、本院认为、裁判结果、`trialCourt` 法院信息、`similarity` 相似度等。

> **注意**：`RunSearchLawQuery` 的接口说明称响应为 SSE 流式，但返回参数与示例是完整的分页 JSON（`totalCount`、`currentPage`）；`RunSearchCaseFullText` 则未声明流式。集成前建议实测响应 `Content-Type`，不要仅依据文字描述选择解析方式。

### 合同抽取

`RunContractExtract`：`fileOssUrl` 必填（公网可访问的文件链接）；`fieldsToExtract[]` 指定 `extractItem`（字段名）、`desc`（字段描述）、`option[]`（固定枚举候选值）。返回 `data.contractText` 与 `data.extractResult[]`，每项含 `value[].data`（抽取值）和 `value[].originalText`（原文出处）。

## 计费

参见 [通义法睿计费说明](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/billing-for-tongyi-farui-1.md)。两种模式互不相同：

**按量后付费**（API 调用适用，开通免费、按实际调用结算，按小时计费、月初汇总上月账单）：

| 应用 | 单价 | 免费额度 |
| --- | --- | --- |
| 合同审查 | 4 元/页 | 100 页 |
| 法律咨询 | 0.7 元/次 | 100 次（三项共享） |
| 案例检索 | 0.8 元/次 | 同上 |
| 法规检索 | 0.3 元/次 | 同上 |

页数口径：每页约 1000 字，超过 1000 字但不足 1500 字按 1 页计。合同审查接口的 `Usage.input` + `Usage.unit=page` 即为计费页数。

**预付费包年包月**：面向控制台产品使用，合同审查分体验/基础/标准/专业/旗舰版（免费 ~ 80,000 元/月），法律研究分体验/基础/专业/旗舰版（免费 ~ 6,000 元/月），各版本有份数/次数额度。企业版可购增购包（合同审查 500 元/10 份，法律研究 100 元/200 次）。

> **注意**：加油包有效期依附主版本，主版本到期或续费后加油包均不可用，需在主版本有效期内用完。另外，预付费额度与按量后付费额度是两套体系，购买包年包月不等于 API 调用免费。

## 限制与注意事项

- **地域单一**：目前只有 `cn-beijing` 公网接入点，无 VPC 地址，跨地域/内网调用需自行解决网络链路。
- **权限双重校验**：AK 有效 + 百炼工作空间权限，二者缺一都会失败；`workspaceId` 在部分接口标注为"否"，但它是路径参数，实际必须提供（`RunContractResultGeneration` 已明确标为必填）。
- **异步解析**：`CreateTextFile` 返回成功仅代表上传成功，不代表解析完成，需处理排队等待。
- **规则依赖**：跳过规则生成直接调结果生成时，必须自带 `customRules`，否则无输出。
- **返回结构分叉**：法律咨询的 `deepThink` 开关会改变返回字段（`ResponseMarkdown` vs `contents`），客户端需兼容两条链路。
- **接口演进**：据 [版本说明](../../raw/_short/api-farui-2024-06-28-changeset-a9b08d66d68f45b0.md)，2025-11-13 `CreateTextFile` 入参与返回结构变更、`RunContractResultGeneration` 返回结构变更；2025-12-13 新增 `RunContractExtract`。升级 SDK 时注意这两次不兼容变更。
- **调试**：各接口均可在 OpenAPI Explorer 直接运行并自动生成 SDK 示例代码；错误码统一查阅 FaRui 错误中心。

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


