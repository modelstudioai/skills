# agent development api reference 1

本页汇总百炼平台全妙轻应用系列（`QuanMiaoLightApp/2024-08-01`）的 OpenAPI 参考信息，涵盖 API 分类目录、服务接入点、鉴权方式与版本变更记录。该 API 集面向电商文案、影视传媒、企业数据挖掘、内容审核、作文批改等垂直场景，提供在线调用和异步任务两种模式。开发者可通过预置 SDK 或自签名方式接入。

---

## API 功能分类

根据 [API概览](../../raw/_short/api-quanmiaolightapp-2024-08-01-overview-0bb70ed3772b8ff1.md)，当前 API 按业务场景划分为以下类别：

| 场景 | 核心 API | 说明 |
|------|----------|------|
| **电商零售推广文案写作** | `RunMarketingInformationWriting`、`RunMarketingInformationExtract` | 文案生成与实体抽取 |
| **传媒/零售文章风格学习** | `RunStyleWriting` | 学习并模仿指定文章的风格与格式 |
| **影视互娱剧本创作** | `RunScriptRefine`、`RunScriptChat`、`RunScriptPlanning`、`RunScriptContinue` | 剧本整理、交互式创作、策划、续写 |
| **影视传媒视频理解** | `SubmitVideoAnalysisTask`、`GetVideoAnalysisTask`、`RunVideoAnalysis` 等 | 支持在线与异步两种模式；含配置管理接口 |
| **影视传媒智能拆条** | `SubmitVideoDetectShotTask`、`GetVideoDetectShotTask`、`RunVideoDetectShot` 等 | 节目/新闻/其他三种场景的视频拆条 |
| **车机网络热点互动问答** | `RunHotTopicChat`、`RunHotTopicSummary` | 热榜问答与自定义摘要生成（流式） |
| **泛企业 VOC 挖掘** | `RunEnterpriseVocAnalysis`、`SubmitEnterpriseVocAnalysisTask` | 在线分析与异步批量分析 |
| **泛企业线索挖掘** | `RunTagMiningAnalysis`、`GenerateOutputFormat` | 标签挖掘及输出格式示例获取 |
| **网络内容安全审核** | `RunNetworkContentAudit` | 内容合规审核 |
| **作文批改** | `RunEssayCorrection`、`RunOcrParse`、`SubmitEssayCorrectionTask`、`GetEssayCorrectionTask` | 在线批改、图片 OCR、异步批改任务 |

此外，[API目录](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-cdcb14cc02c51250.md) 中的"其他"分类包含通用辅助接口：

- `BatchCancelTasks` / `BatchQueryTaskStatus` — 批量取消与查询异步任务
- `CancelAsyncTask` — 按任务 ID 取消单个异步任务
- `GetFileContent` — 获取文件内容
- `GetTaskExecutionStatistics` — 查询任务执行统计
- `ExportAnalysisTagDetailByTaskId` / `ListAnalysisTagDetailByTaskId` — 导出/列出挖掘明细
- `GenerateBroadcastNews` / `HotNewsRecommend` / `ListHotTopicSummaries` — 热榜推荐与播报单查询

---

## 服务接入点

根据 [服务接入点](../../raw/_short/api-quanmiaolightapp-2024-08-01-endpoint-4d4e2ec8c206af82.md)，当前仅开放一个地域：

| 地域 | 地域 ID | 公网地址 | VPC 地址 |
|------|---------|----------|----------|
| 华北2（北京） | `cn-beijing` | `quanmiaolightapp.cn-beijing.aliyuncs.com` | `quanmiaolightapp-vpc.cn-beijing.aliyuncs.com` |

> **注意**：目前仅有 `cn-beijing` 一个接入点，尚无其他地域可用。如需多地域部署，请关注后续版本更新。

---

## 接入方式与关键参数

### API 标准

- **产品标识**：`QuanMiaoLightApp/2024-08-01`
- **签名风格**：ROA（RESTful OpenAPI）
- **预置 SDK**：官方提供多语言 SDK，可在 [阿里云 SDK 下载页](https://api.aliyun.com/api-tools/sdk/QuanMiaoLightApp?version=2024-08-01) 获取，推荐优先使用。
- **自签名对接**：若无适用 SDK，可自行实现 ROA 签名。由于签名逻辑复杂（预计约 5 个工作日），建议通过钉钉服务群（`147535001692`）获取专家指导。

### 身份认证

调用前需准备 AccessKey（AK/SK）。强烈建议使用 RAM 子用户的 AccessKey，而非主账号密钥，遵循最小权限原则。

### 调用模式

| 模式 | 命名规则 | 典型流程 |
|------|----------|----------|
| **在线同步** | `Run*` | 直接调用，返回结果（部分支持流式） |
| **异步任务** | `Submit*Task` → `Get*Task` | 提交任务获取 TaskId，轮询或回调获取结果 |
| **任务管理** | `Update*Task`、`BatchCancelTasks` | 取消任务（目前 Update 仅支持取消操作） |
| **配置管理** | `Get*Config`、`Update*Config` | 读取/更新视频理解、智能拆条的基础配置 |

---

## RAM 授权

根据 [授权信息](../../raw/_short/api-quanmiaolightapp-2024-08-01-ram-5a964f17dc4eea55.md)：

- **RAM 代码**：`quanmiaolightapp`
- **授权粒度**：操作级（不支持资源级 ARN 授权）
- **Resource 字段**：必须设为 `"*"`
- **条件关键字**：无产品级自定义条件，可使用阿里云通用条件关键字

权限策略示例（允许所有轻应用 API 操作）：

```json
{
  "Version": "1",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "quanmiaolightapp:*",
      "Resource": "*"
    }
  ]
}
```

如需精细控制，可将 `Action` 替换为具体操作，例如 `quanmiaolightapp:RunVideoAnalysis`。每个 API 对应的 Action 名称格式为 `quanmiaolightapp:<APIName>`。

> **注意**：授权信息文档中部分 API 的访问级别标注为 `none`（如 `RunStyleWriting`、`RunHotTopicChat` 等），而非标准的 `create`/`read`/`write`。这可能是文档尚未完善，实际授权时仍需在策略中显式声明对应 Action。

---

## 限制与注意事项

1. **智能拆条前置依赖**：使用视频拆条（`RunVideoDetectShot` / `SubmitVideoDetectShotTask`）前，需先在百炼控制台免费开通"影视传媒视频理解"功能。
2. **异步任务取消**：`UpdateVideoAnalysisTask` 和 `UpdateVideoDetectShotTask` 目前仅支持取消操作，不支持修改任务参数。
3. **地域限制**：仅 `cn-beijing` 可用，VPC 接入需确保网络互通。
4. **SDK 优先**：自签名实现成本高，生产环境建议使用官方 SDK。

---

## 近期版本变更

根据 [版本说明](../../raw/_short/api-quanmiaolightapp-2024-08-01-changeset-22b678c21d286cd1.md)，主要变更如下：

| 日期 | 变更概要 |
|------|----------|
| 2026-01-14 | `GetEssayCorrectionTask` 返回结构变更；`RunEssayCorrection` 错误码变更 |
| 2026-01-07 | `SubmitEssayCorrectionTask` 错误码变更 |
| 2025-12-16 | `RunVideoAnalysis` 入参、返回结构、错误码均变更；`SubmitVideoAnalysisTask` 入参变更；`GetVideoAnalysisTask` 返回结构变更 |
| 2025-11-24 | `RunVideoAnalysis`、`GetVideoAnalysisTask` 返回结构与错误码变更 |
| 2025-10-20 | 新增智能拆条全套 API：`RunVideoDetectShot`、`SubmitVideoDetectShotTask`、`GetVideoDetectShotConfig`、`UpdateVideoDetectShotConfig`、`UpdateVideoDetectShotTask` |

> **注意**：视频理解相关 API（`RunVideoAnalysis`、`SubmitVideoAnalysisTask`、`GetVideoAnalysisTask`）在 2025-11 至 2025-12 期间经历了多次入参和返回结构的不兼容变更。如果你基于旧版接口开发，请务必对照最新 API 文档更新请求和响应解析逻辑。

## 来源文档

- [API参考](../../raw/_short/api-reference-1-bd7b12764ecc4c91.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-1)
- [API概览](../../raw/_short/api-quanmiaolightapp-2024-08-01-overview-0bb70ed3772b8ff1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-overview)
- [服务接入点](../../raw/_short/api-quanmiaolightapp-2024-08-01-endpoint-4d4e2ec8c206af82.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-endpoint)
- [授权信息](../../raw/_short/api-quanmiaolightapp-2024-08-01-ram-5a964f17dc4eea55.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-ram)
- [API目录](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-cdcb14cc02c51250.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir)
- [版本说明](../../raw/_short/api-quanmiaolightapp-2024-08-01-changeset-22b678c21d286cd1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-changeset)


