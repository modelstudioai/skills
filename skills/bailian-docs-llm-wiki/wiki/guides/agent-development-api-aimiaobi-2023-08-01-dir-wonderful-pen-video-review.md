# agent development api aimiaobi 2023 08 01 dir wonderful pen video review

本页汇总 AiMiaoBi（妙笔）`2023-08-01` 版本下「视频审校」目录的 OpenAPI 接口，用于对视频进行抽帧、分镜与内容风险审核。整体为**异步两段式调用**：先调用 `SubmitVideoAudit` 提交任务拿到 `TaskId`，再轮询 `QueryVideoAuditResult` 获取视频元信息、抽帧图片列表与逐帧审核结果。接口清单见 [妙笔-视频审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--9c6830cd5258dccb.md)。

## 功能与接口清单

| 接口 | 作用 | HTTP 方法 | 路径 |
| --- | --- | --- | --- |
| SubmitVideoAudit | 提交视频审校任务 | POST | `/quanmiao/aimiaobi/pop/videoAudit/submitVideoAudit` |
| QueryVideoAuditResult | 按 TaskId 查询审校结果（视频信息、分镜信息、审核结果） | POST | `/quanmiao/aimiaobi/pop/videoAudit/queryVideoAuditResult` |

产品名 AiMiaoBi，API 版本 `2023-08-01`。两个接口均可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码，无需手工计算签名。

## 关键参数

### SubmitVideoAudit 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 业务空间 ID，如 `llm-xxxxx` |
| FileKey | string | 否 | 妙笔系统内部文件唯一标识，如 `oss://default/xxx/video/test.mp4`；与 `Url` 二选一 |
| Url | string | 否 | 视频 URL；与 `FileKey` 二选一 |
| SnapshotInterval | number | 否 | 抽帧间隔，示例 `1.0` |
| Ext | string | 否 | 扩展参数，JSON 字符串，如 `{}` |

返回体核心字段为 `Data.TaskId`，外层为通用响应结构 `RequestId` / `HttpStatusCode` / `Code` / `Message` / `Success`。完整定义见 [SubmitVideoAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitvideoaudit-b7445c8adb8a8d2a.md)。

> **注意**：`FileKey` 与 `Url` 在文档中均标注为「否」，但描述明确要求二选一，实际调用必须至少提供其中一个，否则无法定位待审视频。

### QueryVideoAuditResult 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 业务空间 ID |
| TaskId | string | 是 | 提交接口返回的任务 ID |

### 结果数据结构（Data）

**任务与视频元信息**

- `Status`：`PENDING`（排队中）、`RUNNING`（执行中）、`SUCCESSED`（执行成功）、`FAILED`（执行失败）、`CANCELED`（已取消）
- `ErrorMessage`：失败时的错误信息；`Text`：审校文本
- `VideoUrl` / `VideoFileKey`：视频地址与内部文件标识
- `Duration`（时长）、`Width` / `Height`（分辨率）、`Fps`（帧率）、`TotalFrames`（总帧数）、`TotalShots`（总分镜数）
- `TotalFrameAudit`（待审核帧数）、`FrameAudited`（已审帧数）——可用于计算进度

**抽帧图片列表 `ImageUrls[]`**

- `Url`：图片 URL
- `Id`：图片 ID，与 `Results[].DataId` 关联
- `Timestamp`：毫秒级时间戳，用于定位视频中的位置

**审核结果 `Results[]`**

- `ReqId`：审核请求 ID
- `DataId`：图片 ID，与 `ImageUrls[].Id` 关联
- `RiskLevel`：`high` / `medium` / `low` / `none`
- `Result[]`：`Label`（风险标签，`nonLabel` 表示未检出风险）、`Confidence`（0–100，保留 2 位小数，部分标签无置信分）、`Description`（标签释义）

字段全表与返回示例见 [QueryVideoAuditResult](../../raw/_short/api-aimiaobi-2023-08-01-queryvideoauditresult-3b8b4811530192fa.md)。

## 使用方式

1. **提交任务**：POST `submitVideoAudit`，传入 `WorkspaceId` + `FileKey` 或 `Url`，按需设置 `SnapshotInterval` 控制抽帧密度。记录返回的 `Data.TaskId`。
2. **轮询结果**：POST `queryVideoAuditResult`，传入 `WorkspaceId` + `TaskId`，直到 `Data.Status` 进入终态（`SUCCESSED` / `FAILED` / `CANCELED`）。轮询期间可用 `FrameAudited / TotalFrameAudit` 展示进度。
3. **关联解析**：以 `Results[].DataId == ImageUrls[].Id` 做 join，把风险标签映射回具体帧及其 `Timestamp`，再结合 `TotalShots` 定位分镜。
4. **风险判定**：优先看 `RiskLevel`，再用 `Result[].Label` 与 `Confidence` 做细分策略（例如 high 直接拦截、medium 转人工）。

提交成功返回示例：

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

### RAM 授权

在权限策略 `Action` 中授予对应权限点，两者均为资源级不支持授权（全部资源 `*`），无条件关键字与关联操作：

- `aimiaobi:SubmitVideoAudit`
- `aimiaobi:QueryVideoAuditResult`

> **注意**：授权表中「访问级别」列填写的是 `create` / `get`，与同页说明中定义的枚举（Write / Read / List）不一致，属于文档表述差异；以 `Action` 名称为准配置策略即可。

## 限制与注意事项

- **异步接口**：提交接口只返回 `TaskId`，不返回审核结论；不要在提交后立刻期望拿到结果。
- **状态拼写**：成功状态为 `SUCCESSED`（非 `SUCCESS`），代码中做字符串匹配时不要写错。
- **抽帧成本**：`SnapshotInterval` 越小抽帧越密，`TotalFrameAudit` 越大，耗时与审核量随之上升；长视频建议适当放大间隔。
- **业务码与 HTTP 码分离**：需同时判断 `Success` / `Code`（`success`）与 `HttpStatusCode`，失败原因看 `Message` 和 `Data.ErrorMessage`。
- **错误码**：统一查阅 AiMiaoBi `2023-08-01` 错误中心；接口变更以官方变更历史为准。
- **iframe 集成**：全妙产品支持 iframe 嵌入，`SubmitVideoAudit` 的「接口说明」中给出了《客户对接_全妙公有云 iframe 定制方案》外部文档链接（钉钉文档），与本 API 调用流程无直接依赖。

> **注意**：文档中存在若干示例/描述不一致，接入时请以实际返回为准：① 提交参数 `FileKey` 示例为 `oss://default/xxx/video/test.mp4`，而查询返回的 `VideoFileKey` 示例为 `video/test.mp4`，前缀形式不同；② 返回示例中 `ImageUrls[].Id` 为 `img001`，而 `Results[].DataId` 为 `d411ed15e8fc154fd0ef5addabfee04b`，示例本身未对齐，但关联语义仍是二者相等；③ `Result[].Label` 的描述里混入了 `RiskLevel` 的风险等级说明，风险等级应读取 `RiskLevel` 字段；④ `Results` 的类型在表格中被重复标注为 `array<object>`，实际为单层对象数组。

## 来源文档

- [妙笔-视频审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--9c6830cd5258dccb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-video-review)
- [SubmitVideoAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitvideoaudit-b7445c8adb8a8d2a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitvideoaudit)
- [QueryVideoAuditResult](../../raw/_short/api-aimiaobi-2023-08-01-queryvideoauditresult-3b8b4811530192fa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryvideoauditresult)


