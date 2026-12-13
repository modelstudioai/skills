# agent development tongyi farui

通义法睿是以千问为基座、经法律行业数据与知识训练的法律行业大模型应用，在百炼应用广场中以「应用 + OpenAPI」形式提供法律咨询、合同审查、法规/案例检索、合同抽取等能力。开发者通过 `FaRui/2024-06-28` 版本的 OpenAPI（ROA 风格）调用，所有接口均以百炼工作空间 ID 作为路径前缀，多数生成类接口以 SSE 流式返回。本页汇总能力矩阵、接入方式、关键参数、计费与已知限制。

## 能力与接口对应关系

产品侧描述的场景与已开放的 OpenAPI 并非一一对应，详见 [通义法睿](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui.md) 与 [API概览](../../raw/_short/api-farui-2024-06-28-overview-d39a6123d7feb702.md)。

| 能力 | OpenAPI | 请求路径（POST） | 返回形式 |
| --- | --- | --- | --- |
| 法律咨询 | RunLegalAdviceConsultation | `/{workspaceId}/farui/legalAdvice/consult` | SSE |
| 上传合同文件 | CreateTextFile | `/{WorkspaceId}/data/textFile` | 同步 JSON |
| 生成审查规则 | RunContractRuleGeneration | `/{workspaceId}/farui/contract/rule/genarate` | SSE（增量） |
| 生成审查结果 | RunContractResultGeneration | `/{workspaceId}/farui/contract/result/genarate` | SSE（增量） |
| 法规检索 | RunSearchLawQuery | `/{workspaceId}/farui/search/law/query` | 分页 JSON |
| 案例检索 | RunSearchCaseFullText | `/{workspaceId}/farui/search/case/fulltext` | 分页 JSON |
| 合同抽取 | RunContractExtract | `/{workspaceId}/pop/contract/extraction` | 同步 JSON |

> **注意**：产品介绍中列出的「文本阅读」「文书生成」两项场景在当前 API 目录中没有对应 OpenAPI；而「合同抽取」有 API 但未出现在产品场景表中。集成前请以 [API目录](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/api-reference/api-farui-2024-06-28-dir.md) 为准，不要按产品文案假设接口存在。

> **注意**：合同审查两个接口的路径末段在官方文档中拼写为 `genarate`（非 `generate`），请照原样拼接，勿自行"纠正"。

## 接入准备

1. **开通服务**：所有接口均要求先开通法睿「按量后付费」商品（开通免费，仅调用产生费用）。
2. **身份凭证**：使用 AccessKey / AccessKeySecret 调用。建议创建仅具备 API 访问权限的 RAM 用户并按最小权限原则配置策略，避免使用主账号 AK。
3. **工作空间权限**：调用方需具备阿里云百炼平台对应工作空间（`workspaceId`，形如 `llm-9w5y60lseff0jiqm`）的权限。
4. **SDK**：官方提供多语言预置 SDK，可在 OpenAPI Explorer 中调试并自动生成示例代码；自签名对接复杂度高（官方估计约 5 个工作日），建议优先用 SDK。
5. **接入点**：目前仅开放华北2（北京），公网地址 `farui.cn-beijing.aliyuncs.com`，无 VPC 接入地址，见 [服务接入点](../../raw/_short/api-farui-2024-06-28-endpoint-1f8185e3f350dda3.md)。

> **注意**：[RunContractExtract](../../raw/_short/api-farui-2024-06-28-runcontractextract-9e69183201fa901b.md) 的 `regionId` 示例值为 `cn-hangzhou`，与服务接入点表中唯一的 `cn-beijing` 不一致。以接入点表为准，`regionId` 建议留空或按实际开通地域填写。

## 关键参数

### 公共参数

| 参数 | 说明 |
| --- | --- |
| `workspaceId` | 百炼工作空间 ID，路径参数 |
| `appId` | 应用 ID，枚举值固定为 `farui` |
| `stream` | 是否流式输出，生成类接口通常传 `true` |
| `assistant.type` / `version` | 智能体类型与版本，如 `legal_advice_consult` / `contract_examime`，版本示例 `1.0.0` |
| `thread.messages[]` | 上下文消息，`role` 取 `user` / `assistant` / `system`，`content` 为文本 |

> **注意**：多数接口文档把 `workspaceId` 标为"非必填"，但它是 URL 路径占位符，实际不可省略（RunContractResultGeneration 已明确标为必填）。按必填处理。

### 法律咨询

参见 [RunLegalAdviceConsultation - 法律咨询](../../raw/_short/api-farui-2024-06-28-runlegaladviceconsultation-327b91e6b1a55929.md)。

- `extra.deepThink`（boolean）：开启深度思考；`extra.onlineSearch`（boolean）：开启联网检索。`extra` 不传时保持旧版返回结构。
- 返回分两条链路：
  - **非深度思考**：`ResponseMarkdown` 为答案正文，配合 `Round`、`Status`。
  - **深度思考**：`contents` 为 JSON 字符串数组，按 `contentType` 区分 `deepThink`（思考过程）、`text`（回答）、`referenceList`（引用，含 `caseList` 案例、`lawList` 法规、`searchList` 网络资料，后者需打开联网开关）。
- `Usage.InputTokens` / `OutputTokens` 给出 token 用量（注意计费按次，不按 token）。

客户端需按 `extra` 是否传入分别实现两套解析逻辑，不能只解析 `ResponseMarkdown`。

### 合同审查（三步流水线）

1. **CreateTextFile**：传 `TextFileName`（带后缀）、`TextFileUrl`（可下载 URL）；返回 `TextFileId`。若需直接上传本地文件，使用 SDK 的 `CreateFileAdvanceRequest`。`ClientToken` 用于幂等（仅 ASCII）。合同比对场景：第一次上传返回 `ContractId`，第二次上传标准文档时回传该 `ContractId`。
2. **RunContractRuleGeneration**：传 `assistant.metaData.fileId`、`position`（`0` 中立 / `1` 甲方 / `2` 乙方），SSE 增量返回 `Output.ruleTaskId` 与 `rules[]`（`ruleSequence`、`ruleTag`、`ruleTitle`、`riskLevel` ∈ high/medium/low）。
3. **RunContractResultGeneration**：传 `fileId`、`position`，以及规则来源——`rules`、`ruleTaskId`、`customRuleConfig.customRules` **三者至少提供其一**，全部省略无法生成结果。自定义规则字段为 `ruleTitle` / `ruleDesc` / `riskLevel`。

审查结果 `Output.result` 关键字段：`examineBrief`（概述）、`examineResult`（结论）、`riskLevel`、`subRisks[]`（`originalContent` 原文、`resultContent` 修改后文本、`resultType` ∈ 需修改/需删除/需新增/通过、`riskBrief`、`riskClause`、`riskExplain`；`standardOriginalContent` 仅合同比对模式返回）、`resultTaskId`。用量以 `Usage.input` + `unit=page` 表示。

细节见 [RunContractResultGeneration](../../raw/_short/api-farui-2024-06-28-runcontractresultgeneration-92c4ff736dce7460.md) 与 [CreateTextFile - 上传合同审查文件](../../raw/_short/api-farui-2024-06-28-createtextfile-a9c9a2221dac788c.md)。

### 检索服务

| 参数 | 法规检索 RunSearchLawQuery | 案例检索 RunSearchCaseFullText |
| --- | --- | --- |
| `query` | 必填，待查询问题 | 必填，待查询问题 |
| `queryKeywords` | 关键词数组 | 关键词数组 |
| `pageParam` | 非必填；`pageSize` 默认 10，**最大 50** | **必填**；`pageSize` 默认 10，**最大 200** |
| `filterCondition` | `lawName` 法规名称 | `caseTitle`、`caseNo`、`referLevel`（其他/参考/指导性，默认"其他"） |
| 排序 | 返回 `sortKeyAndDirection`：`similarity`、`releaseYearMonthDate` | 请求 `sortKeyAndDirection`，如 `{"trialYearMonthDate":"desc"}` |

法规结果核心字段：`lawDomain`（`lawName`、`lawOrder` 法条名、`lawId`/`lawItemId`、`issuingOrgan`、`potencyLevel` 效力级别、`implementYearMonthDate`、`timeliness` 时效性、`abolitionBasis`/`invalidBasis`/`modifyBasis`）、`lawSourceContent` 正文、`similarity` 相似度。案例结果核心字段：`caseDomain`（`caseNo`、`caseTitle`、`caseCause`、`disputeFocus` 争议焦点、`keyfacts` 核心事实、`courtThink` 本院认为、`verdict` 裁判结果、`trialCourt`、`trialDate`、`referLevel`/`caseLevel`）、`sourceContent` 文书正文、`similarity`。

> **注意**：[RunSearchLawQuery - 法规检索](../../raw/_short/api-farui-2024-06-28-runsearchlawquery-b37e8e210b80874b.md) 的"接口说明"声称响应为 SSE 流式，但其返回参数与示例均为一次性分页 JSON（`data.lawResult` + `totalCount`），且同目录的案例检索接口未作流式声明。按同步 JSON 实现解析，并对 SSE 响应做兼容兜底。

### 合同抽取

- `fileOssUrl`（必填）：公网可访问的文件 OSS 链接。
- `fieldsToExtract[]`：`extractItem` 字段名、`desc` 字段描述、`option[]` 固定枚举值（用于收敛取值，如金额类型）。
- 返回 `data.contractText` 与 `data.extractResult[]`，每项含 `extractItem`、`option`、`desc` 及 `value[]`（`data` 抽取值、`originalText` 原文出处），便于回溯校验。

## 计费

两种模式，见 [通义法睿计费说明](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/billing-for-tongyi-farui-1.md)。

**按量后付费**（API 集成常用，开通免费、按实际调用计费、按小时计费周期、月初结算上月用量）：

| 应用 | 单价 | 免费额度 |
| --- | --- | --- |
| 合同审查 | 4 元/页 | 100 页 |
| 法律咨询 | 0.7 元/次 | 100 次（三项共享该额度口径） |
| 案例检索 | 0.8 元/次 | 同上 |
| 法规检索 | 0.3 元/次 | 同上 |

页数口径：每页约 1000 字，超过 1000 字但不足 1500 字按 1 页计。

**预付费包年包月**：合同审查分体验/基础/标准/专业/旗舰版（体验版免费 3 份；基础版 1,000 元/月或 10,000 元/年；旗舰版 80,000 元/月或 800,000 元/年），增购包 500 元/10 份。法律研究分体验/基础/专业/旗舰版（体验版免费 10 次；基础版 100 元/月或 1,000 元/年；旗舰版 6,000 元/月或 60,000 元/年），增购包 100 元/200 次。增购包有效期受主版本约束，主版本到期或续费后加油包均不可用。

> **注意**：预付费按「份/次」计量、后付费按「页/次」计量，两套额度不可直接换算；且预付费的「法律研究」与后付费的「法律咨询/案例检索/法规检索」并非同名计费项。另外，后付费价目表未列出「合同抽取」单价，而该接口已于 2025-12-13 新增，上线前请向官方确认其计费口径。

## 限制与注意事项

- **地域限制**：仅 `cn-beijing` 提供公网接入，无 VPC 地址；跨地域调用需自行处理网络与延迟。
- **文件解析异步排队**：CreateTextFile 成功后系统自动解析，队列较长时需等待。拿到 `TextFileId` 不代表解析完成，调用规则/结果生成前应做重试与退避。
- **规则依赖**：RunContractResultGeneration 必须携带 `rules` / `ruleTaskId` / `customRuleConfig.customRules` 之一，`rules` 至少一条。
- **流式解析**：法律咨询与合同审查两接口为 SSE 增量返回，`rules[]`、`result` 会分片下发，客户端需按 `ruleSequence` / `resultTaskId` 做合并去重。
- **权限与授权**：各接口"授权信息"均为"暂无授权信息透出"，即无法用细粒度 RAM Action 精确授权，只能通过工作空间权限 + AK 管控，需在应用层自行做访问控制。
- **接口演进**：2025-11-13 CreateTextFile 入参与返回结构变更、RunContractResultGeneration 返回结构变更；2025-12-13 新增 RunContractExtract。详见 [版本说明](../../raw/_short/api-farui-2024-06-28-changeset-a9b08d66d68f45b0.md)，升级 SDK 后需回归解析逻辑。
- **结果可靠性**：法规检索返回的 `timeliness` 可能为「已废止/失效」，务必结合 `abolitionBasis`、`invalidBasis`、`implementYearMonthDate` 过滤；模型输出（咨询建议、审查结论、抽取值）应作为辅助参考并由专业人员复核，抽取场景可用 `originalText` 回溯原文。
- **错误处理**：统一关注 `Success`/`success`、`Code`/`code`、`Message`/`message` 与 `RequestId`；注意不同接口字段大小写不一致（生成类多为大驼峰，检索/抽取类多为小驼峰），错误码参见官方错误中心。

## 来源文档

- [通义法睿](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-farui)
- [通义法睿计费说明](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/billing-for-tongyi-farui-1.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-for-tongyi-farui-1)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference)
- [API概览](../../raw/_short/api-farui-2024-06-28-overview-d39a6123d7feb702.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-overview)
- [API目录](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/api-reference/api-farui-2024-06-28-dir.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir)
- [服务接入点](../../raw/_short/api-farui-2024-06-28-endpoint-1f8185e3f350dda3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-endpoint)
- [RunLegalAdviceConsultation - 法律咨询](../../raw/_short/api-farui-2024-06-28-runlegaladviceconsultation-327b91e6b1a55929.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runlegaladviceconsultation)
- [法律咨询](../../raw/_short/api-farui-2024-06-28-dir-legal-advice-4037ae689d6c4518.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-legal-advice)
- [合同审查](../../raw/_short/api-farui-2024-06-28-dir-contract-review-c0d55af4009beceb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-contract-review)
- [RunContractRuleGeneration - 生成合同审查规则](../../raw/_short/api-farui-2024-06-28-runcontractrulegeneration-22c0a99af7786d5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractrulegeneration)
- [CreateTextFile - 上传合同审查文件](../../raw/_short/api-farui-2024-06-28-createtextfile-a9c9a2221dac788c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-createtextfile)
- [RunContractResultGeneration](../../raw/_short/api-farui-2024-06-28-runcontractresultgeneration-92c4ff736dce7460.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractresultgeneration)
- [搜索服务](../../raw/_short/api-farui-2024-06-28-dir-search-services-97c797dac5cb5a84.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-search-services)
- [RunSearchLawQuery - 法规检索](../../raw/_short/api-farui-2024-06-28-runsearchlawquery-b37e8e210b80874b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runsearchlawquery)
- [RunSearchCaseFullText - 案例检索](../../raw/_short/api-farui-2024-06-28-runsearchcasefulltext-827ee74679ff24fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runsearchcasefulltext)
- [RunContractExtract](../../raw/_short/api-farui-2024-06-28-runcontractextract-9e69183201fa901b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractextract)
- [合同抽取](../../raw/_short/api-farui-2024-06-28-dir-contract-extraction-19a9c6675774c324.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-contract-extraction)
- [版本说明](../../raw/_short/api-farui-2024-06-28-changeset-a9b08d66d68f45b0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-changeset)


