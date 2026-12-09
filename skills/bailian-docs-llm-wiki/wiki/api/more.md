# more

本页汇总百炼应用 API 参考中「更多」分类下的辅助能力，包括服务关联角色（SLR）授权、临时 API Key 生成以及知识库检索过滤条件 SearchFilters。这些能力不属于模型调用主链路，但在权限治理、客户端安全鉴权和 RAG 检索精度控制上是开发过程中的常见依赖项。完整目录见 [更多](../../raw/application-api-reference/more.md)。

## 包含的能力

| 能力 | 用途 | 典型使用方 |
| --- | --- | --- |
| 服务关联角色 | 百炼访问 FC、OSS、ADB-PG、MNS、SLS、CMS、内容安全等云资源的授权载体 | 平台管理员 / 运维 |
| 生成临时 API Key | 在浏览器、移动 App 等不可信环境中替代永久 API Key | 后端服务开发者 |
| 知识库 SearchFilters | 对 Retrieve 语义检索结果做结构化过滤 | RAG 应用开发者 |

## 服务关联角色（SLR）

首次开通相关功能（如工作流中的函数计算节点）时，系统会自动创建对应的服务关联角色，无需手动配置策略。可在 RAM 控制台的角色管理页面查看全部角色。详见 [服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md)。

常用角色与对应功能：

| 角色名称 | 关联功能 | 目标云服务 |
| --- | --- | --- |
| `AliyunServiceRoleForSFMAccessFC` | 工作流应用、流程编排的函数计算节点 | FC |
| `AliyunServiceRoleForSFMDataHubOSSImport` | 数据管理的 OSS 数据导入 | OSS |
| `AliyunServiceRoleForAccessOSS` | 安全存储空间 | OSS |
| `AliyunServiceRoleForSFMAccessADB` | 知识库、安全存储空间 | ADB-PG |
| `AliyunServiceRoleForSFMAccessingMNS` | 数据管理自动同步 OSS 变更 | MNS |
| `AliyunServiceRoleForSFMTelemetry` | 用量监控与性能分析 | OpenTelemetry |
| `AliyunServiceRoleForSFMAccessingCIP` | 百炼应用内容审核 | 内容安全 |
| `AliyunServiceRoleForSFMAccessSLS` / `...AccessCMS` | 模型监控 | SLS / CMS |
| `AliyunServiceRoleForAccessCusOss` | 平台托管操作 OSS 文件 | OSS |
| `AliyunServiceRoleForSFMConnectorAccessDTS` | 数据源接入任务 | DTS |
| `AliyunServiceRoleForSFMFineTuning` | 模型调优、数据管理 | CPFS / OSS |

权限范围要点：

- FC 角色仅授予 `fc:ListFunctions`、`fc:InvokeFunction`。
- OSS 类角色通过 Bucket Tag 限定作用范围：数据导入要求 `bailian-datahub-access=read`（只读），安全存储空间要求 `bailian-safe-workspace-oss-access=ReadAndWrite`（含 `PutObject`、`DeleteObject`）。未打标签的 Bucket 不会被访问。
- ADB-PG 角色覆盖实例查询、Namespace/Collection 增删改查及向量索引管理。

删除注意事项：删除 SLR 会导致对应功能不可用，删除前必须先清理依赖资源——例如先删除并重新发布所有含函数计算节点的工作流/流程、确认无进行中的 OSS 导入任务、在安全存储空间中断开全部 OSS 与 ADB-PG 连接。

> **注意**：原文角色总表将 `AliyunServiceRoleForSFMAccessADB` 描述为「知识库和安全存储空间」共用，但该角色的应用场景与删除说明章节仅提及安全存储空间。以总表为准理解其影响面：删除该角色可能同时影响知识库检索。

## 生成临时 API Key

用于避免在不可信客户端暴露永久 API Key：由后端持有永久 Key 换取短期凭证下发给前端。临时 Key **继承生成它的永久 API Key 的全部权限**，包括对特定模型或知识库的访问限制，因此不要用它来做权限降级。接口细节见 [生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md)。

前提：已在对应地域的密钥管理页面创建永久 API Key，并配置到环境变量 `DASHSCOPE_API_KEY`。

请求：

```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

关键参数：

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `expire_in_seconds` | Query | TTL，取值范围 [1, 1800] 秒，默认 60 秒 |
| `Authorization` | Header | `Bearer <永久 API Key>` |

响应字段：`token`（形如 `st-****`）、`expires_at`（UNIX 秒级时间戳）。失败时返回 `code`、`message`、`request_id`，例如 `InvalidApiKey`。

限制：

- 临时 Key 无法手动删除或提前吊销，只能等待到期自动失效。需要即时止损时应处理源永久 Key。
- 各地域的 API Key 不通用，需按业务所在地域选择 Endpoint 与 Key。

> **注意**：原文示例声明「使用新加坡地域的 Endpoint」，但给出的替换 URL 与示例 URL 同为 `https://dashscope.aliyuncs.com/...`，未体现地域差异。实际集成时请以对应地域控制台的 Endpoint 为准，不要直接照抄该段说明。

## 知识库 SearchFilters

在调用知识库 Retrieve 接口时传入 `searchFilters`，对语义检索召回的切片做结构化过滤，排除与 Query 无关的内容，尤其适合数据查询类（结构化表格）知识库。语法与完整 Python/Java 示例见 [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md)。

### 逻辑结构

- `searchFilters` 是数组，每个元素为一个子分组；**子分组之间恒为 AND**。
- 子分组内多个字段默认 AND，可通过该子分组的 `_operator: "OR"`（也接受小写 `or`）改为 OR。`_operator` 只影响其所在子分组。

```json
{
  "indexId": "o73yjlxxxx",
  "query": "公司中姓名为张三的员工",
  "searchFilters": [
    { "_operator": "OR", "doc_name": "长上下文Qwen-Long", "title": "返回结果" },
    { "性别": "男" }
  ]
}
```

### 不同调用方式的能力差异

| 调用方式 | 检索地址 | 嵌套 `_conditions` |
| --- | --- | --- |
| OpenAPI Retrieve 及其 SDK | `POST https://bailian.cn-beijing.aliyuncs.com/{WorkspaceId}/index/retrieve` | 不支持，仅平铺 Map |
| RAG API | `POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve` | 支持 `_operator` + `_conditions` |
| Spring AI Alibaba DashScope SDK | `/api/v1/indices/pipeline/{pipeline_id}/retrieve` | 支持 `_operator` + `_conditions` |

OpenAPI SDK 的 `SearchFilters` 为字符串值 Map，字段名不可重复，因此无法表达同一字段的多个独立条件；需要此类能力时改用 RAG API 或 Spring AI Alibaba（SAA 也可用 `RestClient`/`WebClient` 直连 RAG API 地址）。

同一字段多条件 OR（RAG API / SAA）：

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

### 支持的查询类型

| 类型 | 写法 | 字段类型限制 |
| --- | --- | --- |
| 单值 | `{"姓名": "张三"}` | long / double / string |
| 多值 | 字段值为数组 | 纯数值或纯字符串数组 |
| 等值 | `eq`、`neq` | 数值、字符串；单字段不可配多值 |
| 区间 | `gt`、`gte`、`lt`、`lte` | 仅数值 |
| 模糊 | `like`（如 `%Research%`） | 仅 string |
| 标签 Tag | 见原文标签查询示例 | 仅文档搜索、音视频搜索类知识库 |

### 前置条件

- 子账号需具备 `AliyunBailianDataFullAccess` 策略并加入业务空间；子账号只能操作已加入空间的知识库，主账号可操作全部空间。
- 获取业务空间 ID，安装百炼 SDK，并将 AccessKey ID / Secret 配置到环境变量。
- 知识库中被过滤的字段需在索引设置中参与检索；示例使用「数据查询」类型知识库、上传数据表，字段为姓名/性别/岗位（string）与年龄（double）。

> **注意**：向 OpenAPI Retrieve 传入嵌套 `_conditions` 时，请求可能仍返回成功响应但不生效，结果未经预期筛选且不会报错。排查召回异常时应先确认调用方式与语法是否匹配。

## 通用注意事项

- SLR 由平台自动创建，不要在 RAM 中随意修改其关联系统策略；确需删除时先清理依赖资源。
- 临时 API Key 只做「缩短暴露窗口」，不做权限隔离；权限收敛应在永久 Key 层面配置。
- SearchFilters 是对语义召回结果的**后置过滤**，不能提升召回率；若目标切片本身未被召回，过滤条件不会将其补回。

## 来源文档

- [更多](../../raw/application-api-reference/more.md) · [官网](https://help.aliyun.com/zh/model-studio/more)
- [服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-service-linked-role)
- [生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md) · [官网](https://help.aliyun.com/zh/model-studio/application-obtain-temporary-authentication-token)
- [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md) · [官网](https://help.aliyun.com/zh/model-studio/how-to-use-search-filters)


