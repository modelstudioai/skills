# agent development amb api reference

AI 妙笔（AiMiaoBi）是全妙解决方案产品下的内容生成与审校服务，其 OpenAPI 版本为 `AiMiaoBi/2023-08-01`，采用 RPC 签名风格，覆盖妙笔（写作/审校/素材/视频）、妙策（选题与话题分析）、妙搜（数据源与智能搜索）、妙读（文档理解）以及深度写作、PPT 生成、标书生成等能力。本页汇总接入点、鉴权方式、接口分组、通用调用模式与已知限制，便于开发者快速定位所需接口。完整接口清单见 [API参考](../../raw/_short/amb-api-reference-d72979fde6306ecc.md)。

## 1. 产品标识与接入点

| 项 | 值 |
| --- | --- |
| 产品代号 / 版本 | `AiMiaoBi` / `2023-08-01` |
| 签名风格 | RPC（V3 请求结构与签名） |
| RAM Code | `aimiaobi` |
| 授权粒度 | 操作级（Action 级） |

服务接入点目前仅列出亚太一个地域：

| 地域名称 | 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- | --- |
| 华北2（北京） | cn-beijing | `aimiaobi.cn-beijing.aliyuncs.com` | `aimiaobi-vpc.cn-beijing.aliyuncs.com` |

详见 [服务接入点](../../raw/_short/api-aimiaobi-2023-08-01-endpoint-b7c4556c22ecded6.md)。同地域 ECS/VPC 内调用优先使用 VPC 地址。

## 2. 鉴权与授权

### 2.1 AccessKey 与 SDK

- 调用前需准备身份账号与 AccessKey；官方提供多语言预置 SDK，可直接调用而无需处理签名细节。
- 若必须自签名对接，官方提示自签名细节复杂（约需 5 个工作日），建议先通过服务钉钉群（147535001692）获取指导。
- 安全建议：不要使用阿里云主账号 AccessKey；创建仅具备 API 访问权限的 RAM 用户，并按最小权限原则（PoLP）配置策略。

### 2.2 RAM 策略结构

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

- `Effect`：`Allow` / `Deny`。
- `Action`：形如 `aimiaobi:<ApiName>`，例如 `aimiaobi:CreateToken`、`aimiaobi:RunStyleFeatureAnalysis`、`aimiaobi:ListMaterialDocuments`、`aimiaobi:DeleteAuditTerms`。
- `Resource`：当前所有已列出的操作资源类型均为「全部资源」，即 `*`。
- `Condition`：可选；已列出的操作条件关键字与关联操作均为「无」。

完整 Action 列表见 [授权信息](../../raw/_short/api-aimiaobi-2023-08-01-ram-dffffa31b6d090b1.md)。

> **注意**：授权文档声明访问级别取值为「写入（Write）、读取（Read）、列出（List）」，但表格实际填写的是 `get`/`create`/`update`/`delete`/`list`/`none` 等值，二者不一致；编写策略时请以 `Action` 名称为准，不要依赖访问级别字段做批量通配。同时，虽然声明支持「操作级」授权，但所有操作的资源类型都是「全部资源」，实际上无法按资源实例做细粒度隔离。

## 3. 功能模块与接口分组

接口按业务模块分组，目录结构见 [API目录](../../raw/_short/api-aimiaobi-2023-08-01-dir-78d19d7992a915d5.md)。

| 分组 | 典型能力 |
| --- | --- |
| 通用接口 | Token、历史会话、版本信息、配置信息 |
| 通用接口-文件上传下载 | 上传配置、临时文件 URL |
| 通用接口-异步任务管理 | 提交/取消/查询/列举异步任务 |
| 通用接口-通用配置 | 配置的增删改查 |
| 妙笔-创作文章 | 智能写作、直接写作、分步写作、润色、扩写/缩写/续写、标题/摘要/关键词、翻译、配图 |
| 妙笔-文体仿写 | 文体特征分析、自定义文体保存与列表 |
| 妙笔-文章审校 | 规则库管理、词库管理、事实性审核、审校结果 |
| 妙笔-视频审校 / 视频混剪 | 视频审核任务、素材上传与时间线生成 |
| 妙笔-文档管理 / 素材库 | 生成内容管理、素材文档、自定义文本抽取 |
| 妙策 | 自定义数据源、选题热点、自定义话题、新闻播报、企业 VOC 挖掘、openapi |
| 妙搜 | 数据源（Dataset）管理、智能搜索 |
| 妙读 | 基础操作、生成类、抽取类、问答类、其他（翻译/智能卡片） |
| 系统配置 | 干预配置、信源管理 |
| 其他 | 深度写作、PPT 生成、标书生成、公文库检索 |

### 3.1 常用写作接口

| API | 说明 |
| --- | --- |
| `RunWritingV2` | 智能写作（推荐版本） |
| `RunWriting` | 直接写作 |
| `RunStepByStepWriting` | 大纲 + 摘编的分步骤写作 |
| `RunQuickWriting` | 直接输入写作指令的快速写作 |
| `RunAiHelperWriting` | AI 帮写助手 |
| `RunTextPolishing` / `RunExpandContent` / `RunAbbreviationContent` / `RunContinueContent` | 润色 / 扩写 / 缩写 / 续写 |
| `RunTitleGeneration` / `RunSummaryGenerate` / `RunKeywordsExtractionGeneration` | 标题 / 摘要 / 关键词 |
| `RunWriteToneGeneration` / `RunTranslateGeneration` | 文风改写 / 中英翻译 |
| `SearchNews` | 信息检索，**目前仅支持互联网搜索** |
| `ListBuildConfigs` | 获取系统预设选项（文体、篇幅、输出语言、生成篇数等） |
| `GenerateImageTask` / `FetchImageTask` | 异步智能配图：提交任务 + 轮询结果 |
| `FeedbackDialogue` | 反馈生成内容质量 |

各接口的详细入参见 [API概览](../../raw/_short/api-aimiaobi-2023-08-01-overview-500da1a15e86ab2e.md)。

> **注意**：写作与 PPT 接口存在新旧版本并存的情况（`RunWriting` 与 `RunWritingV2`；变更日志新增 `InitiatePptCreation`，而 RAM 表中已存在 `InitiatePptCreationV2`）。新接入建议优先使用 V2 版本，并确认对应 Action 已在 RAM 授权表中列出，否则可能出现权限策略无法精确匹配的情况。

## 4. 关键通用接口与调用模式

### 4.1 通用接口

| API | 用途 |
| --- | --- |
| `CreateToken` | 创建在线推理 API 的临时 Token |
| `ListDialogues` | 在线推理场景的历史记录列表 |
| `ListVersions` | 获取用户已购买的版本信息 |
| `GetProperties` | 获取配置信息（智能配置风格、推理元数据等） |

### 4.2 文件上传三步式流程

`GenerateUploadConfig` 定义了标准上传链路：

1. 调用 `GenerateUploadConfig`，获得 `PostUrl`（妙笔内部 OSS 地址）与临时鉴权信息：`key`、`OSSAccessKeyId`、`Signature`、`policy`，以及文件唯一标识 `fileKey`。
2. 客户端使用 `PostUrl` + 上述鉴权字段以表单方式直传文件到 OSS。
3. 后续接口使用 `fileKey` 引用该文件（如 `GenerateFileUrlByKey` 生成临时可访问的公开 URL）。

> **注意**：`SubmitAuditNote`（提交自定义规则库）当前**只接受 `fileKey`**，不接受可访问的文件 URL；文档明确说明该接口仍在迭代，未来可能改为支持 URL 入参。请勿按 URL 方式实现，以免后续不兼容。

### 4.3 异步任务模式

耗时能力（视频审校、视频混剪、配图、选题分析、深度写作等）普遍采用「提交 + 轮询」：

- 通用异步任务：`SubmitAsyncTask` → `QueryAsyncTask` / `ListAsyncTasks`，未完成前可 `CancelAsyncTask`。
- 专用异步接口成对出现，例如 `SubmitVideoAudit` / `QueryVideoAuditResult`、`GenerateImageTask` / `FetchImageTask`、`AsyncUploadVideo` / `AsyncCreateClipsTimeLine` / `GetAutoClipsTaskInfo`。
- 深度写作提供 `CancelDeepWriteTask` 用于终止任务。

### 4.4 自定义规则库的完整链路

审校规则库需经过「上传 → 结构化 → 确认 → 后处理 → 可用」：

1. `SubmitAuditNote`（入参 `fileKey`）提交规则库，服务端结构化解析并生成 xlsx 结果。
2. `GetAuditNoteProcessingStatus` 查询解析状态，可获取解析后文件大小、存储路径。
3. `DownloadAuditNote` 下载结构化结果核对（支持下载未后处理版本或当前生效版本）。
4. 满意则调用 `ConfirmAndPostProcessAuditNote`（入参为上一步的 `TaskId`）触发后处理；不满意则重新 `SubmitAuditNote`。
5. `GetAuditNotePostProcessingStatus` 查询后处理进度；`GetAvailableAuditNotes` 查询当前可用规则库。
6. `DeleteAuditNote` 会删除账户下**所有**可用自定义规则库，且不可恢复，删除前务必先 `DownloadAuditNote` 备份。

词库侧则使用 `ListAuditTerms` / `AddAuditTerms` / `EditAuditTerms` / `DeleteAuditTerms` / `SubmitImportTermsTask` 维护。

### 4.5 通用配置 CRUD

`CreateGeneralConfig`、`ListGeneralConfigs`、`GetGeneralConfig`、`UpdateGeneralConfig`、`DeleteGeneralConfig` 提供统一的配置管理入口，可用于持久化业务侧的生成参数预设。

## 5. 限制与注意事项

- **地域限制**：仅 `cn-beijing` 提供接入点，跨地域调用需走公网并考虑延迟。
- **授权粒度限制**：所有 Action 的 Resource 均为 `*`，无法按文档/数据集实例做权限隔离；多租户隔离需在业务层实现。
- **检索能力限制**：`SearchNews` 仅支持互联网搜索；如需私有数据检索，请使用妙搜数据源（`CreateDataset`、`AddDatasetDocument`、`ListDatasetDocuments`、`GetDatasetDocument`）与智能搜索接口。
- **破坏性操作**：`DeleteAuditNote`（批量删除规则库）、`DeleteDataset`、`ClearIntervenes`、`DeleteGeneratedContent` 等均为不可逆操作，建议在 RAM 策略中单独收紧或显式 `Deny`。
- **文件时效性**：`GenerateFileUrlByKey` 生成的是临时可访问 URL，不应作为长期链接持久化到业务数据中，应保存 `fileKey`。
- **自签名成本**：优先使用官方 SDK；自签名建议先联系技术支持。

## 6. 版本变更跟踪

近期变更（摘自 [版本说明](../../raw/_short/api-aimiaobi-2023-08-01-changeset-c90bbbbf8d87e9d0.md)）：

| 日期 | API | 变更 |
| --- | --- | --- |
| 2025-12-29 | `RunTextPolishing` | 错误码变更、入参变更 |
| 2025-12-25 | `RunTextPolishing` | 错误码变更、入参变更 |
| 2025-12-19 | `GetPptConfig`、`BindPptArtifact`、`InitiatePptCreation`、`RunPptOutlineGeneration`、`RunAiHelperWriting` | 新增 OpenAPI |
| 2025-12-16 | `GetDatasetDocument` | 新增 OpenAPI；入参与返回结构变更 |
| 2025-12-16 | `AddDatasetDocument` | 内部配置变更，不影响调用 |

> **注意**：`RunTextPolishing` 在短期内连续两次发生入参与错误码变更，`GetDatasetDocument` 在新增当日即调整了入参与返回结构。对接这些接口时应做好参数兼容与错误码兜底，并在上线前复核最新官方 API 文档；本页所依据的原始文档为快照，可能滞后于线上版本。

## 来源文档

- [API参考](../../raw/_short/amb-api-reference-d72979fde6306ecc.md) · [官网](https://help.aliyun.com/zh/model-studio/amb-api-reference)
- [服务接入点](../../raw/_short/api-aimiaobi-2023-08-01-endpoint-b7c4556c22ecded6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-endpoint)
- [API概览](../../raw/_short/api-aimiaobi-2023-08-01-overview-500da1a15e86ab2e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-overview)
- [授权信息](../../raw/_short/api-aimiaobi-2023-08-01-ram-dffffa31b6d090b1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-ram)
- [API目录](../../raw/_short/api-aimiaobi-2023-08-01-dir-78d19d7992a915d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir)
- [版本说明](../../raw/_short/api-aimiaobi-2023-08-01-changeset-c90bbbbf8d87e9d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-changeset)


