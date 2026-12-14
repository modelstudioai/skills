# more

百炼平台提供了一系列辅助功能以增强应用的安全性与检索精度，主要包括服务关联角色（SLR）管理、临时 API Key 生成以及知识库高级检索过滤。这些功能旨在帮助开发者在不可信环境中安全调用模型，并通过结构化条件优化 RAG 场景下的检索结果。

## 服务关联角色 (Service Linked Roles)

为实现特定功能，百炼需要通过服务关联角色获取对其他云服务或资源的访问权限。当首次在百炼中授权开通相关功能时，系统会自动创建对应的 SLR。

### 常见角色及用途
根据 [服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md)，主要包含以下角色：

| 角色名称 | 用途说明 |
| :--- | :--- |
| `AliyunServiceRoleForSFMAccessFC` | 工作流应用和流程编排访问函数计算 (FC) 资源。 |
| `AliyunServiceRoleForSFMDataHubOSSImport` | 数据管理模块访问 OSS 进行数据导入。 |
| `AliyunServiceRoleForAccessOSS` | 安全存储空间访问 OSS 资源。 |
| `AliyunServiceRoleForSFMAccessADB` | 知识库和安全存储空间访问 ADB-PG 实例。 |
| `AliyunServiceRoleForSFMTelemetry` | 用量监控与性能分析访问 OpenTelemetry 实例。 |
| `AliyunServiceRoleForSFMAccessingCIP` | 百炼应用访问内容安全服务。 |

> **注意**：删除服务关联角色前必须解除依赖关系。例如，删除 `AliyunServiceRoleForSFMAccessFC` 前需先删除所有已发布工作流中的函数计算节点；删除 `AliyunServiceRoleForAccessOSS` 前需断开安全存储空间中的所有 OSS 连接。否则将导致对应功能不可用。

## 生成临时 API Key

在浏览器、移动 App 等不可信环境中，为避免永久 API Key 泄露，可通过后端服务生成具有有限生命周期的临时 API Key。

### 关键参数与使用方式
参考 [生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md)，核心逻辑如下：

*   **有效期**：默认 60 秒，支持通过 `expire_in_seconds` 参数设置，范围为 `[1, 1800]` 秒。
*   **权限继承**：临时 Key 完全继承生成它的永久 API Key 的所有权限（包括模型或知识库访问限制）。
*   **不可手动删除**：临时 Key 到期自动失效，无法提前撤销。

**请求示例：**

```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
-H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

**响应字段：**
*   `token`: 生成的临时 API Key 字符串。
*   `expires_at`: UNIX 时间戳格式的过期时间。

## 知识库 SearchFilters

针对 Retrieve 接口返回结果包含干扰信息的情况，可使用 `SearchFilters` 对语义检索结果进行结构化过滤。此功能尤其适用于包含明确字段（如姓名、部门、标签）的结构化数据场景。

### 语法与逻辑
依据 [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md)，过滤逻辑遵循以下规则：

1.  **子分组间关系**：数组中的不同子分组之间采用 **AND** 语义。
2.  **子分组内关系**：
    *   默认为 **AND**。
    *   可通过 `_operator: "OR"` 设置为 OR 语义。
3.  **支持的查询类型**：
    *   **单值/多值查询**：支持数值和字符串。
    *   **范围查询**：支持 `eq`, `neq`, `gt`, `gte`, `lt`, `lte`。
    *   **模糊查询**：仅支持字符串，使用 `like` 属性（如 `%Research%`）。
    *   **标签查询**：仅支持文档搜索和音视频搜索类知识库。

### 不同接口的差异
> **注意**：不同调用方式对嵌套条件的支持存在差异。
> *   **OpenAPI Retrieve SDK**：不支持嵌套 `_conditions`，仅支持平铺 Map。若传入嵌套结构，请求可能成功但不会按预期过滤。
> *   **RAG API / Spring AI Alibaba SDK**：支持 `_operator` 和嵌套 `_conditions`，允许在同一字段上组合多个条件（如同时满足“等于”和“包含”）。

**JSON 示例（通用结构）：**

```json
{
  "searchFilters": [
    {
      "_operator": "OR",
      "doc_name": "长上下文Qwen-Long",
      "title": "返回结果"
    },
    {
      "department": "Corporate"
    }
  ]
}
```

上述示例表示：筛选出（文档名为“长上下文Qwen-Long” **或** 标题为“返回结果”）**且** 部门为“Corporate”的切片。

## 来源文档

- [更多](../../raw/application-api-reference/more.md) · [官网](https://help.aliyun.com/zh/model-studio/more)
- [服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-service-linked-role)
- [生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md) · [官网](https://help.aliyun.com/zh/model-studio/application-obtain-temporary-authentication-token)
- [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md) · [官网](https://help.aliyun.com/zh/model-studio/how-to-use-search-filters)


