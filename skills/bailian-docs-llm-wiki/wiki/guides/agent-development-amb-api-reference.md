# agent development amb api reference

AMB（AiMiaoBi）是百炼平台全妙解决方案产品的 OpenAPI 服务，产品标识为 `AiMiaoBi/2023-08-01`，采用 RPC 签名风格。该 API 覆盖智能写作、文章审校、选题策划、智能搜索、文档阅读、PPT 生成等多个业务模块，提供多语言预置 SDK 供开发者直接调用。本文汇总 AMB API 的接入方式、功能分类、权限配置及近期变更，帮助开发者快速完成集成。

## 服务接入点

当前 AMB API 仅在华北2（北京）地域提供服务，详见[服务接入点](../../raw/_short/api-aimiaobi-2023-08-01-endpoint-b7c4556c22ecded6.md)。

| 地域 | 地域 ID | 公网接入地址 | VPC 接入地址 |
|------|---------|-------------|-------------|
| 华北2（北京） | cn-beijing | `aimiaobi.cn-beijing.aliyuncs.com` | `aimiaobi-vpc.cn-beijing.aliyuncs.com` |

> **注意**：目前仅支持单一地域（cn-beijing），如需其他地域部署需关注后续版本更新。

## 认证与授权

### AccessKey 准备

调用 API 前需准备阿里云账号的 AccessKey。出于安全考虑，建议创建 RAM 用户并按最小权限原则配置策略，避免直接使用主账号 AccessKey。

### RAM 权限策略

AMB 的 RAM 代码为 `aimiaobi`，授权粒度为**操作级**。权限策略采用标准 JSON 格式，核心字段包括：

- **Effect**：`Allow` 或 `Deny`
- **Action**：具体操作，格式为 `aimiaobi:<ApiName>`，如 `aimiaobi:RunWriting`、`aimiaobi:CreateToken`
- **Resource**：当前所有操作的资源类型均为 `*`（全部资源），不支持资源级细粒度授权
- **Condition**：可选，用于附加授权条件

完整的 Action 列表及访问级别定义参见[授权信息](../../raw/_short/api-aimiaobi-2023-08-01-ram-dffffa31b6d090b1.md)。

### SDK 与自签名

官方已封装常见编程语言的 SDK，可通过 [SDK 下载页](https://api.aliyun.com/api-tools/sdk/AiMiaoBi?version=2023-08-01) 获取。若需自签名对接，预计耗时约 5 个工作日，建议通过钉钉群（147535001692）联系技术支持获取指导。

## API 功能分类

根据[API概览](../../raw/_short/api-aimiaobi-2023-08-01-overview-500da1a15e86ab2e.md)和[API目录](../../raw/_short/api-aimiaobi-2023-08-01-dir-78d19d7992a915d5.md)，AMB API 按业务领域划分为以下模块：

### 通用接口

| 子模块 | 关键 API | 说明 |
|--------|---------|------|
| 基础通用 | `CreateToken`、`ListDialogues`、`ListVersions`、`GetProperties` | Token 管理、历史记录、版本与配置查询 |
| 文件上传下载 | `GenerateUploadConfig`、`GenerateFileUrlByKey` | 先获取 OSS 临时鉴权信息上传文件，再通过 fileKey 获取可访问 URL |
| 异步任务管理 | `SubmitAsyncTask`、`QueryAsyncTask`、`CancelAsyncTask`、`ListAsyncTasks` | 提交/查询/取消异步任务 |
| 通用配置 | `CreateGeneralConfig`、`ListGeneralConfigs`、`GetGeneralConfig`、`UpdateGeneralConfig`、`DeleteGeneralConfig` | CRUD 配置项 |

### 妙笔（智能创作与审校）

- **创作文章**：`RunWritingV2`（智能写作）、`RunStepByStepWriting`（分步骤写作）、`RunQuickWriting`（快速写作）、`RunTextPolishing`（润色）、`RunContinueContent`（续写）、`RunExpandContent`（扩写）、`RunAbbreviationContent`（缩写）、`RunTitleGeneration`（标题生成）、`RunSummaryGenerate`（摘要）、`RunTranslateGeneration`（中英翻译）、`RunKeywordsExtractionGeneration`（关键词抽取）、`SearchNews`（新闻检索）、`GenerateImageTask` / `FetchImageTask`（智能配图）等
- **文体仿写**：`RunStyleFeatureAnalysis`（内容特点分析）、`SaveStyleLearningResult`（保存自定义文体）、`ListWritingStyles`（文体列表）
- **文章审校**：规则库管理（`SubmitAuditNote` → `ConfirmAndPostProcessAuditNote` 流程）、词库管理（`AddAuditTerms` / `EditAuditTerms`）、事实性审核、智能审校结果查询
- **视频审校**：`SubmitVideoAudit`、`QueryVideoAuditResult`
- **视频混剪**：`AsyncUploadVideo`、`AsyncCreateClipsTimeLine`、`GetAutoClipsTaskInfo`
- **文档管理与素材库**：文档 CRUD、素材文档管理、自定义文本抽取

### 妙策（选题与策划）

- 选题热点（`ListHotTopics`、`ListFreshViewPoints`）
- 自定义话题与数据源
- 新闻播报
- 企业 VOC 挖掘
- OpenAPI 扩展接口

### 妙搜（智能搜索）

- 数据源管理（`CreateDataset`、`DeleteDataset`、`ListDatasetDocuments`、`GetDatasetDocument`）
- 智能搜索

### 妙读（文档理解）

- 基础操作类（`ListDocs` 等）
- 生成类（`RunDocIntroduction`、`RunCommentGeneration`）
- 抽取类、问答类（`RunGenerateQuestions`）
- 其他（`RunDocTranslation`、`RunDocSmartCard`）

### 其他能力

- **深度写作**：含 `CancelDeepWriteTask` 等任务管理接口
- **PPT 生成**：`InitiatePptCreationV2`、`RunPptOutlineGeneration`、`BindPptArtifact`、`GetPptConfig`
- **标书生成**
- **系统配置**：干预配置（规则增删改查）、信源管理
- **公文库检索**

## 文件上传流程

文件上传采用三步式流程：

1. 调用 `GenerateUploadConfig` 获取上传配置，返回 `PostUrl`（OSS 地址）及临时鉴权信息（`key`、`OSSAccessKeyId`、`Signature`、`policy`）和文件唯一标识 `fileKey`
2. 客户端使用上述信息向 OSS 上传文件
3. 后续接口通过 `fileKey` 引用已上传文件（如调用 `GenerateFileUrlByKey` 生成临时访问 URL）

> **注意**：部分接口（如 `SubmitAuditNote`）当前要求使用 `fileKey` 作为入参，未来可能改为支持文件 URL，请关注[版本说明](../../raw/_short/api-aimiaobi-2023-08-01-changeset-c90bbbbf8d87e9d0.md)中的变更记录。

## 近期 API 变更

以下为截至 2025 年 12 月底的重要变更：

| 日期 | API | 变更内容 |
|------|-----|---------|
| 2025-12-29 | `RunTextPolishing` | 错误码及入参变更 |
| 2025-12-25 | `RunTextPolishing` | 错误码及入参变更 |
| 2025-12-19 | `GetPptConfig`、`BindPptArtifact`、`InitiatePptCreation`、`RunPptOutlineGeneration`、`RunAiHelperWriting` | 新增 API |
| 2025-12-16 | `GetDatasetDocument` | 新增 API，入参及返回结构变更 |
| 2025-12-16 | `AddDatasetDocument` | 内部配置变更，不影响调用 |

> **注意**：`RunTextPolishing` 在短期内连续两次变更入参和错误码，集成时请确认使用最新版本的参数定义。PPT 生成模块存在 `InitiatePptCreation` 和 `InitiatePptCreationV2` 两个版本，RAM 授权表中列出的是 V2 版本，开发时请注意区分。

## 限制与注意事项

- **地域限制**：当前仅支持 cn-beijing 单地域部署
- **授权粒度**：所有 API 操作的资源类型均为"全部资源"（`*`），暂不支持资源级别的细粒度权限控制
- **异步模式**：图片生成、视频审校、视频混剪、深度写作等耗时操作采用异步任务模式，需通过轮询或回调获取结果
- **自签名复杂度**：RPC 签名机制较为复杂，优先使用官方 SDK；如需自签名务必联系技术支持
- **规则库管理流程**：自定义审校规则库需经过"上传 → 查询解析状态 → 确认并后处理 → 查询后处理状态"的多步流程，不可跳过确认步骤

## 来源文档

- [API参考](../../raw/_short/amb-api-reference-d72979fde6306ecc.md) · [官网](https://help.aliyun.com/zh/model-studio/amb-api-reference)
- [API概览](../../raw/_short/api-aimiaobi-2023-08-01-overview-500da1a15e86ab2e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-overview)
- [服务接入点](../../raw/_short/api-aimiaobi-2023-08-01-endpoint-b7c4556c22ecded6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-endpoint)
- [授权信息](../../raw/_short/api-aimiaobi-2023-08-01-ram-dffffa31b6d090b1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-ram)
- [API目录](../../raw/_short/api-aimiaobi-2023-08-01-dir-78d19d7992a915d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir)
- [版本说明](../../raw/_short/api-aimiaobi-2023-08-01-changeset-c90bbbbf8d87e9d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-changeset)


