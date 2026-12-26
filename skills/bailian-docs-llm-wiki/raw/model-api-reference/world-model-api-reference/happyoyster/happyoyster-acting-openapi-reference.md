---
source_url: https://help.aliyun.com/zh/model-studio/happyoyster-acting-openapi-reference
---

# HappyOyster Acting Open API参考

通过百炼公网网关调用时，业务响应封装在 `output` 中。服务端应先检查是否有 `output` 对象，再从该对象或原始响应中读取 `code`、`message` 和 `data`。HTTP 200 不代表业务成功，请检查 `code` 是否为 `0`。官方 SDK 自动解包。

<a id="code-block"></a>

```json
{
  "request_id": "8f8ce1d4-...",
  "output": { "code": 0, "message": null, "data": {} }
}
```

各接口的响应示例省略了网关外层的 `request_id` 和 `output`。

-   [创建World](../../../_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md)
-   [查询World构建状态](../../../_short/happyoyster-acting-query-world-build-status-api--5436f98af63bbe85.md)
-   [获取体验凭证](../../../_short/happyoyster-acting-get-travel-credential-api-ref-dfc7dc5832959ca8.md)
-   [客户端进入房间](../../../_short/happyoyster-acting-enter-travel-api-reference-56ea4df0a872fdb7.md)
-   [查询Travel状态](../../../_short/happyoyster-acting-query-travel-status-api-refer-bb36f15c26e6c92c.md)
-   [暂停Travel](../../../_short/happyoyster-acting-pause-travel-api-reference-65ff563386f561f7.md)
-   [恢复Travel](../../../_short/happyoyster-acting-resume-travel-api-reference-e2cfa0a73db72db0.md)
-   [结束Travel](../../../_short/happyoyster-acting-end-travel-api-reference-07665d664cc3dbc3.md)
-   [发送文本过程指令](../../../_short/happyoyster-acting-instruct-travel-api-reference-5c29e8efed3870dd.md)
-   [查询World详情](../../../_short/happyoyster-acting-query-world-detail-api-refere-e3d3323e9887a0c6.md)
-   [查询World列表](../../../_short/happyoyster-acting-query-world-list-api-referenc-3550b0de031bc3dc.md)
-   [删除World](../../../_short/happyoyster-acting-delete-world-api-reference-e7a48c5a6f87668c.md)
-   [查询Travel列表](../../../_short/happyoyster-acting-query-travel-list-api-referen-643c3b55678ff459.md)
-   [查询Travel产物](../../../_short/happyoyster-acting-query-travel-artifacts-api-re-af546d869e863975.md)
