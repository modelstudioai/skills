# agent development api aimiaobi 2023 08 01 dir wonderful pen video review

妙笔视频审校是 AiMiaoBi（API 版本 `2023-08-01`）下的一组异步接口，用于对视频进行抽帧并做内容风险审核。整体流程为「提交任务 → 轮询结果」两步：先调用 [SubmitVideoAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitvideoaudit-b7445c8adb8a8d2a.md) 拿到 `TaskId`，再用 [QueryVideoAuditResult](../../raw/_short/api-aimiaobi-2023-08-01-queryvideoauditresult-3b8b4811530192fa.md) 查询视频信息、分镜信息与逐帧审核结论。接口目录见 [妙笔-视频审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--9c6830cd5258dccb.md)。

## 功能概览

| 接口 | HTTP 方法与路径 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitVideoAudit | `POST /quanmiao/aimiaobi/pop/videoAudit/submitVideoAudit` | `aimiaobi:SubmitVideoAudit` | create |
| QueryVideoAuditResult | `POST /quanmiao/aimiaobi/pop/videoAudit/queryVideoAuditResult` | `aimiaobi:QueryVideoAuditResult` | get |

两个接口均不支持资源级授权（资源类型为「全部资源 `*`」），无条件关键字与关联操作。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

能力范围：按指定间隔抽帧 → 对抽取的图片帧做内容安全检测 → 返回每帧的风险等级（`high` / `medium` / `low` / `none`）、风险标签与置信分。同时返回视频元信息（时长、分辨率、帧率、总帧数、总分镜数）与审校进度。

## 关键参数

### SubmitVideoAudit 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 业务空间 ID，如 `llm-xxxxx` |
| FileKey | string | 否 | 妙笔系统内部文件唯一标识，如 `oss://default/xxx/video/test.mp4`；与 `Url` 二选一 |
| Url | string | 否 | 视频 URL；与 `FileKey` 二选一 |
| SnapshotInterval | number | 否 | 抽帧间隔，示例值 `1.0` |
| Ext | string | 否 | 扩展参数，JSON 字符串，如 `{}` |

返回体核心字段为 `Data.TaskId`，外层统一包含 `RequestId`、`HttpStatusCode`、`Code`、`Message`、`Success`。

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

### QueryVideoAuditResult 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 业务空间 ID |
| TaskId | string | 是 | 提交接口返回的任务 ID |

### 结果数据结构（Data）

- **任务状态** `Status`：`PENDING`（排队中）、`RUNNING`（执行中）、`SUCCESSED`（执行成功）、`FAILED`（执行失败）、`CANCELED`（已取消）；失败时读 `ErrorMessage`。
- **视频信息**：`VideoUrl`、`VideoFileKey`、`Duration`、`Width`、`Height`、`Fps`、`TotalFrames`、`TotalShots`、`Text`（审校文本）。
- **进度**：`TotalFrameAudit`（待审核帧数）、`FrameAudited`（已审帧数），可用于估算完成度。
- **抽帧图片** `ImageUrls[]`：`Url`、`Id`、`Timestamp`（毫秒级时间戳）。
- **审核结果** `Results[]`：`ReqId`、`DataId`、`RiskLevel`，以及 `Result[]` 中的 `Label`（如 `nonLabel` 表示未检出风险）、`Confidence`（0–100，保留 2 位小数，部分标签无置信分）、`Description`。

> **注意**：`ImageUrls[].Id` 与 `Results[].DataId` 是关联键，但原始文档示例中两者取值不一致（`img001` vs `d411ed15e8fc154fd0ef5addabfee04b`），示例仅为占位值。实际实现请以字段语义为准做 join，不要依赖示例值格式。

## 使用方式

1. 准备视频源：上传到妙笔得到 `FileKey`，或提供可公网访问的 `Url`（二者传其一）。
2. 调用 `SubmitVideoAudit`，传入 `WorkspaceId` + 视频源，按需设置 `SnapshotInterval` 控制抽帧密度，保存返回的 `TaskId`。
3. 轮询 `QueryVideoAuditResult`，直到 `Status` 进入终态（`SUCCESSED` / `FAILED` / `CANCELED`）。轮询期间可用 `FrameAudited / TotalFrameAudit` 展示进度。
4. 遍历 `Results[]`，按 `RiskLevel` 过滤命中项，通过 `DataId` 反查 `ImageUrls[]` 得到对应帧的 `Url` 与 `Timestamp`，定位到视频具体时间点。

RAM 授权策略示例（Action 元素）：

```json
{
  "Effect": "Allow",
  "Action": [
    "aimiaobi:SubmitVideoAudit",
    "aimiaobi:QueryVideoAuditResult"
  ],
  "Resource": "*"
}
```

若需要前端集成而非纯 API 调用，全妙产品支持 iframe 嵌入，参见 SubmitVideoAudit 接口说明中给出的《客户对接_全妙公有云 iframe 定制方案》链接。

## 限制与注意事项

- **异步接口**：提交接口只返回 `TaskId`，不返回审核结论，必须配合查询接口使用。
- **视频源互斥**：`FileKey` 与 `Url` 二选一，虽然文档中两者都标注为「否」，但实际至少需提供其中一个。
- **抽帧成本**：`SnapshotInterval` 越小，抽帧数量越多，处理耗时与计费量随之上升；长视频建议适当放大间隔。

> **注意**：`SnapshotInterval` 在原文中仅描述为「抽帧间隔」，未明确单位（秒/帧）与取值范围、默认值，示例值为 `1.0`。接入前建议通过 OpenAPI Explorer 实测确认，不要按假设写死逻辑。

> **注意**：状态枚举拼写为 `SUCCESSED`（非标准英文 `SUCCEEDED`），这是服务端实际返回值，代码中请严格按此字符串匹配，避免拼写「纠正」导致状态判断失效。

> **注意**：`QueryVideoAuditResult` 语义上是读取操作（RAM 访问级别为 `get`），但请求语法为 `POST`。请勿按 REST 习惯改用 GET。

- **错误处理**：外层 `Success` / `Code` 表示接口调用是否成功，`Data.Status` 表示审校任务本身是否成功，两者需分别判断。完整错误码见 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。
- **置信分缺失**：部分风险标签不返回 `Confidence`，解析时需做空值兜底。

## 来源文档

- [妙笔-视频审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--9c6830cd5258dccb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-video-review)
- [SubmitVideoAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitvideoaudit-b7445c8adb8a8d2a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitvideoaudit)
- [QueryVideoAuditResult](../../raw/_short/api-aimiaobi-2023-08-01-queryvideoauditresult-3b8b4811530192fa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryvideoauditresult)


