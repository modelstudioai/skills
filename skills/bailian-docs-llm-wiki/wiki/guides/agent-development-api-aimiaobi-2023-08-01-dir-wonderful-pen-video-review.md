# agent development api aimiaobi 2023 08 01 dir wonderful pen video review

妙笔视频审校是 AiMiaoBi（API 版本 `2023-08-01`）下的异步视频内容审核能力，通过抽帧对视频画面进行风险检测。接口分为两步：先调用 `SubmitVideoAudit` 提交任务获取 `TaskId`，再轮询 `QueryVideoAuditResult` 获取分镜、抽帧图片及逐帧审核结果。完整接口目录见 [妙笔-视频审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--9c6830cd5258dccb.md)。

## 功能概览

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitVideoAudit | 提交视频审校任务，返回 TaskId | `aimiaobi:SubmitVideoAudit` | create |
| QueryVideoAuditResult | 按 TaskId 查询视频信息、分镜信息与审核结果 | `aimiaobi:QueryVideoAuditResult` | get |

两个接口均为 `POST`，不支持资源级授权（资源类型为「全部资源」），无条件关键字与关联操作。除 API 调用外，全妙产品也支持 iframe 嵌入方式对接（详见 [SubmitVideoAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitvideoaudit-b7445c8adb8a8d2a.md) 中的「客户对接_全妙公有云 iframe 定制方案」链接）。

## 使用方式

### 1. 提交任务

```text
POST /quanmiao/aimiaobi/pop/videoAudit/submitVideoAudit HTTP/1.1
```

请求参数：

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 业务空间 ID，如 `llm-xxxxx` |
| FileKey | string | 否 | 妙笔系统内部文件唯一标识，如 `oss://default/xxx/video/test.mp4`；与 `Url` 二选一 |
| Url | string | 否 | 视频 URL；与 `FileKey` 二选一 |
| SnapshotInterval | number | 否 | 抽帧间隔，示例值 `1.0` |
| Ext | string | 否 | 扩展参数，JSON 字符串，如 `{}` |

成功响应中 `Data.TaskId` 为后续查询凭据：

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

```text
POST /quanmiao/aimiaobi/pop/videoAudit/queryVideoAuditResult HTTP/1.1
```

请求参数仅两项，均必填：`WorkspaceId`、`TaskId`。

`Data` 主要字段：

- **任务状态**：`Status`、`ErrorMessage`、`Text`（审校文本）
- **视频元信息**：`VideoUrl`、`VideoFileKey`、`Duration`（时长）、`Width`、`Height`、`Fps`、`TotalFrames`（总帧数）、`TotalShots`（总分镜数）
- **进度**：`TotalFrameAudit`（待审核帧数）、`FrameAudited`（已审帧数）
- **抽帧图片** `ImageUrls[]`：`Url`、`Id`、`Timestamp`（毫秒级时间戳）
- **审核结果** `Results[]`：`ReqId`、`DataId`、`RiskLevel`、`Result[]`（`Label`、`Confidence`、`Description`）

任务状态枚举：`PENDING`（排队中）、`RUNNING`（执行中）、`SUCCESSED`（执行成功）、`FAILED`（执行失败）、`CANCELED`（已取消）。

风险等级 `RiskLevel`：`high` / `medium` / `low` / `none`。`Confidence` 取值 0–100，保留两位小数，部分标签无置信分；未检出风险时 `Label` 为 `nonLabel`。

### 3. 结果关联

`ImageUrls[].Id` 与 `Results[].DataId` 一一对应，用于把某条审核结论定位到具体抽帧图片及其时间点。典型处理流程：

1. 轮询直到 `Status` 为 `SUCCESSED` / `FAILED` / `CANCELED`；
2. 用 `DataId` 建立索引，遍历 `Results[]` 过滤 `RiskLevel != none` 的条目；
3. 通过对应 `ImageUrls[]` 项的 `Timestamp` 换算视频内时间点，输出问题片段。

字段定义与完整返回示例见 [QueryVideoAuditResult](../../raw/_short/api-aimiaobi-2023-08-01-queryvideoauditresult-3b8b4811530192fa.md)。

## 限制与注意事项

- `FileKey` 与 `Url` 必须二选一传入，两者在文档中均标记为「否」，但实际不可同时缺省。
- 接口为异步任务模型，提交成功仅代表任务入队，不代表审核完成；需自行实现轮询与超时控制。
- 两个接口都可在 OpenAPI Explorer 中直接调试并自动生成 SDK 示例，无需手工计算签名。
- 错误码统一查阅 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

> **注意**：成功状态的字面量是 `SUCCESSED`（非标准拼写 `SUCCEEDED`），代码中做状态判断时请按原文拼写匹配，避免死循环轮询。

> **注意**：[QueryVideoAuditResult](../../raw/_short/api-aimiaobi-2023-08-01-queryvideoauditresult-3b8b4811530192fa.md) 中 `Result[].Label` 的描述混入了「风险等级 high/medium/low/none」的说明，与同级 `RiskLevel` 字段职责重复。实际语义应以 `Label` 为风险标签（如 `nonLabel`）、`RiskLevel` 为风险等级为准。

> **注意**：官方返回示例里 `ImageUrls[].Id` 为 `img001`，而 `Results[].DataId` 为 `d411ed15e8fc154fd0ef5addabfee04b`，两者并不相等，与「通过 Id/DataId 关联」的说明不一致。该示例应为占位数据，联调时请以真实返回为准验证关联关系。

> **注意**：`SnapshotInterval` 仅给出示例值 `1.0`，未标明单位（秒/帧）与取值范围；`Ext` 也未列出可用键。这两项属于文档缺失信息，接入前建议通过 OpenAPI Explorer 实测或向服务方确认。

## 来源文档

- [妙笔-视频审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--9c6830cd5258dccb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-video-review)
- [SubmitVideoAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitvideoaudit-b7445c8adb8a8d2a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitvideoaudit)
- [QueryVideoAuditResult](../../raw/_short/api-aimiaobi-2023-08-01-queryvideoauditresult-3b8b4811530192fa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryvideoauditresult)


