# agent development api aimiaobi 2023 08 01 dir wonderful pen video review

妙笔视频审校 API 提供异步处理机制，支持开发者提交视频文件进行内容安全与合规性检测。该功能通过“提交任务”和“查询结果”两个核心接口实现，能够返回详细的分镜信息、抽帧图片及风险等级判定。

## 核心功能与流程

视频审校采用异步调用模式，主要包含以下两个步骤：

1.  **提交审校任务**：调用 `SubmitVideoAudit` 接口上传视频或指定视频 URL，系统生成唯一的 `TaskId`。
2.  **查询审校结果**：使用上一步获取的 `TaskId` 调用 `QueryVideoAuditResult` 接口，轮询获取审校状态及详细检测结果。

具体接口定义请参考 [妙笔-视频审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--9c6830cd5258dccb.md)。

## 关键参数说明

### 1. SubmitVideoAudit (提交任务)

*   **WorkspaceId** (必填): 业务空间 ID，格式如 `llm-xxxxx`。
*   **FileKey / Url** (二选一):
    *   `FileKey`: 妙笔系统内部文件唯一标识（例如 OSS 路径）。
    *   `Url`: 公网可访问的视频链接。
*   **SnapshotInterval**: 抽帧间隔（秒），用于控制审核密度。

更多请求语法与授权细节请参见 [SubmitVideoAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitvideoaudit-b7445c8adb8a8d2a.md)。

### 2. QueryVideoAuditResult (查询结果)

*   **WorkspaceId** (必填): 业务空间 ID。
*   **TaskId** (必填): 由提交接口返回的任务 ID。

返回数据包含视频基础信息（时长、分辨率、帧率）、分镜统计以及具体的审核结果列表。详细字段定义请参见 [QueryVideoAuditResult](../../raw/_short/api-aimiaobi-2023-08-01-queryvideoauditresult-3b8b4811530192fa.md)。

## 返回数据结构解析

查询结果中的 `Data` 对象包含以下关键部分：

*   **Status**: 任务状态枚举值包括 `PENDING`（排队中）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`FAILED`（失败）、`CANCELED`（取消）。
*   **ImageUrls**: 抽帧图片列表，每个元素包含 `Url`、`Id` 和 `Timestamp`。
*   **Results**: 审核结果数组，通过 `DataId` 与 `ImageUrls` 中的 `Id` 关联。
    *   **RiskLevel**: 风险等级，分为 `high`、`medium`、`low`、`none`。
    *   **Result**: 具体检测标签数组，包含 `Label`（如 `nonLabel`）、`Confidence`（置信度 0-100）和 `Description`。

> **注意**：在 `QueryVideoAuditResult` 的文档示例中，任务成功状态的枚举值拼写为 `SUCCESSED`（双 S），而非标准的 `SUCCESS`。开发者在代码中进行状态判断时，请务必严格匹配此拼写，否则可能导致逻辑错误。

## 权限与调试

*   **RAM 权限**：
    *   提交任务需授予 `aimiaobi:SubmitVideoAudit` 权限（Create 级别）。
    *   查询结果需授予 `aimiaobi:QueryVideoAuditResult` 权限（Get 级别）。
*   **调试方式**：建议直接使用阿里云 OpenAPI Explorer 进行在线调试，可自动生成 SDK 代码并免去签名计算过程。

## 来源文档

- [妙笔-视频审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--9c6830cd5258dccb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-video-review)
- [SubmitVideoAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitvideoaudit-b7445c8adb8a8d2a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitvideoaudit)
- [QueryVideoAuditResult](../../raw/_short/api-aimiaobi-2023-08-01-queryvideoauditresult-3b8b4811530192fa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryvideoauditresult)


