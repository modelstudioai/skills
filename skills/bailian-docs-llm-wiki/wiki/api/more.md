# more

本页汇总百炼应用 API 参考中「更多」分类下的辅助能力，包括服务关联角色（SLR）的权限说明、临时 API Key 的生成方式，以及知识库检索过滤条件 SearchFilters 的语法。这些内容不属于某个具体模型或应用接口，但在鉴权、云资源授权和 RAG 检索精度控制中经常用到。入口索引见 [更多](../../raw/application-api-reference/more.md)。

## 包含的能力

| 能力 | 用途 | 文档 |
| --- | --- | --- |
| 服务关联角色 | 百炼访问 FC / OSS / ADB-PG / MNS / SLS / CMS / DTS / CPFS 等云资源的授权机制 | [服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md) |
| 生成临时 API Key | 在浏览器、移动 App 等不可信环境中替代永久 API Key | [生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md) |
| 知识库 SearchFilters | 对 Retrieve 语义检索结果做结构化过滤 | [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md) |

## 服务关联角色（SLR）

首次在百炼中开通相关功能（如工作流的函数计算节点）时，系统自动创建对应的 SLR，无需手动配置策略。可在 RAM 控制台的角色管理页面查看全部角色。

常用角色与对应功能：

| 角色名称 | 关联功能 | 目标云服务 |
| --- | --- | --- |
| `AliyunServiceRoleForSFMAccessFC` | 工作流应用、流程编排的函数计算节点 | FC |
| `AliyunServiceRoleForSFMDataHubOSSImport` | 数据管理的 OSS 数据导入 | OSS（只读） |
| `AliyunServiceRoleForAccessOSS` | 安全存储空间 | OSS（读写） |
| `AliyunServiceRoleForSFMAccessADB` | 知识库、安全存储空间 | ADB-PG |
| `AliyunServiceRoleForSFMAccessingMNS` | 数据管理监听 OSS 变更消息 | MNS |
| `AliyunServiceRoleForSFMTelemetry` | 用量监控与性能分析 | OpenTelemetry |
| `AliyunServiceRoleForSFMAccessingCIP` | 应用内容审核 | 内容安全 |
| `AliyunServiceRoleForSFMAccessSLS` / `...CMS` | 模型监控 | SLS / CMS |
| `AliyunServiceRoleForAccessCusOss` | 平台托管操作 OSS 文件 | OSS |
| `AliyunServiceRoleForSFMConnectorAccessDTS` | 数据源接入 | DTS |
| `AliyunServiceRoleForSFMFineTuning` | 模型调优、数据管理 | CPFS、OSS |

权限范围要点：

- FC 角色仅含 `fc:ListFunctions`、`fc:InvokeFunction`。
- OSS 类角色通过 Bucket Tag 限定作用范围：数据导入要求 `bailian-datahub-access=read`；安全存储空间要求 `bailian-safe-workspace-oss-access=ReadAndWrite`。未打标签的 Bucket 不会被访问。
- ADB-PG 角色覆盖实例查询、Namespace/Collection 管理及向量数据的增删改查。

删除注意事项：删除 SLR 会导致对应功能不可用，且必须先清理依赖：

- FC：先删除所有已发布工作流/流程中的函数计算节点并重新发布。
- OSS 导入：确保没有进行中的导入任务。
- 安全存储空间：先在控制台断开全部 OSS / ADB-PG 连接。

> **注意**：[服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md) 的汇总表中写明 `AliyunServiceRoleForSFMAccessADB` 同时服务于「创建和使用知识库」与「安全存储空间」，但该角色的应用场景与删除章节只提到安全存储空间。若你使用 ADB-PG 作为知识库向量存储，删除该角色同样会影响知识库检索，请以汇总表为准。此外原文中 MNS 角色的策略 JSON 被截断，完整策略请在 RAM 控制台查看。

## 生成临时 API Key

用于前端/移动端直连模型服务的场景：由可信后端持有永久 API Key，签发短期 token 下发给客户端。

前提：在对应地域的密钥管理页面创建永久 API Key，并配置到环境变量 `DASHSCOPE_API_KEY`。各地域的 API Key 不通用。

请求：

```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

关键参数：

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `expire_in_seconds` | Query | TTL，取值 `[1, 1800]` 秒，默认 60 秒 |
| `Authorization` | Header | `Bearer <永久 API Key>` |

响应字段：`token`（形如 `st-****`）、`expires_at`（UNIX 秒级时间戳）。失败时返回 `code`、`message`、`request_id`，例如 `InvalidApiKey`。

限制：

- 临时 Key 继承签发它的全部权限，包括模型和知识库的访问限制，因此签发前应使用最小权限的永久 Key。
- 无法手动吊销或删除，只能等待到期自动失效；对泄露风险敏感的场景应把 TTL 设得尽量短。

> **注意**：[生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md) 中示例声明使用新加坡 Endpoint，但给出的 URL 与「北京地域替换地址」完全相同（均为 `dashscope.aliyuncs.com`）。实际调用时请按目标地域选择正确的 Endpoint，不要直接照抄示例域名。

## 知识库 SearchFilters

在调用知识库 Retrieve 接口时传入 `searchFilters`，对语义检索召回的切片做二次结构化过滤，适合数据查询类（结构化表）知识库。

### 语法结构

- `searchFilters` 是数组，每个元素为一个子分组，**子分组之间为 AND**。
- 子分组内多个字段默认 AND，可通过 `_operator: "OR"`（也接受小写 `or`）改为 OR。`_operator` 只影响其所在子分组。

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

上例语义为：`(doc_name=长上下文Qwen-Long OR title=返回结果) AND doc_name=长上下文Qwen-Long`。

### 不同调用方式的能力差异

| 调用方式 | 检索地址 | 嵌套 `_conditions` |
| --- | --- | --- |
| OpenAPI Retrieve 及 SDK | `POST https://bailian.cn-beijing.aliyuncs.com/{WorkspaceId}/index/retrieve` | 不支持，仅平铺 Map |
| RAG API | `POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve` | 支持 `_operator` + `_conditions` |
| Spring AI Alibaba DashScope SDK | `/api/v1/indices/pipeline/{pipeline_id}/retrieve` | 支持 `_operator` + `_conditions` |

OpenAPI SDK 的 `SearchFilters` 为字符串值 Map，字段名不可重复，因此无法表达同一字段的多个独立条件。需要「同字段多条件 OR」时改用 RAG API 或 SAA SDK：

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

Spring AI Alibaba（1.1.2.3）中通过 `DashScopeDocumentRetrieverOptions.searchFilters(...)` 传入等价结构；SAA 应用也可用 `RestClient`/`WebClient` 直连 RAG API 地址。

> **注意**：向 OpenAPI Retrieve 传入嵌套 `_conditions` 时，请求可能仍返回成功响应，但过滤条件不会生效，结果未经预期筛选。排查「过滤没起作用」时应先确认调用方式是否支持嵌套结构。

### 支持的查询类型

| 类型 | 写法 | 字段类型限制 |
| --- | --- | --- |
| 单值 | `{"姓名": "张三"}` | long / double / string |
| 多值 | 值为纯数值或纯字符串数组 | 数组元素类型需一致 |
| 等值 | `eq`、`neq` | 数值、字符串；单字段不可配多值（不区分大小写） |
| 区间 | `gt`、`gte`、`lt`、`lte` | 仅数值（long / double） |
| 模糊 | `like`，如 `"%Research%"` | 仅 string |
| 标签（Tag） | 见原文示例 | 仅文档搜索、音视频搜索类知识库 |

### 前置条件

- 子账号需具备 `AliyunBailianDataFullAccess` 策略并加入业务空间；子账号只能操作已加入空间的知识库，主账号可操作全部空间。
- 获取业务空间 ID、安装百炼 SDK（`bailian20231229`），并将 AccessKey ID / Secret 配置到环境变量。
- 参与过滤的字段必须在知识库索引设置中开启检索。示例知识库为「数据查询」类型，字段：姓名、性别、岗位（string）、年龄（double）。

Python 调用骨架（详见 [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md) 的完整示例）：

```python
retrieve_request = bailian_20231229_models.RetrieveRequest()
retrieve_request.query = '公司中叫张三的员工'
retrieve_request.index_id = '<知识库ID>'
retrieve_request.search_filters = [{"姓名": "张三"}, {"性别": "女"}]
resp = client.retrieve('<业务空间ID>', retrieve_request)
```

> **注意**：上述示例中两个子分组分别限定「姓名=张三」和「性别=女」，由于子分组间为 AND，在示例员工数据下不会命中任何切片。实际使用时请按需调整字段值或改用 `_operator: "OR"`。

## 来源文档

- [更多](../../raw/application-api-reference/more.md) · [官网](https://help.aliyun.com/zh/model-studio/more)
- [服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-service-linked-role)
- [生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md) · [官网](https://help.aliyun.com/zh/model-studio/application-obtain-temporary-authentication-token)
- [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md) · [官网](https://help.aliyun.com/zh/model-studio/how-to-use-search-filters)


