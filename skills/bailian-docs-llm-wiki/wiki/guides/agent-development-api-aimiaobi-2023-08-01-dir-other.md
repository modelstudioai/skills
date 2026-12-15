# agent development api aimiaobi 2023 08 01 dir other

本文档汇总了阿里云百炼平台“全妙”（AiMiaoBi）解决方案中，版本为 `2023-08-01` 的 API 目录下“其他”类别的接口说明。这些接口主要涵盖视频脚本生成、智能一键成片、内容审核、PPT 信息查询、文档排版解析以及数据权限管理等辅助功能，旨在完善 Agent 开发中的多媒体处理与内容管控能力。开发者可通过 OpenAPI Explorer 进行调试并获取 SDK 代码示例。

## 核心功能模块

### 1. 视频创作与剪辑
该模块支持从脚本生成到最终成片的自动化流程。

*   **AI 生成视频剪辑脚本**：通过 [RunVideoScriptGenerate - AI生成视频剪辑脚本](../../raw/_short/api-aimiaobi-2023-08-01-runvideoscriptgenerate-3bc899c41f140c1f.md) 接口，开发者可传入提示词（Prompt），指定脚本篇幅（如 10-15s, 30-60s 等）、语言及生成篇数（最多 3 篇并行）。支持联网检索素材以增强脚本相关性。
*   **智能一键成片**：包含提交任务与查询结果两个步骤。
    *   使用 [SubmitSmartClipTask - 提交智能一键成片任务](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartcliptask-f428eaea1e0c51a0.md) 提交视频素材 ID、背景音乐、贴纸、口播文本及输出配置（分辨率、时长、文件名模板等）。
    *   使用 [GetSmartClipTask - 获取智能剪辑任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartcliptask-c9166cfc941760b9.md) 轮询任务状态（PENDING/RUNNING/SUCCESSED/FAILED），获取生成的视频临时访问 URL 及属性信息。

### 2. 内容审核与管理
提供异步的内容安全审核能力，适用于文章或 HTML 内容。

*   **审核流程**：
    1.  调用 [SubmitAuditTask](../../raw/_short/api-aimiaobi-2023-08-01-submitaudittask-c89e9e79c8c2943f.md) 提交待审核内容（支持纯文本或 HTML），返回 `TaskId`。
    2.  调用 [QueryAuditTask - 查询审核结果](../../raw/_short/api-aimiaobi-2023-08-01-queryaudittask-4649ac6969ac59fc.md) 根据 `TaskId` 或 `ArticleId` 查询审核状态及详细结果。
    3.  如需中断，可调用 [CancelAuditTask - 取消审核任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelaudittask-2c8ab9606eeda99c.md)。

### 3. 文档解析与 PPT 辅助
*   **文档排版解析**：通过 [FetchParseDocumentLayoutTask](../../raw/_short/api-aimiaobi-2023-08-01-fetchparsedocumentlayout-4560135ea6cda4ce.md) 获取排版任务的结构化结果，包括标题层级（H1-H6）、段落、表格、代码块等元素及其索引顺序。
*   **PPT 信息查询**：使用 [GetPptInfo](../../raw/_short/api-aimiaobi-2023-08-01-getpptinfo-204afb4585337757.md) 查询 PPT 生成任务的进度、封面图及导出文件链接。
*   **选题视角生成**：[GenerateViewPoint](../../raw/_short/api-aimiaobi-2023-08-01-generateviewpoint-2bad7e470e8c9975.md) 接口可根据参考数据生成多个写作视角，辅助内容创作。

### 4. 配置与权限管理
*   **OSS 配置**：通过 [SaveOrUpdateOssConfig](../../raw/_short/api-aimiaobi-2023-08-01-saveorupdateossconfig-90d3b00a842fbe4f.md) 设置业务空间关联的 OSS Bucket 和 Endpoint，用于存储生成的媒体文件。
*   **数据权限**：提供 [CreateDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-createdatapermissions-92bb8122d208ea90.md)、[DeleteDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-deletedatapermissions-ea275f3378d861c1.md) 和 [ListDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-listdatapermissions-221440708fc649f4.md) 接口，用于管理数据集（Dataset）级别的 RAM 用户或角色访问权限。

## 关键参数说明

| 参数名 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `WorkspaceId` | string | 是 | 阿里云百炼业务空间唯一标识。几乎所有接口均需此参数来隔离不同业务空间的数据。 |
| `TaskId` | string | 视情况而定 | 异步任务（如剪辑、审核、排版）的唯一标识符，用于后续查询结果。 |
| `InputConfig` / `OutputConfig` | object | 否 | 在智能剪辑等复杂任务中，用于定义输入素材源（视频、音频、贴纸）和输出规格（分辨率、文件名模板）。 |
| `Prompt` | string | 是 | 在脚本生成接口中，定义视频内容的主题和要求。 |

## 使用方式与限制

1.  **鉴权与授权**：
    *   所有接口均需在请求头中包含有效的签名。
    *   部分接口（如 `RunVideoScriptGenerate`, `SubmitSmartClipTask`）需要在 RAM 策略中授予对应的 Action 权限（例如 `aimiaobi:RunVideoScriptGenerate`）。
    *   > **注意**：部分接口（如 `SaveOrUpdateOssConfig`, `CreateDataPermissions`）在原始文档中标注“当前API暂无授权信息透出”，但在实际调用时仍需确保账号具备相应的操作权限，建议遵循最小权限原则配置 RAM 策略。

2.  **异步任务处理**：
    *   视频剪辑、内容审核、文档排版均为异步操作。提交任务后需通过轮询查询接口获取结果。
    *   任务状态通常包括：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`FAILED`（失败）、`CANCELED`（已取消）。
    *   生成的视频文件临时访问 URL 有效期通常为 1 小时，请及时下载或转存至自有 OSS。

3.  **错误处理**：
    *   常见错误码包括 `NoPermission`（检查 WorkspaceId 赋值及 RAM 权限）、`ScriptNumberExceed`（脚本生成篇数超限）、`DataNotExists`（任务 ID 无效或数据不存在）。
    *   具体错误码详情可访问阿里云 API 错误中心查询。

4.  **兼容性提示**：
    *   本目录下的 API 属于 `AiMiaoBi` 产品线的 `2023-08-01` 版本。随着百炼平台功能的迭代，部分旧版接口可能逐步被新版通用 Agent API 替代，建议关注官方最新文档以获取最佳实践。

## 来源文档

- [其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-other-1ce106dc7aeaa36d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-other)
- [RunVideoScriptGenerate - AI生成视频剪辑脚本](../../raw/_short/api-aimiaobi-2023-08-01-runvideoscriptgenerate-3bc899c41f140c1f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runvideoscriptgenerate)
- [GetSmartClipTask - 获取智能剪辑任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartcliptask-c9166cfc941760b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getsmartcliptask)
- [SubmitSmartClipTask - 提交智能一键成片任务](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartcliptask-f428eaea1e0c51a0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitsmartcliptask)
- [SaveOrUpdateOssConfig](../../raw/_short/api-aimiaobi-2023-08-01-saveorupdateossconfig-90d3b00a842fbe4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-saveorupdateossconfig)
- [CreateDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-createdatapermissions-92bb8122d208ea90.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createdatapermissions)
- [DeleteDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-deletedatapermissions-ea275f3378d861c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedatapermissions)
- [ListDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-listdatapermissions-221440708fc649f4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatapermissions)
- [GetPptInfo](../../raw/_short/api-aimiaobi-2023-08-01-getpptinfo-204afb4585337757.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptinfo)
- [FetchParseDocumentLayoutTask](../../raw/_short/api-aimiaobi-2023-08-01-fetchparsedocumentlayout-4560135ea6cda4ce.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchparsedocumentlayouttask)
- [GenerateViewPoint](../../raw/_short/api-aimiaobi-2023-08-01-generateviewpoint-2bad7e470e8c9975.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateviewpoint)
- [QueryAuditTask - 查询审核结果](../../raw/_short/api-aimiaobi-2023-08-01-queryaudittask-4649ac6969ac59fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryaudittask)
- [CancelAuditTask - 取消审核任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelaudittask-2c8ab9606eeda99c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-cancelaudittask)
- [SubmitAuditTask](../../raw/_short/api-aimiaobi-2023-08-01-submitaudittask-c89e9e79c8c2943f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitaudittask)


