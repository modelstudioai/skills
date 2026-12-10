# agent development tongyi farui

通义法睿（FaRui）是以千问为基座、经法律行业数据专门训练的法律大模型产品，在百炼平台以应用形式提供法律咨询、案例/法规检索、合同审查、合同抽取等能力。开发者通过 `FaRui/2024-06-28` 版本的 OpenAPI（ROA 签名风格）接入，多数接口以 SSE 流式返回结果。本页汇总其功能范围、API 清单、关键参数与计费限制。

## 支持的功能与对应 API

根据 [通义法睿](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui.md)，产品覆盖法律咨询、案例检索、法律法规检索、文本阅读、文书生成、合同审查六类场景；当前已开放的 OpenAPI 见 [API概览](../../raw/_short/api-farui-2024-06-28-overview-d39a6123d7feb702.md)：

| 分类 | API | 说明 | 响应方式 |
| --- | --- | --- | --- |
| 法律咨询 | `RunLegalAdviceConsultation` | 法律问题解答，支持深度思考与联网检索 | SSE |
| 合同审查 | `CreateTextFile` | 上传合同文件并解析，返回 `TextFileId` | 同步 |
| 合同审查 | `RunContractRuleGeneration` | 按文件 ID + 审查立场生成审查规则 | SSE |
| 合同审查 | `RunContractResultGeneration` | 按规则生成审查结果、风险项与修改建议 | SSE |
| 搜索服务 | `RunSearchLawQuery` | 法规法条语义检索，支持分页与筛选 | SSE |
| 搜索服务 | `RunSearchCaseFullText` | 裁判文书类案检索，支持排序与过滤 | 同步 |
| 合同抽取 | `RunContractExtract` | 按字段定义从合同中抽取结构化信息 | 同步 |

> **注意**：产品介绍中提到的「文本阅读」「文书生成」在 API 目录中暂无对应开放接口，目前仅能通过上述 API 集成其余能力。

## 接入准备

1. **开通服务**：调用任何接口前需开通法睿后付费商品（开通本身免费，按实际调用计费），详见下文计费部分。
2. **AccessKey**：使用阿里云账号或 RAM 用户的 AccessKey/AccessSecret 签名调用。官方建议使用最小权限的 RAM 用户，避免主账号 AK 泄露风险。
3. **工作空间权限**：所有接口均要求百炼平台工作空间（`workspaceId`，形如 `llm-xxxx`）权限，作为路径参数传入。
4. **SDK**：官方提供多语言预置 SDK，可在 OpenAPI Explorer 调试并自动生成示例代码；自签名对接复杂度高（官方估计约 5 个工作日），建议优先用 SDK。
5. **服务接入点**：目前仅华北2（北京）`cn-beijing`，公网地址 `farui.cn-beijing.aliyuncs.com`，未提供 VPC 接入地址。

请求语法统一为 ROA 风格 POST，例如：

```text
POST /{workspaceId}/farui/legalAdvice/consult      # 法律咨询
POST /{WorkspaceId}/data/textFile                  # 上传合同文件
POST /{workspaceId}/farui/contract/rule/genarate   # 生成审查规则
POST /{workspaceId}/farui/contract/result/genarate # 生成审查结果
POST /{workspaceId}/farui/search/law/query         # 法规检索
POST /{workspaceId}/farui/search/case/fulltext     # 案例检索
POST /{workspaceId}/pop/contract/extraction        # 合同抽取
```

> **注意**：审查规则/结果接口路径中的 `genarate` 为服务端实际拼写（非 `generate`），拼接 URL 时请照抄，勿"纠正"。

## 关键参数

### 通用参数

- `appId`：固定填 `farui`。
- `stream`：是否流式输出，SSE 接口建议 `true`。
- `assistant.type` / `version`：智能体类型与版本，如法律咨询为 `legal_advice_consult`、合同审查为 `contract_examime`（原文拼写），版本 `1.0.0`。
- `thread.messages[]`：对话上下文，`role` 取 `user` / `assistant` / `system`，`content` 为对话内容。

### 法律咨询（RunLegalAdviceConsultation）

参见 [RunLegalAdviceConsultation - 法律咨询](../../raw/_short/api-farui-2024-06-28-runlegaladviceconsultation-327b91e6b1a55929.md)：

- `extra.deepThink`（boolean）：开启深度思考；`extra.onlineSearch`（boolean）：开启联网检索。不传 `extra` 则保持旧版返回结构。
- 返回：非深度思考链路走 `ResponseMarkdown`；深度思考链路走 `contents`，按 `contentType` 区分 `deepThink`（思考过程）、`text`（回答）、引用列表（`caseList` 案例 / `lawList` 法规 / `searchList` 网络资料，后者需开启联网检索）。
- `Usage` 返回 `InputTokens` / `OutputTokens`。

### 合同审查三步流程

1. **上传文件** `CreateTextFile`：传 `TextFileUrl`（可下载的文件 URL）或经 SDK `CreateFileAdvanceRequest` 直传文件；返回 `TextFileId`。文件解析有排队机制，队列长时需等待解析完成后再进行后续步骤。合同比对场景下，第二次上传标准文档时携带首次返回的 `ContractId`。支持 `ClientToken` 幂等。
2. **生成规则** `RunContractRuleGeneration`：传 `metaData.fileId` 与 `position`（审查立场：`0`=中立、`1`=甲方、`2`=乙方），SSE 增量返回 `rules[]`（含 `riskLevel`：high/medium/low、`ruleSequence`、`ruleTag`、`ruleTitle`）及 `ruleTaskId`。
3. **生成结果** `RunContractResultGeneration`：传 `fileId`、`position`，以及规则来源——`rules`、`ruleTaskId`、`customRuleConfig.customRules` **三者至少提供其一**，全部省略将无法生成结果。自定义规则包含 `ruleTitle`、`ruleDesc`、`riskLevel`。返回 `examineBrief`（概述）、`examineResult`（结论）、`subRisks[]`（风险子项，含 `originalContent` 原文、`resultContent` 修改后文本、`resultType`：需修改/需删除/需新增/通过）。比对模式下额外返回 `standardOriginalContent`。

两个 Run 接口的 `Usage` 均按页计（`unit` 固定为 `page`）。

### 检索接口

- **法规检索**：`query` 必填；可选 `queryKeywords`、`filterCondition.lawName`、`pageParam`（`pageSize` 默认 10，最大 50）。返回法条正文、发文机关、施行/发布日期、时效性（如"已废止/失效"）、相似度等，支持按相似度或发布日期排序。
- **案例检索**：`query` 与 `pageParam` 必填；`pageSize` 默认 10，最高 200；可按 `trialYearMonthDate` 排序，按 `caseTitle`、`caseNo`、`referLevel`（其他/参考/指导性）过滤。返回争议焦点、核心事实、裁判理由、审理法院等结构化字段。

### 合同抽取（RunContractExtract）

`fileOssUrl` 必填（公网可访问的 OSS 链接）；`fieldsToExtract[]` 定义抽取字段：`extractItem`（字段名）、`option`（固定枚举值）、`desc`（字段描述）。返回 `extractResult[]`，每项含抽取值 `data` 与 `originalText` 原文定位。

## 计费

依据 [通义法睿计费说明](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/billing-for-tongyi-farui-1.md)，分两种模式：

**按量后付费**（API 集成常用，开通免费、按调用计费、按小时出账）：

| 应用 | 单价 | 免费额度 |
| --- | --- | --- |
| 合同审查 | 4 元/页 | 100 页 |
| 法律咨询 | 0.7 元/次 | 100 次（三项共享） |
| 案例检索 | 0.8 元/次 | 同上 |
| 法规检索 | 0.3 元/次 | 同上 |

页数口径：每页约 1000 字，超过 1000 字但不足 1500 字按 1 页计。

**预付费包年包月**：合同审查分体验/基础/标准/专业/旗舰五档（免费至 80,000 元/月），法律研究分体验/基础/专业/旗舰四档（免费至 6,000 元/月），按份数/次数限额；企业版可购增购包（合同审查 500 元/10 份，法律研究 100 元/200 次），增购包有效期依附主版本，主版本到期即失效。

> **注意**：按量计费表中未列出「合同抽取」（`RunContractExtract`）的单价，但该接口文档明确要求了解收费方式；集成前请向官方确认其计费口径。另外计费文档一处写"按小时计费"、另一处写"每月初对上月总使用量计费"，表述不一致，以账单实际结算为准。

## 限制与注意事项

- **地域限制**：仅 `cn-beijing` 提供接入点，无 VPC 内网地址，跨地域调用需走公网。
- **授权信息未透出**：各 API 文档均标注"当前 API 暂无授权信息透出"，RAM 精细化授权策略需咨询官方（服务钉钉群 147535001692）。
- **文件解析异步排队**：`CreateTextFile` 返回成功不代表解析完成，直接调用规则生成可能失败，需处理等待/重试逻辑。
- **参数必填标注偏松**：多数接口 `workspaceId`、`fileId` 等在文档中标为"否"，但实际为路径参数或业务必需（如 `RunContractResultGeneration` 的 `workspaceId` 标"是"，同类接口标"否"），建议一律传入。
- **接口演进**：据 [版本说明](../../raw/_short/api-farui-2024-06-28-changeset-a9b08d66d68f45b0.md)，2025-11-13 `CreateTextFile` 入参与返回结构、`RunContractResultGeneration` 返回结构发生变更；2025-12-13 新增 `RunContractExtract`。升级 SDK 时注意兼容性。
- **返回结构大小写不统一**：合同审查/法律咨询接口返回 `RequestId`/`Success`（首字母大写），检索/抽取接口返回 `requestId`/`success`（小写），反序列化时需分别建模。
- 完整错误码见阿里云 OpenAPI 错误中心（产品 `FaRui`，版本 `2024-06-28`）。

## 来源文档

- [通义法睿](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-farui)
- [通义法睿计费说明](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/billing-for-tongyi-farui-1.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-for-tongyi-farui-1)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference)
- [API概览](../../raw/_short/api-farui-2024-06-28-overview-d39a6123d7feb702.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-overview)
- [服务接入点](../../raw/_short/api-farui-2024-06-28-endpoint-1f8185e3f350dda3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-endpoint)
- [API目录](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/api-reference/api-farui-2024-06-28-dir.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir)
- [法律咨询](../../raw/_short/api-farui-2024-06-28-dir-legal-advice-4037ae689d6c4518.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-legal-advice)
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
- [RunLegalAdviceConsultation - 法律咨询](../../raw/_short/api-farui-2024-06-28-runlegaladviceconsultation-327b91e6b1a55929.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runlegaladviceconsultation)


