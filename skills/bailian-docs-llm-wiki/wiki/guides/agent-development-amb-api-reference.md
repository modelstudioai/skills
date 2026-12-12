# agent development amb api reference

AI 妙笔（AiMiaoBi，AMB）是百炼「应用广场 - 全妙解决方案」下的内容生产类应用，其 OpenAPI 版本为 `AiMiaoBi/2023-08-01`，采用阿里云 RPC 签名风格，覆盖妙笔（写作/审校/素材/混剪）、妙策（选题热点/话题/VOC）、妙搜（数据源/智能搜索）、妙读（文档理解）以及深度写作、PPT 生成、标书生成等能力。本页汇总接入点、鉴权、接口分类与典型调用流程，便于开发者快速定位所需 API。完整接口清单见 [API参考](../../raw/_short/amb-api-reference-d72979fde6306ecc.md) 与 [API目录](../../raw/_short/api-aimiaobi-2023-08-01-dir-78d19d7992a915d5.md)。

## 接入准备

### API 标准与 SDK

- 产品标识：`AiMiaoBi`，版本 `2023-08-01`，RPC 签名风格。
- 官方提供多语言预置 SDK（可在阿里云 OpenAPI 门户下载），推荐直接使用 SDK，避免自行处理签名。
- 如必须自签名对接，官方提示实现复杂度较高（约 5 个工作日），建议先通过服务钉钉群（147535001692）获取指导。
- 调用前需准备 AccessKey；建议使用仅具备 API 访问权限的 RAM 用户，并按最小权限原则（PoLP）配置策略，避免使用主账号 AK。

详见 [API概览](../../raw/_short/api-aimiaobi-2023-08-01-overview-500da1a15e86ab2e.md)。

### 服务接入点

当前仅公布亚太一个地域：

| 地域名称 | 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- | --- |
| 华北2（北京） | cn-beijing | `aimiaobi.cn-beijing.aliyuncs.com` | `aimiaobi-vpc.cn-beijing.aliyuncs.com` |

来源：[服务接入点](../../raw/_short/api-aimiaobi-2023-08-01-endpoint-b7c4556c22ecded6.md)。同 VPC 内的 ECS/容器优先使用 VPC 地址。

### RAM 授权

- RamCode：`aimiaobi`；授权粒度：**操作级**（不支持资源级授权，Resource 一律为 `*`）。
- Action 命名规则：`aimiaobi:<ApiName>`，例如 `aimiaobi:RunWriting`、`aimiaobi:CreateToken`、`aimiaobi:CreateGeneralConfig`。
- 策略结构为标准 RAM JSON（`Version` / `Statement` / `Effect` / `Action` / `Resource` / `Condition`）。

最小可用策略示例（仅允许写作与获取 Token）：

```json
{
  "Version": "1",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "aimiaobi:CreateToken",
        "aimiaobi:RunWriting"
      ],
      "Resource": "*"
    }
  ]
}
```

完整 Action 列表见 [授权信息](../../raw/_short/api-aimiaobi-2023-08-01-ram-dffffa31b6d090b1.md)。

> **注意**：授权信息文档正文将访问级别描述为「写入（Write）、读取（Read）、列出（List）」，但表格实际取值为 `create` / `get` / `list` / `update` / `delete` / `none`。以表格中的实际取值为准；另该文档标题使用「大模型服务平台百炼」，而 RamCode 与接口均属 AI 妙笔（aimiaobi），配置策略时不要与百炼其他 RamCode 混用。

## 接口分类

按 [API目录](../../raw/_short/api-aimiaobi-2023-08-01-dir-78d19d7992a915d5.md) 的分组：

| 分组 | 代表接口 | 用途 |
| --- | --- | --- |
| 通用接口 | `CreateToken`、`ListDialogues`、`ListVersions`、`GetProperties` | 临时 Token、历史会话、已购版本、推理元数据/风格配置 |
| 通用-文件上传下载 | `GenerateUploadConfig`、`GenerateFileUrlByKey` | 获取 OSS 直传配置、生成临时可访问 URL |
| 通用-异步任务管理 | `SubmitAsyncTask`、`QueryAsyncTask`、`ListAsyncTasks`、`CancelAsyncTask` | 提交/查询/取消系统预定义异步任务 |
| 通用-通用配置 | `CreateGeneralConfig`、`ListGeneralConfigs`、`GetGeneralConfig`、`UpdateGeneralConfig`、`DeleteGeneralConfig` | 业务侧通用配置 CRUD |
| 妙笔-创作文章 | `RunWriting`、`RunWritingV2`、`RunQuickWriting`、`RunStepByStepWriting`、`RunAiHelperWriting`、`RunTextPolishing`、`RunTitleGeneration`、`RunSummaryGenerate`、`RunExpandContent`、`RunAbbreviationContent`、`RunContinueContent`、`RunWriteToneGeneration`、`RunTranslateGeneration`、`RunKeywordsExtractionGeneration`、`SearchNews`、`ListBuildConfigs`、`GenerateImageTask`/`FetchImageTask`、`FeedbackDialogue` | 各类文本生成与改写、配图、检索、反馈 |
| 妙笔-文体仿写 | `RunStyleFeatureAnalysis`、`SaveStyleLearningResult`、`ListStyleLearningResult`、`GetStyleLearningResult`、`DeleteStyleLearningResult`、`ListWritingStyles` | 文体学习、自定义文体管理 |
| 妙笔-文章审校 | 规则库：`SubmitAuditNote`、`ConfirmAndPostProcessAuditNote`、`DownloadAuditNote`、`GetAuditNoteProcessingStatus`、`GetAuditNotePostProcessingStatus`、`GetAvailableAuditNotes`、`DeleteAuditNote`；词库：`ListAuditTerms`、`AddAuditTerms`、`EditAuditTerms`、`DeleteAuditTerms`、`SubmitImportTermsTask`；结果：`GetSmartAuditResult`、`ListAuditContentErrorTypes`；另有事实性审核分组 | 自定义规则/词库管理与审校结果获取 |
| 妙笔-视频 | `SubmitVideoAudit`/`QueryVideoAuditResult`；`AsyncUploadVideo`、`AsyncCreateClipsTimeLine`、`GetAutoClipsTaskInfo`、`GetClipsBuildInResource` | 视频审校与视频混剪 |
| 妙笔-文档/素材 | `SaveMaterialDocument`、`ListMaterialDocuments`、`UpdateMaterialDocument`、`UpdateGeneratedContent`、`DeleteGeneratedContent`、`DocumentExtraction`、`ListCustomText` | 素材库、自定义文本、生成内容管理 |
| 妙策 | `ListHotTopics`、`ListFreshViewPoints`、自定义话题/自定义数据源、`SubmitTopicSelectionPerspectiveAnalysisTask`、新闻播报、企业 VOC 挖掘 | 选题热点、观点分析、话题与数据源 |
| 妙搜 | `CreateDataset`、`DeleteDataset`、`AddDatasetDocument`、`GetDatasetDocument`、`ListDatasetDocuments`、智能搜索 | 检索数据源与智能搜索 |
| 妙读 | `ListDocs`、`RunDocIntroduction`、`RunCommentGeneration`、`RunGenerateQuestions`、`RunDocTranslation`、`RunDocSmartCard` | 文档基础操作、生成、抽取、问答 |
| 系统配置 | `InsertInterveneRule`、`ListInterveneRules`、`DeleteInterveneRule`、`ClearIntervenes`、`GetInterveneGlobalReply`、`GetDataSourceOrderConfig` | 干预配置与信源管理 |
| 深度写作 / PPT / 标书 | `CancelDeepWriteTask`、`InitiatePptCreationV2`、`RunPptOutlineGeneration`、`GetPptConfig`、`BindPptArtifact`、标书生成 | 长文与结构化文档生成 |

各接口的详细入参、返回结构与错误码以阿里云 OpenAPI 门户 `AiMiaoBi/2023-08-01` 对应文档为准。

## 典型调用流程

### 1. 文件上传（OSS 直传三步式）

1. 调用 `GenerateUploadConfig`，获得 `PostUrl`（妙笔内部 OSS 地址）、临时鉴权字段 `key`、`OSSAccessKeyId`、`Signature`、`policy`，以及文件唯一标识 `fileKey`。
2. 客户端用 `PostUrl` + 上述鉴权字段以表单方式上传文件（不经过 OpenAPI 网关）。
3. 后续接口用 `fileKey` 引用该文件；需要外部可访问链接时调用 `GenerateFileUrlByKey` 生成临时公开 URL。

### 2. 异步任务

- 长耗时能力（配图、视频混剪、视频审校、选题分析、深度写作、PPT 等）普遍为「提交 + 轮询」模式：
  - 通用异步任务：`SubmitAsyncTask` → `QueryAsyncTask` / `ListAsyncTasks`，必要时 `CancelAsyncTask`。
  - 专用任务对：`GenerateImageTask` → `FetchImageTask`；`SubmitVideoAudit` → `QueryVideoAuditResult`；`AsyncCreateClipsTimeLine` → `GetAutoClipsTaskInfo`。
- 建议采用退避轮询，避免高频查询；任务未完成前不要重复提交相同任务。

### 3. 自定义规则库审校

1. 上传规则库文件取得 `fileKey` → `SubmitAuditNote`（服务端做结构化解析，产出 xlsx）。
2. `GetAuditNoteProcessingStatus` 查询解析状态；`DownloadAuditNote` 下载解析结果核对。
3. 满意则以本次 `TaskId` 调用 `ConfirmAndPostProcessAuditNote` 做后处理；不满意可修改文件后重新 `SubmitAuditNote`。
4. `GetAuditNotePostProcessingStatus` 查询后处理进度，`GetAvailableAuditNotes` 确认当前可用规则库。

### 4. 写作参数预设

调用 `ListBuildConfigs` 获取系统预设选项（文体、篇幅、输出语言、生成篇数等），再将这些取值填入 `RunWriting` / `RunWritingV2` 等接口；文体列表可通过 `ListWritingStyles` 获取，自定义文体由 `SaveStyleLearningResult` 保存后使用。

## 限制与注意事项

- **地域限制**：目前仅 `cn-beijing` 提供接入点，跨地域调用需走公网或打通网络。
- **授权粒度**：所有 Action 均为「全部资源（`*`）」，无法按数据集/文档做资源级隔离；数据隔离需在业务层实现。
- **规则库入参**：`SubmitAuditNote` 当前只接受 `fileKey`，不接受文件 URL。
- **删除不可恢复**：`DeleteAuditNote` 会删除账户下**所有**可用于审核的自定义规则库，删除前先用 `DownloadAuditNote` 存档。
- **检索能力范围**：`SearchNews` 目前仅支持互联网搜索。
- **临时凭证有效期**：`CreateToken` 生成的 Token 与 `GenerateFileUrlByKey` 生成的 URL 均为临时凭证，不要长期缓存或写入前端硬编码。
- **自签名成本**：优先使用官方 SDK；自签名建议先联系技术支持。

> **注意**：`SubmitAuditNote` 的文档说明「接口功能正在迭代中，预计未来使用可访问的文件 URL 作为入参」，属于计划性描述而非当前能力；集成时请按 `fileKey` 实现，并关注后续变更。

> **注意**：[版本说明](../../raw/_short/api-aimiaobi-2023-08-01-changeset-c90bbbbf8d87e9d0.md) 记录 2025-12-19 新增 `InitiatePptCreation`，而授权信息表中出现的是 `InitiatePptCreationV2`，两者并存且命名不一致；PPT 相关集成请以 OpenAPI 门户的最新接口列表为准，并确认对应的 RAM Action 名称。

## 近期变更要点

| 日期 | 接口 | 变更 |
| --- | --- | --- |
| 2025-12-29 / 2025-12-25 | `RunTextPolishing` | 入参与错误码两次变更，升级 SDK 后需回归测试 |
| 2025-12-19 | `GetPptConfig`、`BindPptArtifact`、`InitiatePptCreation`、`RunPptOutlineGeneration`、`RunAiHelperWriting` | 新增 OpenAPI |
| 2025-12-16 | `GetDatasetDocument` | 新增，且入参/返回结构发生变更 |
| 2025-12-16 | `AddDatasetDocument` | 内部配置变更，不影响调用 |

完整变更历史见 [版本说明](../../raw/_short/api-aimiaobi-2023-08-01-changeset-c90bbbbf8d87e9d0.md)。

## 来源文档

- [API参考](../../raw/_short/amb-api-reference-d72979fde6306ecc.md) · [官网](https://help.aliyun.com/zh/model-studio/amb-api-reference)
- [API概览](../../raw/_short/api-aimiaobi-2023-08-01-overview-500da1a15e86ab2e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-overview)
- [服务接入点](../../raw/_short/api-aimiaobi-2023-08-01-endpoint-b7c4556c22ecded6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-endpoint)
- [授权信息](../../raw/_short/api-aimiaobi-2023-08-01-ram-dffffa31b6d090b1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-ram)
- [API目录](../../raw/_short/api-aimiaobi-2023-08-01-dir-78d19d7992a915d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir)
- [版本说明](../../raw/_short/api-aimiaobi-2023-08-01-changeset-c90bbbbf8d87e9d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-changeset)


