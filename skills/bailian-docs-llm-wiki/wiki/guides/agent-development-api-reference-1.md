# agent development api reference 1

本文档汇总百炼平台全妙轻应用（QuanMiaoLightApp）`2024-08-01` 版本的 OpenAPI 参考信息，涵盖服务接入点、功能分类、授权机制及版本变更。该 API 采用 ROA 签名风格，提供多语言预置 SDK，支持电商文案写作、影视剧本创作、视频理解与拆条、企业 VOC 挖掘等十余个业务场景的在线和异步调用。

---

## 服务接入点

当前仅支持华北2（北京）地域，详见 [服务接入点](../../raw/_short/api-quanmiaolightapp-2024-08-01-endpoint-4d4e2ec8c206af82.md)。

| 地域 | 地域 ID | 公网接入地址 | VPC 接入地址 |
|------|---------|-------------|-------------|
| 华北2（北京） | `cn-beijing` | `quanmiaolightapp.cn-beijing.aliyuncs.com` | `quanmiaolightapp-vpc.cn-beijing.aliyuncs.com` |

> **注意**：目前仅有 `cn-beijing` 一个地域可用，暂无其他地域接入点。如需跨地域访问，请通过公网地址调用。

---

## 功能分类与 API 列表

根据 [API概览](../../raw/_short/api-quanmiaolightapp-2024-08-01-overview-0bb70ed3772b8ff1.md)，QuanMiaoLightApp 按业务场景划分为以下类别：

### 电商零售推广文案写作

| API | 说明 |
|-----|------|
| `RunMarketingInformationWriting` | 生成电商零售推广文案 |
| `RunMarketingInformationExtract` | 电商零售内容实体抽取 |

### 传媒/零售文章风格与格式学习

| API | 说明 |
|-----|------|
| `RunStyleWriting` | 学习并模仿指定文章的风格与格式进行写作 |

### 影视互娱剧本创作

| API | 说明 |
|-----|------|
| `RunScriptRefine` | 剧本对话内容整理 |
| `RunScriptChat` | 交互式长剧本创作 |
| `RunScriptPlanning` | 剧本策划 |
| `RunScriptContinue` | 剧本续写 |

### 影视传媒视频理解

| API | 说明 |
|-----|------|
| `RunVideoAnalysis` | 在线视频理解任务 |
| `SubmitVideoAnalysisTask` | 提交视频理解异步任务 |
| `GetVideoAnalysisTask` | 获取异步任务状态和结果 |
| `UpdateVideoAnalysisConfig` | 更新视频理解配置 |
| `GetVideoAnalysisConfig` | 获取视频理解基础配置 |
| `UpdateVideoAnalysisTask` | 修改异步任务状态（仅支持取消） |
| `UpdateVideoAnalysisTasks` | 批量取消视频理解任务 |

### 影视传媒智能拆条

| API | 说明 |
|-----|------|
| `RunVideoDetectShot` | 在线视频拆条任务 |
| `SubmitVideoDetectShotTask` | 提交视频拆条异步任务 |
| `GetVideoDetectShotTask` | 获取拆条异步任务结果 |
| `UpdateVideoDetectShotTask` | 修改拆条任务状态（仅支持取消） |
| `UpdateVideoDetectShotConfig` | 更新拆条配置 |
| `GetVideoDetectShotConfig` | 获取拆条配置 |

> **注意**：使用智能拆条功能前，需先在百炼控制台免费开通"影视传媒视频理解"服务。拆条支持三种场景：节目场景、新闻场景、其他场景。

### 车机网络热点信息互动问答

| API | 说明 |
|-----|------|
| `RunHotTopicChat` | 播报单（热榜）问答，支持新闻和开放域内容 |
| `RunHotTopicSummary` | 流式生成自定义风格的热点摘要 |

### 泛企业 VOC 挖掘

| API | 说明 |
|-----|------|
| `RunEnterpriseVocAnalysis` | 在线企业 VOC 分析 |
| `SubmitEnterpriseVocAnalysisTask` | 提交企业 VOC 异步任务 |
| `GetEnterpriseVocAnalysisTask` | 获取企业 VOC 分析任务结果 |

### 泛企业线索挖掘

| API | 说明 |
|-----|------|
| `GenerateOutputFormat` | 获取标签挖掘示例输出格式 |
| `RunTagMiningAnalysis` | 在线标签挖掘分析 |
| `SubmitTagMiningAnalysisTask` | 提交标签挖掘异步任务 |
| `GetTagMiningAnalysisTask` | 获取标签挖掘任务结果 |

### 网络内容安全审核

| API | 说明 |
|-----|------|
| `RunNetworkContentAudit` | 网络内容安全审核 |

### 作文批改

| API | 说明 |
|-----|------|
| `RunEssayCorrection` | 在线作文批改 |
| `RunOcrParse` | 作文图片 OCR 解析 |
| `SubmitEssayCorrectionTask` | 提交作文批改异步任务 |
| `GetEssayCorrectionTask` | 获取作文批改任务结果 |

### 通用辅助接口

| API | 说明 |
|-----|------|
| `GenerateBroadcastNews` | 播报单热点推荐 |
| `ListHotTopicSummaries` | 查询完整播报单内容 |
| `HotNewsRecommend` | 新闻热点推荐 |
| `GetFileContent` | 获取文件内容 |
| `BatchCancelTasks` | 批量取消异步任务 |
| `BatchQueryTaskStatus` | 批量查询异步任务状态 |
| `CancelAsyncTask` | 根据任务 ID 取消异步任务 |
| `ExportAnalysisTagDetailByTaskId` | 导出挖掘任务明细 |
| `ListAnalysisTagDetailByTaskId` | 获取挖掘结果明细列表 |
| `GetTaskExecutionStatistics` | 查询任务执行情况统计 |

---

## 接入方式与关键参数

### 签名与 SDK

- **产品标识**：`QuanMiaoLightApp/2024-08-01`
- **签名风格**：ROA（Resource Oriented Architecture）
- **SDK 下载**：[多语言 SDK](https://api.aliyun.com/api-tools/sdk/QuanMiaoLightApp?version=2024-08-01)（Java、Python、Go 等）
- **自签名对接**：复杂度较高（约 5 个工作日），建议通过钉钉群 `147535001692` 获取技术支持

### 身份认证

调用 API 前需准备 AccessKey（AK/SK）。强烈建议使用 RAM 用户而非主账号 AccessKey，遵循最小权限原则。

### 调用模式

API 分为两种调用模式：

| 模式 | 命名规则 | 适用场景 |
|------|---------|---------|
| **在线同步** | `Run*` | 实时性要求高、数据量较小的请求 |
| **异步任务** | `Submit*` → `Get*` | 视频处理、大批量分析等耗时任务 |

异步任务的典型流程：
1. 调用 `Submit*Task` 提交任务，获取 `taskId`
2. 轮询 `Get*Task` 查询任务状态和结果
3. 如需取消，调用 `Update*Task` 或 `CancelAsyncTask`

---

## 授权与权限控制

根据 [授权信息](../../raw/_short/api-quanmiaolightapp-2024-08-01-ram-5a964f17dc4eea55.md)，RAM 相关要点如下：

- **RamCode**：`quanmiaolightapp`
- **授权粒度**：操作级（不支持资源级 ARN 授权）
- **Resource 字段**：必须设置为 `"*"`
- **条件关键字**：无产品级自定义条件，仅支持阿里云通用条件关键字

权限策略示例（允许所有 QuanMiaoLightApp 操作）：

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

如仅需部分功能，可按 Action 精确授权，例如：

```json
{
  "Effect": "Allow",
  "Action": [
    "quanmiaolightapp:RunVideoAnalysis",
    "quanmiaolightapp:GetVideoAnalysisTask",
    "quanmiaolightapp:SubmitVideoAnalysisTask"
  ],
  "Resource": "*"
}
```

各 API 对应的 Action 格式为 `quanmiaolightapp:<API名称>`，访问级别包括 `create`、`get`、`list`、`update`、`none`。

---

## 版本变更记录

根据 [版本说明](../../raw/_short/api-quanmiaolightapp-2024-08-01-changeset-22b678c21d286cd1.md)，近期重要变更如下：

| 日期 | 变更内容 |
|------|---------|
| 2026-01-14 | `GetEssayCorrectionTask` 返回结构变更；`RunEssayCorrection` 错误码变更 |
| 2026-01-07 | `SubmitEssayCorrectionTask` 错误码变更 |
| 2025-12-16 | `RunVideoAnalysis` 入参和返回结构变更；`SubmitVideoAnalysisTask` 入参变更；`GetVideoAnalysisTask` 返回结构变更 |
| 2025-11-24 | `RunVideoAnalysis` 和 `GetVideoAnalysisTask` 返回结构变更 |
| 2025-10-20 | 新增智能拆条全部 API：`RunVideoDetectShot`、`SubmitVideoDetectShotTask`、`GetVideoDetectShotConfig`、`UpdateVideoDetectShotConfig`、`UpdateVideoDetectShotTask` |

> **注意**：视频理解和作文批改相关 API 在近期有多次入参/返回结构变更，升级 SDK 或调整集成代码时请务必核对最新文档，避免因字段变动导致解析失败。

---

## 限制与注意事项

1. **地域限制**：当前仅 `cn-beijing` 可用，无海外节点。
2. **资源级授权不支持**：RAM 策略中 Resource 只能为 `*`，无法限定到具体实例或任务。
3. **智能拆条前置依赖**：必须先开通"影视传媒视频理解"服务才能使用拆条 API。
4. **异步任务取消**：`UpdateVideoAnalysisTask` 和 `UpdateVideoDetectShotTask` 目前仅支持取消操作，不支持暂停或恢复。
5. **自签名复杂度高**：官方建议优先使用预置 SDK；如需自签名，建议联系技术支持（钉钉群 `147535001692`）。
6. **API 版本固定**：当前版本号为 `2024-08-01`，所有接口均在此版本下发布，请关注变更日志及时适配。

## 来源文档

- [服务接入点](../../raw/_short/api-quanmiaolightapp-2024-08-01-endpoint-4d4e2ec8c206af82.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-endpoint)
- [API参考](../../raw/_short/api-reference-1-bd7b12764ecc4c91.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-1)
- [API概览](../../raw/_short/api-quanmiaolightapp-2024-08-01-overview-0bb70ed3772b8ff1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-overview)
- [授权信息](../../raw/_short/api-quanmiaolightapp-2024-08-01-ram-5a964f17dc4eea55.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-ram)
- [API目录](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-cdcb14cc02c51250.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir)
- [版本说明](../../raw/_short/api-quanmiaolightapp-2024-08-01-changeset-22b678c21d286cd1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-changeset)


