# agent development tongyi farui

通义法睿（FaRui）是百炼应用广场中以千问为基座、经法律行业数据训练的法律大模型应用，通过 `FaRui/2024-06-28` 版本的 OpenAPI 对外提供法律咨询、案例检索、法规检索、合同审查与合同抽取能力。本文面向需要通过 API 集成法睿能力的开发者，梳理接口清单、关键参数、调用流程与计费/限制事项。产品能力定义见 [通义法睿](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui.md)。

## 一、能力与接口清单

产品侧宣称的场景包括法律咨询、案例检索、法律法规检索、文本阅读、文书生成、合同审查；当前 OpenAPI 已开放的接口如下（见 [API概览](../../raw/_short/api-farui-2024-06-28-overview-d39a6123d7feb702.md)）：

| 分类 | API | 请求路径（POST） | 响应形式 |
| --- | --- | --- | --- |
| 法律咨询 | RunLegalAdviceConsultation | `/{workspaceId}/farui/legalAdvice/consult` | SSE 流式 |
| 合同审查 | CreateTextFile | `/{WorkspaceId}/data/textFile` | 同步 JSON |
| 合同审查 | RunContractRuleGeneration | `/{workspaceId}/farui/contract/rule/genarate` | SSE 流式 |
| 合同审查 | RunContractResultGeneration | `/{workspaceId}/farui/contract/result/genarate` | SSE 流式 |
| 搜索服务 | RunSearchLawQuery | `/{workspaceId}/farui/search/law/query` | 同步 JSON（分页） |
| 搜索服务 | RunSearchCaseFullText | `/{workspaceId}/farui/search/case/fulltext` | 同步 JSON（分页） |
| 合同抽取 | RunContractExtract | `/{workspaceId}/pop/contract/extraction` | 同步 JSON |

> **注意**：产品介绍中的「文本阅读」「文书生成」在 API 目录中暂无对应 OpenAPI；合同审查规则/结果接口的路径拼写为 `genarate`（原文如此，非 `generate`），集成时须按文档原样拼接，不要自行"纠正"。

## 二、接入准备

1. **开通服务**：所有接口均要求先开通法睿的**按量后付费**商品（开通本身免费，不调用不计费）。
2. **身份凭证**：使用阿里云 AccessKey / AccessSecret 调用。建议创建仅具备 API 访问权限的 RAM 用户并按最小权限原则配置策略，避免主账号 AK 泄露。
3. **工作空间权限**：调用需要百炼平台工作空间（`workspaceId`，形如 `llm-9w5y60lseff0jiqm`）的权限。
4. **签名与 SDK**：本产品 OpenAPI 采用 **ROA** 签名风格，官方提供多语言预置 SDK，优先使用 SDK；自签名复杂度高（官方估计约 5 个工作日），建议先通过服务钉钉群（147535001692）获取指导。
5. **接入点**：目前仅公布华北2（北京）`cn-beijing`，公网地址 `farui.cn-beijing.aliyuncs.com`，未提供 VPC 接入地址，详见 [服务接入点](../../raw/_short/api-farui-2024-06-28-endpoint-1f8185e3f350dda3.md)。

> **注意**：[RunContractExtract](../../raw/_short/api-farui-2024-06-28-runcontractextract-9e69183201fa901b.md) 的 `regionId` 示例值为 `cn-hangzhou`，与服务接入点文档中唯一的 `cn-beijing` 不一致。以接入点文档为准，或在实际调用中验证地域参数。

## 三、关键参数

### 3.1 通用参数

| 参数 | 说明 |
| --- | --- |
| `workspaceId` | 路径参数，百炼工作空间 ID。多数接口表格标注"否"，但作为路径占位符实际必须提供 |
| `appId` | 应用 ID，枚举值固定为 `farui` |
| `stream` | 是否流式输出，生成类接口通常传 `true` |
| `assistant.type` / `version` | 智能体类型与版本，如 `legal_advice_consult`、`contract_examime`（原文拼写）、`1.0.0` |
| `thread.messages[]` | 上下文消息，`role` 取 `user` / `assistant` / `system`，`content` 为文本 |

### 3.2 法律咨询：深度思考与联网检索

`extra.deepThink`、`extra.onlineSearch` 控制是否深度思考、是否联网检索；**不传 `extra` 则保持旧版返回结构**。返回结构随之分叉（见 [RunLegalAdviceConsultation - 法律咨询](../../raw/_short/api-farui-2024-06-28-runlegaladviceconsultation-327b91e6b1a55929.md)）：

- 非深度思考链路：读取 `ResponseMarkdown`，配合 `Round`、`Status`、`Usage.InputTokens/OutputTokens`。
- 深度思考链路：读取 `contents`，按 `contentType` 区分：
  - `deepThink`：思考过程；
  - `text`：正式回答；
  - `referenceList`：引用，含 `caseList`（案例）、`lawList`（法规，含 `lawId`/`lawItemId`）、`searchList`（网络资料，需 `onlineSearch=true`）。

### 3.3 合同审查：立场与规则

- `position`：审查立场，`0`=中立、`1`=甲方、`2`=乙方。
- `metaData.fileId`：CreateTextFile 返回的 `TextFileId`。
- `riskLevel`：`high` / `medium` / `low`。
- 生成审查结果时，**`rules`、`ruleTaskId`、`customRuleConfig.customRules` 三者至少提供其一**，全部省略无法生成结果（见 [RunContractResultGeneration](../../raw/_short/api-farui-2024-06-28-runcontractresultgeneration-92c4ff736dce7460.md)）。
- 自定义规则字段：`ruleTitle`、`ruleDesc`、`riskLevel`；模型规则字段：`ruleSequence`、`ruleTag`、`ruleTitle`、`riskLevel`。
- 结果字段：`examineResult`（如"需要修改"）、`examineBrief`、`subRisks[]`（`originalContent`、`resultContent`、`resultType` 取 需修改/需删除/需新增/通过、`riskBrief`、`riskClause`、`riskExplain`）。
- 合同比对模式下，`subRisks[].standardOriginalContent` 才有值。

### 3.4 检索类：分页与过滤

| 项 | RunSearchLawQuery | RunSearchCaseFullText |
| --- | --- | --- |
| `query` | 必填 | 必填 |
| `pageParam` | 选填 | **必填** |
| `pageSize` | 默认 10，**最大 50** | 默认 10，**最大 200** |
| 排序 | `similarity`、`releaseYearMonthDate`（desc/asc） | `trialYearMonthDate`（desc/asc） |
| 过滤 | `filterCondition.lawName` | `caseTitle`、`caseNo`、`referLevel`（其他/参考/指导性，默认"其他"） |
| 其他 | `queryKeywords[]` 关键词 | `queryKeywords[]` 关键词 |

法规结果核心字段：`lawDomain`（`lawName`、`lawOrder`、`lawSourceContent`、`timeliness`、`potencyLevel`、`issuingOrgan`、`implementYearMonthDate`、`abolitionBasis` 等）、`similarity`、`totalCount`。案例结果核心字段：`caseDomain`（`caseNo`、`caseTitle`、`caseCause`、`disputeFocus`、`keyfacts`、`courtThink`、`verdict`、`sourceContent`、`trialCourt` 等）、`similarity`、`caseLevel`。

> **注意**：法规检索返回的 `timeliness` 可能为"已废止/失效"，业务侧必须校验时效性并结合 `abolitionBasis`/`invalidBasis` 过滤，不能直接把命中法条当作现行有效依据。

### 3.5 合同抽取

`fileOssUrl`（必填，公网可访问的 OSS 链接）+ `fieldsToExtract[]`（`extractItem` 字段名、`option` 固定枚举值、`desc` 字段描述）。返回 `data.contractText` 与 `extractResult[].value[]`（`data` 抽取值、`originalText` 原文定位）。

## 四、典型使用方式

### 4.1 法律咨询（SSE）

```text
POST /{workspaceId}/farui/legalAdvice/consult
{
  "appId": "farui",
  "stream": true,
  "assistant": { "type": "legal_advice_consult", "version": "1.0.0" },
  "thread": { "messages": [ { "role": "user", "content": "借款逾期未还，能否主张利息？" } ] },
  "extra": { "deepThink": true, "onlineSearch": true }
}
```

客户端需按 SSE 增量消费，并根据是否开启 `deepThink` 选择解析 `ResponseMarkdown` 或 `contents`。

### 4.2 合同审查（三步流水线）

1. **上传文件** —— [CreateTextFile - 上传合同审查文件](../../raw/_short/api-farui-2024-06-28-createtextfile-a9c9a2221dac788c.md)：传 `TextFileName`（带后缀）+ `TextFileUrl`（可下载 URL），返回 `TextFileId`。直接上传本地文件请使用 SDK 的 `CreateFileAdvanceRequest`。可用 `ClientToken`（ASCII）保证幂等。
   - 合同比对：第一次上传返回 `ContractId`，第二次上传标准文档时回传该 `ContractId`。
2. **生成规则** —— [RunContractRuleGeneration - 生成合同审查规则](../../raw/_short/api-farui-2024-06-28-runcontractrulegeneration-22c0a99af7786d5f.md)：传 `fileId` + `position`，SSE 增量返回 `Output.ruleTaskId` 与 `Output.rules[]`。
3. **生成结果** —— RunContractResultGeneration：传 `fileId` + `position` + 规则（`ruleTaskId` 或 `rules` 或 `customRules`），SSE 增量返回 `Output.result` 与 `resultTaskId`。

> **注意**：文件上传后系统自动解析，且**解析存在排队机制**，队列较长时需等待。步骤 2 前应确认解析完成，不要上传后立即发起规则生成。

### 4.3 检索与抽取

- 法规检索：`query` 描述问题，可选 `queryKeywords` 与 `filterCondition.lawName` 收敛范围，按 `pageSize<=50` 分页。
- 案例检索：`pageParam` 必填；需要指导性案例时设置 `filterCondition.referLevel="指导性"`。
- 合同抽取：直接给 OSS 链接与字段定义，无需先走 CreateTextFile。

## 五、计费

法睿有两套独立商品，API 调用走**按量后付费**（见 [通义法睿计费说明](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/billing-for-tongyi-farui-1.md)）：

| 应用 | 单价 | 免费额度 |
| --- | --- | --- |
| 合同审查 | 4 元/页 | 100 页（开通即得） |
| 法律咨询 | 0.7 元/次 | 100 次（三项共享该额度口径） |
| 案例检索 | 0.8 元/次 | 同上 |
| 法规检索 | 0.3 元/次 | 同上 |

- 页数口径：每页约 1000 字，超过 1000 字但不足 1500 字按 1 页计。合同审查接口的 `Usage.input` + `unit=page` 即为计费页数。
- 计费周期文档表述为"按小时计费"，同时说明"按量计费每月初对上个月总使用量进行计费"。

> **注意**：计费文档中"按小时计费"与"每月初对上月总用量计费"两处表述不一致，实际结算节奏请以账单为准。此外，计费表未列出 **合同抽取（RunContractExtract）** 的价格，该接口于 2025-12-13 才新增，接入前需向官方确认计费口径。

预付费包年包月为另一套商品，按版本划分额度：合同审查体验版免费 3 份/月，基础版 1,000 元/月（17 份）至旗舰版 80,000 元/月（1800 份）；法律研究体验版免费 10 次/月，基础版 100 元/月至旗舰版 6,000 元/月。企业版可购增购包（合同审查 500 元/10 份、法律研究 100 元/200 次），**加油包有效期依附主版本，主版本到期或续费后加油包均不可用**。

> **注意**：预付费包年包月的额度与 OpenAPI 调用所需的后付费服务不是同一商品；各 API 文档均明确要求"开通法睿商品相关的后付费服务"，仅购买预付费套餐不代表 API 可直接调用。

## 六、限制与注意事项

- **地域限制**：仅 `cn-beijing` 公网接入，无 VPC 地址，内网/合规部署场景需提前评估。
- **权限**：需同时具备阿里云 AK 与百炼工作空间权限；接口暂无 RAM 授权信息透出，无法按 API 粒度做精细授权。
- **流式处理**：法律咨询、合同规则/结果生成均为 SSE，需实现增量拼接、超时与断流重试；`stream=false` 与 SSE 说明并存，建议统一按流式实现。
- **幂等**：仅 CreateTextFile 提供 `ClientToken`；未指定时系统用 RequestId 兜底，而每次请求 RequestId 可能不同，重试务必自行传入固定 `ClientToken`。
- **字段类型不一致**：CreateTextFile 文档中 `ContractId` 声明为 string，示例 JSON 中却是数字 `11123`；`Success` 示例写作 `True`。反序列化时建议做宽松类型兼容。
- **结果不可直接作为法律意见**：模型输出的法条、案号、修改建议需人工复核，尤其注意法规时效性与案例相似度（`similarity`）。
- **文件来源**：`TextFileUrl` / `fileOssUrl` 必须公网可访问，注意链接有效期与敏感合同的访问控制。

## 七、版本变更

依据 [版本说明](../../raw/_short/api-farui-2024-06-28-changeset-a9b08d66d68f45b0.md)：

| 时间 | 变更 |
| --- | --- |
| 2025-12-13 | 新增 `RunContractExtract`（合同抽取） |
| 2025-11-13 | `CreateTextFile` 入参与返回结构变更；`RunContractResultGeneration` 返回结构变更 |

> **注意**：2025-11-13 的结构性变更意味着旧 SDK/旧解析代码可能失效，升级 SDK 版本并回归合同审查链路的字段解析。

## 来源文档

- [通义法睿计费说明](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/billing-for-tongyi-farui-1.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-for-tongyi-farui-1)
- [通义法睿](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-farui)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference)
- [服务接入点](../../raw/_short/api-farui-2024-06-28-endpoint-1f8185e3f350dda3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-endpoint)
- [法律咨询](../../raw/_short/api-farui-2024-06-28-dir-legal-advice-4037ae689d6c4518.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-legal-advice)
- [API目录](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/api-reference/api-farui-2024-06-28-dir.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir)
- [RunLegalAdviceConsultation - 法律咨询](../../raw/_short/api-farui-2024-06-28-runlegaladviceconsultation-327b91e6b1a55929.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runlegaladviceconsultation)
- [合同审查](../../raw/_short/api-farui-2024-06-28-dir-contract-review-c0d55af4009beceb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-contract-review)
- [CreateTextFile - 上传合同审查文件](../../raw/_short/api-farui-2024-06-28-createtextfile-a9c9a2221dac788c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-createtextfile)
- [RunContractRuleGeneration - 生成合同审查规则](../../raw/_short/api-farui-2024-06-28-runcontractrulegeneration-22c0a99af7786d5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractrulegeneration)
- [API概览](../../raw/_short/api-farui-2024-06-28-overview-d39a6123d7feb702.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-overview)
- [RunSearchLawQuery - 法规检索](../../raw/_short/api-farui-2024-06-28-runsearchlawquery-b37e8e210b80874b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runsearchlawquery)
- [RunSearchCaseFullText - 案例检索](../../raw/_short/api-farui-2024-06-28-runsearchcasefulltext-827ee74679ff24fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runsearchcasefulltext)
- [RunContractResultGeneration](../../raw/_short/api-farui-2024-06-28-runcontractresultgeneration-92c4ff736dce7460.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractresultgeneration)
- [搜索服务](../../raw/_short/api-farui-2024-06-28-dir-search-services-97c797dac5cb5a84.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-search-services)
- [RunContractExtract](../../raw/_short/api-farui-2024-06-28-runcontractextract-9e69183201fa901b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractextract)
- [版本说明](../../raw/_short/api-farui-2024-06-28-changeset-a9b08d66d68f45b0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-changeset)
- [合同抽取](../../raw/_short/api-farui-2024-06-28-dir-contract-extraction-19a9c6675774c324.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-contract-extraction)


