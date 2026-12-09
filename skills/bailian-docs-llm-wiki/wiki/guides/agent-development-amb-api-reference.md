# agent development amb api reference

全妙（AiMiaoBi）是百炼平台应用广场中的智能内容创作解决方案，提供涵盖写作、审校、搜索、阅读、视频处理等场景的 OpenAPI。本文档汇总 AMB API 的核心接口分类、接入方式、鉴权机制及近期变更，帮助开发者快速定位所需能力并完成集成。

---

## 产品标识与签名风格

- **产品代码**：`AiMiaoBi/2023-08-01`
- **签名风格**：RPC（非 RESTful），需按阿里云 RPC 签名规范构造请求。
- **SDK 支持**：官方已封装多语言 SDK，推荐直接使用；自签名对接复杂度高（约 5 个工作日），建议通过钉钉群 `147535001692` 获取技术支持。

详见 [API概览](../../raw/_short/api-aimiaobi-2023-08-01-overview-500da1a15e86ab2e.md)。

---

## 服务接入点

当前仅支持华北2（北京）地域：

| 网络类型 | 接入地址 |
|---------|---------|
| 公网 | `aimiaobi.cn-beijing.aliyuncs.com` |
| VPC | `aimiaobi-vpc.cn-beijing.aliyuncs.com` |

完整信息参见 [服务接入点](../../raw/_short/api-aimiaobi-2023-08-01-endpoint-b7c4556c22ecded6.md)。

---

## 功能模块与核心 API

AMB API 按业务场景划分为以下模块（完整目录见 [API参考](../../raw/_short/amb-api-reference-d72979fde6306ecc.md)）：

### 通用接口

| 分类 | 关键 API | 说明 |
|------|---------|------|
| 授权与会话 | `CreateToken`、`ListDialogues`、`ListVersions`、`GetProperties` | Token 创建、历史记录、版本查询、配置获取 |
| 文件上传下载 | `GenerateUploadConfig`、`GenerateFileUrlByKey` | 先获取 OSS 临时凭证上传文件，再用 `fileKey` 调用后续接口 |
| 异步任务管理 | `SubmitAsyncTask`、`QueryAsyncTask`、`CancelAsyncTask`、`ListAsyncTasks` | 提交/查询/取消异步任务 |
| 通用配置 | `CreateGeneralConfig`、`ListGeneralConfigs`、`GetGeneralConfig`、`UpdateGeneralConfig`、`DeleteGeneralConfig` | CRUD 操作 |

### 妙笔（内容创作与审校）

- **创作文章**：`RunWritingV2`（智能写作）、`RunStepByStepWriting`（分步写作）、`RunQuickWriting`（快速写作）、`RunTextPolishing`（润色）、`RunContinueContent`（续写）、`RunExpandContent`（扩写）、`RunAbbreviationContent`（缩写）、`RunTitleGeneration`（标题生成）、`RunSummaryGenerate`（摘要）、`RunTranslateGeneration`（中英翻译）、`GenerateImageTask` / `FetchImageTask`（智能配图）等。
- **文体仿写**：`RunStyleFeatureAnalysis`（分析文体特征）、`SaveStyleLearningResult`（保存自定义文体）、`ListWritingStyles`（文体列表）。
- **文章审校**：规则库管理（`SubmitAuditNote` → `ConfirmAndPostProcessAuditNote`）、词库管理（`AddAuditTerms` / `EditAuditTerms`）、事实性审核、智能审校结果查询。
- **视频审校**：`SubmitVideoAudit`、`QueryVideoAuditResult`。
- **视频混剪**：`AsyncUploadVideo`、`AsyncCreateClipsTimeLine`、`GetAutoClipsTaskInfo`。
- **文档管理与素材库**：文档 CRUD、素材文档管理、自定义文本抽取。

### 妙策（选题与数据洞察）

- 选题热点：`ListHotTopics`、`ListFreshViewPoints`
- 自定义话题与数据源：话题分析任务提交与查询
- 新闻播报、企业 VOC 挖掘
- OpenAPI：`SubmitTopicSelectionPerspectiveAnalysisTask` 等

### 妙搜（智能搜索）

- 数据源管理：`CreateDataset`、`DeleteDataset`、`ListDatasetDocuments`、`GetDatasetDocument`
- 智能搜索接口

### 妙读（文档理解）

- 基础操作：`ListDocs` 等
- 生成类：`RunDocIntroduction`、`RunCommentGeneration`
- 抽取类：`DocumentExtraction`
- 问答类：`RunGenerateQuestions`
- 其他：`RunDocTranslation`（文档翻译）、`RunDocSmartCard`

### 高级生成

- **深度写作**：含 `CancelDeepWriteTask` 等任务管理接口
- **PPT 生成**：`InitiatePptCreationV2`、`RunPptOutlineGeneration`、`BindPptArtifact`、`GetPptConfig`
- **标书生成**

### 系统配置

- 干预配置：规则增删改查、全局回复配置
- 信源管理：数据源排序配置

---

## 鉴权与权限控制

### AccessKey 准备

调用前需创建 RAM 用户并获取 AccessKey，遵循最小权限原则，避免使用主账号密钥。

### RAM 策略

- **RamCode**：`aimiaobi`
- **授权粒度**：操作级（所有操作的资源类型均为 `*`，即全部资源）
- **Action 格式**：`aimiaobi:<ApiName>`，如 `aimiaobi:RunWriting`、`aimiaobi:CreateToken`

策略示例：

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

完整 Action 列表参见 [授权信息](../../raw/_short/api-aimiaobi-2023-08-01-ram-dffffa31b6d090b1.md)。

---

## 文件上传流程

1. 调用 `GenerateUploadConfig` 获取 `PostUrl`、OSS 临时鉴权字段（`key`、`OSSAccessKeyId`、`Signature`、`policy`）及 `fileKey`。
2. 客户端使用上述信息向 OSS 上传文件。
3. 后续接口以 `fileKey` 引用已上传文件（如 `GenerateFileUrlByKey` 生成临时访问 URL）。

---

## 近期 API 变更

> **注意**：以下为截至 2025-12-29 的变更记录，集成时请确认使用最新入参和错误码定义。

| 日期 | API | 变更类型 |
|------|-----|---------|
| 2025-12-29 | `RunTextPolishing` | 入参 & 错误码变更 |
| 2025-12-25 | `RunTextPolishing` | 入参 & 错误码变更 |
| 2025-12-19 | `GetPptConfig`、`BindPptArtifact`、`InitiatePptCreation`、`RunPptOutlineGeneration`、`RunAiHelperWriting` | 新增 API |
| 2025-12-16 | `GetDatasetDocument` | 新增 + 入参/返回结构变更 |

详细变更日志见 [版本说明](../../raw/_short/api-aimiaobi-2023-08-01-changeset-c90bbbbf8d87e9d0.md)。

---

## 限制与注意事项

1. **地域限制**：当前仅 `cn-beijing` 可用，无海外节点。
2. **签名复杂度**：自签名对接成本高，强烈建议使用官方 SDK 或联系技术支持。
3. **规则库接口迭代中**：`SubmitAuditNote` 当前要求 `fileKey` 入参，未来可能改为文件 URL，注意跟踪变更。
4. **异步模式**：配图生成、视频审校、深度写作等耗时操作均为异步，需轮询或回调获取结果。
5. **权限无资源级隔离**：所有 Action 的资源类型均为 `*`，无法按单个文档/数据集做细粒度授权，需在业务层自行实现隔离逻辑。

## 来源文档

- [API参考](../../raw/_short/amb-api-reference-d72979fde6306ecc.md) · [官网](https://help.aliyun.com/zh/model-studio/amb-api-reference)
- [服务接入点](../../raw/_short/api-aimiaobi-2023-08-01-endpoint-b7c4556c22ecded6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-endpoint)
- [API概览](../../raw/_short/api-aimiaobi-2023-08-01-overview-500da1a15e86ab2e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-overview)
- [API目录](../../raw/_short/api-aimiaobi-2023-08-01-dir-78d19d7992a915d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir)
- [授权信息](../../raw/_short/api-aimiaobi-2023-08-01-ram-dffffa31b6d090b1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-ram)
- [版本说明](../../raw/_short/api-aimiaobi-2023-08-01-changeset-c90bbbbf8d87e9d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-changeset)


