# agent development api aimiaobi 2023 08 01 dir other

本文档汇总了阿里云百炼平台“全妙”（AiMiaoBi）解决方案中，属于“其他”分类的辅助 API 接口。这些接口主要涵盖视频智能剪辑、内容审核、数据权限管理、OSS 配置及文档解析等扩展功能，旨在完善 Agent 开发中的多媒体处理与资源管控能力。开发者可通过 OpenAPI Explorer 进行调试，并需确保 RAM 用户具备相应的 `aimiaobi` 操作权限。

## 核心功能模块

### 1. 视频智能剪辑 (Smart Clip)
该模块支持通过 AI 生成视频脚本并提交一键成片任务，适用于短视频自动化生产场景。

*   **RunVideoScriptGenerate**: 根据提示词生成视频口播脚本。支持联网检索素材、指定脚本篇幅（如 15-30s, >60s）及语言（zh-CN/en-US）。若指定多篇脚本，系统将通过不同的 `SessionId` 并行返回结果。详见 [RunVideoScriptGenerate - AI生成视频剪辑脚本](../../raw/_short/api-aimiaobi-2023-08-01-runvideoscriptgenerate-3bc899c41f140c1f.md)。
*   **SubmitSmartClipTask**: 提交剪辑任务。输入包括视频素材 ID（支持 `materialId`, `fileKey`, `url`）、背景音乐、贴纸坐标及口播文本。输出配置可控制分辨率、时长及是否保存至内容管理。
*   **GetSmartClipTask**: 查询剪辑任务状态及结果。返回子任务列表，包含视频临时访问 URL（有效期 1 小时）、文件大小、时长及分辨率等信息。

> **注意**：在调用 `SubmitSmartClipTask` 时，`InputConfig` 中的 `VideoIds` 为必填项，且每个对象必须明确指定 `Type` 和 `Id`。若使用 `fileKey`，请确保文件已正确上传至 OSS 并获取有效 Key。

### 2. 内容审核 (Content Audit)
提供异步的内容安全审核能力，支持对文章或 HTML 内容进行合规性检查。

*   **SubmitAuditTask**: 提交审核任务。可传入 `ArticleId` 或直接传入 `Content`/`HtmlContent`。返回 `TaskId` 用于后续查询。
*   **QueryAuditTask**: 查询审核结果。通过 `TaskId` 或 `ArticleId` 获取审核状态（PENDING/RUNNING/SUCCESSED/FAILED/CANCELED）及详细反馈。响应中包含原始内容、格式化内容及 Token 用量统计。
*   **CancelAuditTask**: 取消正在进行的审核任务。

### 3. 数据权限管理 (Data Permissions)
用于管理业务空间内数据集的访问权限，支持批量添加、删除和查询。

*   **CreateDataPermissions**: 批量为用户分配数据集权限。需指定 `DataType`（目前仅支持 `dataset`）、`DataId` 以及目标用户信息（RAM 子账号 Aliuid 或角色 ID）。
*   **ListDataPermissions**: 分页查询当前业务空间下的数据权限列表。支持按 `DataType` 和 `DataId` 过滤，返回创建者、创建时间及权限类型（默认只读 `read`）。
*   **DeleteDataPermissions**: 根据权限 ID 批量删除数据权限记录。

### 4. 其他辅助功能
*   **SaveOrUpdateOssConfig**: 配置业务空间关联的 OSS Bucket 和 Endpoint，用于存储生成的媒体文件。
*   **GenerateViewPoint**: 基于参考数据生成选题视角，常用于内容创作前的灵感发散。
*   **GetPptInfo**: 查询 PPT 生成任务的详细信息，包括导出链接和封面图。
*   **FetchParseDocumentLayoutTask**: 获取文档排版解析任务的结果，返回结构化的元素列表（如标题、段落、表格等），便于前端渲染或二次处理。

## 关键参数说明

| 参数名 | 类型 | 描述 | 备注 |
| :--- | :--- | :--- | :--- |
| `WorkspaceId` | string | 百炼业务空间唯一标识 | **所有接口必填**。格式通常为 `llm-xxx`。 |
| `TaskId` | string | 任务唯一标识 | 由提交类接口返回，用于查询类接口。 |
| `AgentKey` | string | 业务空间标识 | 仅在 `GenerateViewPoint` 中使用，替代 WorkspaceId。 |
| `Prompt` | string | 提示词 | 用于 `RunVideoScriptGenerate`，决定生成内容方向。 |
| `UseSearch` | boolean | 是否联网检索 | 开启后模型会检索相关素材以增强脚本真实性。 |

## 使用方式与限制

1.  **认证与授权**：
    *   所有接口均需通过阿里云 AccessKey 进行签名认证。
    *   RAM 用户需授予对应的 Action 权限，例如 `aimiaobi:RunVideoScriptGenerate`、`aimiaobi:SubmitSmartClipTask` 等。部分接口（如 `SaveOrUpdateOssConfig`）暂无明确的细粒度授权透出，建议使用管理员账号或宽泛策略测试。
    *   参见 [其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-other-1ce106dc7aeaa36d.md) 目录下的具体接口文档获取最新权限点。

2.  **请求语法**：
    *   大部分接口采用 `POST` 方法。
    *   请求体通常为 JSON 格式。
    *   示例端点：`POST /miaobi/runVideoScriptGenerate HTTP/1.1`。

3.  **异步任务处理**：
    *   视频剪辑、内容审核、文档解析均为异步任务。
    *   流程：调用 Submit/Create 接口 -> 获取 TaskId -> 轮询 Query/Get 接口 -> 直到状态变为 `SUCCESSED` 或 `FAILED`。
    *   建议设置合理的轮询间隔（如 2-5 秒），避免高频请求触发限流。

4.  **错误处理**：
    *   常见错误码包括 `NoPermission`（检查 WorkspaceId 和 RAM 权限）、`ScriptNumberExceed`（脚本篇数超限，最多 3 篇）、`DataNotExists`（任务 ID 无效或过期）。
    *   详细错误码请参考各接口文档底部的“错误码”章节或访问阿里云 API 错误中心。

> **注意**：不同接口的 `WorkspaceId` 获取方式可能略有差异，部分旧版文档链接指向 `application-api-reference`，新版统一指向百炼控制台。请以实际调用时的报错信息为准，确保 WorkspaceId 与当前登录账号所属的业务空间一致。

## 来源文档

- [其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-other-1ce106dc7aeaa36d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-other)
- [RunVideoScriptGenerate - AI生成视频剪辑脚本](../../raw/_short/api-aimiaobi-2023-08-01-runvideoscriptgenerate-3bc899c41f140c1f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runvideoscriptgenerate)
- [GetSmartClipTask - 获取智能剪辑任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartcliptask-c9166cfc941760b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getsmartcliptask)
- [SaveOrUpdateOssConfig](../../raw/_short/api-aimiaobi-2023-08-01-saveorupdateossconfig-90d3b00a842fbe4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-saveorupdateossconfig)
- [SubmitSmartClipTask - 提交智能一键成片任务](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartcliptask-f428eaea1e0c51a0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitsmartcliptask)
- [DeleteDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-deletedatapermissions-ea275f3378d861c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedatapermissions)
- [GenerateViewPoint](../../raw/_short/api-aimiaobi-2023-08-01-generateviewpoint-2bad7e470e8c9975.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateviewpoint)
- [GetPptInfo](../../raw/_short/api-aimiaobi-2023-08-01-getpptinfo-204afb4585337757.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptinfo)
- [FetchParseDocumentLayoutTask](../../raw/_short/api-aimiaobi-2023-08-01-fetchparsedocumentlayout-4560135ea6cda4ce.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchparsedocumentlayouttask)
- [CancelAuditTask - 取消审核任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelaudittask-2c8ab9606eeda99c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-cancelaudittask)
- [QueryAuditTask - 查询审核结果](../../raw/_short/api-aimiaobi-2023-08-01-queryaudittask-4649ac6969ac59fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryaudittask)
- [SubmitAuditTask](../../raw/_short/api-aimiaobi-2023-08-01-submitaudittask-c89e9e79c8c2943f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitaudittask)
- [ListDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-listdatapermissions-221440708fc649f4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatapermissions)
- [CreateDataPermissions](../../raw/_short/api-aimiaobi-2023-08-01-createdatapermissions-92bb8122d208ea90.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createdatapermissions)


