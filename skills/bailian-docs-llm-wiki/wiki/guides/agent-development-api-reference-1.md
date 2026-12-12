# agent development api reference 1

本页汇总百炼「全妙轻应用」系列 OpenAPI（产品代号 `QuanMiaoLightApp`，版本 `2024-08-01`）的接入信息，包括服务接入点、签名与 SDK 方式、RAM 授权规则、各业务场景的 API 清单以及异步任务的使用约定。内容面向需要通过 API 直接集成轻应用能力（文案写作、剧本创作、视频理解/拆条、热榜问答、VOC 与标签挖掘、内容审核、作文批改等）的开发者。完整的文档索引见 [API参考](../../raw/_short/api-reference-1-bd7b12764ecc4c91.md)。

## 1. 产品标识与接入点

| 项 | 值 |
| --- | --- |
| 产品代号 / 版本 | `QuanMiaoLightApp` / `2024-08-01` |
| 签名风格 | ROA |
| RAM Code | `quanmiaolightapp`（授权粒度：操作级） |
| 地域 | 华北2（北京），`cn-beijing` |
| 公网 Endpoint | `quanmiaolightapp.cn-beijing.aliyuncs.com` |
| VPC Endpoint | `quanmiaolightapp-vpc.cn-beijing.aliyuncs.com` |

目前仅提供北京一个地域的接入地址，详见 [服务接入点](../../raw/_short/api-quanmiaolightapp-2024-08-01-endpoint-4d4e2ec8c206af82.md)。跨地域调用需自行评估网络时延；部署在同地域 VPC 内的服务优先使用 VPC 接入地址。

## 2. 使用方式

### 2.1 前置准备

1. 准备阿里云账号或 RAM 用户，并创建 AccessKey（AK/SK）。
2. 为 RAM 用户按最小权限原则授予 `quanmiaolightapp:*` 相关操作权限（见第 3 节）。
3. 部分能力需先在控制台开通对应轻应用。例如**视频拆条（智能拆条）依赖「影视传媒视频理解」应用，需先免费开通**后才能调用。

### 2.2 调用方式选择

- **推荐：官方 SDK**。已提供多语言预置 SDK，可直接下载后调用，无需处理签名细节。
- **CLI / OpenAPI 门户**：适合调试与验证参数。
- **自签名对接**：仅在 SDK 无法满足需求时使用。官方说明自签名细节复杂，预计约需 5 个工作日，建议先通过服务钉钉群（147535001692）获取指导。

上述接入建议与账号安全要求出自 [API概览](../../raw/_short/api-quanmiaolightapp-2024-08-01-overview-0bb70ed3772b8ff1.md)。

> **注意**：不要使用阿里云主账号 AccessKey 调用 API。主账号拥有全部资源权限，AK 泄露风险面极大；应创建仅具备 API 访问权限的 RAM 用户并按最小权限原则配置策略。

## 3. RAM 授权要点

- 权限策略采用标准 JSON 结构：`Version` / `Statement`（`Effect`、`Action`、`Resource`、可选 `Condition`）。
- **Action 命名规则**：`quanmiaolightapp:<API 名称>`，例如 `quanmiaolightapp:RunVideoAnalysis`、`quanmiaolightapp:GetEssayCorrectionTask`。
- **Resource 不支持资源级 ARN**，必须写 `"Resource": "*"`；即无法按应用、任务或文件维度做细粒度隔离。
- **未定义产品级条件关键字**，只能使用阿里云通用条件关键字（如来源 IP 等）。
- 所有操作的「关联操作」均为无，即单个 Action 授权即可调用对应 API。

最小可用策略示例（仅允许视频理解在线调用与结果查询）：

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

完整 Action 列表见 [授权信息](../../raw/_short/api-quanmiaolightapp-2024-08-01-ram-5a964f17dc4eea55.md)。

> **注意**：授权文档正文将访问级别定义为「写入（Write）/读取（Read）/列出（List）」，但 Action 表格中实际取值为 `create`、`get`、`list`、`update`、`none`，两处口径不一致；且大量 `Run*` 类写操作被标为 `none`。编写策略时请以 Action 名称为准，不要依赖访问级别字段做批量通配推断。

> **注意**：授权信息表未覆盖 API 概览中的部分接口（如 `BatchCancelTasks`、`BatchQueryTaskStatus`、`GetTaskExecutionStatistics`）。这些接口可能为后续新增而授权文档未同步，实际调用前请验证 RAM 用户是否具备权限，必要时临时放宽为 `quanmiaolightapp:*` 定位问题。

## 4. 能力与 API 清单

按业务场景组织（场景目录见 [API目录](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-cdcb14cc02c51250.md)）。命名约定：`Run*` 为在线（同步/流式）调用，`Submit*` + `Get*` 为异步任务，`Update*` 用于修改配置或任务状态。

| 场景 | 在线接口 | 异步 / 辅助接口 |
| --- | --- | --- |
| 电商零售推广文案写作 | `RunMarketingInformationWriting`、`RunMarketingInformationExtract` | — |
| 传媒/零售文章风格与格式学习 | `RunStyleWriting` | — |
| 影视互娱剧本创作 | `RunScriptPlanning`（策划）、`RunScriptChat`（交互式长剧本）、`RunScriptContinue`（续写）、`RunScriptRefine`（对话整理） | — |
| 影视传媒视频理解 | `RunVideoAnalysis` | `SubmitVideoAnalysisTask`、`GetVideoAnalysisTask`、`UpdateVideoAnalysisTask`（仅取消）、`UpdateVideoAnalysisTasks`（批量取消）、`GetVideoAnalysisConfig`、`UpdateVideoAnalysisConfig` |
| 影视传媒智能拆条 | `RunVideoDetectShot` | `SubmitVideoDetectShotTask`、`GetVideoDetectShotTask`、`UpdateVideoDetectShotTask`（仅取消）、`GetVideoDetectShotConfig`、`UpdateVideoDetectShotConfig` |
| 车机/内容平台热点互动 | `RunHotTopicChat`（播报单问答）、`RunHotTopicSummary`（流式自定义摘要） | `GenerateBroadcastNews`（热点推荐）、`ListHotTopicSummaries`（完整播报单）、`HotNewsRecommend` |
| 泛企业 VOC 挖掘 | `RunEnterpriseVocAnalysis` | `SubmitEnterpriseVocAnalysisTask`、`GetEnterpriseVocAnalysisTask` |
| 泛企业线索（标签）挖掘 | `RunTagMiningAnalysis`、`GenerateOutputFormat`（输出格式示例） | `SubmitTagMiningAnalysisTask`、`GetTagMiningAnalysisTask`、`ListAnalysisTagDetailByTaskId`、`ExportAnalysisTagDetailByTaskId` |
| 网络内容安全审核 | `RunNetworkContentAudit` | — |
| 作文批改 | `RunEssayCorrection`、`RunOcrParse`（图片 OCR） | `SubmitEssayCorrectionTask`、`GetEssayCorrectionTask` |
| 通用任务管理 | — | `CancelAsyncTask`、`BatchCancelTasks`、`BatchQueryTaskStatus`、`GetTaskExecutionStatistics`、`GetFileContent` |

### 关键参数与约定

- **配置类接口**：视频理解与智能拆条均提供 `Get*Config` / `Update*Config`，用于读取和更新账号级基础配置；调用业务接口前建议先确认配置。
- **拆条场景枚举**：智能拆条支持三类视频场景——节目场景、新闻场景、其他场景；不同场景的 prompt 建议参见对应 API 文档的补充说明。
- **输出格式**：标签挖掘可先调用 `GenerateOutputFormat` 获取示例输出结构，再据此约束 `RunTagMiningAnalysis` / `SubmitTagMiningAnalysisTask` 的结果解析逻辑。
- **任务状态修改**：`UpdateVideoAnalysisTask`、`UpdateVideoDetectShotTask` 当前**仅支持取消任务**，不能用于修改任务参数或重跑。

## 5. 异步任务使用模式

```text
Submit*Task  ->  返回 taskId
      |
      +-- 轮询 Get*Task（单任务） 或 BatchQueryTaskStatus（多任务）
      |
      +-- 需要终止：CancelAsyncTask / Update*Task / BatchCancelTasks
      |
      +-- 结果明细：ListAnalysisTagDetailByTaskId / ExportAnalysisTagDetailByTaskId（挖掘类）
```

- 长耗时任务（视频理解、视频拆条、作文批改、VOC/标签挖掘）优先使用异步接口，避免在线接口超时。
- 批量场景使用 `BatchQueryTaskStatus` 降低轮询请求数；用 `GetTaskExecutionStatistics` 做整体执行监控。
- 流式能力（如 `RunHotTopicSummary`）需按流式响应处理客户端读取逻辑。

## 6. 限制与注意事项

1. **地域限制**：仅 `cn-beijing` 提供接入点。
2. **授权粒度限制**：操作级授权，`Resource` 只能为 `*`，无产品级条件关键字，无法做资源级隔离。
3. **依赖开通**：智能拆条必须先开通「影视传媒视频理解」轻应用。
4. **取消语义**：任务更新类接口目前只实现取消，不要按「更新任务」语义设计重试流程。
5. **自签名成本高**：优先使用官方 SDK；确需自签名请先联系技术支持。
6. **接口演进频繁**：视频理解与作文批改相关接口的入参、返回结构、错误码近期多次变更，升级 SDK 或解析逻辑前务必核对变更记录。

> **注意**：`GetVideoAnalysisTask`、`RunVideoAnalysis`、`SubmitVideoAnalysisTask` 在 2025-11-24 与 2025-12-16 两次发生返回结构/入参变更；`GetEssayCorrectionTask` 于 2026-01-14 变更返回结构与错误码。基于旧版返回结构编写的解析代码可能失效，请以最新 API 文档为准。

## 7. 版本变更摘要

| 变更时间 | 涉及 API | 变更概要 |
| --- | --- | --- |
| 2026-01-14 | `GetEssayCorrectionTask`、`RunEssayCorrection` | 错误码变更；前者返回结构变更 |
| 2026-01-07 | `SubmitEssayCorrectionTask` | 错误码变更 |
| 2025-12-16 | `GetVideoAnalysisTask`、`RunVideoAnalysis`、`SubmitVideoAnalysisTask` | 错误码、入参、返回结构变更 |
| 2025-11-24 | `GetVideoAnalysisTask`、`RunVideoAnalysis` | 错误码、返回结构变更 |
| 2025-10-20 | `RunVideoDetectShot`、`SubmitVideoDetectShotTask`、`GetVideoDetectShotConfig`、`UpdateVideoDetectShotConfig`、`UpdateVideoDetectShotTask` | 新增 OpenAPI（智能拆条能力上线） |

明细见 [版本说明](../../raw/_short/api-quanmiaolightapp-2024-08-01-changeset-22b678c21d286cd1.md)。

> **注意**：版本说明中的变更日期存在 2026 年条目，可能为文档预发布或时间标注问题。以线上 OpenAPI 门户（`api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/<API名>`）的实际定义为准。

## 来源文档

- [API概览](../../raw/_short/api-quanmiaolightapp-2024-08-01-overview-0bb70ed3772b8ff1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-overview)
- [API参考](../../raw/_short/api-reference-1-bd7b12764ecc4c91.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-1)
- [授权信息](../../raw/_short/api-quanmiaolightapp-2024-08-01-ram-5a964f17dc4eea55.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-ram)
- [服务接入点](../../raw/_short/api-quanmiaolightapp-2024-08-01-endpoint-4d4e2ec8c206af82.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-endpoint)
- [API目录](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-cdcb14cc02c51250.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir)
- [版本说明](../../raw/_short/api-quanmiaolightapp-2024-08-01-changeset-22b678c21d286cd1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-changeset)


