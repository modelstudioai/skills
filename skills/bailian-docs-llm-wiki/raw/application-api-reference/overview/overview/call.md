---
source_url: https://help.aliyun.com/zh/model-studio/mcp-api/tool/call
---

# 调用工具

调用 MCP 服务中的指定工具，并传入工具参数。

<a id="接口"></a>

<a id="h-mcp-call-endpoint"></a>

## 接口

POST`/api/v1/mcp/servers/{mcpCode}/tools/call`

<a id="路径参数"></a>

<a id="h-mcp-call-params"></a>

## 路径参数

`mcpCode`string必填

MCP 编码

<a id="请求体"></a>

<a id="h-mcp-call-params-body"></a>

## 请求体

`tool_name`string必填

工具名称，使用[查询工具列表](list-64eddd50625ee03f.md)返回的名称

`tool_params`object可选

工具参数，键和值按工具 schema 传入；省略时按空对象处理

<a id="响应字段"></a>

<a id="h-mcp-call-response"></a>

## 响应字段

`isError`boolean / null

工具是否执行出错

`content`array<Content> / null

工具返回内容

`content[].type`string / null

内容类型，例如 `text`

`content[].text`string / null

文本内容

<a id="请求示例"></a>

<a id="h-mcp-call-example"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers/mcp-a1b2c3d4e5f6g7h8/tools/call" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "get_weather",
    "tool_params": {
      "city": "杭州"
    }
  }'
```

<a id="响应示例"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "success": true,
  "error_code": null,
  "error_msg": null,
  "data": {
    "isError": false,
    "content": [
      {
        "type": "text",
        "text": "杭州今天晴，气温 18~26℃"
      }
    ]
  },
  "request_id": "6f1c2a8e-3b0d-4c55-9a0e-2f7d1c9b8a11"
}
```

<a id="错误码"></a>

<a id="h-mcp-call-errors"></a>

## 错误码

| HTTP 状态码 | error\_code | 说明 |
| --- | --- | --- |
| 400 | InvalidParameter | `tool_name` 缺失，或 `tool_params` 不是 JSON 对象 |
| 400 | \- | MCP 服务调用失败，错误码由服务返回 |

> **说明**
>
> 工具自身执行出错时，接口可能返回 `200`、`success=true`、`data.isError=true`。请同时检查 HTTP 状态码和 `data.isError`。
