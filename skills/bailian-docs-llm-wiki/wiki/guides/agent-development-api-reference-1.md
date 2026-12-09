# agent development api reference 1

本页汇总百炼平台「全妙轻应用系列」（产品代码 `QuanMiaoLightApp`，API 版本 `2024-08-01`）的 OpenAPI 参考信息，涵盖接口分类、服务接入点、鉴权方式与近期变更。该系列面向电商文案、影视传媒、企业数据挖掘、教育批改等垂直场景，提供在线（同步/流式）与异步任务两类调用模式。完整的接口清单与参数定义请参见 [API参考](../../raw/_short/api-reference-1-bd7b12764ecc4c91.md) 及其子页面。

## 接口标准与 SDK

- **签名风格**：ROA。
- **多语言 SDK**：官方已封装常见编程语言 SDK，可在阿里云 OpenAPI 门户按 `QuanMiaoLightApp` + `2024-08-01` 下载后直接调用，无需处理签名细节。
- **自签名对接**：仅在 SDK 无法满足需求时使用。据 [API概览](../../raw/_short/api-quanmiaolightapp-2024-08-01-overview-0bb70ed3772b8ff1.md) 说明，自签名实现复杂度较高（预计约 5 个工作日），建议先通过服务钉钉群（147535001692）获取指导。
- **凭证准备**：调用前需准备账号及 AccessKey；推荐使用仅具备 API 访问权限的 RAM 用户，并按最小权限原则配置策略，避免直接使用主账号 AccessKey。

## 服务接入点

当前仅提供华北 2（北京）地域，详见 [服务接入点](../../raw/_short/api-quanmiaolightapp-2024-08-01-endpoint-4d4e2ec8c206af82.md)。

| 地域 | 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- | --- |
| 华北2（北京） | cn-beijing | quanmiaolightapp.cn-beijing.aliyuncs.com | quanmiaolightapp-vpc.cn-beijing.aliyuncs.com |

> **注意**：文档中未列出其他地域的接入点。跨地域部署时需通过公网访问北京端点，或自行评估网络延迟与合规要求。

## 功能与接口分类

按业务场景划分的主要接口如下（完整目录见 [API目录](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-cdcb14cc02c51250.md)）：

| 场景 | 主要接口 |
| --- | --- |
| 电商零售推广文案写作 | `RunMarketingInformationWriting`、`RunMarketingInformationExtract` |
| 传媒/零售文章风格与格式学习 | `RunStyleWriting` |
| 影视互娱剧本创作 | `RunScriptRefine`（整理）、`RunScriptChat`（交互式创作）、`RunScriptPlanning`（策划）、`RunScriptContinue`（续写） |
| 影视传媒视频理解 | `RunVideoAnalysis`（在线）、`SubmitVideoAnalysisTask` / `GetVideoAnalysisTask`（异步）、`UpdateVideoAnalysisConfig` / `GetVideoAnalysisConfig`、`UpdateVideoAnalysisTask` / `UpdateVideoAnalysisTasks`（取消） |
| 影视传媒智能拆条 | `RunVideoDetectShot`（在线）、`SubmitVideoDetectShotTask` / `GetVideoDetectShotTask`（异步）、`UpdateVideoDetectShotConfig` / `GetVideoDetectShotConfig`、`UpdateVideoDetectShotTask`（取消） |
| 车机网络热点信息互动问答 | `RunHotTopicChat`（热榜问答）、`RunHotTopicSummary`（自定义摘要，流式） |
| 泛企业 VOC 挖掘 | `RunEnterpriseVocAnalysis`（在线）、`SubmitEnterpriseVocAnalysisTask` / `GetEnterpriseVocAnalysisTask`（异步） |
| 泛企业线索挖掘 | `GenerateOutputFormat`（输出格式示例）、`RunTagMiningAnalysis`（在线）、`SubmitTagMiningAnalysisTask` / `GetTagMiningAnalysisTask`（异步） |
| 网络内容安全审核 | `RunNetworkContentAudit` |
| 作文批改 | `RunEssayCorrection`（在线）、`RunOcrParse`（图片 OCR）、`SubmitEssayCorrectionTask` / `GetEssayCorrectionTask`（异步） |
| 通用/其他 | `GenerateBroadcastNews`、`ListHotTopicSummaries`、`HotNewsRecommend`、`GetFileContent`、`BatchCancelTasks`、`BatchQueryTaskStatus`、`CancelAsyncTask`、`ExportAnalysisTagDetailByTaskId`、`ListAnalysisTagDetailByTaskId`、`GetTaskExecutionStatistics` |

### 调用模式约定

从命名可归纳出统一的调用范式，便于集成时抽象封装：

- `Run*`：在线任务，直接返回结果（部分接口为流式输出，如 `RunHotTopicSummary`）。
- `Submit*Task` → `Get*Task`：提交异步任务并轮询状态与结果。
- `Update*Task` / `Update*Tasks`：修改任务状态，目前仅支持取消。
- `Get*Config` / `Update*Config`：读取与更新场景级基础配置。
- `BatchCancelTasks`、`BatchQueryTaskStatus`、`CancelAsyncTask`：跨场景的通用异步任务管理接口。

各接口的具体入参、返回结构与错误码以对应 API 详情页为准。

## 鉴权与 RAM 授权

RAM 代码为 `quanmiaolightapp`，授权粒度为**操作级**。Action 命名规则为 `quanmiaolightapp:<API名称>`，例如 `quanmiaolightapp:RunVideoAnalysis`。完整映射表见 [授权信息](../../raw/_short/api-quanmiaolightapp-2024-08-01-ram-5a964f17dc4eea55.md)。

关键约束：

- **不支持资源级授权**：所有操作的资源类型均为「全部资源」，策略中必须写 `"Resource": "*"`，无法通过 ARN 限定到具体应用或任务。
- **无产品级条件关键字**：仅可使用阿里云通用条件关键字（如来源 IP 等）。
- **无关联操作**：各 Action 独立生效，不需要额外附带其他权限。

最小可用策略示例（仅开放视频理解在线与异步查询）：

```json
{
  "Version": "1",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "quanmiaolightapp:RunVideoAnalysis",
        "quanmiaolightapp:SubmitVideoAnalysisTask",
        "quanmiaolightapp:GetVideoAnalysisTask"
      ],
      "Resource": "*"
    }
  ]
}
```

> **注意**：[授权信息](../../raw/_short/api-quanmiaolightapp-2024-08-01-ram-5a964f17dc4eea55.md) 正文描述访问级别取值为 Write / Read / List，但表格中实际出现的是 `create`、`get`、`list`、`update`、`none`，两处口径不一致。编写策略时请以 Action 名称为准，不要依赖访问级别字段做批量通配。

## 使用限制与注意事项

- **智能拆条依赖视频理解**：调用 `RunVideoDetectShot` / `SubmitVideoDetectShotTask` 前，需先在百炼控制台免费开通「影视传媒视频理解」应用。拆条目前支持节目、新闻、其他三类场景，不同场景建议使用对应的 [prompt](prompt.md)。
- **地域单一**：仅北京地域可用，VPC 接入需与端点同地域。
- **异步任务取消能力有限**：`Update*Task` 系列当前仅支持取消操作，不能修改任务参数；批量场景请使用 `BatchCancelTasks`。
- **接口仍在演进**：视频理解与作文批改相关接口的入参、返回结构和错误码近期多次调整，集成时应做好字段兼容与错误码兜底，避免硬编码解析逻辑。

## 近期版本变更

摘自 [版本说明](../../raw/_short/api-quanmiaolightapp-2024-08-01-changeset-22b678c21d286cd1.md)：

| 变更时间 | 涉及接口 | 变更概要 |
| --- | --- | --- |
| 2026-01-14 | `GetEssayCorrectionTask`、`RunEssayCorrection` | 错误码变更；`GetEssayCorrectionTask` 返回结构变更 |
| 2026-01-07 | `SubmitEssayCorrectionTask` | 错误码变更 |
| 2025-12-16 | `RunVideoAnalysis`、`SubmitVideoAnalysisTask`、`GetVideoAnalysisTask` | 错误码变更；前两者入参变更，`RunVideoAnalysis` 与 `GetVideoAnalysisTask` 返回结构变更 |
| 2025-11-24 | `RunVideoAnalysis`、`GetVideoAnalysisTask` | 错误码与返回结构变更 |
| 2025-10-20 | `RunVideoDetectShot`、`SubmitVideoDetectShotTask`、`GetVideoDetectShotConfig`、`UpdateVideoDetectShotConfig`、`UpdateVideoDetectShotTask` | 智能拆条相关接口新增 |

> **注意**：`GetVideoDetectShotTask` 已出现在 API 概览与授权表中，但版本说明的 2025-10-20 批次未记录其新增条目，变更记录可能不完整。以 API 概览和实际接口文档为准。

## 来源文档

- [API参考](../../raw/_short/api-reference-1-bd7b12764ecc4c91.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-1)
- [API概览](../../raw/_short/api-quanmiaolightapp-2024-08-01-overview-0bb70ed3772b8ff1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-overview)
- [授权信息](../../raw/_short/api-quanmiaolightapp-2024-08-01-ram-5a964f17dc4eea55.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-ram)
- [API目录](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-cdcb14cc02c51250.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir)
- [服务接入点](../../raw/_short/api-quanmiaolightapp-2024-08-01-endpoint-4d4e2ec8c206af82.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-endpoint)
- [版本说明](../../raw/_short/api-quanmiaolightapp-2024-08-01-changeset-22b678c21d286cd1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-changeset)


