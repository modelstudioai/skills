# agent development api reference 1

本文档汇总百炼平台全妙轻应用系列（QuanMiaoLightApp）的 OpenAPI 参考信息，涵盖 API 版本 `2024-08-01` 的功能分类、服务接入点、RAM 授权配置及近期变更记录。开发者可通过该 API 集合调用电商文案写作、影视视频理解与拆条、企业 VOC 挖掘、作文批改等垂直场景能力。

## 支持的功能模块

根据 [API概览](../../raw/_short/api-quanmiaolightapp-2024-08-01-overview-0bb70ed3772b8ff1.md)，当前 API 按业务场景划分为以下模块：

| 功能模块 | 核心 API | 说明 |
|---|---|---|
| 电商零售推广文案写作 | `RunMarketingInformationWriting`、`RunMarketingInformationExtract` | 文案生成与实体抽取 |
| 传媒/零售文章风格学习 | `RunStyleWriting` | 基于样本的风格化写作 |
| 影视互娱剧本创作 | `RunScriptRefine`、`RunScriptChat`、`RunScriptPlanning`、`RunScriptContinue` | 剧本整理、交互创作、策划、续写 |
| 影视传媒视频理解 | `SubmitVideoAnalysisTask`、`GetVideoAnalysisTask`、`RunVideoAnalysis` 等 | 在线/异步视频分析，含配置管理 |
| 影视传媒智能拆条 | `SubmitVideoDetectShotTask`、`RunVideoDetectShot` 等 | 节目/新闻/其他场景的视频拆条 |
| 车机热点互动问答 | `RunHotTopicChat`、`RunHotTopicSummary` | 热榜问答与摘要生成 |
| 泛企业 VOC 挖掘 | `RunEnterpriseVocAnalysis`、`SubmitEnterpriseVocAnalysisTask` | 在线/异步 VOC 分析 |
| 泛企业线索挖掘 | `RunTagMiningAnalysis`、`GenerateOutputFormat` | 标签挖掘与输出格式示例 |
| 网络内容安全审核 | `RunNetworkContentAudit` | 内容合规检测 |
| 作文批改 | `RunEssayCorrection`、`RunOcrParse`、`SubmitEssayCorrectionTask` | OCR 解析 + 批改（同步/异步） |
| 通用辅助 | `BatchCancelTasks`、`BatchQueryTaskStatus`、`GetFileContent` 等 | 批量任务管理、文件获取、统计查询 |

完整目录结构参见 [API目录](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-cdcb14cc02c51250.md)。

## 服务接入点

当前仅支持华北2（北京）地域：

| 网络类型 | 接入地址 |
|---|---|
| 公网 | `quanmiaolightapp.cn-beijing.aliyuncs.com` |
| VPC | `quanmiaolightapp-vpc.cn-beijing.aliyuncs.com` |

详见 [服务接入点](../../raw/_short/api-quanmiaolightapp-2024-08-01-endpoint-4d4e2ec8c206af82.md)。

## 使用方式

### SDK 调用（推荐）

产品采用 **ROA 签名风格**，官方提供多语言预置 SDK，可直接下载集成：

```
https://api.aliyun.com/api-tools/sdk/QuanMiaoLightApp?version=2024-08-01
```

调用前需准备 AccessKey。建议使用 RAM 用户的 AccessKey，遵循最小权限原则。

### 自签名对接

若 SDK 无法满足需求，可自行实现 ROA 签名。由于签名细节复杂（预计约 5 个工作日），建议通过钉钉群（147535001692）联系技术支持获取指导。

### RAM 授权配置

根据 [授权信息](../../raw/_short/api-quanmiaolightapp-2024-08-01-ram-5a964f17dc4eea55.md)：

- **RamCode**：`quanmiaolightapp`
- **授权粒度**：操作级（不支持资源级 ARN）
- **Resource 字段**：必须设为 `"*"`
- **条件关键字**：无产品级自定义条件，仅支持通用条件关键字

权限策略示例：

```json
{
  "Version": "1",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "quanmiaolightapp:RunVideoAnalysis",
      "Resource": "*"
    }
  ]
}
```

每个 API 对应一个 Action，格式为 `quanmiaolightapp:<ApiName>`。访问级别包括 `create`、`get`、`list`、`update`、`none`。

## 限制和注意事项

> **注意**：智能拆条功能依赖影视传媒视频理解服务，使用前需在控制台免费开通视频理解能力。

- 所有 API 均不支持资源级授权，无法对单个任务或应用做细粒度权限隔离。
- 异步任务（如视频理解、拆条、作文批改、VOC 挖掘）需通过 `Submit*` 提交后轮询 `Get*` 获取结果；取消任务使用对应的 `Update*Task` 或通用 `CancelAsyncTask` / `BatchCancelTasks`。
- 部分 API 的访问级别标记为 `none`（如 `RunStyleWriting`、`RunHotTopicChat`），在编写 RAM 策略时仍需显式授权。

## 近期变更摘要

根据 [版本说明](../../raw/_short/api-quanmiaolightapp-2024-08-01-changeset-22b678c21d286cd1.md)，主要变更如下：

| 时间 | 变更内容 |
|---|---|
| 2026-01-14 | `GetEssayCorrectionTask` 返回结构与错误码变更；`RunEssayCorrection` 错误码变更 |
| 2026-01-07 | `SubmitEssayCorrectionTask` 错误码变更 |
| 2025-12-16 | `RunVideoAnalysis` 入参、返回结构、错误码变更；`SubmitVideoAnalysisTask` 入参与错误码变更 |
| 2025-11-24 | `GetVideoAnalysisTask`、`RunVideoAnalysis` 返回结构与错误码变更 |
| 2025-10-20 | 新增智能拆条全套 API（`RunVideoDetectShot`、`SubmitVideoDetectShotTask`、`GetVideoDetectShotConfig`、`UpdateVideoDetectShotConfig`、`UpdateVideoDetectShotTask`） |

> **注意**：视频理解和作文批改相关 API 在近几个月内经历了多次入参和返回结构变更，集成时请以最新官方文档为准，避免使用缓存的旧版响应结构进行解析。

## 来源文档

- [API参考](../../raw/_short/api-reference-1-bd7b12764ecc4c91.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-1)
- [API概览](../../raw/_short/api-quanmiaolightapp-2024-08-01-overview-0bb70ed3772b8ff1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-overview)
- [服务接入点](../../raw/_short/api-quanmiaolightapp-2024-08-01-endpoint-4d4e2ec8c206af82.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-endpoint)
- [授权信息](../../raw/_short/api-quanmiaolightapp-2024-08-01-ram-5a964f17dc4eea55.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-ram)
- [API目录](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-cdcb14cc02c51250.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir)
- [版本说明](../../raw/_short/api-quanmiaolightapp-2024-08-01-changeset-22b678c21d286cd1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-changeset)


