---
source_url: https://help.aliyun.com/zh/model-studio/list-quotas
---

# 查询模型限额

查询模型的账号级和业务空间级限流配额，包括请求频率、用量及异步任务排队和并发限制，支持按模型名称或模型 ID 筛选及分页查询。

<a id="前提条件"></a>

<a id="b1c2d3e4f5a010"></a>

<a id="请求说明"></a>

<a id="43f31e8630lzd"></a>

## 请求说明

调用时请将 `{WorkspaceId}` 替换为业务空间 ID，并在请求 Header 中设置 `Authorization: Bearer YOUR_API_KEY`，其中 `YOUR_API_KEY` 需替换为在[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)获取的 API Key。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

GET`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/limits`

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

GET`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/models/limits`

<a id="中国香港"></a>

<a id="中国香港-h4"></a>

#### 中国香港

GET`https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/api/v1/models/limits`

<a id="日本-东京"></a>

<a id="日本-东京-h4"></a>

#### 日本（东京）

GET`https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/api/v1/models/limits`

<a id="德国-法兰克福"></a>

<a id="德国-法兰克福-h4"></a>

#### 德国（法兰克福）

GET`https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/api/v1/models/limits`

<a id="美国-弗吉尼亚"></a>

<a id="美国-弗吉尼亚-h4"></a>

#### 美国（弗吉尼亚）

GET`https://dashscope-us.aliyuncs.com/api/v1/models/limits`

<a id="请求参数"></a>

<a id="b1c2d3e4f5a100"></a>

所有参数均通过 Query String 传递。

`name`String可选

按模型名称进行模糊搜索。示例：`qwen`

`model`String可选

按模型 ID 进行精确查询。示例：`qwen3.8-max`

`page_no`Integer可选

页码，从 1 开始。默认值：`1`。

`page_size`Integer可选

每页返回的模型数量。默认值：`20`。

<a id="请求示例"></a>

<a id="b1c2d3e4f5a300"></a>

<a id="sec-tabs-2"></a>

<a id="所有模型"></a>

<a id="所有模型-h4"></a>

#### 所有模型

<a id="code-block"></a>

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/limits?page_no=1&page_size=100" \
    --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
    --header "Content-Type: application/json"
```

<a id="指定模型"></a>

<a id="指定模型-h4"></a>

#### 指定模型

<a id="code-block-2"></a>

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/limits?model=qwen3.8-max" \
    --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
    --header "Content-Type: application/json"
```

<a id="返回说明"></a>

<a id="返回参数"></a>

<a id="b1c2d3e4f5a200"></a>

## 返回说明

`code`String | null

错误码。请求成功时为 `null`。

`message`String | null

错误信息。请求成功时为 `null`。

`success`Boolean

请求是否成功。

`request_id`String

请求 ID，用于问题排查。

`output.total`Number

符合条件的模型总数。

`output.page_no`Number

当前页码。

`output.page_size`Number

每页条数。

`output.quotas[]`Array\[Object\]

模型限流配额列表，每个元素为一个模型的限流配额。

`supports`Object

模型的动态限流能力。

`autoTPM`Boolean | null

`true` 表示模型支持按每分钟 Token 数（TPM）进行[同步动态限流](../../model-user-guide/get-started-with-models/rate-limit.md#dynamic-rate-limiting)。`false`、`null` 或字段缺省均表示不支持。

当 `supports.autoTPM` 为 `true` 时，`model_limit` 中的 `request_limit` 可能缺省或为 `null`。

`autoAsyncConcurrency`Boolean | null

`true` 表示模型支持[动态调整异步任务的并发额度](../../model-user-guide/get-started-with-models/rate-limit.md#async-dynamic-rate-limiting)。`false`、`null` 或字段缺省均表示不支持。

`model`String

模型 ID。

`workspace_id`String

业务空间 ID。

`model_limit`Object | null

账号级别限流，即该模型在当前账号下的总限流上限。值为 `null` 表示本接口未返回该模型的账号级限流配置，限流额度请参见[限流](../../model-user-guide/get-started-with-models/rate-limit.md)；非 `null` 时包含以下字段。

`request_limit`Number | null

每个周期内的请求次数上限。`null` 表示未返回固定的请求次数上限，此时 `request_limit_period` 也为 `null`。

`request_limit_period`Number | null

请求限流周期，单位为秒。`60` 表示每分钟（RPM），`1` 表示每秒（QPS）。`null` 表示未返回固定的请求限流周期。

`usage_limit`Number | null

用量限制数。值为 `null` 表示无用量限制。

`usage_limit_field`String | null

用量限制类型，如 `total_tokens`。`usage_limit` 为 `null` 时，本字段为 `null`。

`usage_limit_period`Number | null

用量限制的时间周期，单位秒。`usage_limit` 为 `null` 时，本字段为 `null`。

`async_user_queue_limit`Number | null

异步任务排队数上限。值为 `null` 表示未设置异步任务排队数上限。

`async_user_concurrency_limit`Number | null

异步任务最大并发数。值为 `null` 表示未设置异步任务并发数上限。

`workspace_limit`Object | null

业务空间级别限流。可以为每个业务空间单独设置限流，但所有业务空间的总限流不能超过 `model_limit`。值为 `null` 表示未设置业务空间级别限制。包含的字段与 `model_limit` 相同。

<a id="返回示例"></a>

<a id="b1c2d3e4f5a400"></a>

以下示例仅展示部分模型。限流值以实际响应为准。

<a id="code-block-3"></a>

```json
{
    "code": null,
    "message": null,
    "success": true,
    "output": {
        "total": 453,
        "page_no": 1,
        "page_size": 100,
        "quotas": [
            {
                "supports": {
                    "autoTPM": true,
                    "autoAsyncConcurrency": null
                },
                "model": "qwen3.8-max",
                "workspace_id": "{WorkspaceId}",
                "model_limit": {
                    "request_limit": null,
                    "request_limit_period": null,
                    "usage_limit": 500000,
                    "usage_limit_field": "total_tokens",
                    "usage_limit_period": 6,
                    "async_user_queue_limit": null,
                    "async_user_concurrency_limit": null
                },
                "workspace_limit": null
            },
            {
                "supports": {
                    "autoTPM": null,
                    "autoAsyncConcurrency": null
                },
                "model": "wan2.6-i2v-flash",
                "workspace_id": "{WorkspaceId}",
                "model_limit": {
                    "request_limit": 5,
                    "request_limit_period": 1,
                    "usage_limit": null,
                    "usage_limit_field": null,
                    "usage_limit_period": null,
                    "async_user_queue_limit": 500,
                    "async_user_concurrency_limit": 5
                },
                "workspace_limit": null
            },
            {
                "supports": {
                    "autoTPM": null,
                    "autoAsyncConcurrency": null
                },
                "model": "qwen-image-3.0-pro",
                "workspace_id": "{WorkspaceId}",
                "model_limit": {
                    "request_limit": 5,
                    "request_limit_period": 60,
                    "usage_limit": null,
                    "usage_limit_field": null,
                    "usage_limit_period": null,
                    "async_user_queue_limit": 200,
                    "async_user_concurrency_limit": 10
                },
                "workspace_limit": null
            },
            {
                "supports": {
                    "autoTPM": false,
                    "autoAsyncConcurrency": true
                },
                "model": "happywan",
                "workspace_id": "{WorkspaceId}",
                "model_limit": {
                    "request_limit": null,
                    "request_limit_period": null,
                    "usage_limit": null,
                    "usage_limit_field": null,
                    "usage_limit_period": null,
                    "async_user_queue_limit": 500,
                    "async_user_concurrency_limit": 5
                },
                "workspace_limit": null
            }
        ]
    },
    "request_id": "2043b55f-f0d2-95ee-a449-234e1ee57042"
}
```

以上示例中：

-   `qwen3.8-max`：支持动态 TPM 限流。本例中每 6 秒的用量限额为 500,000 Token，未返回固定的请求次数上限。
-   `wan2.6-i2v-flash`：每秒最多 5 次请求，无用量限制，异步任务最大排队数 500、最大并发数 5。
-   `qwen-image-3.0-pro`：每分钟最多 5 次请求，异步任务最多排队 200 个、同时执行 10 个。
-   `happywan`：支持异步动态限流。本例中最多可排队 500 个任务，同时执行 5 个任务。

<a id="错误码"></a>

<a id="b1c2d3e4f5a500"></a>

## 错误码

如果调用失败，会返回错误信息。更多错误码及解决方法，请参见[错误信息](../preparations/error-code.md)。
