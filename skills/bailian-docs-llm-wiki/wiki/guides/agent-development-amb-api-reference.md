# agent development amb api reference

AMB（AiMiaoBi）是百炼平台全妙解决方案产品的 OpenAPI 服务，产品代码为 `AiMiaoBi/2023-08-01`，采用 RPC 签名风格。该 API 覆盖智能写作、文章审校、选题策划、智能搜索、文档阅读、PPT 生成等全链路内容生产能力，面向需要通过程序化方式集成全妙功能的开发者。本文汇总 API 接入方式、功能模块划分、关键参数及权限配置要点。

## 服务接入点

当前 AMB API 仅部署于华北2（北京）地域，详见[服务接入点](../../raw/_short/api-aimiaobi-2023-08-01-endpoint-b7c4556c22ecded6.md)。

| 地域 | 地域 ID | 公网地址 | VPC 地址 |
|------|---------|----------|----------|
| 华北2（北京） | cn-beijing | `aimiaobi.cn-beijing.aliyuncs.com` | `aimiaobi-vpc.cn-beijing.aliyuncs.com` |

> **注意**：目前仅有北京地域可用，无其他地域接入点。如业务部署在其他地域，需通过公网或跨地域 VPC 互通访问。

## SDK 与认证

根据[API概览](../../raw/_short/api-aimiaobi-2023-08-01-overview-500da1a15e86ab2e.md)，推荐接入方式如下：

1. **预置 SDK（推荐）**：官方提供多语言 SDK，可直接从 [SDK 下载页](https://api.aliyun.com/api-tools/sdk/AiMiaoBi?version=2023-08-01) 获取，无需处理签名细节。
2. **自签名对接**：适用于 SDK 无法满足的场景，但实现复杂度高（约 5 个工作日），建议通过钉钉群（147535001692）获取技术支持。

### 身份准备

- 调用前需创建 AccessKey（AK/SK）。
- **安全最佳实践**：创建 RAM 子用户并基于最小权限原则配置策略，避免直接使用主账号 AK。

## 功能模块总览

完整 API 目录见[API目录](../../raw/_short/api-aimiaobi-2023-08-01-dir-78d19d7992a915d5.md)，按业务域划分为以下模块：

### 通用接口

| 分类 | 核心 API | 说明 |
|------|----------|------|
| 授权与会话 | `CreateToken`、`ListDialogues`、`ListVersions`、`GetProperties` | Token 创建、历史记录、版本查询、配置获取 |
| 文件上传下载 | `GenerateUploadConfig`、`GenerateFileUrlByKey` | 先获取 OSS 上传凭证，上传后用 fileKey 关联后续接口 |
| 异步任务管理 | `SubmitAsyncTask`、`QueryAsyncTask`、`CancelAsyncTask`、`ListAsyncTasks` | 提交/查询/取消异步任务 |
| 通用配置 | `CreateGeneralConfig`、`ListGeneralConfigs`、`GetGeneralConfig`、`UpdateGeneralConfig`、`DeleteGeneralConfig` | CRUD 操作管理通用配置项 |

### 妙笔（内容创作与审校）

- **创作文章**：`RunWritingV2`（智能写作）、`RunStepByStepWriting`（分步写作）、`RunQuickWriting`（快速写作）、`RunTextPolishing`（润色）、`RunContinueContent`（续写）、`RunExpandContent`（扩写）、`RunAbbreviationContent`（缩写）、`RunTitleGeneration`（标题生成）、`RunSummaryGenerate`（摘要）、`RunTranslateGeneration`（中英翻译）、`RunKeywordsExtractionGeneration`（关键词抽取）、`SearchNews`（新闻检索）、`GenerateImageTask` / `FetchImageTask`（智能配图）等。
- **文体仿写**：`RunStyleFeatureAnalysis`（特点分析）、`SaveStyleLearningResult`（保存自定义文体）、`ListWritingStyles`（文体列表）。
- **文章审校**：规则库管理（`SubmitAuditNote` → `ConfirmAndPostProcessAuditNote`）、词库管理（`AddAuditTerms` / `EditAuditTerms`）、事实性审核、视频审校（`SubmitVideoAudit` / `QueryVideoAuditResult`）。
- **素材与文档**：素材库管理、自定义文本抽取（`DocumentExtraction`）、文档管理。
- **视频混剪**：`AsyncUploadVideo`、`AsyncCreateClipsTimeLine`、`GetAutoClipsTaskInfo`。

### 妙策（选题策划）

- 选题热点（`ListHotTopics`、`ListFreshViewPoints`）
- 自定义话题与数据源
- 新闻播报
- 企业 VOC 挖掘
- OpenAPI（`SubmitTopicSelectionPerspectiveAnalysisTask` 等）

### 妙搜（智能搜索）

- 数据源管理（`CreateDataset`、`AddDatasetDocument`、`GetDatasetDocument`）
- 智能搜索

### 妙读（文档理解）

- 基础操作（`ListDocs`）
- 生成类（`RunDocIntroduction`、`RunCommentGeneration`）
- 抽取类
- 问答类（`RunGenerateQuestions`）
- 其他（`RunDocTranslation`、`RunDocSmartCard`）

### 其他能力

- **深度写作**：含 `CancelDeepWriteTask` 等异步接口
- **PPT 生成**：`InitiatePptCreationV2`、`RunPptOutlineGeneration`、`BindPptArtifact`、`GetPptConfig`
- **标书生成**
- **系统配置**：干预配置（`InsertInterveneRule`、`ListInterveneRules`）、信源管理

## 关键使用模式

### 文件上传流程

```text
1. 调用 GenerateUploadConfig → 获取 PostUrl + OSS 临时凭证 + fileKey
2. 客户端使用凭证向 PostUrl 上传文件
3. 后续接口使用 fileKey 引用已上传文件（如 GenerateFileUrlByKey）
```

### 异步任务流程

```text
1. SubmitAsyncTask → 获取 taskId
2. QueryAsyncTask(taskId) → 轮询状态直到完成
3. 如需中止：CancelAsyncTask(taskId)
```

### 规则库上传流程

```text
1. SubmitAuditNote(fileKey) → 结构化解析
2. GetAuditNoteProcessingStatus → 等待解析完成
3. DownloadAuditNote → 检查解析结果
4. ConfirmAndPostProcessAuditNote(taskId) → 确认可用于审核
5. GetAuditNotePostProcessingStatus → 确认后处理完成
```

## RAM 权限配置

RAM 代码为 `aimiaobi`，授权粒度为**操作级**（不支持资源级细粒度授权，所有操作的 Resource 均为 `*`）。详细 Action 列表见[授权信息](../../raw/_short/api-aimiaobi-2023-08-01-ram-dffffa31b6d090b1.md)。

权限策略示例：

```json
{
  "Version": "1",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "aimiaobi:RunWritingV2",
        "aimiaobi:RunTextPolishing",
        "aimiaobi:CreateToken"
      ],
      "Resource": "*"
    }
  ]
}
```

常见 Action 命名规则：`aimiaobi:<API名称>`，访问级别包括 create / get / list / update / delete。

## 近期变更

根据[版本说明](../../raw/_short/api-aimiaobi-2023-08-01-changeset-c90bbbbf8d87e9d0.md)，近期重要变更：

| 日期 | API | 变更 |
|------|-----|------|
| 2025-12-29 | `RunTextPolishing` | 错误码和入参变更 |
| 2025-12-19 | `GetPptConfig`、`BindPptArtifact`、`InitiatePptCreation`、`RunPptOutlineGeneration`、`RunAiHelperWriting` | 新增 API |
| 2025-12-16 | `GetDatasetDocument` | 新增 API，入参和返回结构变更 |

> **注意**：`RunTextPolishing` 在短期内（12-25 和 12-29）连续两次入参变更，集成时请确认使用最新版本的参数定义。PPT 生成模块同时存在 `InitiatePptCreation` 和 `InitiatePptCreationV2`，新接入建议使用 V2 版本。

## 限制与注意事项

- **地域限制**：仅支持 cn-beijing，无多地域部署。
- **授权粒度**：当前为操作级，无法对单个文档或数据集做资源级隔离。
- **自签名复杂度**：官方明确提示自签名耗时约 5 个工作日，优先使用 SDK。
- **规则库接口迭代中**：`SubmitAuditNote` 当前要求 fileKey 入参，未来可能改为支持文件 URL 直接传入。
- **删除不可恢复**：`DeleteAuditNote` 会删除账户下所有可用规则库，操作前务必先用 `DownloadAuditNote` 备份。

## 来源文档

- [API参考](../../raw/_short/amb-api-reference-d72979fde6306ecc.md) · [官网](https://help.aliyun.com/zh/model-studio/amb-api-reference)
- [API概览](../../raw/_short/api-aimiaobi-2023-08-01-overview-500da1a15e86ab2e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-overview)
- [服务接入点](../../raw/_short/api-aimiaobi-2023-08-01-endpoint-b7c4556c22ecded6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-endpoint)
- [授权信息](../../raw/_short/api-aimiaobi-2023-08-01-ram-dffffa31b6d090b1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-ram)
- [API目录](../../raw/_short/api-aimiaobi-2023-08-01-dir-78d19d7992a915d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir)
- [版本说明](../../raw/_short/api-aimiaobi-2023-08-01-changeset-c90bbbbf8d87e9d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-changeset)


