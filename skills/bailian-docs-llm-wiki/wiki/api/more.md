# more

`more` 是百炼应用 API 参考中的补充能力集合，收录了三类与主流程接口配套使用的功能：调用鉴权（临时 API Key）、知识库检索过滤（SearchFilters）以及平台访问其他云资源所需的服务关联角色（SLR）。这些内容不属于某个具体的模型或应用调用接口，但在生产环境集成时经常需要查阅。本页汇总各功能的关键参数、调用方式与限制。

## 功能构成

| 功能 | 用途 | 文档 |
| --- | --- | --- |
| 生成临时 API Key | 在浏览器、移动 App 等不可信环境中替代永久 API Key | [生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md) |
| 知识库 SearchFilters | 对 Retrieve 语义检索结果做结构化过滤 | [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md) |
| 服务关联角色 | 百炼访问 FC、OSS、ADB-PG、SLS 等云资源的授权说明 | [服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md) |

入口索引见 [更多](../../raw/application-api-reference/more.md)。

## 生成临时 API Key

### 使用方式

先在控制台创建永久 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`，再由**后端服务**调用 tokens 接口换取临时 Key 下发给前端。

```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 关键参数

请求参数（Query）：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `expire_in_seconds` | Number | 有效期（TTL），取值范围 [1, 1800] 秒，默认 60 秒 |

成功响应：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `token` | String | 临时 API Key，形如 `st-****` |
| `expires_at` | Number | 过期时间，UNIX 时间戳（秒） |

失败响应返回 `code`（如 `InvalidApiKey`）、`message`、`request_id`。

### 限制

- 临时 API Key **继承生成它的永久 API Key 的全部权限**，包括对特定模型或知识库的访问限制；不要把它当作降权手段。
- 无法手动删除或提前吊销，只能等待到期自动失效。因此 TTL 应尽量短。
- 各地域（北京、新加坡、弗吉尼亚、中国香港）的 API Key 与 Endpoint 不通用。

> **注意**：[生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md) 中声明"示例使用新加坡地域的 Endpoint"，但给出的 URL 与"替换为北京地域"的 URL 完全相同（均为 `dashscope.aliyuncs.com`）。实际集成时请以对应地域的官方 Endpoint 为准，不要直接照抄该示例。

## 知识库 SearchFilters

在调用知识库 Retrieve 接口时传入 `searchFilters`，对语义检索命中的文本切片做二次过滤，尤其适合结构化数据（如数据表类知识库）。

```json
{
  "indexId": "o73yjlxxxx",
  "query": "公司中姓名为张三的员工",
  "searchFilters": [{ "姓名": "张三" }]
}
```

### 语法结构

- `searchFilters` 是数组，每个元素为一个**子分组**；子分组之间为 **AND**。
- 子分组内多个字段默认 **AND**，可通过并列的 `_operator: "OR"`（也接受小写 `or`）改为 OR。
- `_operator` 只影响其所在子分组，不改变子分组之间的 AND 关系。

### 不同调用方式的能力差异

| 调用方式 | 检索地址 | 嵌套 `_conditions` |
| --- | --- | --- |
| OpenAPI Retrieve 及其 SDK | `POST https://bailian.cn-beijing.aliyuncs.com/{WorkspaceId}/index/retrieve` | 不支持，仅平铺 Map |
| RAG API | `POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve` | 支持 `_operator` + `_conditions` |
| Spring AI Alibaba DashScope SDK | `/api/v1/indices/pipeline/{pipeline_id}/retrieve` | 支持 `_operator` + `_conditions` |

OpenAPI 方式实现多字段 OR：

```json
{
  "searchFilters": [
    { "_operator": "OR", "doc_name": "长上下文Qwen-Long", "title": "返回结果" }
  ]
}
```

RAG API / Spring AI Alibaba 实现同一字段多条件 OR（等值 + 模糊混合）：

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

> **注意**：OpenAPI SDK 的 `SearchFilters` 是字符串值 Map，传入嵌套 `_conditions` 时**请求可能仍返回成功，但过滤条件被忽略**，结果未经筛选。此外平铺 Map 的字段名不可重复，无法表达同一字段的多个独立条件——需要该能力时请改用 RAG API 或 Spring AI Alibaba。

### 支持的查询类型

| 类型 | 属性 | 字段类型限制 |
| --- | --- | --- |
| 单值查询 | 直接给值 | long / double / string |
| 多值查询 | 数组 | 纯数值数组或纯字符串数组 |
| 等值查询 | `eq`、`neq` | 数值、字符串；一个字段不可配置多个值 |
| 区间查询 | `gt`、`gte`、`lt`、`lte` | 仅数值（long / double） |
| 模糊查询 | `like` | 仅 string |
| 标签（Tag）查询 | — | 仅文档搜索、音视频搜索类知识库 |

### 前置条件

- 子账号需具备 `AliyunBailianDataFullAccess` 策略并加入业务空间；子账号只能操作已加入业务空间的知识库，主账号可操作全部。
- 获取业务空间 ID、知识库 ID，安装百炼 SDK（`alibabacloud_bailian20231229`），并将 AccessKey / AccessKey Secret 配置到环境变量。
- 过滤字段必须是知识库 Schema 中实际参与检索的字段；示例中的 `department`、`document_type`、`姓名` 等需替换为真实字段名。

完整 Python / Java 示例见 [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md)。

## 服务关联角色（SLR）

首次授权开通相关功能（如函数计算节点）时，系统自动创建对应 SLR，可在 RAM 控制台角色管理页查看。

| 角色名称 | 使用方 / 访问的资源 |
| --- | --- |
| `AliyunServiceRoleForSFMAccessFC` | 工作流应用、流程编排访问 FC（`fc:ListFunctions`、`fc:InvokeFunction`） |
| `AliyunServiceRoleForSFMDataHubOSSImport` | 数据管理导入 OSS 数据（按 Bucket 标签 `bailian-datahub-access=read` 限定） |
| `AliyunServiceRoleForAccessOSS` | 安全存储空间读写 OSS（标签 `bailian-safe-workspace-oss-access=ReadAndWrite`） |
| `AliyunServiceRoleForSFMAccessADB` | 知识库、安全存储空间访问 ADB-PG（向量集合、命名空间等操作） |
| `AliyunServiceRoleForSFMAccessingMNS` | 数据管理读取 MNS 队列中的 OSS 变更消息，实现自动同步 |
| `AliyunServiceRoleForSFMTelemetry` | 用量监控与性能分析访问 OpenTelemetry 实例 |
| `AliyunServiceRoleForSFMAccessingCIP` | 百炼应用访问内容安全 |
| `AliyunServiceRoleForSFMAccessSLS` / `...AccessCMS` | 模型监控访问 SLS / CMS |
| `AliyunServiceRoleForAccessCusOss` | 平台托管操作 OSS 文件 |
| `AliyunServiceRoleForSFMConnectorAccessDTS` | 创建管理 DTS 任务，从数据源接入数据 |
| `AliyunServiceRoleForSFMFineTuning` | 模型调优、数据管理访问 CPFS 与 OSS |

### 删除前置条件

删除 SLR 会直接导致对应功能不可用，须先清理依赖：

- `...AccessFC`：删除所有已发布工作流应用与流程中的函数计算节点，并重新发布。
- `...DataHubOSSImport`：确保没有进行中的 OSS 数据导入任务。
- `AliyunServiceRoleForAccessOSS` / `...AccessADB`：先在安全存储空间中断开所有 OSS / ADB-PG 连接。

各角色的完整权限策略 JSON 见 [服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md)。

> **注意**：原文汇总表中 `AliyunServiceRoleForSFMAccessADB` 的使用方包含"创建和使用知识库"与"安全存储空间"，但下方章节的"应用场景"仅描述安全存储空间。以汇总表为准理解其用途，权限策略本身覆盖向量集合读写，知识库场景同样依赖该角色。

## 限制与注意事项汇总

1. 临时 API Key 不降权、不可撤销，仅靠短 TTL 控制风险；生成动作必须放在可信后端。
2. SearchFilters 的表达能力取决于调用通道，OpenAPI 与 RAG API 的 JSON 结构不兼容（`searchFilters` vs `search_filters`、平铺 vs 嵌套），迁移时需同步改写。
3. 过滤条件写错字段名或类型不匹配时，接口未必报错，可能静默返回未过滤结果，建议在集成测试中校验命中切片数量。
4. SLR 由系统自动创建，不建议手工修改其策略；删除前务必按上述前置条件清理资源。

## 来源文档

- [更多](../../raw/application-api-reference/more.md) · [官网](https://help.aliyun.com/zh/model-studio/more)
- [服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-service-linked-role)
- [生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md) · [官网](https://help.aliyun.com/zh/model-studio/application-obtain-temporary-authentication-token)
- [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md) · [官网](https://help.aliyun.com/zh/model-studio/how-to-use-search-filters)


