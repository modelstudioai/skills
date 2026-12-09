# agent development amb api reference

全妙（AiMiaoBi）解决方案产品的 OpenAPI 参考，产品代码为 `AiMiaoBi/2023-08-01`，采用 RPC 签名风格。该 API 体系覆盖妙笔（创作、审校、素材管理）、妙策（选题热点、新闻播报）、妙搜（智能搜索）、妙读（文档理解与问答）以及深度写作、PPT 生成、标书生成等能力模块。开发者可通过预置 SDK 或自签名方式接入，当前仅支持华北2（北京）地域。

---

## 服务接入点

根据 [服务接入点](../../raw/_short/api-aimiaobi-2023-08-01-endpoint-b7c4556c22ecded6.md)，当前可用的接入地址如下：

| 地域 | 地域 ID | 公网接入地址 | VPC 接入地址 |
|------|---------|-------------|-------------|
| 华北2（北京） | `cn-beijing` | `aimiaobi.cn-beijing.aliyuncs.com` | `aimiaobi-vpc.cn-beijing.aliyuncs.com` |

> **注意**：目前仅提供北京地域的接入点，其他地域暂不可用。VPC 接入适用于同地域阿里云内网调用场景。

---

## 认证与授权

### AccessKey 准备

调用 API 前需准备阿里云 AccessKey。出于安全考虑，建议创建 RAM 用户并按最小权限原则配置策略，避免直接使用主账号 AccessKey。

### RAM 权限策略

根据 [授权信息](../../raw/_short/api-aimiaobi-2023-08-01-ram-dffffa31b6d090b1.md)，RAM 代码为 `aimiaobi`，授权粒度为**操作级**。所有操作的资源类型均为"全部资源"（`*`），不支持资源级细粒度授权。

权限策略示例：

```json
{
  "Version": "1",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "aimiaobi:RunWriting",
      "Resource": "*"
    }
  ]
}
```

常见 Action 举例：

| Action | 对应 API | 访问级别 |
|--------|---------|---------|
| `aimiaobi:CreateToken` | CreateToken | create |
| `aimiaobi:RunWriting` | RunWriting | create |
| `aimiaobi:RunStyleFeatureAnalysis` | RunStyleFeatureAnalysis | get |
| `aimiaobi:ListMaterialDocuments` | ListMaterialDocuments | list |
| `aimiaobi:DeleteAuditTerms` | DeleteAuditTerms | delete |
| `aimiaobi:InitiatePptCreationV2` | InitiatePptCreationV2 | create |

完整 Action 列表请查阅原始授权文档。

---

## API 功能模块总览

根据 [API目录](../../raw/_short/api-aimiaobi-2023-08-01-dir-78d19d7992a915d5.md) 和 [API概览](../../raw/_short/api-aimiaobi-2023-08-01-overview-500da1a15e86ab2e.md)，API 按以下模块组织：

### 通用接口

| 分类 | 核心 API | 说明 |
|------|---------|------|
| 基础 | `CreateToken` | 创建在线推理临时 Token |
| 基础 | `ListDialogues` | 获取推理历史记录 |
| 基础 | `ListVersions` / `GetProperties` | 获取版本与配置信息 |
| 文件上传下载 | `GenerateUploadConfig` | 获取 OSS 上传配置（PostUrl + 临时鉴权） |
| 文件上传下载 | `GenerateFileUrlByKey` | 通过 fileKey 生成临时公开 URL |
| 异步任务 | `SubmitAsyncTask` / `QueryAsyncTask` / `CancelAsyncTask` / `ListAsyncTasks` | 异步任务生命周期管理 |
| 通用配置 | `CreateGeneralConfig` / `ListGeneralConfigs` / `GetGeneralConfig` / `UpdateGeneralConfig` / `DeleteGeneralConfig` | CRUD 配置项 |

### 妙笔 — 创作文章

核心写作 API：

| API | 功能 |
|-----|------|
| `RunWritingV2` | 智能写作（推荐） |
| `RunWriting` | 直接写作 |
| `RunStepByStepWriting` | 大纲 + 摘编分步写作 |
| `RunQuickWriting` | 快速写作（直接输入指令） |
| `RunAiHelperWriting` | AI 助手帮写 |
| `RunTextPolishing` | 文本润色 |
| `RunContinueContent` | 内容续写 |
| `RunExpandContent` / `RunAbbreviationContent` | 扩写 / 缩写 |
| `RunWriteToneGeneration` | 文风改写 |
| `RunTitleGeneration` / `RunSummaryGenerate` | 标题 / 摘要生成 |
| `RunKeywordsExtractionGeneration` | 关键词抽取 |
| `RunTranslateGeneration` | 中英翻译 |
| `SearchNews` | 互联网新闻检索 |
| `GenerateImageTask` / `FetchImageTask` | 异步智能配图 |
| `ListBuildConfigs` | 获取系统预设（文体、篇幅、语言等） |
| `FeedbackDialogue` | 反馈生成内容质量 |

### 妙笔 — 文体仿写

`RunStyleFeatureAnalysis` → `SaveStyleLearningResult` → `ListWritingStyles` 完成自定义文体的分析、保存和使用。支持查询（`GetStyleLearningResult`、`ListStyleLearningResult`）和删除（`DeleteStyleLearningResult`）。

### 妙笔 — 审校体系

- **文章审校**：智能审核 + 事实性审核
- **规则库管理**：`SubmitAuditNote` → `GetAuditNoteProcessingStatus` → `ConfirmAndPostProcessAuditNote` → `GetAvailableAuditNotes`，支持下载和删除
- **词库管理**：`AddAuditTerms` / `EditAuditTerms` / `DeleteAuditTerms` / `ListAuditTerms`
- **视频审校**：`SubmitVideoAudit` → `QueryVideoAuditResult`

### 妙笔 — 其他

- **文档管理**：生成内容的增删改查
- **素材库**：素材文档管理 + 自定义文本抽取（`DocumentExtraction`）
- **视频混剪**：异步上传视频、创建剪辑时间线、获取任务结果

### 妙策

- **选题热点**：`ListHotTopics` / `ListFreshViewPoints`
- **自定义话题**：话题观点分析与推荐
- **自定义数据源**：数据源任务管理
- **新闻播报** / **企业 VOC 挖掘**
- **OpenAPI**：选题视角分析任务提交

### 妙搜

- **数据源管理**：`CreateDataset` / `DeleteDataset` / `ListDatasetDocuments` / `GetDatasetDocument`
- **智能搜索**

### 妙读

- **基础操作**：文档列表管理（`ListDocs`）
- **生成类**：文档导读（`RunDocIntroduction`）、评论生成（`RunCommentGeneration`）
- **抽取类** / **问答类**（`RunGenerateQuestions`）
- **其他**：文档翻译（`RunDocTranslation`）、智能卡片（`RunDocSmartCard`）

### 高级生成

- **深度写作**：含取消任务（`CancelDeepWriteTask`）
- **PPT 生成**：`InitiatePptCreationV2` / `RunPptOutlineGeneration` / `BindPptArtifact` / `GetPptConfig`
- **标书生成**

### 系统配置

- **干预配置**：规则增删查清（`InsertInterveneRule` / `DeleteInterveneRule` / `ListInterveneRules` / `ClearIntervenes`）+ 全局回复（`GetInterveneGlobalReply`）
- **信源管理**：`GetDataSourceOrderConfig`

---

## 使用方式

### SDK 接入（推荐）

产品提供多语言预置 SDK，可直接[下载](https://api.aliyun.com/api-tools/sdk/AiMiaoBi?version=2023-08-01)使用，无需处理签名细节。

### 自签名接入

若 SDK 不满足需求，可按 RPC v3 签名规范自行对接。自签名实现复杂度较高（预估约 5 个工作日），建议通过钉钉群（147535001692）联系技术支持获取指导。

### 文件上传流程

1. 调用 `GenerateUploadConfig` 获取 `PostUrl`、OSS 临时鉴权信息和 `fileKey`
2. 客户端使用返回的配置向 OSS 上传文件
3. 后续接口使用 `fileKey` 引用已上传文件（如 `GenerateFileUrlByKey`、`SubmitAuditNote`）

### 异步任务模式

部分耗时操作（配图、视频审校、深度写作等）采用异步模式：提交任务 → 轮询/查询状态 → 获取结果。通用异步任务通过 `SubmitAsyncTask` / `QueryAsyncTask` 管理，特定模块有专用查询接口。

---

## 近期变更

根据 [版本说明](../../raw/_short/api-aimiaobi-2023-08-01-changeset-c90bbbbf8d87e9d0.md)，近期重要变更：

| 日期 | API | 变更 |
|------|-----|------|
| 2025-12-29 | `RunTextPolishing` | 错误码和入参变更 |
| 2025-12-25 | `RunTextPolishing` | 错误码和入参变更 |
| 2025-12-19 | `GetPptConfig` / `BindPptArtifact` / `InitiatePptCreation` / `RunPptOutlineGeneration` / `RunAiHelperWriting` | 新增 API |
| 2025-12-16 | `GetDatasetDocument` | 新增 API，入参和返回结构变更 |

> **注意**：`RunTextPolishing` 在短期内连续两次变更入参和错误码，集成时请关注最新参数定义。PPT 生成模块存在 `InitiatePptCreation` 和 `InitiatePptCreationV2` 两个版本，建议优先使用 V2。

---

## 限制与注意事项

- **地域限制**：仅支持 `cn-beijing`，无海外节点。
- **授权粒度**：所有 API 操作均为全部资源级别（`*`），不支持按具体资源实例授权。
- **规则库入参**：`SubmitAuditNote` 当前要求使用 `fileKey` 而非文件 URL，官方文档注明未来可能改为支持 URL。
- **规则库删除不可逆**：`DeleteAuditNote` 会删除账户下所有可用自定义规则库，删除前务必通过 `DownloadAuditNote` 备份。
- **自签名复杂度高**：官方不建议自行实现签名逻辑，优先使用 SDK。

## 来源文档

- [API概览](../../raw/_short/api-aimiaobi-2023-08-01-overview-500da1a15e86ab2e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-overview)
- [服务接入点](../../raw/_short/api-aimiaobi-2023-08-01-endpoint-b7c4556c22ecded6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-endpoint)
- [API参考](../../raw/_short/amb-api-reference-d72979fde6306ecc.md) · [官网](https://help.aliyun.com/zh/model-studio/amb-api-reference)
- [授权信息](../../raw/_short/api-aimiaobi-2023-08-01-ram-dffffa31b6d090b1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-ram)
- [API目录](../../raw/_short/api-aimiaobi-2023-08-01-dir-78d19d7992a915d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir)
- [版本说明](../../raw/_short/api-aimiaobi-2023-08-01-changeset-c90bbbbf8d87e9d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-changeset)


