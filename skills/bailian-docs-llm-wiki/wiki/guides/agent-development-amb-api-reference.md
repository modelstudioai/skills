# agent development amb api reference

AMB（AiMiaoBi，即百炼「全妙」解决方案产品）的 OpenAPI 版本为 `AiMiaoBi/2023-08-01`，采用 RPC 签名风格，覆盖妙笔（写作/审校/混剪）、妙策（选题与话题分析）、妙搜（数据源与智能搜索）、妙读（文档理解）以及深度写作、PPT 生成、标书生成等能力。本文汇总接入点、鉴权方式、接口分类、通用调用链路与已知限制，便于开发者快速对接。完整目录见 [API参考](../../raw/_short/amb-api-reference-d72979fde6306ecc.md)。

## 接入基础

| 项目 | 值 |
| --- | --- |
| 产品代号 / 版本 | `AiMiaoBi` / `2023-08-01` |
| 签名风格 | RPC（V3 请求结构与签名） |
| RAM Code | `aimiaobi`，授权粒度为**操作级** |
| 地域 | 华北2（北京）`cn-beijing` |
| 公网 Endpoint | `aimiaobi.cn-beijing.aliyuncs.com` |
| VPC Endpoint | `aimiaobi-vpc.cn-beijing.aliyuncs.com` |

目前仅公布北京地域接入点，详见 [服务接入点](../../raw/_short/api-aimiaobi-2023-08-01-endpoint-b7c4556c22ecded6.md)。

推荐使用官方多语言 SDK（可在阿里云 OpenAPI 门户下载 `AiMiaoBi` 2023-08-01 版本），避免自行实现签名。若必须自签名，官方提示实现成本约 5 个工作日，建议先通过服务钉钉群（147535001692）获取指导。参见 [API概览](../../raw/_short/api-aimiaobi-2023-08-01-overview-500da1a15e86ab2e.md)。

## 鉴权与权限

1. 准备阿里云账号或 RAM 用户，并创建 AccessKey；**不要**使用主账号 AK，按最小权限原则（PoLP）配置策略。
2. RAM 策略结构为标准 JSON：`Version` / `Statement[{Effect, Action, Resource, Condition}]`。
3. Action 形如 `aimiaobi:<ApiName>`，例如 `aimiaobi:RunWriting`、`aimiaobi:CreateToken`、`aimiaobi:CreateGeneralConfig`。
4. 当前所有操作的资源类型均为「全部资源」（`*`），即不支持资源级授权；条件关键字与关联操作均为「无」。

策略示例（仅放开写作与 Token 创建）：

```json
{
  "Version": "1",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["aimiaobi:CreateToken", "aimiaobi:RunWriting"],
      "Resource": "*"
    }
  ]
}
```

完整 Action 列表见 [授权信息](../../raw/_short/api-aimiaobi-2023-08-01-ram-dffffa31b6d090b1.md)。

> **注意**：授权信息文档正文声明访问级别取值为「写入（Write）、读取（Read）、列出（List）」，但实际表格中使用的是 `create` / `get` / `list` / `update` / `delete` / `none`，二者不一致；编写策略时以 Action 名称为准，不要依赖访问级别字段做批量通配。

## 接口分类

按业务域划分（完整清单见 [API目录](../../raw/_short/api-aimiaobi-2023-08-01-dir-78d19d7992a915d5.md)）：

- **通用接口**：`CreateToken`、`ListDialogues`、`ListVersions`、`GetProperties`
- **通用接口 - 文件上传下载**：`GenerateUploadConfig`、`GenerateFileUrlByKey`
- **通用接口 - 异步任务管理**：`SubmitAsyncTask`、`CancelAsyncTask`、`QueryAsyncTask`、`ListAsyncTasks`
- **通用接口 - 通用配置**：`CreateGeneralConfig` / `ListGeneralConfigs` / `GetGeneralConfig` / `UpdateGeneralConfig` / `DeleteGeneralConfig`
- **妙笔**：创作文章、文体仿写、文章审校（规则库 / 词库 / 事实性审核）、视频审校、视频混剪、文档管理、素材库（含自定义文本）
- **妙策**：选题热点、自定义话题、自定义数据源、新闻播报、企业 VOC 挖掘、openapi
- **妙搜**：数据源（Dataset）、智能搜索
- **妙读**：基础操作类、生成类、抽取类、问答类、其他
- **系统配置**：干预配置、信源管理
- **其他能力**：深度写作、PPT 生成、标书生成、公文库检索

### 常用写作类接口

| API | 用途 |
| --- | --- |
| `RunQuickWriting` | 直接输入写作指令快速成文 |
| `RunWriting` / `RunWritingV2` | 直接写作 / 智能写作 |
| `RunStepByStepWriting` | 大纲 + 摘编的分步骤写作 |
| `RunAiHelperWriting` | AI 助手帮写 |
| `RunTextPolishing` / `RunWriteToneGeneration` | 润色 / 文风改写 |
| `RunExpandContent` / `RunAbbreviationContent` / `RunContinueContent` | 扩写 / 缩写 / 续写 |
| `RunTitleGeneration` / `RunSummaryGenerate` / `RunKeywordsExtractionGeneration` | 标题 / 摘要 / 关键词 |
| `RunTranslateGeneration` | 中英互译 |
| `SearchNews` | 信息检索（当前仅支持互联网搜索） |
| `ListBuildConfigs` | 获取文体、篇幅、输出语言、生成篇数等预设选项 |
| `GenerateImageTask` / `FetchImageTask` | 智能配图：异步提交 + 轮询结果 |
| `FeedbackDialogue` | 反馈生成内容质量 |

## 关键参数与调用链路

### 文件上传（fileKey 模式）

多数涉及文件的接口以 `fileKey` 而非 URL 作为入参，标准三步：

1. 调用 `GenerateUploadConfig`，获取 `PostUrl`（妙笔内部 OSS 地址）、临时鉴权字段 `key`、`OSSAccessKeyId`、`Signature`、`policy`，以及文件唯一标识 `fileKey`。
2. 客户端用 `PostUrl` + 上述鉴权字段以表单方式上传文件。
3. 后续接口传入 `fileKey`；需要对外分享时用 `GenerateFileUrlByKey` 生成临时公开 URL。

### 异步任务

- 预定义长耗时任务：`SubmitAsyncTask` 提交 → `QueryAsyncTask` 查询明细 / `ListAsyncTasks` 列表 → 未完成前可 `CancelAsyncTask`。
- 视频审校：`SubmitVideoAudit` → `QueryVideoAuditResult`。
- 视频混剪：`AsyncUploadVideo`、`AsyncCreateClipsTimeLine` → `GetAutoClipsTaskInfo`。
- 深度写作：任务可通过 `CancelDeepWriteTask` 取消。

### 自定义规则库（文章审校）

```
SubmitAuditNote(fileKey)
  → GetAuditNoteProcessingStatus(TaskId)        # 结构化解析状态
  → DownloadAuditNote                          # 下载 xlsx 结构化结果核对
  → ConfirmAndPostProcessAuditNote(TaskId)      # 确认用于审核，触发后处理
  → GetAuditNotePostProcessingStatus            # 后处理进度
  → GetAvailableAuditNotes                     # 查询当前可用规则库
```

解析结果不满意时，可修改文件后重新 `SubmitAuditNote`，不必执行确认步骤。

### 其他关键标识

- `TaskId`：异步任务、规则库处理任务的通用句柄。
- Token：`CreateToken` 生成**在线推理 API 的临时 Token**，与 OpenAPI 的 AccessKey 签名是两套机制，不要混用。
- `ListVersions` 返回用户已购买的版本信息，可用于能力开关判断；`GetProperties` 返回风格、推理元数据等配置。

## 限制与注意事项

- **地域单一**：仅 `cn-beijing` 提供接入点，跨地域调用需自行处理网络与延迟。
- **授权粒度粗**：所有 Action 仅支持 `Resource: "*"`，无法按文档 / 数据集隔离权限，需在业务侧做二次鉴权。
- **删除不可逆**：`DeleteAuditNote` 会删除账户下**所有**可用于审核的自定义规则库，且无法找回；删除前先用 `DownloadAuditNote` 存档。
- **检索范围**：`SearchNews` 目前仅支持互联网搜索，不含私域数据源；私域检索走妙搜 Dataset 相关接口。
- **自签名成本高**：优先使用 SDK；确需自签名请先联系技术支持。

> **注意**：`SubmitAuditNote` 当前因鉴权限制只接受 `fileKey`，官方说明该接口仍在迭代，未来可能改为接受可访问的文件 URL。封装时建议把「文件标识」抽象为可替换参数，避免后续变更导致大面积改造。

> **注意**：PPT 相关接口存在版本并存情况——[授权信息](../../raw/_short/api-aimiaobi-2023-08-01-ram-dffffa31b6d090b1.md) 中列出的是 `InitiatePptCreationV2`，而 [版本说明](../../raw/_short/api-aimiaobi-2023-08-01-changeset-c90bbbbf8d87e9d0.md) 记录 2025-12-19 新增的是 `InitiatePptCreation`。写作接口同样存在 `RunWriting` 与 `RunWritingV2` 并存。新接入优先选择 V2 / 最新版本，并以 OpenAPI 门户的实时文档为准。

## 版本变更跟踪

近期变更（摘自版本说明，按时间倒序）：

| 日期 | API | 变更 |
| --- | --- | --- |
| 2025-12-29 | `RunTextPolishing` | 错误码、入参变更 |
| 2025-12-25 | `RunTextPolishing` | 错误码、入参变更 |
| 2025-12-19 | `GetPptConfig`、`BindPptArtifact`、`InitiatePptCreation`、`RunPptOutlineGeneration`、`RunAiHelperWriting` | 新增 OpenAPI |
| 2025-12-16 | `GetDatasetDocument` | 新增，并伴随入参 / 返回结构变更 |
| 2025-12-16 | `AddDatasetDocument` | 内部配置变更，不影响调用 |

`RunTextPolishing` 在半个月内两次调整入参与错误码，若已上线润色功能，建议在升级 SDK 前对照变更详情回归测试；`GetDatasetDocument` 的返回结构变更同样需要校验反序列化逻辑。

## 来源文档

- [API参考](../../raw/_short/amb-api-reference-d72979fde6306ecc.md) · [官网](https://help.aliyun.com/zh/model-studio/amb-api-reference)
- [API概览](../../raw/_short/api-aimiaobi-2023-08-01-overview-500da1a15e86ab2e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-overview)
- [服务接入点](../../raw/_short/api-aimiaobi-2023-08-01-endpoint-b7c4556c22ecded6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-endpoint)
- [授权信息](../../raw/_short/api-aimiaobi-2023-08-01-ram-dffffa31b6d090b1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-ram)
- [API目录](../../raw/_short/api-aimiaobi-2023-08-01-dir-78d19d7992a915d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir)
- [版本说明](../../raw/_short/api-aimiaobi-2023-08-01-changeset-c90bbbbf8d87e9d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-changeset)


