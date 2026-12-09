# agent development tongyi farui

通义法睿是百炼平台应用广场中的法律行业大模型应用，以千问为基座、经法律数据精调并结合 RAG 与法律 Agent 技术构建。它通过 `FaRui/2024-06-28` OpenAPI（ROA 签名风格）对外提供法律咨询、合同审查、法规/案例检索、合同抽取等能力，多数接口以 SSE 流式返回结果。本页汇总开发者接入所需的 API 清单、关键参数、调用方式与计费限制。

## 能力与对应 API

产品侧共六类场景：法律咨询、案例检索、法律法规检索、文本阅读、文书生成、合同审查（见 [通义法睿](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui.md)）。当前 OpenAPI 已覆盖其中的咨询、检索、合同审查，并额外提供合同抽取。

| 分类 | API | 请求路径 | 说明 |
| --- | --- | --- | --- |
| 法律咨询 | `RunLegalAdviceConsultation` | `POST /{workspaceId}/farui/legalAdvice/consult` | 多轮对话式法律问答，支持深度思考与联网检索 |
| 合同审查 | `CreateTextFile` | `POST /{WorkspaceId}/data/textFile` | 上传合同文件并异步解析，返回 `TextFileId` |
| 合同审查 | `RunContractRuleGeneration` | `POST /{workspaceId}/farui/contract/rule/genarate` | 按审查立场生成审查规则（SSE 增量） |
| 合同审查 | `RunContractResultGeneration` | `POST /{workspaceId}/farui/contract/result/genarate` | 依据规则生成审查结论与修改建议（SSE 增量） |
| 搜索服务 | `RunSearchLawQuery` | `POST /{workspaceId}/farui/search/law/query` | 法规法条语义检索，分页返回 |
| 搜索服务 | `RunSearchCaseFullText` | `POST /{workspaceId}/farui/search/case/fulltext` | 裁判文书类案检索，支持排序与过滤 |
| 合同抽取 | `RunContractExtract` | `POST /{workspaceId}/pop/contract/extraction` | 按自定义字段从合同中抽取结构化信息 |

完整清单见 [API概览](../../raw/_short/api-farui-2024-06-28-overview-d39a6123d7feb702.md)。

> **注意**：产品介绍中列出的「文本阅读」「文书生成」在现有 API 目录中没有对应接口，目前只能通过产品界面使用；如需 API 化请先确认能力是否已开放。

## 接入准备

1. **开通服务**：所有接口均要求先开通法睿后付费商品（开通本身免费，按实际调用计费）。
2. **AccessKey**：使用阿里云 AccessKey/AccessSecret 调用。建议创建仅具备 API 访问权限的 RAM 用户并按最小权限原则配置策略，不要直接使用主账号 AK。
3. **工作空间权限**：调用需具备百炼平台工作空间权限，`workspaceId`（形如 `llm-9w5y60lseff0jiqm`）作为路径参数传入。
4. **SDK**：官方提供多语言 SDK，可直接下载调用；自签名对接复杂度高（约 5 个工作日），不建议自行实现。
5. **接入点**：目前仅华北2（北京）`cn-beijing`，公网地址 `farui.cn-beijing.aliyuncs.com`，未提供 VPC 接入地址（见 [服务接入点](../../raw/_short/api-farui-2024-06-28-endpoint-1f8185e3f350dda3.md)）。

各接口均可在 OpenAPI Explorer 中在线调试并自动生成 SDK 示例代码。

## 关键参数

### 公共参数

- `appId`：固定填 `farui`。
- `stream`：布尔值，是否流式输出。咨询与合同审查类接口默认走 SSE。
- `assistant.type` / `assistant.version`：智能体类型与版本，法律咨询为 `legal_advice_consult`，合同审查为 `contract_examime`（文档原文拼写，照抄即可），版本示例 `1.0.0`。
- `thread.messages[]`：对话上下文，元素含 `content` 与 `role`（`user` / `assistant` / `system`）。

### 法律咨询

参见 [RunLegalAdviceConsultation - 法律咨询](../../raw/_short/api-farui-2024-06-28-runlegaladviceconsultation-327b91e6b1a55929.md)。

- `extra.deepThink`：开启深度思考。
- `extra.onlineSearch`：开启联网检索。
- 返回分两条链路：
  - 未开启深度思考：读取 `ResponseMarkdown`（纯文本回答）、`Round`、`Status`。
  - 开启深度思考：读取 `contents`，按 `contentType` 区分 `deepThink`（思考过程）、`text`（回答）、`referenceList`（引用，含 `caseList` 案例、`lawList` 法规、`searchList` 网络资料，后者需 `onlineSearch=true`）。
- `Usage.InputTokens` / `OutputTokens` 返回 token 用量。

> **注意**：`extra` 不传时保持旧版返回结构，即只有 `ResponseMarkdown`。若前端已按 `contents` 解析，务必显式传 `extra`，否则会取不到字段。

### 合同审查（三步流程）

1. **上传文件** `CreateTextFile`：传 `TextFileName`（带后缀）+ `TextFileUrl`（可下载 URL）；若需直接上传本地文件，使用 SDK 的 `CreateFileAdvanceRequest`。返回 `Data.TextFileId`。`ClientToken` 用于幂等，仅支持 ASCII。合同比对场景下，首次上传返回 `ContractId`，第二次上传标准文档时回传该值。
2. **生成规则** `RunContractRuleGeneration`：`assistant.metaData.fileId` + `position`（`0`=中立、`1`=甲方、`2`=乙方）。返回 `Output.ruleTaskId` 与增量 `rules[]`（`riskLevel` high/medium/low、`ruleSequence`、`ruleTag`、`ruleTitle`）。
3. **生成结果** `RunContractResultGeneration`：除 `fileId`、`position` 外，必须提供审查规则——`rules`、`ruleTaskId`、`customRuleConfig.customRules` **三者至少其一**，全部省略将无法生成结果。自定义规则项包含 `ruleTitle`、`ruleDesc`、`riskLevel`。

结果结构要点：`Output.result` 给出 `examineBrief`（概述）、`examineResult`（结论）、`riskLevel`；`subRisks[]` 逐条给出 `originalContent`（合同原文）、`resultContent`（修改后文本）、`resultType`（需修改/需删除/需新增/通过）、`riskBrief`、`riskClause`、`riskExplain`。合同比对模式下额外返回 `standardOriginalContent`。详见 [RunContractResultGeneration](../../raw/_short/api-farui-2024-06-28-runcontractresultgeneration-92c4ff736dce7460.md)。

### 检索服务

- `query`（必填）：自然语言问题；`queryKeywords`：关键词数组，辅助召回。
- `pageParam.pageSize`：法规检索默认 10、**最大 50**；案例检索默认 10、**最大 200**。案例检索的 `pageParam` 为必填。
- `filterCondition`：法规检索支持 `lawName`；案例检索支持 `caseTitle`、`caseNo`、`referLevel`（仅 `其他`/`参考`/`指导性`，默认 `其他`）。
- `sortKeyAndDirection`：案例检索可按 `trialYearMonthDate`（裁判日期）升降序；法规检索返回相似度与发布日期排序信息。
- 返回字段：法规侧重 `lawName`、`lawOrder`、`lawSourceContent`、`timeliness`（时效性）、`similarity`；案例侧重 `caseNo`、`disputeFocus`（争议焦点）、`keyfacts`（核心事实）、`courtThink`、`verdict`、`trialCourt`、`similarity`。

### 合同抽取

`fileOssUrl`（必填，公网可访问的文件链接）+ `fieldsToExtract[]`，每项含 `extractItem`（字段名）、`option`（固定枚举值）、`desc`（字段描述）。返回 `data.contractText` 与 `extractResult[]`，每个字段给出 `value[].data` 与 `value[].originalText`（原文出处），便于溯源校验。

## 计费

两种模式，详见 [通义法睿计费说明](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/billing-for-tongyi-farui-1.md)。

**按量后付费**（API 调用适用，按小时计费、月初结算上月用量）：

| 应用 | 单价 | 免费额度 |
| --- | --- | --- |
| 合同审查 | 4 元/页 | 100 页 |
| 法律咨询 | 0.7 元/次 | 100 次（三项共用） |
| 案例检索 | 0.8 元/次 | 同上 |
| 法规检索 | 0.3 元/次 | 同上 |

页数口径：每页约 1000 字，超过 1000 字但不足 1500 字按 1 页计。合同审查接口的 `Usage.input` + `unit=page` 即为计费页数。

**预付费包年包月**：合同审查分体验/基础/标准/专业/旗舰版（免费 ~ 80,000 元/月），法律研究分体验/基础/专业/旗舰版（免费 ~ 6,000 元/月），按份数或次数配额。企业版可购增购包（合同审查 500 元/10 份，法律研究 100 元/200 次），增购包有效期依附主版本，主版本到期后不可用。

> **注意**：按量后付费价目表中未列出「合同抽取」`RunContractExtract` 的单价，接入前请向官方确认计费口径，避免预算偏差。

## 限制与注意事项

- **地域单一**：仅 `cn-beijing` 提供接入点，跨地域调用需考虑网络延迟；无 VPC 内网地址。
- **文件解析异步排队**：`CreateTextFile` 返回成功仅代表上传成功，解析可能排队。拿到 `TextFileId` 后不要立即发起规则生成，需预留等待或重试逻辑。
- **SSE 解析**：咨询、规则生成、结果生成均为增量流式返回，客户端需按事件累积拼接，不能按单次 JSON 响应处理。
- **规则依赖**：跳过规则生成直接调结果生成时，必须自带 `customRuleConfig.customRules`，否则请求无效。
- **字段命名不一致**：`CreateTextFile` 用大写 `WorkspaceId`、返回 `RequestId`/`Success`（首字母大写），而检索与抽取接口返回 `requestId`/`success`（小写）。序列化时不要复用同一套 DTO。
- **拼写照抄**：路径中的 `genarate`、`assistant.type` 的 `contract_examime` 均为服务端既有拼写，请勿"纠正"。
- **版本变更**：2025-11-13 `CreateTextFile` 入参与返回结构变更、`RunContractResultGeneration` 返回结构变更；2025-12-13 新增 `RunContractExtract`。升级 SDK 前请核对 [版本说明](../../raw/_short/api-farui-2024-06-28-changeset-a9b08d66d68f45b0.md)。
- **结果仅供参考**：模型输出的法条引用、类案与修改建议需人工复核，尤其注意法规 `timeliness` 字段可能为「已废止/失效」。

## 来源文档

- [通义法睿](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-farui)
- [通义法睿计费说明](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/billing-for-tongyi-farui-1.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-for-tongyi-farui-1)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference)
- [API概览](../../raw/_short/api-farui-2024-06-28-overview-d39a6123d7feb702.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-overview)
- [法律咨询](../../raw/_short/api-farui-2024-06-28-dir-legal-advice-4037ae689d6c4518.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-legal-advice)
- [RunLegalAdviceConsultation - 法律咨询](../../raw/_short/api-farui-2024-06-28-runlegaladviceconsultation-327b91e6b1a55929.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runlegaladviceconsultation)
- [合同审查](../../raw/_short/api-farui-2024-06-28-dir-contract-review-c0d55af4009beceb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-contract-review)
- [CreateTextFile - 上传合同审查文件](../../raw/_short/api-farui-2024-06-28-createtextfile-a9c9a2221dac788c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-createtextfile)
- [RunContractRuleGeneration - 生成合同审查规则](../../raw/_short/api-farui-2024-06-28-runcontractrulegeneration-22c0a99af7786d5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractrulegeneration)
- [RunContractResultGeneration](../../raw/_short/api-farui-2024-06-28-runcontractresultgeneration-92c4ff736dce7460.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractresultgeneration)
- [搜索服务](../../raw/_short/api-farui-2024-06-28-dir-search-services-97c797dac5cb5a84.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-search-services)
- [RunSearchLawQuery - 法规检索](../../raw/_short/api-farui-2024-06-28-runsearchlawquery-b37e8e210b80874b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runsearchlawquery)
- [RunSearchCaseFullText - 案例检索](../../raw/_short/api-farui-2024-06-28-runsearchcasefulltext-827ee74679ff24fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runsearchcasefulltext)
- [合同抽取](../../raw/_short/api-farui-2024-06-28-dir-contract-extraction-19a9c6675774c324.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-contract-extraction)
- [RunContractExtract](../../raw/_short/api-farui-2024-06-28-runcontractextract-9e69183201fa901b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractextract)
- [版本说明](../../raw/_short/api-farui-2024-06-28-changeset-a9b08d66d68f45b0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-changeset)
- [API目录](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/api-reference/api-farui-2024-06-28-dir.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir)
- [服务接入点](../../raw/_short/api-farui-2024-06-28-endpoint-1f8185e3f350dda3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-endpoint)


