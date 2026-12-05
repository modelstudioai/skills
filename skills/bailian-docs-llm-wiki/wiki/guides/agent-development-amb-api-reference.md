# agent development amb api reference

AMB（AiMiaoBi）是百炼平台全妙解决方案产品的 OpenAPI 服务，产品代码为 `AiMiaoBi/2023-08-01`，采用 RPC 签名风格。该 API 覆盖智能写作、文章审校、选题策划、智能搜索、文档阅读、PPT 生成等全链路内容生产能力，面向需要通过程序化方式集成全妙功能的开发者。

## 功能模块总览

根据 [API目录](../../raw/_short/api-aimiaobi-2023-08-01-dir-78d19d7992a915d5.md)，AMB API 按业务域划分为以下模块：

| 模块 | 说明 |
|------|------|
| **通用接口** | Token 获取、历史对话、版本查询、配置信息 |
| **文件上传下载** | OSS 临时鉴权上传、文件 URL 生成 |
| **异步任务管理** | 提交 / 取消 / 查询异步任务 |
| **通用配置** | CRUD 操作管理通用配置项 |
| **妙笔 - 创作文章** | 智能写作、直接写作、分步写作、润色、续写、扩写、缩写、翻译、标题/摘要生成、配图等 |
| **妙笔 - 文体仿写** | 文体特征分析、自定义文体保存与管理 |
| **妙笔 - 文章审校** | 规则库管理、词库管理、事实性审核、智能审校 |
| **妙笔 - 视频审校 / 混剪** | 视频内容审核与自动混剪 |
| **妙笔 - 文档 / 素材库** | 文档管理、素材存储、自定义文本抽取 |
| **妙策** | 选题热点、自定义话题、新闻播报、企业 VOC 挖掘、自定义数据源 |
| **妙搜** | 数据源管理与智能搜索 |
| **妙读** | 文档基础操作、内容生成、信息抽取、问答 |
| **深度写作 / PPT 生成 / 标书生成** | 长文深度写作、演示文稿自动生成、标书生成 |
| **系统配置** | 干预规则配置、信源管理 |

## 服务接入点

根据 [服务接入点](../../raw/_short/api-aimiaobi-2023-08-01-endpoint-b7c4556c22ecded6.md)，当前仅支持华北2（北京）地域：

| 接入类型 | 地址 |
|----------|------|
| 公网 | `aimiaobi.cn-beijing.aliyuncs.com` |
| VPC | `aimiaobi-vpc.cn-beijing.aliyuncs.com` |

> **注意**：目前仅提供 `cn-beijing` 单一地域接入点，尚无其他地域可用。如需跨地域低延迟访问，请评估网络链路。

## 认证与授权

### AccessKey 准备

调用 API 前需准备阿里云 AccessKey。强烈建议使用 RAM 子账号而非主账号，遵循最小权限原则。详见 [API概览](../../raw/_short/api-aimiaobi-2023-08-01-overview-500da1a15e86ab2e.md) 中的账号安全建议。

### RAM 权限策略

RAM 代码为 `aimiaobi`，授权粒度为**操作级**（不支持资源级细粒度授权，所有操作的资源类型均为"全部资源"）。策略结构示例：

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

每个 API 对应一个 Action，格式为 `aimiaobi:<ApiName>`，例如 `aimiaobi:CreateToken`、`aimiaobi:RunTextPolishing`。完整映射关系参见 [授权信息](../../raw/_short/api-aimiaobi-2023-08-01-ram-dffffa31b6d090b1.md)。

## SDK 与调用方式

- **推荐方式**：使用官方多语言 SDK（Java / Python / Go / PHP 等），可在 [SDK 下载页](https://api.aliyun.com/api-tools/sdk/AiMiaoBi?version=2023-08-01) 获取。
- **自签名对接**：如 SDK 不满足需求，可自行实现 RPC 签名，但复杂度较高（官方估计约 5 个工作日），建议通过钉钉群（147535001692）获取技术支持。

### 典型调用流程

1. **获取 Token**：调用 `CreateToken` 创建在线推理临时 Token。
2. **文件上传**（如需）：调用 `GenerateUploadConfig` 获取 OSS 上传凭证 → 客户端直传 OSS → 获得 `fileKey` 用于后续接口。
3. **执行业务**：调用具体业务 API（如 `RunWritingV2`、`SubmitAsyncTask`）。
4. **异步结果轮询**：对异步任务调用 `QueryAsyncTask` 查询执行状态和结果。

## 关键 API 速查

### 写作类

| API | 用途 |
|-----|------|
| `RunWritingV2` | 智能写作（推荐） |
| `RunWriting` | 直接写作 |
| `RunStepByStepWriting` | 大纲 + 摘编分步写作 |
| `RunQuickWriting` | 快速指令写作 |
| `RunAiHelperWriting` | AI 助手帮写 |
| `RunTextPolishing` | 文本润色 |
| `RunContinueContent` | 内容续写 |
| `RunExpandContent` / `RunAbbreviationContent` | 扩写 / 缩写 |

### 审校类

| API | 用途 |
|-----|------|
| `SubmitAuditNote` | 上传自定义审校规则库（入参为 fileKey） |
| `ConfirmAndPostProcessAuditNote` | 确认规则库解析结果并启用 |
| `GetSmartAuditResult` | 获取智能审校结果 |
| `SubmitVideoAudit` / `QueryVideoAuditResult` | 视频审校提交与查询 |

### 异步任务

| API | 用途 |
|-----|------|
| `SubmitAsyncTask` | 提交预定义异步任务 |
| `QueryAsyncTask` | 查询任务明细 |
| `CancelAsyncTask` | 取消未完成任务 |
| `ListAsyncTasks` | 列出任务列表 |

## 近期变更

根据 [版本说明](../../raw/_short/api-aimiaobi-2023-08-01-changeset-c90bbbbf8d87e9d0.md)，近期重要变更包括：

- **2025-12-29 / 12-25**：`RunTextPolishing` 入参和错误码连续两次变更，已接入的开发者需检查兼容性。
- **2025-12-19**：新增 PPT 生成系列 API（`InitiatePptCreation`、`RunPptOutlineGeneration`、`BindPptArtifact`、`GetPptConfig`）及 `RunAiHelperWriting`。
- **2025-12-16**：新增 `GetDatasetDocument`，`AddDatasetDocument` 内部配置调整。

> **注意**：`RunTextPolishing` 在短期内经历了两次入参变更，如果你正在使用该接口，请务必对照最新 API 文档更新请求参数，避免调用失败。

## 限制与注意事项

1. **地域限制**：仅 `cn-beijing` 可用，无多地域部署。
2. **授权粒度**：所有操作均为"全部资源"级别，无法按单个文档或任务做细粒度权限隔离。
3. **文件上传**：`SubmitAuditNote` 等接口当前要求使用 `fileKey` 作为入参（需先通过 `GenerateUploadConfig` 上传），未来可能改为支持文件 URL 直传。
4. **自签名复杂度高**：优先使用官方 SDK，避免自行实现签名逻辑。
5. **API 迭代频繁**：关注版本说明中的变更记录，尤其是入参和错误码变更，及时适配。

## 来源文档

- [API参考](../../raw/_short/amb-api-reference-d72979fde6306ecc.md) · [官网](https://help.aliyun.com/zh/model-studio/amb-api-reference)
- [API概览](../../raw/_short/api-aimiaobi-2023-08-01-overview-500da1a15e86ab2e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-overview)
- [服务接入点](../../raw/_short/api-aimiaobi-2023-08-01-endpoint-b7c4556c22ecded6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-endpoint)
- [授权信息](../../raw/_short/api-aimiaobi-2023-08-01-ram-dffffa31b6d090b1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-ram)
- [API目录](../../raw/_short/api-aimiaobi-2023-08-01-dir-78d19d7992a915d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir)
- [版本说明](../../raw/_short/api-aimiaobi-2023-08-01-changeset-c90bbbbf8d87e9d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-changeset)


