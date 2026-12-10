# more

本页汇总百炼应用 API 参考中「更多」分类下的辅助能力，包括服务关联角色（SLR）授权、临时 API Key 生成，以及知识库检索过滤条件 SearchFilters。这些能力不直接参与模型推理，但决定了应用能否访问外部云资源、如何在不可信客户端安全鉴权，以及 RAG 检索结果的精确度。入口索引见 [更多](../../raw/application-api-reference/more.md)。

## 包含的能力

| 能力 | 用途 | 典型场景 |
| --- | --- | --- |
| 服务关联角色 | 授权百炼访问 FC、OSS、ADB-PG、MNS、SLS、CMS、内容安全等云资源 | 工作流函数计算节点、数据导入、安全存储空间、模型监控 |
| 生成临时 API Key | 用永久 API Key 换取短时效凭证 | 浏览器 / 移动 App 直连模型服务 |
| 知识库 SearchFilters | 对 Retrieve 语义检索结果做结构化过滤 | 数据查询类知识库、按字段精确筛选切片 |

## 服务关联角色（SLR）

首次在百炼中开通相关功能（如函数计算节点）时，系统会**自动创建**对应的服务关联角色，无需手动配置策略。可在 RAM 控制台的角色管理页面查看全部 SLR。完整清单与权限策略见 [服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md)。

常用角色及其对应功能：

| 角色名称 | 关联功能 | 目标云服务 |
| --- | --- | --- |
| `AliyunServiceRoleForSFMAccessFC` | 工作流应用、流程编排的函数计算节点 | FC |
| `AliyunServiceRoleForSFMDataHubOSSImport` | 数据管理的 OSS 数据导入 | OSS |
| `AliyunServiceRoleForAccessOSS` | 安全存储空间 | OSS |
| `AliyunServiceRoleForSFMAccessADB` | 知识库、安全存储空间 | ADB-PG |
| `AliyunServiceRoleForSFMAccessingMNS` | 数据管理同步 OSS 变更消息 | MNS |
| `AliyunServiceRoleForSFMTelemetry` | 用量监控与性能分析 | OpenTelemetry |
| `AliyunServiceRoleForSFMAccessingCIP` | 百炼应用内容审核 | 内容安全 |
| `AliyunServiceRoleForSFMAccessSLS` / `...AccessCMS` | 模型监控 | SLS / CMS |
| `AliyunServiceRoleForAccessCusOss` | 平台托管操作 OSS 文件 | OSS |
| `AliyunServiceRoleForSFMConnectorAccessDTS` | 数据源接入任务管理 | DTS |
| `AliyunServiceRoleForSFMFineTuning` | 模型调优、数据管理 | CPFS、OSS |

### 关键权限约束

- **Bucket 标签是访问前提**：OSS 类角色的读写动作带有 `Condition`，只有打了指定标签的 Bucket 才可被访问。
  - 数据导入：`oss:BucketTag/bailian-datahub-access = read`（只读）
  - 安全存储空间：`oss:BucketTag/bailian-safe-workspace-oss-access = ReadAndWrite`（读写）
- FC 角色仅授予 `fc:ListFunctions`、`fc:InvokeFunction`，不含函数创建/修改权限。
- ADB-PG 角色覆盖向量集合与命名空间的增删改查（`CreateCollection`、`UpsertCollectionData`、`QueryCollectionData` 等）。

### 删除注意事项

删除 SLR 会导致对应功能立即不可用，删除前必须先清理依赖：

- `SFMAccessFC`：先删除所有已发布工作流/流程中的函数计算节点，并**重新发布**应用或流程。
- `SFMDataHubOSSImport`：确保没有进行中的 OSS 导入任务。
- `AccessOSS` / `SFMAccessADB`：先在安全存储空间中断开全部 OSS / ADB-PG 连接。

> **注意**：原文汇总表将 `AliyunServiceRoleForSFMAccessADB` 描述为「创建和使用知识库和安全存储空间」共用，但其详细章节的应用场景与删除说明只提到安全存储空间。若你仅为知识库使用该角色，删除前请同时确认知识库侧的 ADB-PG 依赖。

## 生成临时 API Key

用于在浏览器、移动 App 等不可信环境中调用模型服务：由可信后端持永久 API Key 换取临时凭证下发给客户端，避免永久 Key 泄露。详见 [生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md)。

### 请求

```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `Authorization` | Header | `Bearer <永久 API Key>`，需先配置到环境变量 `DASHSCOPE_API_KEY` |
| `expire_in_seconds` | Query | TTL，取值范围 `[1, 1800]` 秒，默认 **60 秒** |

### 响应

```json
{ "token": "st-****", "expires_at": 1744080369 }
```

- `token`（String）：临时 API Key，以 `st-` 开头。
- `expires_at`（Number）：过期时间，UNIX 时间戳（秒）。
- 失败时返回 `code` / `message` / `request_id`，例如 `InvalidApiKey`。

### 限制

- 临时 Key **继承生成它的永久 Key 的全部权限**，包括对特定模型或知识库的访问限制——不要以为临时化就等于降权。
- **无法手动删除或提前吊销**，只能等待到期自动失效。因此应尽量使用较短 TTL。
- 各地域（北京、新加坡、弗吉尼亚、中国香港）的 API Key 相互独立，不可跨地域使用。

> **注意**：原文示例标注「以下示例使用新加坡地域的 Endpoint」，但给出的 URL 与「北京地域替换地址」完全相同（均为 `https://dashscope.aliyuncs.com/api/v1/tokens`）。实际接入时请以对应地域控制台的 Endpoint 为准，不要直接照抄该注释。

## 知识库 SearchFilters

在调用知识库 Retrieve 接口时传入 `searchFilters`，对语义检索召回的切片做二次结构化过滤，排除与 Query 无关的结果，尤其适合数据查询类（结构化）知识库。语法与完整示例见 [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md)。

### 逻辑语义

- `searchFilters` 是一个数组，每个元素为一个**子分组**。
- 子分组之间固定为 **AND**。
- 子分组内多个字段默认 **AND**，可通过该子分组的 `_operator: "OR"`（也接受小写 `or`）改为 OR。
- `_operator` 只影响其所在子分组，不改变分组间的 AND 关系。

```json
{
  "indexId": "o73yjlxxxx",
  "query": "公司中姓名为张三的员工",
  "searchFilters": [
    { "_operator": "OR", "doc_name": "长上下文Qwen-Long", "title": "返回结果" },
    { "doc_name": "长上下文Qwen-Long" }
  ]
}
```

上例等价于：`(doc_name = 长上下文Qwen-Long OR title = 返回结果) AND doc_name = 长上下文Qwen-Long`。

### 不同调用方式的能力差异

| 调用方式 | 检索地址 | 嵌套 `_conditions` |
| --- | --- | --- |
| OpenAPI Retrieve 及其 SDK | `POST https://bailian.cn-beijing.aliyuncs.com/{WorkspaceId}/index/retrieve` | 不支持，仅平铺 Map |
| RAG API | `POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve` | 支持 `_operator` + `_conditions` |
| Spring AI Alibaba DashScope SDK | `/api/v1/indices/pipeline/{pipeline_id}/retrieve` | 支持 `_operator` + `_conditions` |

OpenAPI SDK 的 `SearchFilters` 是字符串值 Map，字段名不可重复，因此**无法表达同一字段的多个独立条件**。需要「同一字段多条件 OR」时改用 RAG API 或 SAA：

```json
{
  "index_id": "your-index-id",
  "query": "查询制度文档",
  "search_filters": [
    {
      "_operator": "OR",
      "_conditions": [
        { "department": "Corporate" },
        { "department": { "like": "%Research%" } },
        { "document_type": { "like": "%Policy%" } }
      ]
    }
  ]
}
```

> **注意**：向 OpenAPI Retrieve 传入嵌套 `_conditions` 时，接口**可能仍返回成功响应但不执行嵌套过滤**，结果静默未经筛选。这是最容易踩的坑，务必按上表选择正确的调用方式并校验返回条数。

### 支持的查询类型

| 类型 | 写法 | 字段类型限制 |
| --- | --- | --- |
| 单值 | `{"姓名": "张三"}` | long / double / string |
| 多值 | 值为数组 | 纯数值数组或纯字符串数组，不可混合 |
| 等值 | `eq`、`neq` | 数值、字符串；一个字段不可配置多个值（不区分大小写） |
| 区间 | `gt`、`gte`、`lt`、`lte` | 仅数值（long / double） |
| 模糊 | `{"like": "%Research%"}` | 仅 string |
| 标签 Tag | — | 仅文档搜索、音视频搜索类知识库 |

### 前置条件

- 子账号需具备 `AliyunBailianDataFullAccess` 策略并加入业务空间；子账号只能操作已加入空间的知识库，主账号可操作全部空间。
- 获取业务空间 ID 与知识库 `indexId`。
- 安装百炼 SDK，并将 `ALIBABA_CLOUD_ACCESS_KEY_ID` / `ALIBABA_CLOUD_ACCESS_KEY_SECRET` 配置到环境变量（注意：此处用的是 AK/SK，与临时 API Key 的 `DASHSCOPE_API_KEY` 是两套鉴权体系）。
- 知识库需将目标字段设置为**参与检索**，否则该字段无法作为过滤条件生效。

### Python 调用片段

```python
retrieve_request = bailian_20231229_models.RetrieveRequest()
retrieve_request.query = '公司中叫张三的员工'
retrieve_request.index_id = '<知识库ID>'
retrieve_request.search_filters = [{"姓名": "张三"}, {"性别": "女"}]
resp = client.retrieve('<业务空间ID>', retrieve_request)
```

Java（Spring AI Alibaba 1.1.2.3）通过 `DashScopeDocumentRetrieverOptions.builder().searchFilters(...)` 传入同构的 `List<Map<String, Object>>`；SAA 应用也可用 `RestClient` / `WebClient` 直连 RAG API 地址，绕过 SDK 的 Pipeline 检索路径。

## 来源文档

- [更多](../../raw/application-api-reference/more.md) · [官网](https://help.aliyun.com/zh/model-studio/more)
- [服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-service-linked-role)
- [生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md) · [官网](https://help.aliyun.com/zh/model-studio/application-obtain-temporary-authentication-token)
- [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md) · [官网](https://help.aliyun.com/zh/model-studio/how-to-use-search-filters)


