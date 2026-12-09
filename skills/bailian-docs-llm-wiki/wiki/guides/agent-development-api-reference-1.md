# agent development api reference 1

本页汇总百炼轻应用系列（QuanMiaoLightApp）OpenAPI `2024-08-01` 版本的接入信息，包括服务接入点、鉴权方式、全部 API 分类清单及近期变更记录。该版本采用 ROA 签名风格，覆盖电商文案、影视创作与视频处理、热点问答、企业挖掘、内容审核、作文批改等场景，适用于需要通过程序化方式调用轻应用能力的开发者。完整索引见 [API参考](../../raw/_short/api-reference-1-bd7b12764ecc4c91.md)。

## 产品标识与接入方式

| 项目 | 值 |
| --- | --- |
| 产品代码 / 版本 | `QuanMiaoLightApp` / `2024-08-01` |
| 签名风格 | ROA |
| RAM Code | `quanmiaolightapp` |
| 授权粒度 | 操作级（Action 级） |

### 服务接入点

目前仅提供华北2（北京）一个地域，详见 [服务接入点](../../raw/_short/api-quanmiaolightapp-2024-08-01-endpoint-4d4e2ec8c206af82.md)：

| 地域名称 | 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- | --- |
| 华北2（北京） | cn-beijing | `quanmiaolightapp.cn-beijing.aliyuncs.com` | `quanmiaolightapp-vpc.cn-beijing.aliyuncs.com` |

> **注意**：文档中该表归类在"亚太"标题下，但实际只列出 `cn-beijing` 一个地域。若业务部署在其他地域，需跨地域访问公网或打通网络，不要假设存在其他地域的接入点。

### SDK 与自签名

- 推荐直接使用官方多语言预置 SDK（下载地址：`https://api.aliyun.com/api-tools/sdk/QuanMiaoLightApp?version=2024-08-01`），无需自行处理签名细节。
- 现有 SDK 不满足需求时才考虑自签名对接。官方说明自签名细节复杂，预计需约 5 个工作日，建议先通过服务钉钉群（147535001692）获取指导。
- 调用前需准备身份账号与 AccessKey。

## 鉴权与权限配置

### 账号安全建议

阿里云主账号拥有全部资源的完全管理权限，AccessKey 泄露风险高。生产环境应创建仅具备 API 访问权限的 RAM 用户，并按最小权限原则（PoLP）配置策略；仅在确实需要主账号权限的场景下使用主账号 AK。

### 权限策略结构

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

关键约束（详见 [授权信息](../../raw/_short/api-quanmiaolightapp-2024-08-01-ram-5a964f17dc4eea55.md)）：

- **不支持资源级授权**：`Resource` 只能写 `"*"`，无法指定资源 ARN。因此权限隔离只能通过 Action 维度实现。
- **无产品级条件关键字**：`Condition` 仅可使用通用条件关键字。
- **无关联操作**：所有 Action 均不需要额外依赖权限。
- Action 命名规则为 `quanmiaolightapp:<ApiName>`，例如 `quanmiaolightapp:SubmitVideoAnalysisTask`、`quanmiaolightapp:GetEssayCorrectionTask`。

> **注意**：授权信息表中"访问级别"列的取值混用了 `create` / `get` / `list` / `update` / `none`，与文档正文声明的"写入（Write）、读取（Read）、列出（List）"不一致，且大量 `Run*` 类接口标为 `none`。编写策略时请以 Action 名称为准，不要依赖访问级别列做批量通配（如按 Read 归类筛选）。

## API 能力清单

按业务场景分组，完整分组目录见 [API目录](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-cdcb14cc02c51250.md)，逐个接口的参数与返回值见 [API概览](../../raw/_short/api-quanmiaolightapp-2024-08-01-overview-0bb70ed3772b8ff1.md)。

### 电商零售推广文案写作

| API | 说明 |
| --- | --- |
| RunMarketingInformationWriting | 生成电商零售推广文案 |
| RunMarketingInformationExtract | 电商零售内容实体抽取 |

### 传媒/零售文章风格与格式学习

| API | 说明 |
| --- | --- |
| RunStyleWriting | 学习并复用目标文章的風格与格式进行写作 |

### 影视互娱剧本创作

| API | 说明 |
| --- | --- |
| RunScriptPlanning | 剧本策划 |
| RunScriptChat | 交互式长剧本创作 |
| RunScriptContinue | 剧本续写 |
| RunScriptRefine | 剧本对话内容整理 |

### 影视传媒视频理解

| API | 类型 | 说明 |
| --- | --- | --- |
| RunVideoAnalysis | 在线 | 同步视频理解 |
| SubmitVideoAnalysisTask | 异步 | 提交离线视频理解任务 |
| GetVideoAnalysisTask | 异步 | 查询任务状态与结果 |
| UpdateVideoAnalysisTask | 异步 | 修改任务状态，**当前仅支持取消** |
| UpdateVideoAnalysisTasks | 异步 | 批量取消任务 |
| GetVideoAnalysisConfig / UpdateVideoAnalysisConfig | 配置 | 读取 / 更新基础配置 |

### 影视传媒智能拆条

| API | 类型 | 说明 |
| --- | --- | --- |
| RunVideoDetectShot | 在线 | 同步视频拆条 |
| SubmitVideoDetectShotTask | 异步 | 提交拆条任务 |
| GetVideoDetectShotTask | 异步 | 查询任务状态与结果 |
| UpdateVideoDetectShotTask | 异步 | 修改任务状态，**当前仅支持取消** |
| GetVideoDetectShotConfig / UpdateVideoDetectShotConfig | 配置 | 读取 / 更新配置 |

拆条支持三类场景：节目场景、新闻场景、其他场景。使用前需先免费开通"影视传媒视频理解"应用：
`https://bailian.console.aliyun.com/?tab=app#/app/app-market/quanmiao/video-comprehend`

### 车机网络热点信息互动问答

| API | 说明 |
| --- | --- |
| RunHotTopicChat | 对播报单、新闻、开放域内容进行问答 |
| RunHotTopicSummary | 流式生成自定义风格的热点摘要 |
| GenerateBroadcastNews | 理解用户意图，返回对应频道热点列表（归类于"其他"） |
| ListHotTopicSummaries | 查询完整播报单内容（归类于"其他"） |
| HotNewsRecommend | 新闻热点推荐（归类于"其他"） |

### 泛企业 VOC 挖掘与线索挖掘

| API | 说明 |
| --- | --- |
| RunEnterpriseVocAnalysis | 在线企业 VOC 分析 |
| SubmitEnterpriseVocAnalysisTask / GetEnterpriseVocAnalysisTask | VOC 异步任务提交与结果查询 |
| RunTagMiningAnalysis | 在线标签（线索）挖掘 |
| SubmitTagMiningAnalysisTask / GetTagMiningAnalysisTask | 标签挖掘异步任务提交与结果查询 |
| GenerateOutputFormat | 获取标签挖掘的示例输出格式，便于对齐结构化解析 |
| ListAnalysisTagDetailByTaskId / ExportAnalysisTagDetailByTaskId | 按任务 ID 查询 / 导出挖掘明细 |

### 网络内容安全审核

| API | 说明 |
| --- | --- |
| RunNetworkContentAudit | 网络内容安全审核 |

### 作文批改

| API | 说明 |
| --- | --- |
| RunOcrParse | 作文图片 OCR 解析 |
| RunEssayCorrection | 在线作文批改 |
| SubmitEssayCorrectionTask / GetEssayCorrectionTask | 异步批改任务提交与结果查询 |

### 通用任务管理

| API | 说明 |
| --- | --- |
| BatchQueryTaskStatus | 批量查询异步任务状态 |
| BatchCancelTasks | 批量取消异步任务 |
| CancelAsyncTask | 按任务 ID 取消单个异步任务 |
| GetTaskExecutionStatistics | 查询任务执行情况统计 |
| GetFileContent | 获取文件内容 |

> **注意**：`BatchCancelTasks` / `CancelAsyncTask` 与各场景专用的 `UpdateVideoAnalysisTask` / `UpdateVideoDetectShotTask` 在功能上存在重叠，原始文档未说明适用范围差异。建议优先使用场景专用接口，通用接口作为兜底，并在集成前实测确认。

## 使用方式

### 典型调用模式

1. **在线（同步/流式）接口**：以 `Run*` 命名，直接返回结果，适合低延迟交互场景（如 `RunHotTopicChat`、`RunScriptChat`、`RunVideoAnalysis`）。部分接口为流式输出（如 `RunHotTopicSummary`）。
2. **异步任务接口**：`Submit*Task` 提交 → `Get*Task` 轮询状态与结果 → 需要中止时用 `Update*Task` 或 `CancelAsyncTask`。适合长视频、批量文本等耗时处理。
3. **配置类接口**：`Get*Config` / `Update*Config` 用于维护视频理解、拆条的基础配置，建议在任务提交前完成配置校验。

### 接入步骤

1. 在百炼控制台开通对应轻应用（智能拆条依赖视频理解应用开通）。
2. 创建 RAM 用户并生成 AccessKey，授予所需 `quanmiaolightapp:*` Action，`Resource` 固定为 `"*"`。
3. 下载对应语言 SDK，配置地域 `cn-beijing` 与接入点（VPC 内网优先使用 VPC 地址）。
4. 先用小样本验证在线接口，再切换到异步任务模式做批量处理。

## 限制与注意事项

- **地域单一**：仅 `cn-beijing` 可用，跨地域调用需自行评估网络延迟与合规要求。
- **权限粒度粗**：不支持资源 ARN 与产品级条件关键字，无法按应用实例或工作空间做细粒度隔离，需在业务侧补充访问控制。
- **任务状态修改能力有限**：`UpdateVideoAnalysisTask`、`UpdateVideoDetectShotTask` 目前仅支持取消操作，不能用于改参重跑。
- **前置开通依赖**：智能拆条必须先开通影视传媒视频理解应用，否则调用会失败。
- **接口仍在演进**：入参、返回结构与错误码均有变更历史，客户端应对未知字段做兼容处理，避免严格反序列化导致解析失败。

## 近期版本变更

摘录自 [版本说明](../../raw/_short/api-quanmiaolightapp-2024-08-01-changeset-22b678c21d286cd1.md)：

| 变更日期 | 涉及 API | 变更内容 |
| --- | --- | --- |
| 2026-01-14 | GetEssayCorrectionTask | 错误码、返回结构变更 |
| 2026-01-14 | RunEssayCorrection | 错误码变更 |
| 2026-01-07 | SubmitEssayCorrectionTask | 错误码变更 |
| 2025-12-16 | RunVideoAnalysis | 错误码、入参、返回结构变更 |
| 2025-12-16 | SubmitVideoAnalysisTask | 错误码、入参变更 |
| 2025-12-16 / 2025-11-24 | GetVideoAnalysisTask | 错误码、返回结构变更 |
| 2025-10-20 | RunVideoDetectShot、SubmitVideoDetectShotTask、GetVideoDetectShotConfig、UpdateVideoDetectShotConfig、UpdateVideoDetectShotTask | 新增 OpenAPI（智能拆条能力上线） |

> **注意**：`RunVideoAnalysis` 与 `SubmitVideoAnalysisTask` 在 2025-12-16 发生过**入参变更**，`GetVideoAnalysisTask`、`GetEssayCorrectionTask` 发生过**返回结构变更**。基于旧版文档或旧 SDK 编写的代码可能失效，升级 SDK 后请回归测试视频理解与作文批改链路。

> **注意**：`GetVideoDetectShotTask` 已出现在 API 概览与授权信息中，但版本说明的 2025-10-20 新增列表未包含该接口，变更记录不完整。判断接口可用性时应以 API 概览和实际调用结果为准，而非仅依赖版本说明。

## 来源文档

- [API参考](../../raw/_short/api-reference-1-bd7b12764ecc4c91.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-1)
- [API概览](../../raw/_short/api-quanmiaolightapp-2024-08-01-overview-0bb70ed3772b8ff1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-overview)
- [服务接入点](../../raw/_short/api-quanmiaolightapp-2024-08-01-endpoint-4d4e2ec8c206af82.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-endpoint)
- [授权信息](../../raw/_short/api-quanmiaolightapp-2024-08-01-ram-5a964f17dc4eea55.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-ram)
- [API目录](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-cdcb14cc02c51250.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir)
- [版本说明](../../raw/_short/api-quanmiaolightapp-2024-08-01-changeset-22b678c21d286cd1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-changeset)


