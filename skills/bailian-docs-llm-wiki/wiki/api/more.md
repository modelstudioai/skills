# more

百炼平台提供了一系列辅助功能以增强应用的安全性与检索精度，主要包括服务关联角色（SLR）管理、临时 API Key 生成以及知识库的高级检索过滤。这些功能旨在帮助开发者在不可信环境中安全调用模型，并通过结构化条件优化 RAG 场景下的召回效果。

## 服务关联角色 (Service Linked Role)

为实现特定功能，百炼需要通过服务关联角色获取对其他云服务（如函数计算 FC、对象存储 OSS、内容安全等）的访问权限。当首次在百炼中授权开通相关功能时，系统会自动创建对应的 SLR。

### 常见角色与用途
根据 [服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md)，主要包含以下核心角色：

| 角色名称 | 应用场景 | 关键权限说明 |
| :--- | :--- | :--- |
| `AliyunServiceRoleForSFMAccessFC` | 工作流应用/流程编排中的函数计算节点 | 允许 `fc:ListFunctions`, `fc:InvokeFunction` |
| `AliyunServiceRoleForSFMDataHubOSSImport` | 数据管理中的 OSS 数据导入 | 允许读取 OSS Bucket 信息及对象，需配合特定 Tag (`bailian-datahub-access`) |
| `AliyunServiceRoleForAccessOSS` | 安全存储空间访问 OSS | 允许读写 OSS 对象，需配合特定 Tag (`bailian-safe-workspace-oss-access`) |
| `AliyunServiceRoleForSFMAccessADB` | 知识库/安全存储空间访问 ADB-PG | 允许向量数据库的增删改查及索引管理 |
| `AliyunServiceRoleForSFMFineTuning` | 模型调优/数据管理访问 CPFS/OSS | 用于训练数据的存取 |

> **注意**：删除服务关联角色前必须解除依赖关系。例如，删除 `AliyunServiceRoleForSFMAccessFC` 前，须先删除所有已发布的工作流应用和流程中的函数计算节点；删除 `AliyunServiceRoleForAccessOSS` 前，须在安全存储空间中断开所有 OSS 连接。否则将导致对应功能不可用。

## 生成临时 API Key

在浏览器、移动 App 等不可信环境中直接暴露永久 API Key 存在安全风险。百炼支持通过后端服务生成具有固定生命周期的临时 API Key。

### 使用方式
参考 [生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md)，请求示例如下：

```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
-H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

*   **默认有效期**：60 秒。
*   **最大有效期**：1800 秒（30 分钟），通过 `expire_in_seconds` 参数设置。
*   **权限继承**：临时 Key 完全继承生成它的永久 API Key 的所有权限限制（包括模型访问范围）。
*   **不可手动删除**：临时 Key 到期后自动失效，无法提前撤销。

### 响应结构
成功响应返回 `token`（字符串，以 `st-` 开头）和 `expires_at`（UNIX 时间戳）。若 API Key 无效，将返回 `InvalidApiKey` 错误码。

## 知识库 SearchFilters

针对 Retrieve 接口返回结果包含干扰信息的问题，可通过 `SearchFilters` 对语义检索结果进行结构化过滤，尤其适用于包含明确字段（如姓名、部门、标签）的数据查询场景。

### 语法逻辑
根据 [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md)，过滤规则遵循以下逻辑：
1.  **子分组间关系**：数组中的不同子分组之间默认为 **AND** 关系。
2.  **子分组内关系**：同一子分组内的多个字段默认为 **AND** 关系，可通过 `_operator: "OR"` 改为 OR 关系。
3.  **支持的查询类型**：
    *   **单值/多值查询**：支持数值（long/double）和字符串。
    *   **范围查询**：支持 `eq`, `neq`, `gt`, `gte`, `lt`, `lte`。
    *   **模糊查询**：仅支持字符串，使用 `like` 属性（如 `%Research%`）。
    *   **标签查询**：仅支持文档搜索和音视频搜索类知识库。

### 调用差异
不同 SDK 或 API 端点对嵌套条件的支持存在差异：

| 调用方式 | 地址示例 | 多条件 OR 支持情况 |
| :--- | :--- | :--- |
| OpenAPI Retrieve (SDK) | `POST .../index/retrieve` | **不支持**嵌套 `_conditions`，仅支持平铺 Map。传入嵌套结构可能不生效。 |
| RAG API / Spring AI Alibaba | `POST .../rag/index/retrieve` | **支持** `_operator` 和嵌套 `_conditions` 数组，可实现复杂逻辑组合。 |

> **注意**：在使用 OpenAPI SDK 时，若需实现“字段A等于X **或** 字段B等于Y”，应将它们放在同一个子分组并设置 `_operator: "OR"`。但需注意，OpenAPI SDK 的 `SearchFilters` 使用字符串值 Map，**不支持**在同一子分组中对**同一字段**配置多个独立条件（因为 Map 键不能重复）。若需对同一字段进行多值匹配，建议使用 RAG API 或 Spring AI Alibaba 的 `_conditions` 数组格式。

### 代码示例 (Python/OpenAPI)

```python
retrieve_request.search_filters = [
    {
        "_operator": "OR",
        "doc_name": "长上下文Qwen-Long",
        "title": "返回结果"
    }
]
```

## 来源文档

- [更多](../../raw/application-api-reference/more.md) · [官网](https://help.aliyun.com/zh/model-studio/more)
- [服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-service-linked-role)
- [生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md) · [官网](https://help.aliyun.com/zh/model-studio/application-obtain-temporary-authentication-token)
- [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md) · [官网](https://help.aliyun.com/zh/model-studio/how-to-use-search-filters)


