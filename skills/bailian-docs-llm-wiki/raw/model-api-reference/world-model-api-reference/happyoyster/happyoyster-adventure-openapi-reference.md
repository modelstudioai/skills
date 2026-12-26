---
source_url: https://help.aliyun.com/zh/model-studio/happyoyster-adventure-openapi-reference
---

# HappyOyster Adventure Open API参考

Adventure Open API 通过请求地址中的模型名选择版本：1.5 使用 `happyoyster-1.5-adventure`，1.0 使用 `happyoyster-1.0-adventure`。World 在创建时绑定版本，后续查询、获取体验凭证和操作 Travel 时，请使用同一版本的请求地址。

Adventure 1.5 支持在创建 World 时指定 `model` 和 `resolution`，进房时可将最大体验时长设为 60–600 秒之间的任意整数。仅 1.5 支持发送自由文本指令。各接口的版本差异见下列文档。

通过百炼公网网关调用时，业务响应封装在 `output` 中。服务端应先检查是否有 `output` 对象，再从该对象或原始响应中读取 `code`、`message` 和 `data`。HTTP 200 不代表业务成功，请检查 `code` 是否为 `0`。官方 SDK 自动解包。

<a id="code-block"></a>

```json
{
  "request_id": "8f8ce1d4-...",
  "output": { "code": 0, "message": null, "data": {} }
}
```

-   [创建World](../../../_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md)
-   [查询World构建状态](../../../_short/happyoyster-adventure-query-world-build-status-a-4830e59b84023226.md)
-   [获取体验凭证](../../../_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md)
-   [客户端进入房间](../../../_short/happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md)
-   [查询Travel状态](../../../_short/happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md)
-   [结束Travel](../../../_short/happyoyster-adventure-end-travel-api-reference-f46d5ab187c27653.md)
-   [发送自由文本指令](../../../_short/happyoyster-adventure-instruct-travel-api-refere-ccf96f037fe5f95d.md)（仅 1.5）
-   [查询World详情](../../../_short/happyoyster-adventure-query-world-detail-api-ref-f8cbdb13a8e701d5.md)
-   [查询World列表](../../../_short/happyoyster-adventure-query-world-list-api-refer-67fcfc6f24ad12e2.md)
-   [删除World](../../../_short/happyoyster-adventure-delete-world-api-reference-55040f62da8f233e.md)
-   [查询Travel列表](../../../_short/happyoyster-adventure-query-travel-list-api-refe-5cc62593b2e05dc6.md)
-   [查询Travel产物](../../../_short/happyoyster-adventure-query-travel-artifacts-api-ae37da872a0bc999.md)
