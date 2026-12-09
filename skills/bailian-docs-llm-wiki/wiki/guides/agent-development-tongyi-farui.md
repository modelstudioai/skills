# agent development tongyi farui

通义法睿（FaRui）是百炼平台应用广场中的法律行业大模型应用，以千问为基座，结合精调、强化学习、RAG 检索增强与法律 Agent 技术训练而成。它通过 `FaRui/2024-06-28` 版本的 OpenAPI 对外提供法律咨询、合同审查、法规/案例检索和合同抽取能力，开发者可用 AccessKey + SDK 直接集成到自己的业务系统中。本文汇总接入方式、接口清单、关键参数与计费限制。

## 能力范围

根据 [通义法睿](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui.md)，产品侧共定义六类场景：法律咨询、案例检索、法律法规检索、文本阅读、文书生成、合同审查。

> **注意**：产品介绍的六大场景中，「文本阅读」「文书生成」在当前 API 目录中没有对应接口；而 API 侧新增的「合同抽取」（`RunContractExtract`，2025-12-13 上线）未出现在产品场景表中。以 [API概览](../../raw/_short/api-farui-2024-06-28-overview-d39a6123d7feb702.md) 的实际接口清单为准做集成设计。

## 接入准备

| 项目 | 说明 |
| --- | --- |
| API 版本 | `FaRui/2024-06-28` |
| 签名风格 | ROA（RESTful），建议直接使用官方多语言 SDK，自签名成本高 |
| 服务接入点 | `farui.cn-beijing.aliyuncs.com`（华北2·北京，`cn-beijing`），仅公网地址，文档未提供 VPC 接入地址 |
| 鉴权 | 阿里云 AccessKey / AccessKeySecret，建议使用最小权限的 RAM 用户 |
| 前置条件 | 开通法睿后付费商品（开通免费）+ 具备百炼平台工作空间（WorkspaceId）权限 |

所有接口的路径都以 `/{workspaceId}` 开头，WorkspaceId 形如 `llm-9w5y60lseff0jiqm`。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

> **注意**：[RunContractExtract](../../raw/_short/api-farui-2024-06-28-runcontractextract-9e69183201fa901b.md) 的请求参数中出现 `regionId`（示例 `cn-hangzhou`），但 [服务接入点](../../raw/_short/api-farui-2024-06-28-endpoint-1f8185e3f350dda3.md) 只列出 `cn-beijing`。实际调用请以北京接入点为准，`regionId` 按业务文件所在地域填写。

## 接口清单

| 模块 | API | 请求路径 | 响应形式 |
| --- | --- | --- | --- |
| 法律咨询 | `RunLegalAdviceConsultation` | `POST /{workspaceId}/farui/legalAdvice/consult` | SSE 流式 |
| 合同审查 | `CreateTextFile` | `POST /{WorkspaceId}/data/textFile` | 同步 JSON |
| 合同审查 | `RunContractRuleGeneration` | `POST /{workspaceId}/farui/contract/rule/genarate` | SSE 增量 |
| 合同审查 | `RunContractResultGeneration` | `POST /{workspaceId}/farui/contract/result/genarate` | SSE 增量 |
| 搜索服务 | `RunSearchLawQuery` | `POST /{workspaceId}/farui/search/law/query` | JSON（分页） |
| 搜索服务 | `RunSearchCaseFullText` | `POST /{workspaceId}/farui/search/case/fulltext` | JSON（分页） |
| 合同抽取 | `RunContractExtract` | `POST /{workspaceId}/pop/contract/extraction` | 同步 JSON |

> **注意**：规则/结果生成接口的路径末段在原文中拼写为 `genarate`（非 `generate`），拼接 URL 时请照抄，不要"纠正"。另外 [RunSearchLawQuery - 法规检索](../../raw/_short/api-farui-2024-06-28-runsearchlawquery-b37e8e210b80874b.md) 的接口说明称"以流式（SSE）返回"，但其返回参数与示例均为一次性分页 JSON，实现时按 JSON 解析并做好兼容。

### 公共请求字段

多数接口共享以下字段：

- `appId`：固定 `farui`
- `stream`：布尔，是否流式输出（流式接口传 `true`）
- `assistant.type` / `assistant.version`：智能体类型与版本，如 `legal_advice_consult`、`contract_examime`（原文拼写）、`1.0.0`
- `thread.messages[]`：上下文数组，元素含 `content` 与 `role`（`user` / `assistant` / `system`）

## 典型调用流程

### 1. 法律咨询

传入 `thread.messages` 描述案情，可选开启深度思考与联网检索：

```json
{
  "appId": "farui",
  "stream": true,
  "assistant": { "type": "legal_advice_consult", "version": "1.0.0" },
  "thread": {
    "messages": [
      { "role": "user", "content": "朋友借了我10万块钱……我可以要求增加利息吗？" }
    ]
  },
  "extra": { "deepThink": true, "onlineSearch": true }
}
```

返回分两条链路：

- **非深度思考**：`ResponseMarkdown` 为完整回答，配合 `Round`、`Status` 判断轮次与状态。
- **深度思考**：`contents` 为 JSON 字符串数组，按 `contentType` 区分——`deepThink`（思考过程）、`text`（正式回答）、`referenceList`（引用，含 `caseList` 案例、`lawList` 法规、`searchList` 网络资料）。`searchList` 仅在 `onlineSearch=true` 时有内容。

`Usage.InputTokens` / `OutputTokens` 给出 token 用量，但计费按调用次数结算，不按 token。

### 2. 合同审查（三步串联）

1. **上传文件** — [CreateTextFile](../../raw/_short/api-farui-2024-06-28-createtextfile-a9c9a2221dac788c.md)：传 `TextFileName`（带后缀）+ `TextFileUrl`（可下载 URL），返回 `TextFileId`。若走本地文件直传，使用 SDK 的 `CreateFileAdvanceRequest`。解析异步排队，需轮询/等待后再进入下一步。合同比对场景下，首次上传返回 `ContractId`，第二次上传标准文档时回传该值。
2. **生成规则** — `RunContractRuleGeneration`：传 `metaData.fileId` 与 `position`，SSE 增量返回 `rules[]`（`ruleSequence`、`ruleTag`、`ruleTitle`、`riskLevel`）及 `ruleTaskId`。
3. **生成结果** — `RunContractResultGeneration`：传 `fileId`、`position`，以及规则来源。**`rules`、`ruleTaskId`、`customRuleConfig.customRules` 三者至少提供其一**，全部省略将无法生成结果。返回 `examineBrief`（概述）、`examineResult`（结论）、`subRisks[]`（含 `originalContent` 原文、`resultContent` 修改建议、`resultType`：需修改/需删除/需新增/通过、`riskBrief`、`riskExplain`）。比对模式下额外返回 `standardOriginalContent`。

关键枚举：

- `position`：`0`=中立，`1`=甲方，`2`=乙方
- `riskLevel`：`high` / `medium` / `low`
- `Usage.unit` 固定为 `page`，`Usage.input` 为文档页数

### 3. 检索服务

两个检索接口都以 `query`（必填）为核心，辅以 `queryKeywords[]`、`pageParam`、`filterCondition`：

| 参数 | 法规检索 | 案例检索 |
| --- | --- | --- |
| `pageSize` | 默认 10，最大 **50** | 默认 10，最大 **200** |
| `pageParam` | 可选 | **必填** |
| 过滤条件 | `lawName` | `caseTitle`、`caseNo`、`referLevel`（其他/参考/指导性，默认"其他"） |
| 排序 | 返回 `sortKeyAndDirection`（`similarity`、`releaseYearMonthDate`） | 请求侧 `sortKeyAndDirection`，如 `{"trialYearMonthDate":"desc"}` |

法规结果关注 `lawDomain` 中的 `lawName`、`lawOrder`、`lawSourceContent`、`timeliness`（时效性，可能为"已废止/失效"）、`potencyLevel`（效力级别）；案例结果关注 `caseDomain` 中的 `disputeFocus`（争议焦点）、`keyfacts`（核心事实）、`courtThink`（本院认为）、`verdict`、`similarity`。**业务上务必校验 `timeliness`，避免引用已废止法条。**

### 4. 合同抽取

传 `fileOssUrl`（公网可访问的文件链接，必填）与 `fieldsToExtract[]`，每项含 `extractItem`（字段名）、`option[]`（固定枚举候选）、`desc`（字段描述，用于约束抽取语义）。返回 `contractText` 与 `extractResult[]`，每个字段给出 `value[].data`（抽取值）和 `value[].originalText`（原文出处），便于溯源核对。

## 计费与额度

详见 [通义法睿计费说明](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/billing-for-tongyi-farui-1.md)。两种模式互不相同：

**按量后付费**（API 集成常用，开通不产生费用，按实际调用计费，按小时计费周期、月初结算上月用量）：

| 应用 | 单价 | 免费额度 |
| --- | --- | --- |
| 合同审查 | 4 元/页 | 100 页 |
| 法律咨询 | 0.7 元/次 | 100 次 |
| 案例检索 | 0.8 元/次 | 100 次 |
| 法规检索 | 0.3 元/次 | 100 次 |

页数口径：每页约 1000 字，超过 1000 字但不足 1500 字按 1 页计。

**预付费包年包月**：合同审查分体验/基础/标准/专业/旗舰五档（免费 ~ 80,000 元/月），法律研究分体验/基础/专业/旗舰四档（免费 ~ 6,000 元/月），按份数或次数配额。企业版可购买增购包（合同审查 500 元/10 份，法律研究 100 元/200 次）。

> **注意**：加油包/增购包的有效期严格绑定主版本，主版本到期或续费后加油包均不可用，需在主版本生效期内用完。另外，合同抽取（`RunContractExtract`）在计费文档中未列出独立价格项，接入前请向服务方确认其计费口径。

## 限制与注意事项

- **地域单一**：目前仅 `cn-beijing` 提供接入点，跨地域调用需考虑网络延迟；无 VPC 内网地址。
- **权限双重要求**：既要有法睿商品开通记录，也要有百炼工作空间权限，缺一会调用失败。
- **幂等控制**：`CreateTextFile` 支持 `ClientToken`（仅 ASCII）；不传时系统用 RequestId 兜底，而每次请求 RequestId 不同，重试场景请自行生成并复用 Token。
- **异步解析**：文件上传后解析排队，队列长时需等待，不要在上传成功后立即发起规则生成。
- **流式解析**：法律咨询与合同审查规则/结果均为 SSE 增量返回，客户端需按事件累积拼接，不能按单次 JSON 处理。
- **字段拼写与类型不一致**：原文中 `contract_examime`、`genarate` 等为既有拼写；`CreateTextFile` 返回参数表声明 `ContractId` 为 string，示例中却是数字 `11123`，反序列化时建议宽松处理。
- **版本演进**：2025-11-13 `CreateTextFile` 入参与返回结构变更、`RunContractResultGeneration` 返回结构变更；2025-12-13 新增 `RunContractExtract`。升级 SDK 前请对照 [版本说明](../../raw/_short/api-farui-2024-06-28-changeset-a9b08d66d68f45b0.md) 校验兼容性。
- **结果性质**：模型输出为辅助性法律参考，涉及诉讼、合规决策时应由专业法律人士复核。

## 来源文档

- [通义法睿](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-farui)
- [通义法睿计费说明](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/billing-for-tongyi-farui-1.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-for-tongyi-farui-1)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference)
- [API概览](../../raw/_short/api-farui-2024-06-28-overview-d39a6123d7feb702.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-overview)
- [法律咨询](../../raw/_short/api-farui-2024-06-28-dir-legal-advice-4037ae689d6c4518.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-legal-advice)
- [服务接入点](../../raw/_short/api-farui-2024-06-28-endpoint-1f8185e3f350dda3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-endpoint)
- [API目录](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui/api-reference/api-farui-2024-06-28-dir.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir)
- [CreateTextFile - 上传合同审查文件](../../raw/_short/api-farui-2024-06-28-createtextfile-a9c9a2221dac788c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-createtextfile)
- [RunLegalAdviceConsultation - 法律咨询](../../raw/_short/api-farui-2024-06-28-runlegaladviceconsultation-327b91e6b1a55929.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runlegaladviceconsultation)
- [RunContractRuleGeneration - 生成合同审查规则](../../raw/_short/api-farui-2024-06-28-runcontractrulegeneration-22c0a99af7786d5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractrulegeneration)
- [合同审查](../../raw/_short/api-farui-2024-06-28-dir-contract-review-c0d55af4009beceb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-contract-review)
- [RunSearchLawQuery - 法规检索](../../raw/_short/api-farui-2024-06-28-runsearchlawquery-b37e8e210b80874b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runsearchlawquery)
- [RunContractResultGeneration](../../raw/_short/api-farui-2024-06-28-runcontractresultgeneration-92c4ff736dce7460.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractresultgeneration)
- [RunSearchCaseFullText - 案例检索](../../raw/_short/api-farui-2024-06-28-runsearchcasefulltext-827ee74679ff24fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runsearchcasefulltext)
- [合同抽取](../../raw/_short/api-farui-2024-06-28-dir-contract-extraction-19a9c6675774c324.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-contract-extraction)
- [RunContractExtract](../../raw/_short/api-farui-2024-06-28-runcontractextract-9e69183201fa901b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-runcontractextract)
- [搜索服务](../../raw/_short/api-farui-2024-06-28-dir-search-services-97c797dac5cb5a84.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-dir-search-services)
- [版本说明](../../raw/_short/api-farui-2024-06-28-changeset-a9b08d66d68f45b0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-farui-2024-06-28-changeset)


