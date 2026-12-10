# agent development api aimiaobi 2023 08 01 dir wonderful pen video review

妙笔视频审校是 AiMiaoBi（API 版本 `2023-08-01`）下的异步视频内容审核能力，通过抽帧对视频画面进行风险检测。整个流程分为两步：先调用 SubmitVideoAudit 提交任务获取 TaskId，再调用 QueryVideoAuditResult 轮询获取分镜、抽帧图片及逐帧审核结果。接口目录见 [妙笔-视频审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--9c6830cd5258dccb.md)。

## 功能概述

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitVideoAudit | 提交视频审校任务，返回 TaskId | `aimiaobi:SubmitVideoAudit` | create |
| QueryVideoAuditResult | 按 TaskId 查询视频信息、分镜信息和审核结果 | `aimiaobi:QueryVideoAuditResult` | get |

两个接口均不支持资源级授权（资源类型为「全部资源」），无条件关键字和关联操作。除 API 调用外，全妙产品也支持 iframe 嵌入方式对接（详见 SubmitVideoAudit 文档中的「客户对接_全妙公有云 iframe 定制方案」链接）。

## 使用方式

### 1. 提交任务

请求语法（[SubmitVideoAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitvideoaudit-b7445c8adb8a8d2a.md)）：

```text
POST /quanmiao/aimiaobi/pop/videoAudit/submitVideoAudit HTTP/1.1
```

请求参数：

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 业务空间 ID，如 `llm-xxxxx` |
| FileKey | string | 否 | 妙笔系统内部文件唯一标识，与 Url **二选一**，如 `oss://default/xxx/video/test.mp4` |
| Url | string | 否 | 视频 URL，与 FileKey **二选一** |
| SnapshotInterval | number | 否 | 抽帧间隔，示例值 `1.0` |
| Ext | string | 否 | 扩展参数（JSON 字符串），如 `{}` |

成功响应中 `Data.TaskId` 即后续查询所需的任务 ID：

```json
{
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "HttpStatusCode": 200,
  "Code": "success",
  "Message": "任务提交成功",
  "Success": true,
  "Data": { "TaskId": "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx" }
}
```

### 2. 查询结果

请求语法（[QueryVideoAuditResult](../../raw/_short/api-aimiaobi-2023-08-01-queryvideoauditresult-3b8b4811530192fa.md)）：

```text
POST /quanmiao/aimiaobi/pop/videoAudit/queryVideoAuditResult HTTP/1.1
```

请求参数仅两个，均必填：`WorkspaceId`（业务空间 ID）和 `TaskId`（提交时返回的任务 ID）。

任务状态 `Data.Status` 取值：

| 状态 | 含义 |
| --- | --- |
| PENDING | 排队中 |
| RUNNING | 执行中 |
| SUCCESSED | 执行成功 |
| FAILED | 执行失败（可读取 `ErrorMessage`） |
| CANCELED | 任务被取消 |

> **注意**：成功状态的枚举拼写为 `SUCCESSED`（非标准英文 `SUCCEEDED`），代码中做状态判断时请以接口实际返回值为准，避免拼写不匹配导致轮询无法结束。

### 3. 解析审核结果

`Data` 中除状态外还包含三类信息：

- **视频元信息**：`VideoUrl`、`VideoFileKey`、`Duration`（时长）、`Width`/`Height`（分辨率）、`Fps`（帧率）、`TotalFrames`（总帧数）、`TotalShots`（总分镜数）、`TotalFrameAudit`（待审核帧数）、`FrameAudited`（已审帧数）、`Text`（审校文本）。
- **抽帧图片列表 `ImageUrls[]`**：每项含 `Url`（图片地址）、`Id`（图片 ID）、`Timestamp`（毫秒级时间戳）。
- **审核结果列表 `Results[]`**：每项含 `ReqId`、`DataId`、`RiskLevel` 及 `Result[]` 检测明细（`Label` 风险标签、`Confidence` 置信分 0–100 保留两位小数、`Description` 标签说明）。

关键关联关系：**`Results[].DataId` 与 `ImageUrls[].Id` 对应**，需通过该字段将审核结论回连到具体抽帧图片及其时间戳。

`RiskLevel` 取值：`high`（高风险）、`medium`（中风险）、`low`（低风险）、`none`（无风险）。未检出风险时 `Label` 为 `nonLabel`。

> **注意**：原文档中 `Label` 字段的描述混入了风险等级（high/medium/low/none）的说明，与 `RiskLevel` 字段内容重复。实际使用中风险等级请读取 `RiskLevel`，`Label` 为具体风险标签（部分标签无置信分）。

## 限制和注意事项

- `FileKey` 与 `Url` 必须二选一提供，不能同时缺省；`FileKey` 为妙笔系统内部标识（OSS 路径形式），外部视频请使用 `Url`。
- 接口为异步模式，提交成功仅代表任务受理，需轮询 QueryVideoAuditResult 直至 `Status` 进入终态（SUCCESSED / FAILED / CANCELED）。
- 两个接口均为 POST 请求，可在 OpenAPI Explorer 中直接调试并自动生成 SDK 示例代码，免去手工签名。
- 调用前需为 RAM 用户/角色授予对应的 `aimiaobi:SubmitVideoAudit`、`aimiaobi:QueryVideoAuditResult` 权限。
- 错误码统一参见 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)；接口变更历史可在 OpenAPI 门户的变更详情中查看。

## 来源文档

- [妙笔-视频审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--9c6830cd5258dccb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-video-review)
- [SubmitVideoAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitvideoaudit-b7445c8adb8a8d2a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitvideoaudit)
- [QueryVideoAuditResult](../../raw/_short/api-aimiaobi-2023-08-01-queryvideoauditresult-3b8b4811530192fa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryvideoauditresult)


