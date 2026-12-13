# agent development api reference 1

本页汇总百炼「全妙轻应用」（QuanMiaoLightApp）系列 OpenAPI（版本 `2024-08-01`）的接入信息，包括服务接入点、鉴权与 RAM 授权、各业务场景的 API 清单及调用模式。内容面向需要通过 SDK 或 HTTP 直接集成轻应用能力的开发者，具体请求参数与返回结构以各 API 的独立文档为准。

## 产品与调用标准

- 产品标识：`QuanMiaoLightApp`，API 版本：`2024-08-01`。
- 签名风格：**ROA**（非 RPC）。
- 官方提供多语言预置 SDK，建议优先使用 SDK 调用；自签名对接复杂度高（官方估计约 5 个工作日），建议先咨询技术支持（服务钉钉群 147535001692）。
- 调用前需准备账号与 AccessKey。详见 [API概览](../../raw/_short/api-quanmiaolightapp-2024-08-01-overview-0bb70ed3772b8ff1.md)。

## 服务接入点

当前仅公布一个地域：

| 地域名称 | 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- | --- |
| 华北2（北京） | cn-beijing | quanmiaolightapp.cn-beijing.aliyuncs.com | quanmiaolightapp-vpc.cn-beijing.aliyuncs.com |

来源：[服务接入点](../../raw/_short/api-quanmiaolightapp-2024-08-01-endpoint-4d4e2ec8c206af82.md)。部署在阿里云 VPC 内的服务建议使用 VPC 接入地址。

## 鉴权与 RAM 授权

- RAM 代码（RamCode）：`quanmiaolightapp`，授权粒度为**操作级**。
- **不支持资源级授权**：策略中 `Resource` 只能写 `"*"`，无法指定资源 ARN。
- **未定义产品级条件关键字**，仅可使用通用条件关键字。
- Action 命名规则：`quanmiaolightapp:<ApiName>`，例如 `quanmiaolightapp:RunVideoAnalysis`、`quanmiaolightapp:GetVideoAnalysisTask`。
- 所有已定义操作的资源类型均为「全部资源」，无关联操作依赖。

最小权限策略示例（只读视频理解任务结果）：

```json
{
  "Version": "1",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "quanmiaolightapp:GetVideoAnalysisTask",
        "quanmiaolightapp:GetVideoAnalysisConfig"
      ],
      "Resource": "*"
    }
  ]
}
```

完整 Action 列表见 [授权信息](../../raw/_short/api-quanmiaolightapp-2024-08-01-ram-5a964f17dc4eea55.md)。安全实践上应使用仅具备 API 访问权限的 RAM 用户 AccessKey，避免使用阿里云主账号密钥。

> **注意**：授权信息文档正文声明访问级别取值为「写入（Write）、读取（Read）、列出（List）」，但 Action 表格中实际出现的是 `create`/`get`/`list`/`update`/`none`，其中大量 `Run*` 类接口标记为 `none`。编写策略时请以 Action 名称为准，不要依赖访问级别列做批量通配推断。

## 能力与 API 清单

按业务场景划分（目录结构见 [API目录](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-cdcb14cc02c51250.md)）：

| 场景 | 主要 API |
| --- | --- |
| 电商零售推广文案写作 | RunMarketingInformationWriting、RunMarketingInformationExtract |
| 传媒/零售文章风格与格式学习 | RunStyleWriting |
| 影视互娱剧本创作 | RunScriptRefine（剧本整理）、RunScriptChat（交互式创作）、RunScriptPlanning（策划）、RunScriptContinue（续写） |
| 影视传媒视频理解 | RunVideoAnalysis（在线）、SubmitVideoAnalysisTask / GetVideoAnalysisTask（异步）、UpdateVideoAnalysisTask / UpdateVideoAnalysisTasks（取消）、GetVideoAnalysisConfig / UpdateVideoAnalysisConfig |
| 影视传媒智能拆条 | RunVideoDetectShot（在线）、SubmitVideoDetectShotTask / GetVideoDetectShotTask、UpdateVideoDetectShotTask、GetVideoDetectShotConfig / UpdateVideoDetectShotConfig |
| 车机网络热点信息互动问答 | RunHotTopicChat（播报单问答）、RunHotTopicSummary（流式自定义摘要） |
| 泛企业 VOC 挖掘 | RunEnterpriseVocAnalysis（在线）、SubmitEnterpriseVocAnalysisTask / GetEnterpriseVocAnalysisTask |
| 泛企业线索挖掘（标签挖掘） | GenerateOutputFormat（示例输出格式）、RunTagMiningAnalysis、SubmitTagMiningAnalysisTask / GetTagMiningAnalysisTask |
| 网络内容安全审核 | RunNetworkContentAudit |
| 作文批改 | RunEssayCorrection、RunOcrParse（图片 OCR）、SubmitEssayCorrectionTask / GetEssayCorrectionTask |
| 通用/其他 | GenerateBroadcastNews、HotNewsRecommend、ListHotTopicSummaries、GetFileContent、BatchCancelTasks、BatchQueryTaskStatus、CancelAsyncTask、ExportAnalysisTagDetailByTaskId、ListAnalysisTagDetailByTaskId、GetTaskExecutionStatistics |

## 使用方式

### 1. 命名约定与调用模式

- `Run*`：在线（同步或流式）执行，直接返回结果，适合短文本、实时交互场景。
- `Submit*Task` → `Get*Task`：异步任务模式，提交后拿到任务 ID，再轮询获取状态与结果，适合视频理解、拆条、批量挖掘、作文批改等长耗时任务。
- `Update*Task` / `UpdateVideoAnalysisTasks`：修改任务状态，**目前仅支持取消**。
- `Get*Config` / `Update*Config`：读取与更新场景基础配置（视频理解、智能拆条）。
- 通用任务管理：`BatchQueryTaskStatus`（批量查状态）、`BatchCancelTasks` / `CancelAsyncTask`（取消）、`GetTaskExecutionStatistics`（执行统计）。

### 2. 典型异步流程

1. 调用 `SubmitVideoAnalysisTask` 提交任务，获取任务 ID。
2. 使用 `GetVideoAnalysisTask` 或 `BatchQueryTaskStatus` 轮询状态。
3. 任务完成后读取结果；如需中止，调用 `UpdateVideoAnalysisTask` 或 `CancelAsyncTask`。
4. 标签挖掘类任务可通过 `ListAnalysisTagDetailByTaskId` 分页查看明细，或 `ExportAnalysisTagDetailByTaskId` 导出。

### 3. 关键约定

- 请求需携带 AccessKey 签名（ROA 风格），并指向 `cn-beijing` 接入点。
- 标签挖掘建议先调用 `GenerateOutputFormat` 获取示例输出格式，再据此约束 `RunTagMiningAnalysis` 的输出结构。
- 各接口的具体入参、返回字段与错误码不在本概览页展开，请查阅对应 API 文档；作文批改、视频理解相关接口近期有参数与返回结构变更（见下节）。

## 版本变更要点

摘自 [版本说明](../../raw/_short/api-quanmiaolightapp-2024-08-01-changeset-22b678c21d286cd1.md)：

| 变更时间 | 涉及 API | 变更内容 |
| --- | --- | --- |
| 2026-01-14 | GetEssayCorrectionTask | 错误码、返回结构变更 |
| 2026-01-14 | RunEssayCorrection | 错误码变更 |
| 2026-01-07 | SubmitEssayCorrectionTask | 错误码变更 |
| 2025-12-16 | RunVideoAnalysis | 错误码、入参、返回结构变更 |
| 2025-12-16 | SubmitVideoAnalysisTask | 错误码、入参变更 |
| 2025-12-16 / 2025-11-24 | GetVideoAnalysisTask | 错误码、返回结构变更 |
| 2025-10-20 | RunVideoDetectShot、SubmitVideoDetectShotTask、GetVideoDetectShotConfig、UpdateVideoDetectShotConfig、UpdateVideoDetectShotTask | 新增 OpenAPI（智能拆条能力上线） |

集成视频理解与作文批改时，建议锁定 SDK 版本并对照最新变更详情校验解析逻辑，返回结构变更可能导致旧解析代码失效。

## 限制与注意事项

- **地域限制**：仅 `cn-beijing` 提供服务接入点，跨地域调用需自行处理网络与延迟。
- **授权限制**：不支持资源 ARN 与产品级条件关键字，无法按应用/任务维度做细粒度隔离，只能通过 Action 组合控制。
- **前置开通**：使用视频拆条（`RunVideoDetectShot` / `SubmitVideoDetectShotTask`）前，需先免费开通「影视传媒视频理解」轻应用；拆条目前支持节目、新闻、其他三类场景，需按场景选择合适的 prompt。
- **任务取消语义**：`Update*Task` 系列当前只支持取消，不能用于修改其他任务属性。
- **自签名成本**：ROA 自签名实现复杂，非必要不建议绕过官方 SDK。

> **注意**：[API参考](../../raw/_short/api-reference-1-bd7b12764ecc4c91.md) 与 API目录按业务场景组织，但 API概览把 `SubmitEnterpriseVocAnalysisTask`、`SubmitTagMiningAnalysisTask`、`GetEnterpriseVocAnalysisTask` 等异步接口归入「其他」分类，与场景目录的归属不一致；此外 `RunEssayCorrection` 标题为「作文批改」而概述写作「作业批改」。检索接口时建议直接按 API 名称查找，不要依赖分类位置。

## 来源文档

- [API概览](../../raw/_short/api-quanmiaolightapp-2024-08-01-overview-0bb70ed3772b8ff1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-overview)
- [API参考](../../raw/_short/api-reference-1-bd7b12764ecc4c91.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-1)
- [授权信息](../../raw/_short/api-quanmiaolightapp-2024-08-01-ram-5a964f17dc4eea55.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-ram)
- [服务接入点](../../raw/_short/api-quanmiaolightapp-2024-08-01-endpoint-4d4e2ec8c206af82.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-endpoint)
- [API目录](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-cdcb14cc02c51250.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir)
- [版本说明](../../raw/_short/api-quanmiaolightapp-2024-08-01-changeset-22b678c21d286cd1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-changeset)


