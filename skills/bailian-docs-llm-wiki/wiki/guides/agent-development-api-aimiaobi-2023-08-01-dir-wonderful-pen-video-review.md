# agent development api aimiaobi 2023 08 01 dir wonderful pen video review

妙笔视频审校 API（AiMiaoBi 2023-08-01）提供异步视频内容审核能力，采用"提交任务 → 轮询结果"的两步调用模式。开发者通过 `SubmitVideoAudit` 提交视频文件，再通过 `QueryVideoAuditResult` 获取逐帧风险检测结果，适用于视频合规审查、内容安全过滤等场景。

## 接口总览

本模块包含两个接口，详见 [妙笔-视频审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--9c6830cd5258dccb.md)：

| 接口 | 用途 | HTTP 方法 |
|------|------|-----------|
| SubmitVideoAudit | 提交视频审校任务 | POST |
| QueryVideoAuditResult | 查询审校结果 | POST |

## 使用流程

```
1. 调用 SubmitVideoAudit，传入视频来源 → 获得 TaskId
2. 轮询 QueryVideoAuditResult，传入 TaskId → 检查 Status
3. Status 为 SUCCESSED 时读取 Results；FAILED 时读取 ErrorMessage
```

### 步骤一：提交任务

请求路径：`POST /quanmiao/aimiaobi/pop/videoAudit/submitVideoAudit`

详细参数定义见 [SubmitVideoAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitvideoaudit-b7445c8adb8a8d2a.md)。

**关键请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID，如 `llm-xxxxx` |
| FileKey | string | 否 | 妙笔内部文件标识，与 Url **二选一** |
| Url | string | 否 | 视频公网 URL，与 FileKey **二选一** |
| SnapshotInterval | number | 否 | 抽帧间隔（秒），控制审核粒度 |
| Ext | string | 否 | 扩展参数，JSON 字符串 |

**返回核心字段：**

- `Data.TaskId` — 后续查询所需的任务标识

### 步骤二：查询结果

请求路径：`POST /quanmiao/aimiaobi/pop/videoAudit/queryVideoAuditResult`

完整返回结构见 [QueryVideoAuditResult](../../raw/_short/api-aimiaobi-2023-08-01-queryvideoauditresult-3b8b4811530192fa.md)。

**请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| TaskId | string | 是 | 提交任务时返回的 TaskId |

**任务状态枚举（Data.Status）：**

| 值 | 含义 |
|----|------|
| PENDING | 排队中 |
| RUNNING | 执行中 |
| SUCCESSED | 执行成功 |
| FAILED | 执行失败 |
| CANCELED | 已取消 |

> **注意**：状态值拼写为 `SUCCESSED`（非标准英文 SUCCEEDED），请以实际返回值为准进行判断。

**结果数据结构要点：**

- **视频元信息**：`Duration`、`Width`、`Height`、`Fps`、`TotalFrames`、`TotalShots`
- **抽帧图片列表**（`ImageUrls[]`）：每张图片含 `Url`、`Id`、`Timestamp`（毫秒）
- **审核结果列表**（`Results[]`）：每条含 `DataId`（关联 `ImageUrls[].Id`）、`RiskLevel`、`Result[]`

**风险等级（RiskLevel）：**

| 值 | 含义 |
|----|------|
| high | 高风险 |
| medium | 中风险 |
| low | 低风险 |
| none | 无风险 |

每条 `Result` 包含 `Label`（风险标签，如 `nonLabel`）、`Confidence`（置信分 0–100）、`Description`（标签说明）。

## RAM 授权

| 操作 | Action | 访问级别 |
|------|--------|----------|
| 提交审校 | `aimiaobi:SubmitVideoAudit` | create |
| 查询结果 | `aimiaobi:QueryVideoAuditResult` | get |

两者均为全部资源级别授权，无条件关键字和关联操作。

## 限制与注意事项

1. **视频来源互斥**：`FileKey` 和 `Url` 必须且只能提供一个，不可同时传入或同时为空。
2. **异步模型**：提交后不会立即返回审核结果，需客户端自行实现轮询逻辑，建议间隔 3–5 秒。
3. **抽帧间隔**：`SnapshotInterval` 越小，审核帧数越多，耗时越长；根据业务精度需求合理设置。
4. **结果关联**：通过 `Results[].DataId` 与 `ImageUrls[].Id` 匹配，定位具体哪一帧存在风险。
5. **iframe 集成**：全妙产品支持 iframe 嵌入方式对接，适合需要可视化界面的场景，具体方案参考官方对接文档。
6. **调试工具**：可在 OpenAPI Explorer 中直接调试，自动生成 SDK 代码示例，免去手动签名。

## 来源文档

- [妙笔-视频审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--9c6830cd5258dccb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-video-review)
- [SubmitVideoAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitvideoaudit-b7445c8adb8a8d2a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitvideoaudit)
- [QueryVideoAuditResult](../../raw/_short/api-aimiaobi-2023-08-01-queryvideoauditresult-3b8b4811530192fa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryvideoauditresult)


