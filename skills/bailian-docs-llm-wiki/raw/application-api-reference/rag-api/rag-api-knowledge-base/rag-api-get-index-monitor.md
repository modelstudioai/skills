---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-get-index-monitor
---

# 获取知识库监控数据

查询指定知识库在给定时间范围内的存储用量和 QPS 监控数据。

排查指标异常时，按同一时间范围查看[检索日志](../../../application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-log-monitoring.md)。估算成本时另查[计费项](../../../application-user-guide/agent-billing/billing-for-knowledge-base.md)。

<a id="请求"></a>

<a id="h-ragapi-get-index-monitor-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/monitor`

<a id="h-ragapi-get-index-monitor-prereq"></a>

已获取 API Key 和业务空间 ID，并完成鉴权配置，详见[API 总览](../rag-api-overview.md)与[鉴权说明](../rag-api-authentication.md)。

> **警告**
>
> 时间戳为**秒级** Unix 时间戳（不是毫秒）。建议以字符串格式传入（如 `"1780900000"`），也支持整数格式。

[请求体](#h-ragapi-get-index-monitor-req) · [请求示例](#h-ragapi-get-index-monitor-eg) · [返回字段](#h-ragapi-get-index-monitor-dto) · [响应示例](#h-ragapi-get-index-monitor-resp)

<a id="请求体"></a>

<a id="h-ragapi-get-index-monitor-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)
-   [`data.storageMonitorData`](#kb-out-data--storageMonitorData)
-   [`data.qpsMonitorData`](#kb-out-data--qpsMonitorData)
-   [`data.qpsMonitorData.monitorData[].successData`](#kb-out-data--qpsMonitorData--monitorData-array--successData)
-   [`data.qpsMonitorData.monitorData[]`](#kb-out-data--qpsMonitorData--monitorData)
-   [`data.qpsMonitorData.monitorData[].limitData`](#kb-out-data--qpsMonitorData--monitorData-array--limitData)
-   [`data.qpsMonitorData.monitorData[].failData`](#kb-out-data--qpsMonitorData--monitorData-array--failData)

点按完整路径选中后即可复制。

<a id="kb-in-indexId"></a>

`indexId`string必填

示例值 `your-kb-id`

知识库 ID。

<a id="kb-in-startTimestamp"></a>

`startTimestamp`string 或 integer必填

示例值 `1780900000`

查询起始时间，秒级 Unix 时间戳（不是毫秒），支持字符串或整数格式（如 `"1780900000"` 或 `1780900000`）。

<a id="kb-in-endTimestamp"></a>

`endTimestamp`string 或 integer必填

示例值 `1781000000`

结束时间，与 `startTimestamp` 一样使用秒级 Unix 时间戳。单次最多查询 30 天，两个时间戳相差 2,592,000 秒时仍可查询。再多 1 秒就会返回 HTTP 400 和 `Index.InvalidParameter`，请分段查询。

<a id="请求示例"></a>

<a id="h-ragapi-get-index-monitor-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。把示例时间换成要查询的起止时间，单位为秒。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/monitor" \
    --data '{
      "indexId": "YOUR_INDEX_ID",
      "startTimestamp": "1780900000",
      "endTimestamp": "1781000000"
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "indexId": "YOUR_INDEX_ID",
  "startTimestamp": "1780900000",
  "endTimestamp": "1781000000"
}
```

<a id="返回字段"></a>

<a id="h-ragapi-get-index-monitor-dto"></a>

## 返回字段

以下数值仅用于演示结构，时间序列只展示一个窗口。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-status_code"></a>

`status_code`integer

HTTP 状态码。

<a id="kb-out-request_id"></a>

`request_id`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-success"></a>

`success`boolean

请求是否成功。

<a id="kb-out-message"></a>

`message`string

提示信息，成功时为 `success`。

<a id="kb-out-status"></a>

`status`string

请求状态：`SUCCESS` 或 `FAILED`。

<a id="h-ragapi-get-index-monitor-data"></a>

<a id="kb-out-data"></a>

`data`object

本次请求的返回数据。

子字段（3）

<a id="kb-out-data--pipelineCommercialType"></a>

`pipelineCommercialType`string

data.pipelineCommercialType

知识库商业化类型，如 `standard`。

<a id="kb-out-data--storageMonitorData"></a>

`storageMonitorData`object

data.storageMonitorData

存储用量监控数据。

子字段（2）

<a id="kb-out-data--storageMonitorData--indexStorageLimit"></a>

`indexStorageLimit`number

data.storageMonitorData.indexStorageLimit

存储上限，单位 GB。

<a id="kb-out-data--storageMonitorData--indexStorageUsage"></a>

`indexStorageUsage`number

data.storageMonitorData.indexStorageUsage

已用存储，单位 GB。

<a id="kb-out-data--qpsMonitorData"></a>

`qpsMonitorData`object

data.qpsMonitorData

QPS 监控数据。

子字段（4）

<a id="kb-out-data--qpsMonitorData--peakQps"></a>

`peakQps`integer

data.qpsMonitorData.peakQps

统计区间内的峰值 QPS。

<a id="h-ragapi-get-index-monitor-dataitems"></a>

<a id="kb-out-data--qpsMonitorData--monitorData"></a>

`monitorData`array

data.qpsMonitorData.monitorData

按时间窗口聚合的监控数据列表。

子字段（8）

<a id="kb-out-data--qpsMonitorData--monitorData-array--windowRange"></a>

`windowRange`integer

data.qpsMonitorData.monitorData\[\].windowRange

窗口开始时间，Unix 时间戳（秒）。

<a id="kb-out-data--qpsMonitorData--monitorData-array--windowRangeEnd"></a>

`windowRangeEnd`integer

data.qpsMonitorData.monitorData\[\].windowRangeEnd

窗口结束时间，Unix 时间戳（秒）。

<a id="kb-out-data--qpsMonitorData--monitorData-array--successData"></a>

`successData`object

data.qpsMonitorData.monitorData\[\].successData子字段（3）

<a id="kb-out-data--qpsMonitorData--monitorData-array--successData--totalRequests"></a>

`totalRequests`integer

data.qpsMonitorData.monitorData\[\].successData.totalRequests

窗口内请求总数。

<a id="kb-out-data--qpsMonitorData--monitorData-array--successData--avgQpsOfActiveSeconds"></a>

`avgQpsOfActiveSeconds`number

data.qpsMonitorData.monitorData\[\].successData.avgQpsOfActiveSeconds

窗口内活跃秒的平均 QPS。

<a id="kb-out-data--qpsMonitorData--monitorData-array--successData--peakQpsInWindowRange"></a>

`peakQpsInWindowRange`integer

data.qpsMonitorData.monitorData\[\].successData.peakQpsInWindowRange

窗口内峰值 QPS。

<a id="kb-out-data--qpsMonitorData--monitorData-array--limitData"></a>

`limitData`object

data.qpsMonitorData.monitorData\[\].limitData子字段（3）

<a id="kb-out-data--qpsMonitorData--monitorData-array--limitData--totalRequests"></a>

`totalRequests`integer

data.qpsMonitorData.monitorData\[\].limitData.totalRequests

窗口内请求总数。

<a id="kb-out-data--qpsMonitorData--monitorData-array--limitData--avgQpsOfActiveSeconds"></a>

`avgQpsOfActiveSeconds`number

data.qpsMonitorData.monitorData\[\].limitData.avgQpsOfActiveSeconds

窗口内活跃秒的平均 QPS。

<a id="kb-out-data--qpsMonitorData--monitorData-array--limitData--peakQpsInWindowRange"></a>

`peakQpsInWindowRange`integer

data.qpsMonitorData.monitorData\[\].limitData.peakQpsInWindowRange

窗口内峰值 QPS。

<a id="kb-out-data--qpsMonitorData--monitorData-array--failData"></a>

`failData`object

data.qpsMonitorData.monitorData\[\].failData子字段（3）

<a id="kb-out-data--qpsMonitorData--monitorData-array--failData--totalRequests"></a>

`totalRequests`integer

data.qpsMonitorData.monitorData\[\].failData.totalRequests

请求总数。

<a id="kb-out-data--qpsMonitorData--monitorData-array--failData--avgQpsOfActiveSeconds"></a>

`avgQpsOfActiveSeconds`number

data.qpsMonitorData.monitorData\[\].failData.avgQpsOfActiveSeconds

活跃秒的平均 QPS。

<a id="kb-out-data--qpsMonitorData--monitorData-array--failData--peakQpsInWindowRange"></a>

`peakQpsInWindowRange`integer

data.qpsMonitorData.monitorData\[\].failData.peakQpsInWindowRange

窗口内峰值 QPS。

<a id="kb-out-data--qpsMonitorData--monitorData-array--peakQpsInWindowRange"></a>

`peakQpsInWindowRange`integer

data.qpsMonitorData.monitorData\[\].peakQpsInWindowRange

窗口内峰值 QPS。

<a id="kb-out-data--qpsMonitorData--monitorData-array--totalRequests"></a>

`totalRequests`integer

data.qpsMonitorData.monitorData\[\].totalRequests

请求总数。

<a id="kb-out-data--qpsMonitorData--monitorData-array--avgQpsOfActiveSeconds"></a>

`avgQpsOfActiveSeconds`number

data.qpsMonitorData.monitorData\[\].avgQpsOfActiveSeconds

活跃秒的平均 QPS。

<a id="kb-out-data--qpsMonitorData--totalRequests"></a>

`totalRequests`integer

data.qpsMonitorData.totalRequests

请求总数。

<a id="kb-out-data--qpsMonitorData--avgQpsOfActiveSeconds"></a>

`avgQpsOfActiveSeconds`number

data.qpsMonitorData.avgQpsOfActiveSeconds

活跃秒的平均 QPS。

<a id="响应示例"></a>

<a id="h-ragapi-get-index-monitor-resp"></a>

### 响应示例

查询成功返回 200。

<a id="code-block"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "data": {
    "pipelineCommercialType": "standard",
    "storageMonitorData": {
      "indexStorageLimit": 1,
      "indexStorageUsage": 0.01
    },
    "qpsMonitorData": {
      "peakQps": 0,
      "totalRequests": 0,
      "avgQpsOfActiveSeconds": 0,
      "monitorData": [
        {
          "peakQpsInWindowRange": 0,
          "totalRequests": 0,
          "avgQpsOfActiveSeconds": 0,
          "windowRange": 1780900000,
          "windowRangeEnd": 1780900060,
          "successData": {
            "peakQpsInWindowRange": 0,
            "totalRequests": 0,
            "avgQpsOfActiveSeconds": 0
          },
          "limitData": {
            "peakQpsInWindowRange": 0,
            "totalRequests": 0,
            "avgQpsOfActiveSeconds": 0
          },
          "failData": {
            "peakQpsInWindowRange": 0,
            "totalRequests": 0,
            "avgQpsOfActiveSeconds": 0
          }
        }
      ]
    }
  },
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "success": true,
  "message": "success",
  "status": "SUCCESS"
}
```

<a id="错误码"></a>

<a id="h-ragapi-get-index-monitor-err"></a>

## 错误码

| HTTP | 错误码 | 处理建议 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 检查时间戳是否以秒为单位。查询跨度超过 30 天时，请分段查询。 |
| 401 | `InvalidApiKey` | 检查 `Authorization` 请求头是否使用 `Bearer <API Key>` 格式，并确认 [API Key](../rag-api-authentication.md) 有效且与知识库属于同一业务空间。 |
