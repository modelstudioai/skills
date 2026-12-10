# agent development api aimiaobi 2023 08 01 dir wonderful pen video review

本页面汇总 AiMiaoBi（妙笔）2023-08-01 版本 API 中「视频审校」目录下的接口，用于对视频进行抽帧、分镜与内容风险审核。该能力采用异步任务模式：先调用 `SubmitVideoAudit` 提交任务获取 `TaskId`，再轮询 `QueryVideoAuditResult` 获取视频信息、分镜信息与逐帧审核结果。接口目录见 [妙笔-视频审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--9c6830cd5258dccb.md)。

## 接口清单与能力

| 接口 | 作用 | 请求路径（POST） | RAM Action |
| --- | --- | --- | --- |
| SubmitVideoAudit | 提交视频审校任务，返回 TaskId | `/quanmiao/aimiaobi/pop/videoAudit/submitVideoAudit` | `aimiaobi:SubmitVideoAudit` |
| QueryVideoAuditResult | 按 TaskId 查询审校结果 | `/quanmiao/aimiaobi/pop/videoAudit/queryVideoAuditResult` | `aimiaobi:QueryVideoAuditResult` |

两个接口均不支持资源级授权（资源类型为「全部资源」`*`），无条件关键字与关联操作。产品侧还支持 iframe 嵌入方式对接（全妙公有云 iframe 定制方案），适用于需要在自有系统中直接展示审校界面的场景。

## 关键参数

### SubmitVideoAudit 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 业务空间 ID，如 `llm-xxxxx` |
| FileKey | string | 否 | 妙笔系统内部文件唯一标识，与 `Url` 二选一 |
| Url | string | 否 | 视频 URL，与 `FileKey` 二选一 |
| SnapshotInterval | number | 否 | 抽帧间隔，示例 `1.0` |
| Ext | string | 否 | 扩展参数（JSON 字符串），示例 `{}` |

返回体核心字段为 `Data.TaskId`，外层为通用响应字段 `RequestId`、`HttpStatusCode`、`Code`、`Message`、`Success`。详见 [SubmitVideoAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitvideoaudit-b7445c8adb8a8d2a.md)。

### QueryVideoAuditResult 请求参数

仅需 `WorkspaceId`（必填）与 `TaskId`（必填）。

### 查询返回结构（Data）

- **任务状态**：`Status`、`ErrorMessage`、`Text`（审校文本）。
- **视频元信息**：`VideoUrl`、`VideoFileKey`、`Duration`（时长）、`Width`/`Height`、`Fps`、`TotalFrames`（总帧数）、`TotalShots`（总分镜数）。
- **审核进度**：`TotalFrameAudit`（待审核帧数）、`FrameAudited`（已审帧数）。
- **抽帧图片列表** `ImageUrls[]`：`Url`、`Id`、`Timestamp`（毫秒级时间戳）。
- **审核结果列表** `Results[]`：`ReqId`、`DataId`、`RiskLevel`，以及 `Result[]` 中的 `Label`（风险标签，如 `nonLabel`）、`Confidence`（0–100，保留 2 位小数，部分标签无置信分）、`Description`。

`RiskLevel` 取值：`high`（高风险）、`medium`（中风险）、`low`（低风险）、`none`（无风险）。

**关联方式**：`Results[].DataId` 与 `ImageUrls[].Id` 对应，用于把风险结论定位到具体抽帧图片及其时间点。完整字段与示例见 [QueryVideoAuditResult](../../raw/_short/api-aimiaobi-2023-08-01-queryvideoauditresult-3b8b4811530192fa.md)。

## 使用方式

1. **准备视频源**：上传到妙笔获取 `FileKey`，或提供可访问的视频 `Url`（二者只传其一）。
2. **提交任务**：POST `submitVideoAudit`，携带 `WorkspaceId` 与视频源，按需设置 `SnapshotInterval` 控制抽帧密度；记录返回的 `Data.TaskId`。
3. **轮询结果**：POST `queryVideoAuditResult`，传入同一 `WorkspaceId` 与 `TaskId`，直到 `Status` 进入终态。
4. **消费结果**：以 `DataId ↔ Id` 关联 `Results` 与 `ImageUrls`，按 `RiskLevel`/`Label` 做拦截或人工复核，用 `Timestamp` 定位视频时间点。

任务状态机：`PENDING`（排队中）→ `RUNNING`（执行中）→ `SUCCESSED`（成功）/ `FAILED`（失败）/ `CANCELED`（已取消）。

调试建议：在 OpenAPI Explorer 中直接运行接口，可免去签名计算并自动生成 SDK 示例代码。

## 限制和注意事项

- **异步接口**：提交接口只返回 `TaskId`，不返回审核结论；必须轮询查询接口。建议采用退避轮询，并可通过 `FrameAudited / TotalFrameAudit` 估算进度。
- **参数互斥**：`FileKey` 与 `Url` 二选一，虽然文档中两者均标为「否」，但实际必须提供其中一个。
- **业务空间隔离**：提交与查询需使用同一 `WorkspaceId`，否则无法命中任务。
- **抽帧成本**：`SnapshotInterval` 越小抽帧越多，审核帧数与耗时相应上升，需结合视频时长权衡。
- **置信分缺失**：部分风险标签不返回 `Confidence`，解析时需做空值兜底。
- **错误码**：统一查阅 AiMiaoBi 2023-08-01 错误中心；接口变更以官方变更历史为准。

> **注意**：状态枚举在原文中写作 `SUCCESSED`（非标准英文拼写 `SUCCEEDED`）。集成时请以接口实际返回值为准，不要自行"纠正"拼写，否则终态判断会失效。

> **注意**：授权信息表中的访问级别使用了 `create` / `get`，与同页说明的「写入（Write）、读取（Read）、列出（List）」枚举不一致。编写 RAM 策略时以 `Action`（`aimiaobi:SubmitVideoAudit`、`aimiaobi:QueryVideoAuditResult`）为准，访问级别仅供理解语义。

> **注意**：`FileKey` 的请求示例为 `oss://default/xxx/video/test.mp4`，而查询返回的 `VideoFileKey` 示例为 `video/test.mp4`，两者格式不同。不要假设提交值与返回值可直接字符串比对，应以 `TaskId` 作为唯一关联键。

> **注意**：查询接口返回参数表中 `Results` 下方出现了重复的 `array<object>` 层级，且 `Result[].Label` 的描述里混入了 `RiskLevel` 的风险等级说明。以 JSON 示例的结构为准：`Results[]` 为对象数组，风险等级读取 `Results[].RiskLevel`，标签读取 `Results[].Result[].Label`。

## 来源文档

- [SubmitVideoAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitvideoaudit-b7445c8adb8a8d2a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitvideoaudit)
- [妙笔-视频审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--9c6830cd5258dccb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-video-review)
- [QueryVideoAuditResult](../../raw/_short/api-aimiaobi-2023-08-01-queryvideoauditresult-3b8b4811530192fa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryvideoauditresult)


