---
source_url: https://help.aliyun.com/zh/model-studio/memory/errors
---

# 错误码

API 错误响应与处理建议

<a id="http-状态码"></a>

## HTTP 状态码

| 状态码 | 含义 | 处理建议 |
| --- | --- | --- |
| 200 | 成功 | — |
| 400 | 请求参数错误 | 校对参数 |
| 401 | 鉴权失败 | 检查 API Key |
| 403 | 无权限或服务未开通 | 检查 API Key 所属业务空间是否已开通记忆服务，以及账号是否具备调用权限 |
| 404 | 资源不存在 | 校对 ID |
| 429 | 限流 | 退避重试 |
| 500 | 服务内部错误 | 按下方重试策略处理，持续失败联系支持 |

<a id="错误响应结构"></a>

## 错误响应结构

<a id="code-block"></a>

```json
{
  "code": "InvalidParameter",
  "message": "user_id is required",
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
}
```

<a id="重试策略"></a>

## 重试策略

| 错误类型 | 是否重试 | 间隔 |
| --- | --- | --- |
| 4xx（限流除外） | 否 | — |
| 429 限流 | 是 | 1s/2s/4s 指数退避 |
| 5xx | 仅幂等查询接口可自动重试 | 1s/2s/4s，最多 3 次 |

同步或异步写入接口（如 [AddMemory](../fragments-overview/add-memory.md)、[AddMemoryAsync](../fragments-overview/add-memory-async.md)）遇到提交超时或未知状态时，不要直接重发同一批消息，以免导致重复抽取和重复计费。应先查询实际写入的记忆或画像，无法确认结果时，保留 `request_id` 和 `event_id`（如已返回），联系技术支持排查。

<a id="排错"></a>

## 排错

每个响应都带 `request_id`。联系支持时附上该 ID，可快速定位日志。

> **重要**
>
> 限流规则参见[限流说明](../../../application-user-guide/agent-context/memory-library-overview/integration-overview/limits.md)。
