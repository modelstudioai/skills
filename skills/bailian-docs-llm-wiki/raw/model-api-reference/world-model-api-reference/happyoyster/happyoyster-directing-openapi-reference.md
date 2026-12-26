---
source_url: https://help.aliyun.com/zh/model-studio/happyoyster-directing-openapi-reference
---

# HappyOyster Directing Open API参考

通过百炼公网网关调用时，业务响应封装在 `output` 中。服务端应先检查是否有 `output` 对象，再从该对象或原始响应中读取 `code`、`message` 和 `data`。HTTP 200 不代表业务成功，请检查 `code` 是否为 `0`。官方 SDK 自动解包。

<a id="code-block"></a>

```json
{
  "request_id": "8f8ce1d4-...",
  "output": { "code": 0, "message": null, "data": {} }
}
```

各接口的响应示例省略了网关外层的 `request_id` 和 `output`。

-   [创建World](../../../_short/happyoyster-directing-create-world-api-reference-6f3bdbbb6537960b.md)
-   [查询World构建状态](../../../_short/happyoyster-directing-query-world-build-status-a-48bf75e27c43945d.md)
-   [获取体验凭证](../../../_short/happyoyster-directing-get-travel-credential-api--3e983dc0416050b9.md)
-   [客户端进入房间](../../../_short/happyoyster-directing-enter-travel-api-reference-094ec4d460aff9ef.md)
-   [查询Travel状态](../../../_short/happyoyster-directing-query-travel-status-api-re-d536083e25c2aee5.md)
-   [回溯Travel](../../../_short/happyoyster-directing-rewind-travel-api-referenc-869fcb622ca2907a.md)
-   [暂停Travel](../../../_short/happyoyster-directing-pause-travel-api-reference-21bb582a9c4e8b95.md)
-   [恢复Travel](../../../_short/happyoyster-directing-resume-travel-api-referenc-594ac8725680fe8b.md)
-   [结束Travel](../../../_short/happyoyster-directing-end-travel-api-reference-5fe76226682ff253.md)
-   [发送过程指令](../../../_short/happyoyster-directing-instruct-travel-api-refere-2cd5aa6eabceb2c4.md)
-   [剧本全量更新](../../../_short/happyoyster-directing-update-script-api-referenc-559783f11176cb54.md)
-   [查询World详情](../../../_short/happyoyster-directing-query-world-detail-api-ref-43291135e5d5652f.md)
-   [查询World列表](../../../_short/happyoyster-directing-query-world-list-api-refer-77a7187e20e73d36.md)
-   [删除World](../../../_short/happyoyster-directing-delete-world-api-reference-3e47ecd2da7486dd.md)
-   [查询Travel列表](../../../_short/happyoyster-directing-query-travel-list-api-refe-d243ea07e641f43d.md)
-   [查询Travel产物](../../../_short/happyoyster-directing-query-travel-artifacts-api-2da27b6ffc227186.md)
