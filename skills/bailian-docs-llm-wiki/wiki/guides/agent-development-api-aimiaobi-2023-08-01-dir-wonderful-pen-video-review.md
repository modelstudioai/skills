# agent development api aimiaobi 2023 08 01 dir wonderful pen video review

妙笔视频审校 API（AiMiaoBi 2023-08-01）提供异步的视频内容审核能力，采用"提交任务 + 轮询结果"的两步调用模式。开发者通过 `SubmitVideoAudit` 提交视频文件，获取任务 ID 后使用 `QueryVideoAuditResult` 查询逐帧审核结果，包括风险等级、风险标签和置信分值。该接口属于全妙产品体系，支持 iframe 嵌入集成。

## 功能概述

视频审校模块包含两个核心接口：

| 接口 | 用途 | HTTP 方法 |
|------|------|-----------|
| [SubmitVideoAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitvideoaudit-b7445c8adb8a8d2a.md) | 提交视频审校任务 | POST |
| [QueryVideoAuditResult](../../raw/_short/api-aimiaobi-2023-08-01-queryvideoauditresult-3b8b4811530192fa.md) | 查询审校结果（含分镜与逐帧审核详情） | POST |

审核结果覆盖以下维度：
- **视频元信息**：时长、分辨率、帧率、总帧数、总分镜数
- **抽帧图片列表**：每帧的 URL、ID 和时间戳
- **逐帧风险检测**：风险等级（high / medium / low / none）、风险标签、置信分值（0–100）

## 关键参数

### SubmitVideoAudit 请求参数

```
POST /quanmiao/aimiaobi/pop/videoAudit/submitVideoAudit
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID，如 `llm-xxxxx` |
| FileKey | string | 否 | 妙笔内部文件标识，如 `oss://default/xxx/video/test.mp4`。**与 Url 二选一** |
| Url | string | 否 | 视频公网 URL。**与 FileKey 二选一** |
| SnapshotInterval | number | 否 | 抽帧间隔（秒），如 `1.0` |
| Ext | string | 否 | 扩展参数，JSON 字符串 |

返回的 `Data.TaskId` 用于后续查询。

### QueryVideoAuditResult 请求参数

```
POST /quanmiao/aimiaobi/pop/videoAudit/queryVideoAuditResult
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| TaskId | string | 是 | 由 SubmitVideoAudit 返回的任务 ID |

### 任务状态枚举

| Status 值 | 含义 |
|-----------|------|
| PENDING | 排队中 |
| RUNNING | 执行中 |
| SUCCESSED | 执行成功 |
| FAILED | 执行失败 |
| CANCELED | 任务被取消 |

> **注意**：成功状态的拼写为 `SUCCESSED`（非标准英文 `SUCCEEDED`），开发时请以实际返回值为准，避免拼写匹配错误。

### 审核结果数据结构

查询成功后，`Data` 中包含：

- `ImageUrls[]`：抽帧图片数组，每项含 `Url`、`Id`、`Timestamp`（毫秒）
- `Results[]`：审核结果数组，每项含 `DataId`（关联 `ImageUrls[].Id`）、`RiskLevel`、`Result[]`
  - `Result[]` 中每项含 `Label`（风险标签，如 `nonLabel`）、`Confidence`（置信分）、`Description`

通过 `ImageUrls[].Id` 与 `Results[].DataId` 进行关联，可定位具体哪一帧存在何种风险。

## 使用方式

典型调用流程：

```python
import time
import requests

# 1. 提交审校任务
submit_resp = call_api("SubmitVideoAudit", {
    "WorkspaceId": "llm-xxxxx",
    "Url": "https://example.com/video.mp4",
    "SnapshotInterval": 1.0
})
task_id = submit_resp["Data"]["TaskId"]

# 2. 轮询结果
while True:
    result = call_api("QueryVideoAuditResult", {
        "WorkspaceId": "llm-xxxxx",
        "TaskId": task_id
    })
    status = result["Data"]["Status"]
    if status in ("SUCCESSED", "FAILED", "CANCELED"):
        break
    time.sleep(5)

# 3. 处理审核结果
if status == "SUCCESSED":
    for item in result["Data"]["Results"]:
        if item["RiskLevel"] != "none":
            print(f"帧 {item['DataId']} 存在风险: {item['RiskLevel']}")
```

两个接口均可在 OpenAPI Explorer 中直接调试，自动生成 SDK 代码示例。RAM 授权 Action 分别为 `aimiaobi:SubmitVideoAudit`（create）和 `aimiaobi:QueryVideoAuditResult`（get）。

## 限制和注意事项

1. **FileKey 与 Url 互斥**：提交任务时二者必须且只能提供一个，不可同时传入或均为空。
2. **异步模型**：提交接口仅返回 TaskId，不返回审核结果。需自行实现轮询逻辑，建议间隔 3–5 秒。
3. **抽帧间隔影响性能**：`SnapshotInterval` 越小，抽帧越多，审核耗时越长。根据视频时长合理设置。
4. **全妙产品集成**：如需 iframe 嵌入方式对接，参考[妙笔-视频审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--9c6830cd5258dccb.md)目录页中提及的全妙公有云 iframe 定制方案文档。
5. **错误码**：统一参见 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 来源文档

- [妙笔-视频审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--9c6830cd5258dccb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-video-review)
- [SubmitVideoAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitvideoaudit-b7445c8adb8a8d2a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitvideoaudit)
- [QueryVideoAuditResult](../../raw/_short/api-aimiaobi-2023-08-01-queryvideoauditresult-3b8b4811530192fa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryvideoauditresult)


