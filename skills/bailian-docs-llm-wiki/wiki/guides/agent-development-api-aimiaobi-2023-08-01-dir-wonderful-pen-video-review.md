# agent development api aimiaobi 2023 08 01 dir wonderful pen video review

妙笔（AiMiaoBi）视频审校是全妙解决方案下的一个 API 目录，提供「提交视频审校任务」与「查询审校结果」两个接口，采用异步任务模式：先提交视频获得 `TaskId`，再轮询获取抽帧图片与内容风险检测结果。API 版本为 `2023-08-01`，两个接口均为 HTTP POST，通过 `WorkspaceId`（业务空间 ID）隔离资源。目录索引见 [妙笔-视频审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--9c6830cd5258dccb.md)。

## 功能概览

| 接口 | 作用 | 请求路径 | RAM Action |
| --- | --- | --- | --- |
| SubmitVideoAudit | 提交视频审校任务，返回 `TaskId` | `POST /quanmiao/aimiaobi/pop/videoAudit/submitVideoAudit` | `aimiaobi:SubmitVideoAudit`（create） |
| QueryVideoAuditResult | 按 `TaskId` 查询视频信息、分镜信息与审核结果 | `POST /quanmiao/aimiaobi/pop/videoAudit/queryVideoAuditResult` | `aimiaobi:QueryVideoAuditResult`（get） |

两个接口均不支持资源级授权（资源类型为「全部资源」），无条件关键字与关联操作。除 API 调用外，全妙产品也支持 iframe 嵌入方式对接（参见 SubmitVideoAudit 文档中的「客户对接_全妙公有云 iframe 定制方案」链接）。

## 关键参数

### SubmitVideoAudit 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 业务空间 ID，如 `llm-xxxxx` |
| FileKey | string | 否 | 妙笔系统内部文件唯一标识，与 `Url` 二选一，如 `oss://default/xxx/video/test.mp4` |
| Url | string | 否 | 视频 URL，与 `FileKey` 二选一 |
| SnapshotInterval | number | 否 | 抽帧间隔，示例值 `1.0` |
| Ext | string | 否 | 扩展参数，示例值 `{}` |

返回体为通用响应结构（`RequestId`、`HttpStatusCode`、`Code`、`Message`、`Success`）加 `Data.TaskId`。完整字段与示例见 [SubmitVideoAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitvideoaudit-b7445c8adb8a8d2a.md)。

> **注意**：`SnapshotInterval` 原文仅写「抽帧间隔」，未说明单位（秒/帧）与取值范围；`FileKey` 与 `Url` 虽都标为「否」，但实际必须至少提供一个。这两点在原文中未明确约束，接入前建议实测确认。

### QueryVideoAuditResult 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 业务空间 ID |
| TaskId | string | 是 | 提交接口返回的任务 ID |

### 查询结果主要字段（Data）

- 任务状态：`Status`、`ErrorMessage`、`Text`（审校文本）。
- 视频元信息：`VideoUrl`、`VideoFileKey`、`Duration`、`Width`、`Height`、`Fps`、`TotalFrames`、`TotalShots`。
- 进度：`TotalFrameAudit`（待审核帧数）、`FrameAudited`（已审帧数），可用于计算轮询进度。
- 抽帧图片：`ImageUrls[]`，含 `Url`、`Id`、`Timestamp`（毫秒级）。
- 审核结果：`Results[]`，含 `ReqId`、`DataId`、`RiskLevel`、`Result[]`（`Label`、`Confidence`、`Description`）。

`Status` 取值：`PENDING`（排队中）、`RUNNING`（执行中）、`SUCCESSED`（执行成功）、`FAILED`（执行失败）、`CANCELED`（已取消）。

`RiskLevel` 取值：`high` / `medium` / `low` / `none`；`Confidence` 为 0–100 分、保留 2 位小数，部分标签无置信分；无风险时 `Label` 为 `nonLabel`。

字段全表与 JSON 示例见 [QueryVideoAuditResult](../../raw/_short/api-aimiaobi-2023-08-01-queryvideoauditresult-3b8b4811530192fa.md)。

> **注意**：成功状态在原文中拼写为 `SUCCESSED`（非标准英文 `SUCCEEDED`），代码中做状态判断时须按原文拼写匹配，避免轮询无法退出。

> **注意**：`Label` 字段的描述里混入了「风险等级 high/medium/low/none」的说明，与同级 `RiskLevel` 字段重复，疑为文档复制残留；风险等级请以 `RiskLevel` 为准。此外 `Results` 在参数表中被标为 `array<object>` 且下方紧跟一行空的 `array<object>`，而 JSON 示例中 `Results` 为单层对象数组，实现时以示例结构为准。

## 使用方式

1. **提交任务**：调用 `SubmitVideoAudit`，传入 `WorkspaceId` 与 `FileKey` 或 `Url`（可选 `SnapshotInterval` 控制抽帧密度），从 `Data.TaskId` 取得任务 ID。
2. **轮询结果**：以相同 `WorkspaceId` + `TaskId` 调用 `QueryVideoAuditResult`，直到 `Status` 进入 `SUCCESSED` / `FAILED` / `CANCELED` 终态；`RUNNING` 期间可用 `FrameAudited / TotalFrameAudit` 展示进度。
3. **关联图片与结论**：用 `Results[].DataId` 匹配 `ImageUrls[].Id`，再通过 `ImageUrls[].Timestamp` 定位到视频时间点，结合 `RiskLevel`、`Result[].Label` 输出风险画面清单。
4. **调试与 SDK**：两个接口均可在 OpenAPI Explorer 中直接运行，免去签名计算，并可自动生成 SDK 示例代码。

```json
// QueryVideoAuditResult 返回片段（结构示意）
{
  "Success": true,
  "Data": {
    "Status": "SUCCESSED",
    "TotalFrameAudit": 120,
    "FrameAudited": 120,
    "ImageUrls": [{ "Url": "https://example.com/image1.jpg", "Id": "img001", "Timestamp": 1000 }],
    "Results": [{
      "DataId": "d411ed15e8fc154fd0ef5addabfee04b",
      "RiskLevel": "none",
      "Result": [{ "Label": "nonLabel", "Confidence": 99.5, "Description": "未检测出风险" }]
    }]
  }
}
```

> **注意**：上例中 `ImageUrls[].Id` 为 `img001`，而 `Results[].DataId` 为一串哈希值，两者在原文示例里并不相等，无法直接演示关联关系。实际关联逻辑以字段说明（`Id` ↔ `DataId`）为准，示例值不可作为格式约定。

## 限制与注意事项

- **异步接口**：提交接口只返回 `TaskId`，不返回审校结论；必须轮询查询接口，原文未给出轮询间隔、任务超时时长与结果保留期，需自行设置退避策略与超时上限。
- **输入二选一**：`FileKey`（妙笔内部 OSS 标识）与 `Url`（外部可访问视频地址）互斥选一；使用 `Url` 时需保证服务侧可下载。
- **FileKey 格式不一致**：提交示例为 `oss://default/xxx/video/test.mp4`，查询返回的 `VideoFileKey` 示例为 `video/test.mp4`，两者前缀不同，不要直接把查询返回值回填到提交参数。
- **权限**：需在 RAM 策略中授予 `aimiaobi:SubmitVideoAudit` 与 `aimiaobi:QueryVideoAuditResult`；二者均为全部资源级授权，无法按业务空间做资源级限制，空间隔离依赖 `WorkspaceId` 参数。
- **错误处理**：先判断 `Success` / `Code`（成功为 `success`），再判断 `Data.Status`；任务失败时读取 `Data.ErrorMessage`。更多错误码见 AiMiaoBi 2023-08-01 错误中心，接口变更见对应「变更历史」页面。
- **抽帧成本**：`SnapshotInterval` 越小抽帧越多，`TotalFrameAudit` 与处理耗时随之上升，长视频建议放宽间隔。

更多接口目录与上下级 API 关系，参见 [妙笔-视频审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--9c6830cd5258dccb.md)。

## 来源文档

- [妙笔-视频审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--9c6830cd5258dccb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-video-review)
- [SubmitVideoAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitvideoaudit-b7445c8adb8a8d2a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitvideoaudit)
- [QueryVideoAuditResult](../../raw/_short/api-aimiaobi-2023-08-01-queryvideoauditresult-3b8b4811530192fa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryvideoauditresult)


