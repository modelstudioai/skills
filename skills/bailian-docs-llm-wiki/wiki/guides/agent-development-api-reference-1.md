# agent development api reference 1

本页汇总百炼「全妙轻应用」系列（产品代码 `QuanMiaoLightApp`，版本 `2024-08-01`）的 OpenAPI 参考信息，包括 API 标准与 SDK、服务接入点、RAM 授权、按业务场景划分的接口清单以及版本变更记录。适用于需要通过 API 而非控制台集成轻应用能力（文案写作、剧本创作、视频理解与拆条、热榜问答、VOC/标签挖掘、内容审核、作文批改等）的开发者。各接口的完整入参、出参与错误码请以 [API参考](../../raw/_short/api-reference-1-bd7b12764ecc4c91.md) 下对应子文档为准。

## 一、API 标准与接入准备

- **签名风格**：ROA。官方已提供多语言预置 SDK，建议优先使用 SDK 调用，避免自行处理签名细节。
- **自签名成本**：文档明确说明自签名对接约需 5 个工作日，建议先通过服务钉钉群（147535001692）获取指导。
- **凭证准备**：调用前需准备账号与 AccessKey；SDK、CLI 等客户端工具均依赖 AccessKey 鉴权。
- **安全建议**：不要使用阿里云主账号 AccessKey。创建仅具备 API 访问权限的 RAM 用户，并按最小权限原则（PoLP）配置策略。

详见 [API概览](../../raw/_short/api-quanmiaolightapp-2024-08-01-overview-0bb70ed3772b8ff1.md)。

> **注意**：本组参考文档未披露各轻应用底层使用的具体模型名称与版本，也未给出模型可选参数（如 temperature、top_p）。模型能力由轻应用侧封装，开发者只能通过各接口自身的业务参数控制输出，不要按通用文本生成 API 的参数假设进行开发。

## 二、服务接入点

当前仅公布一个地域：

| 地域名称 | 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- | --- |
| 华北2（北京） | cn-beijing | `quanmiaolightapp.cn-beijing.aliyuncs.com` | `quanmiaolightapp-vpc.cn-beijing.aliyuncs.com` |

来源：[服务接入点](../../raw/_short/api-quanmiaolightapp-2024-08-01-endpoint-4d4e2ec8c206af82.md)。跨地域部署时需注意：无其他地域接入点可选，VPC 调用要求业务侧同样位于 cn-beijing。

## 三、RAM 授权

- **RamCode**：`quanmiaolightapp`，授权粒度为**操作级**。
- **Resource**：不支持资源 ARN，策略中必须写 `"Resource": "*"`。
- **Condition**：未定义产品级条件关键字，仅可使用通用条件关键字。
- **Action 命名**：`quanmiaolightapp:<ApiName>`，例如 `quanmiaolightapp:RunVideoAnalysis`、`quanmiaolightapp:GetEssayCorrectionTask`。

最小权限策略示例（仅允许视频理解在线调用与结果查询）：

```json
{
  "Version": "1",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "quanmiaolightapp:RunVideoAnalysis",
        "quanmiaolightapp:GetVideoAnalysisTask"
      ],
      "Resource": "*"
    }
  ]
}
```

完整 Action 列表见 [授权信息](../../raw/_short/api-quanmiaolightapp-2024-08-01-ram-5a964f17dc4eea55.md)。

> **注意**：授权文档正文称访问级别取值为「写入（Write）、读取（Read）、列出（List）」，但同页表格实际使用 `create` / `get` / `list` / `update` / `none`，其中大量 `Run*` 接口标为 `none`。两处描述不一致，编写策略时请以 Action 名称本身为准，不要依赖访问级别字段做批量通配。

> **注意**：`BatchCancelTasks`、`BatchQueryTaskStatus`、`GetTaskExecutionStatistics` 出现在 API 概览中，但未出现在授权信息的 Action 表内。使用这些接口前需确认对应权限点是否已补齐，否则 RAM 用户可能鉴权失败。

## 四、按场景划分的接口清单

场景目录结构见 [API目录](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-cdcb14cc02c51250.md)。

| 场景 | 主要接口 |
| --- | --- |
| 电商零售推广文案写作 | `RunMarketingInformationWriting`、`RunMarketingInformationExtract`（实体抽取） |
| 传媒/零售文章风格与格式学习 | `RunStyleWriting` |
| 影视互娱剧本创作 | `RunScriptPlanning`（策划）、`RunScriptChat`（交互式长剧本）、`RunScriptContinue`（续写）、`RunScriptRefine`（对话整理） |
| 影视传媒视频理解 | `RunVideoAnalysis`（在线）、`SubmitVideoAnalysisTask` / `GetVideoAnalysisTask`（异步）、`UpdateVideoAnalysisTask` / `UpdateVideoAnalysisTasks`（取消）、`GetVideoAnalysisConfig` / `UpdateVideoAnalysisConfig` |
| 影视传媒智能拆条 | `RunVideoDetectShot`（在线）、`SubmitVideoDetectShotTask` / `GetVideoDetectShotTask`、`UpdateVideoDetectShotTask`（取消）、`GetVideoDetectShotConfig` / `UpdateVideoDetectShotConfig` |
| 车机/内容平台热点互动 | `RunHotTopicChat`（播报单问答）、`RunHotTopicSummary`（流式自定义摘要）、`GenerateBroadcastNews`（热点推荐）、`ListHotTopicSummaries`（完整播报单）、`HotNewsRecommend` |
| 泛企业 VOC 挖掘 | `RunEnterpriseVocAnalysis`（在线）、`SubmitEnterpriseVocAnalysisTask` / `GetEnterpriseVocAnalysisTask` |
| 泛企业线索（标签）挖掘 | `GenerateOutputFormat`（输出格式示例）、`RunTagMiningAnalysis`、`SubmitTagMiningAnalysisTask` / `GetTagMiningAnalysisTask`、`ListAnalysisTagDetailByTaskId`、`ExportAnalysisTagDetailByTaskId` |
| 网络内容安全审核 | `RunNetworkContentAudit` |
| 作文批改 | `RunOcrParse`（图片 OCR）、`RunEssayCorrection`（在线）、`SubmitEssayCorrectionTask` / `GetEssayCorrectionTask` |
| 通用任务管理 | `CancelAsyncTask`、`BatchCancelTasks`、`BatchQueryTaskStatus`、`GetTaskExecutionStatistics`、`GetFileContent` |

## 五、使用方式与调用模式

轻应用接口按命名前缀区分三类调用模式，集成时按此约定设计流程：

1. **在线同步/流式（`Run*`）**：一次请求直接返回结果，适合短文本、低时延场景，如 `RunStyleWriting`、`RunHotTopicChat`；`RunHotTopicSummary` 明确为流式生成。
2. **异步任务（`Submit*` + `Get*`）**：适合视频、批量文本等长耗时任务。提交后拿到任务 ID，再轮询 `Get*Task` 获取状态与结果；批量场景可用 `BatchQueryTaskStatus` 降低轮询请求数。
3. **任务与配置管理（`Update*` / `Cancel*` / `*Config`）**：`UpdateVideoAnalysisTask`、`UpdateVideoDetectShotTask` 目前**仅支持取消任务**，不能用于修改任务内容；批量取消用 `UpdateVideoAnalysisTasks` 或 `BatchCancelTasks`。视频理解与拆条均提供 `Get*Config` / `Update*Config` 用于读取和更新基础配置。

典型异步流程：

```text
SubmitVideoAnalysisTask -> taskId
  -> GetVideoAnalysisTask(taskId) 轮询直至终态
  -> 需要中止时：UpdateVideoAnalysisTask / CancelAsyncTask
  -> 批量场景：BatchQueryTaskStatus / BatchCancelTasks
```

挖掘类任务的结果消费建议先用 `GenerateOutputFormat` 获取输出格式示例，据此定义解析结构，再通过 `ListAnalysisTagDetailByTaskId` 分页读取明细或 `ExportAnalysisTagDetailByTaskId` 导出。

## 六、限制与注意事项

- **地域限制**：仅 cn-beijing 提供接入点。
- **依赖开通**：使用视频拆条（`RunVideoDetectShot` / `SubmitVideoDetectShotTask`）前，必须先免费开通「影视传媒视频理解」应用，否则调用不可用。
- **拆条场景约束**：拆条目前仅覆盖三类场景——节目、新闻、其他；需按场景选择合适的 [prompt](prompt.md)，参考各接口文档的补充说明。
- **权限粒度粗**：不支持资源级授权与产品级条件关键字，无法按应用/任务隔离权限，只能通过 Action 维度做最小化控制。
- **取消语义有限**：`Update*Task` 仅支持取消；不存在暂停、恢复或修改进行中任务参数的能力。
- **接口稳定性**：视频理解与作文批改相关接口的入参、返回结构、错误码近期多次变更，集成时应做兼容性解析（忽略未知字段）并避免硬编码错误码分支。

## 七、版本变更要点

依据 [版本说明](../../raw/_short/api-quanmiaolightapp-2024-08-01-changeset-22b678c21d286cd1.md)：

| 变更时间 | 接口 | 变更内容 |
| --- | --- | --- |
| 2026-01-14 | `GetEssayCorrectionTask` | 错误码、返回结构变更 |
| 2026-01-14 | `RunEssayCorrection` | 错误码变更 |
| 2026-01-07 | `SubmitEssayCorrectionTask` | 错误码变更 |
| 2025-12-16 | `RunVideoAnalysis` | 错误码、入参、返回结构变更 |
| 2025-12-16 | `SubmitVideoAnalysisTask` | 错误码、入参变更 |
| 2025-11-24 / 2025-12-16 | `GetVideoAnalysisTask` | 错误码、返回结构变更 |
| 2025-10-20 | `RunVideoDetectShot`、`SubmitVideoDetectShotTask`、`GetVideoDetectShotConfig`、`UpdateVideoDetectShotConfig`、`UpdateVideoDetectShotTask` | 新增 OpenAPI（智能拆条能力上线） |

> **注意**：变更集中存在标注为 2026 年的记录，时间戳可能超前于当前实际发布节奏；同时 `GetVideoAnalysisTask` / `RunVideoAnalysis` 在两个月内连续发生返回结构变更。以线上 API 文档与 SDK 最新版本为准，不要将本页表格视为最终契约。

## 来源文档

- [API参考](../../raw/_short/api-reference-1-bd7b12764ecc4c91.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-1)
- [API概览](../../raw/_short/api-quanmiaolightapp-2024-08-01-overview-0bb70ed3772b8ff1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-overview)
- [服务接入点](../../raw/_short/api-quanmiaolightapp-2024-08-01-endpoint-4d4e2ec8c206af82.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-endpoint)
- [授权信息](../../raw/_short/api-quanmiaolightapp-2024-08-01-ram-5a964f17dc4eea55.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-ram)
- [API目录](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-cdcb14cc02c51250.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir)
- [版本说明](../../raw/_short/api-quanmiaolightapp-2024-08-01-changeset-22b678c21d286cd1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-changeset)


