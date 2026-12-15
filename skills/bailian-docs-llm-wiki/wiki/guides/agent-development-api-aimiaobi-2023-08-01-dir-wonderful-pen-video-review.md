# agent development api aimiaobi 2023 08 01 dir wonderful pen video review

妙笔（AiMiaoBi）视频审校 API 提供了一套异步处理流程，用于对视频内容进行自动化审核。开发者需先通过 `SubmitVideoAudit` 接口提交视频任务获取 TaskId，随后轮询调用 `QueryVideoAuditResult` 接口查询审校进度及详细的风险检测结果。该功能主要服务于需要合规性检查或内容过滤的视频应用场景。

## 核心工作流与接口

视频审校采用“提交-查询”的异步模式，具体包含以下两个关键接口：

### 1. 提交视频审校任务 (SubmitVideoAudit)

该接口用于发起视频审核请求。支持通过 URL 或内部 FileKey 指定视频源。

*   **请求路径**：`POST /quanmiao/aimiaobi/pop/videoAudit/submitVideoAudit`
*   **关键参数**：
    *   `WorkspaceId` (必填): 业务空间 ID。
    *   `Url` / `FileKey`: 二选一。`Url` 为公网可访问的视频地址；`FileKey` 为妙笔系统内部文件标识。
    *   `SnapshotInterval` (可选): 抽帧间隔，默认值为 1.0。
*   **返回结果**：成功时返回 `TaskId`，后续查询需依赖此 ID。

详细参数定义及示例请参见 [SubmitVideoAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitvideoaudit-b7445c8adb8a8d2a.md)。

### 2. 查询视频审校结果 (QueryVideoAuditResult)

使用上一步获取的 `TaskId` 查询审核状态和结果。

*   **请求路径**：`POST /quanmiao/aimiaobi/pop/videoAudit/queryVideoAuditResult`
*   **关键参数**：
    *   `WorkspaceId` (必填): 业务空间 ID。
    *   `TaskId` (必填): 提交任务时返回的任务 ID。
*   **返回结构**：
    *   `Status`: 任务状态，包括 `PENDING`（排队中）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`FAILED`（失败）、`CANCELED`（取消）。
    *   `ImageUrls`: 抽帧图片列表，包含图片 URL、ID 和时间戳。
    *   `Results`: 审核结果列表，通过 `DataId` 与 `ImageUrls` 中的 `Id` 关联，包含风险等级 (`RiskLevel`) 和具体检测标签 (`Label`)。

完整的响应字段说明及 JSON 示例请参考 [QueryVideoAuditResult](../../raw/_short/api-aimiaobi-2023-08-01-queryvideoauditresult-3b8b4811530192fa.md)。

## 权限与安全配置

调用上述 API 需要具备相应的 RAM 权限。在创建自定义权限策略时，需在 `Action` 元素中添加对应的操作点：

| 接口 | Action 名称 | 访问级别 | 资源类型 |
| :--- | :--- | :--- | :--- |
| SubmitVideoAudit | `aimiaobi:SubmitVideoAudit` | create | \*全部资源 |
| QueryVideoAuditResult | `aimiaobi:QueryVideoAuditResult` | get | \*全部资源 |

> **注意**：文档中提到全妙产品支持 iframe 嵌入方案，若前端集成涉及跨域或特定 UI 需求，建议同时参考官方提供的 [客户对接\_全妙公有云 iframe 定制方案](https://alidocs.dingtalk.com/i/nodes/m9bN7RYPWdyrPBREcyM6jDQ2VZd1wyK0?cid=116617178%3A898142682&utm_source=im&utm_scene=team_space&iframeQuery=utm_medium%3Dim_card%26utm_source=im&utm_medium=im_card&corpId=dingd8e1123006514592) 以确保兼容性。

## 开发注意事项

1.  **异步轮询机制**：由于视频处理耗时较长，`SubmitVideoAudit` 仅返回任务 ID。开发者必须实现轮询逻辑调用 `QueryVideoAuditResult`，直到 `Status` 变为 `SUCCESSED` 或 `FAILED`。建议设置合理的轮询间隔（如 2-5 秒）以避免触发限流。
2.  **数据关联**：在解析 `QueryVideoAuditResult` 返回的 `Results` 数组时，务必通过 `DataId` 字段去匹配 `ImageUrls` 数组中的 `Id`，从而将具体的风险检测结果定位到特定的视频帧或时间点。
3.  **错误处理**：当 `Status` 为 `FAILED` 时，请检查 `ErrorMessage` 字段以排查原因。常见错误可能包括视频格式不支持、URL 无法访问或超时等。更多错误码详情可查阅阿里云 OpenAPI 错误中心。
4.  **调试工具**：推荐使用阿里云 OpenAPI Explorer 进行接口调试，它可以自动生成 SDK 代码并处理签名计算，简化开发初期的联调过程。

## 来源文档

- [妙笔-视频审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--9c6830cd5258dccb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-video-review)
- [SubmitVideoAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitvideoaudit-b7445c8adb8a8d2a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitvideoaudit)
- [QueryVideoAuditResult](../../raw/_short/api-aimiaobi-2023-08-01-queryvideoauditresult-3b8b4811530192fa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryvideoauditresult)


