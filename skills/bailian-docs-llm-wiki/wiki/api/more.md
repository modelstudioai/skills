# more

「更多（more）」是百炼应用 API 参考下的补充能力集合，收录了三类与主流程解耦但生产环境常用的功能：用于跨云资源授权的**服务关联角色（SLR）**、用于不可信客户端调用的**临时 API Key**，以及用于知识库检索结果精筛的 **SearchFilters**。本页汇总三者的关键参数、调用方式与限制，便于开发者快速定位与集成。

## 模块组成

| 子文档 | 用途 | 典型场景 |
| --- | --- | --- |
| [服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md) | 百炼访问 FC / OSS / ADB-PG / SLS 等云资源的授权说明 | 开通函数计算节点、OSS 数据导入、安全存储空间 |
| [生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md) | 由后端签发短时效 Key | 浏览器、移动 App 直连模型服务 |
| [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md) | 对 Retrieve 语义检索结果做结构化过滤 | 数据查询类知识库、按字段精确筛选切片 |

入口索引见 [更多](../../raw/application-api-reference/more.md)。

## 一、服务关联角色（SLR）

首次在百炼中授权开通相关功能（如工作流的函数计算节点）时，系统**自动创建**对应的服务关联角色，无需手动配置。可在 RAM 控制台的角色管理页查看全部 SLR。

### 角色与用途对照

| 角色名称 | 关联功能 | 目标云服务 |
| --- | --- | --- |
| `AliyunServiceRoleForSFMAccessFC` | 工作流应用、流程编排的函数计算节点 | FC |
| `AliyunServiceRoleForSFMDataHubOSSImport` | 数据管理 OSS 数据导入 | OSS |
| `AliyunServiceRoleForAccessOSS` | 安全存储空间 | OSS |
| `AliyunServiceRoleForSFMAccessADB` | 知识库、安全存储空间 | ADB-PG |
| `AliyunServiceRoleForSFMAccessingMNS` | 数据管理（OSS 变更消息同步） | MNS |
| `AliyunServiceRoleForSFMTelemetry` | 用量监控与性能分析 | OpenTelemetry |
| `AliyunServiceRoleForSFMAccessingCIP` | 百炼应用内容审核 | 内容安全 |
| `AliyunServiceRoleForSFMAccessSLS` / `...AccessCMS` | 模型监控 | SLS / CMS |
| `AliyunServiceRoleForAccessCusOss` | 平台托管 OSS 文件操作 | OSS |
| `AliyunServiceRoleForSFMConnectorAccessDTS` | 数据源接入（创建/管理 DTS 任务） | DTS |
| `AliyunServiceRoleForSFMFineTuning` | 模型调优、数据管理 | CPFS、OSS |

### 权限设计要点

- **最小动作集**：如 FC 角色仅授予 `fc:ListFunctions`、`fc:InvokeFunction`。
- **Bucket Tag 条件约束**：OSS 类角色通过标签限定可访问范围，而非全量放开。
  - 数据导入：`oss:BucketTag/bailian-datahub-access = read`（只读动作）。
  - 安全存储空间：`oss:BucketTag/bailian-safe-workspace-oss-access = ReadAndWrite`（含 `PutObject`、`DeleteObject` 等写动作）。
  - 未打标签的 Bucket 不会被百炼访问，排查「导入看不到 Bucket」时优先检查标签。
- **自删除权限**：策略中包含带 `ram:ServiceName` 条件的 `ram:DeleteServiceLinkedRole`，服务名如 `datahub.sfm.aliyuncs.com`、`ossaccess.sfm.aliyuncs.com`、`adb-access.sfm.aliyuncs.com`。

### 删除前置条件

删除 SLR 会直接导致对应功能不可用，须先清理依赖：

| 角色 | 删除前必须完成 |
| --- | --- |
| `...SFMAccessFC` | 删除所有已发布工作流/流程中的函数计算节点，并**重新发布**应用或流程 |
| `...SFMDataHubOSSImport` | 确保无进行中的 OSS 数据导入任务 |
| `...AccessOSS` / `...SFMAccessADB` | 在安全存储空间中断开所有 OSS / ADB-PG 连接 |

> **注意**：[服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md) 的汇总表中，`AliyunServiceRoleForSFMAccessADB` 标注为「创建和使用知识库 + 安全存储空间」共用，但下方详情章节的「应用场景」与删除警告仅描述安全存储空间。若业务使用了 ADB-PG 向量库，删除该角色同样会影响知识库检索，请以汇总表为准并谨慎操作。此外，表中引用的「流程编排」指向 `what-is-process-orchestration-old`（旧版文档），新项目建议使用工作流应用。

## 二、生成临时 API Key

在浏览器、移动 App 等不可信环境中，应由后端持永久 API Key 换取临时 Key 下发给客户端，避免永久 Key 泄露。

### 前提条件

在对应地域的密钥管理页创建永久 API Key，并配置到环境变量 `DASHSCOPE_API_KEY`。**各地域的 API Key 不通用**。

### 请求

```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
-H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `Authorization` | Header | `Bearer <永久 API Key>` |
| `expire_in_seconds` | Query | TTL，取值范围 `[1, 1800]` 秒，默认 **60 秒** |

### 响应

```json
{
  "token": "st-****",
  "expires_at": 1744080369
}
```

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `token` | String | 临时 API Key，前缀 `st-` |
| `expires_at` | Number | 过期时间，UNIX 时间戳（秒） |

失败时返回 `code` / `message` / `request_id`，例如 `InvalidApiKey: Invalid API-key provided.`。

### 限制

- 临时 Key **继承签发它的全部权限**，包括对特定模型或知识库的访问限制；不要用过宽权限的永久 Key 签发。
- **无法手动删除或提前吊销**，只能等待到期自动失效。因此客户端场景建议签发短 TTL（如 60~300 秒），并在后端做签发频率与身份校验。

> **注意**：[生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md) 中「以下示例使用新加坡地域的 Endpoint」的说明与示例 URL 存在矛盾——示例与「替换为北京地域」给出的地址均为 `https://dashscope.aliyuncs.com/api/v1/tokens`（北京）。实际集成时请按目标地域选择正确的 DashScope Endpoint，并使用该地域创建的 API Key。

## 三、知识库 SearchFilters

在调用知识库 Retrieve 接口时传入 `searchFilters`，可对语义检索命中的切片做**结构化二次过滤**，剔除与 Query 无关的干扰结果，尤其适合数据查询类（结构化）知识库。

### 基本语法

```json
{
  "indexId": "o73yjlxxxx",
  "query": "公司中姓名为张三的员工",
  "searchFilters": [
    { "姓名": "张三", "性别": "男" },
    { "岗位": "技术员" }
  ]
}
```

- 数组中的**子分组之间为 AND**。
- 同一子分组内多个字段**默认 AND**，可通过并列的 `_operator: "OR"`（也接受小写 `or`）改为 OR。
- `_operator` 只影响其所在子分组，不改变子分组之间的 AND 关系。

### 调用方式差异（重要）

| 调用方式 | 检索地址 | 嵌套 `_conditions` / 同字段多条件 OR |
| --- | --- | --- |
| OpenAPI Retrieve 及其 SDK | `POST https://bailian.cn-beijing.aliyuncs.com/{WorkspaceId}/index/retrieve` | **不支持**，仅平铺 Map |
| RAG API | `POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve` | 支持 `_operator` + `_conditions` |
| Spring AI Alibaba DashScope SDK | `/api/v1/indices/pipeline/{pipeline_id}/retrieve` | 支持 `_operator` + `_conditions` |

**OpenAPI 多字段 OR：**

```json
{
  "searchFilters": [
    { "_operator": "OR", "doc_name": "长上下文Qwen-Long", "title": "返回结果" }
  ]
}
```

**RAG API / SAA 同字段多条件 OR：**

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

Spring AI Alibaba（1.1.2.3）在 `DashScopeDocumentRetrieverOptions` 中通过 `searchFilters(List<Map<String, Object>>)` 传入等价结构；SAA 应用也可用 `RestClient` / `WebClient` 直连 RAG API，绕过 SDK 的 Pipeline 检索路径。

> **注意**：OpenAPI SDK 的 `SearchFilters` 是**字符串值 Map**。传入嵌套 `_conditions` 时请求**可能仍返回成功响应，但过滤条件不会生效**，结果未经筛选——这是静默失败，务必在集成测试中校验返回切片。同时平铺 Map 的字段名不可重复，无法表达同一字段的多个独立条件；此类需求请改用 RAG API 或 SAA SDK。

### 支持的查询类型

| 类型 | 属性/写法 | 字段类型限制 |
| --- | --- | --- |
| 单值查询 | `{"姓名": "张三"}` | long / double / string |
| 多值查询 | 数组值 | 纯数值数组或纯字符串数组，不可混合 |
| 等值查询 | `eq`、`neq` | 数值、字符串；一个字段不可配置多个值（不区分大小写） |
| 区间查询 | `gt`、`gte`、`lt`、`lte` | **仅**数值（long / double） |
| 模糊查询 | `like`（如 `%Research%`） | **仅** string |
| 标签（Tag）查询 | — | **仅**文档搜索、音视频搜索类知识库 |

### 前置准备

1. 子账号需授予 `AliyunBailianDataFullAccess` 策略并加入业务空间（主账号无需授权，可操作所有业务空间）；子账号只能操作已加入空间的知识库。
2. 获取业务空间 ID（WorkspaceId）与知识库 ID（IndexId）。
3. 安装百炼 SDK，并将 `ALIBABA_CLOUD_ACCESS_KEY_ID` / `ALIBABA_CLOUD_ACCESS_KEY_SECRET` 配置到环境变量（生产建议改用 STS）。
4. 知识库侧：参与过滤的字段必须在**索引设置中开启「参与检索」**，字段名需与实际 Schema 一致（如示例中的 `姓名`/`性别`/`岗位` 为 string，`年龄` 为 double）。

### Python 调用片段

```python
retrieve_request = bailian_20231229_models.RetrieveRequest()
retrieve_request.query = '公司中叫张三的员工'
retrieve_request.index_id = '<知识库ID>'
retrieve_request.search_filters = [{"姓名": "张三"}]
resp = client.retrieve('<业务空间ID>', retrieve_request)
```

完整的多值、范围、模糊、Tag 及子分组示例见 [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md)。

## 通用限制与注意事项

- **地域一致性**：临时 API Key 按地域隔离；知识库 OpenAPI 与 RAG API 示例地址均为 `cn-beijing`，跨地域部署需替换 Endpoint 与 WorkspaceId。
- **鉴权体系不同**：临时 API Key 走 DashScope `Authorization: Bearer`；知识库 OpenAPI 走阿里云 AK/SK 签名，两者不可混用。
- **SLR 不可随意删除**：删除后相关功能立即失效，且部分场景需重新发布应用才能恢复。
- **静默失败风险**：SearchFilters 字段名拼写错误、字段未开启检索、或在 OpenAPI 中传入嵌套结构，都可能返回「看似正常」的未过滤结果，建议以命中切片数量与内容做断言校验。
- 示例代码仅供参考，请勿直接用于生产环境；异常处理与密钥管理需按工程规范加固。

## 来源文档

- [更多](../../raw/application-api-reference/more.md) · [官网](https://help.aliyun.com/zh/model-studio/more)
- [服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-service-linked-role)
- [生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md) · [官网](https://help.aliyun.com/zh/model-studio/application-obtain-temporary-authentication-token)
- [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md) · [官网](https://help.aliyun.com/zh/model-studio/how-to-use-search-filters)


