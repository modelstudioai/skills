---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-authentication
---

# 认证

RAG API 的 API Key 获取、使用方式与安全建议。

[获取 API Key](#h-ragapi-auth-get) · [验证连接](#h-ragapi-auth-use) · [权限](#h-ragapi-auth-permission) · [安全建议](#h-ragapi-auth-security)

用同一业务空间的 API Key 和域名[试查一个已知知识库](../../application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md#fa1aa9ede9zck)。如果代码要求提供 AccessKey ID 和 AccessKey Secret，请先[核对请求路径和鉴权方式](rag-api-overview.md#h-ragapi-overview-openapi)。其他错误请[检查状态和错误码](rag-api-errors.md#parse-error)。

Knowledge API 采用 **API Key** 鉴权。请求通过 `Authorization` Header 携带 API Key，业务空间由 Endpoint 中的 `{workspace_id}` 标识，格式为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/`。

<a id="获取-api-key"></a>

<a id="h-ragapi-auth-get"></a>

## 获取 API Key

1.  打开[百炼控制台](https://bailian.console.aliyun.com/)，使用阿里云账号登录，进入 [**API Key**](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 页面。
2.  创建新的 API Key，或复制已有的 API Key。

> **警告**
>
> API Key 具有账号级权限，请妥善保管，不要在公开渠道分享或提交到代码仓库。

<a id="使用方式"></a>

<a id="h-ragapi-auth-use"></a>

## 使用方式

每个请求携带 `Authorization` Header 即可：

<a id="code-block"></a>

```text
Authorization: Bearer <API-Key>
```

完整示例：

<a id="code-block-2"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/list?page_number=1&page_size=10"
```

请使用[知识库 API 指南](../../application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md#71fcfbd434agq)中的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。请求成功后，检查 `data.rows`。业务空间中没有知识库时，列表可以为空。

旧示例中的 `BASE_URL` 是业务空间的服务地址，`BAILIAN_API_KEY` 是同一空间的 API Key。要运行旧示例，在当前终端设置以下别名。

<a id="code-block-3"></a>

```bash
export BASE_URL="https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com"
export BAILIAN_API_KEY="$DASHSCOPE_API_KEY"
```

<a id="权限说明"></a>

<a id="h-ragapi-auth-permission"></a>

## 权限说明

-   **阿里云主账号**：可直接调用所有接口。
-   **RAM 子账号**：需先获取 `AliyunBailianDataFullAccess` 权限并加入目标业务空间。
-   API Key 的权限范围由控制台配置。

<a id="安全建议"></a>

<a id="h-ragapi-auth-security"></a>

## 安全建议

-   **不入代码仓库**：使用环境变量存储 API Key（如 `BAILIAN_API_KEY`）。
-   **按应用拆分**：每个应用使用独立的 API Key，便于追踪和撤销。
-   **定期轮转**：定期更换 API Key，降低泄露风险。

> **重要**
>
> 准备好凭证后，试试调用[查询知识库列表](rag-api-knowledge-base/rag-api-list-indices.md)接口。
