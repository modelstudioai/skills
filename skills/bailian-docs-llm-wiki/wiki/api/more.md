# more

「更多」是百炼应用 API 参考下的补充能力集合，收录了三类不属于具体业务接口的通用内容：平台访问其他云资源所需的服务关联角色（SLR）、面向不可信客户端的临时 API Key 生成接口，以及知识库检索的结果过滤语法 SearchFilters。本页汇总这三部分的关键参数、调用方式与限制，便于开发者快速定位。原始目录见 [更多](../../raw/application-api-reference/more.md)。

## 包含的能力

| 能力 | 用途 | 典型场景 |
| --- | --- | --- |
| 服务关联角色（SLR） | 授权百炼访问 FC、OSS、ADB-PG、MNS、SLS、CMS、DTS、CPFS、内容安全等云资源 | 首次开通函数计算节点、OSS 数据导入、安全存储空间等功能时自动创建 |
| 生成临时 API Key | 由后端签发短期凭证，避免永久 API Key 泄露 | 浏览器、移动 App 直连模型服务 |
| 知识库 SearchFilters | 对 Retrieve 语义检索结果做结构化过滤 | 数据查询类知识库、需要精确字段约束的 RAG 检索 |

## 服务关联角色

首次在百炼中授权开通相关功能时，系统会**自动创建**对应的服务关联角色，无需手动配置。可在 RAM 控制台的角色管理页面查看全部 SLR。常用角色如下（完整列表与权限策略 JSON 见 [服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md)）：

| 角色名称 | 关联功能 | 目标云服务 |
| --- | --- | --- |
| `AliyunServiceRoleForSFMAccessFC` | 工作流应用、流程编排的函数计算节点 | FC |
| `AliyunServiceRoleForSFMDataHubOSSImport` | 数据管理 OSS 数据导入 | OSS |
| `AliyunServiceRoleForAccessOSS` | 安全存储空间 | OSS |
| `AliyunServiceRoleForSFMAccessADB` | 知识库、安全存储空间 | ADB-PG |
| `AliyunServiceRoleForSFMAccessingMNS` | 数据管理同步 OSS 变更消息 | MNS |
| `AliyunServiceRoleForSFMTelemetry` | 用量监控与性能分析 | OpenTelemetry |
| `AliyunServiceRoleForSFMAccessingCIP` | 百炼应用内容审核 | 内容安全 |
| `AliyunServiceRoleForSFMAccessSLS` / `AliyunServiceRoleForSFMAccessCMS` | 模型监控 | SLS / CMS |
| `AliyunServiceRoleForAccessCusOss` | 平台托管 OSS 文件操作 | OSS |
| `AliyunServiceRoleForSFMConnectorAccessDTS` | 数据源接入 | DTS |
| `AliyunServiceRoleForSFMFineTuning` | 模型调优、数据管理 | CPFS、OSS |

**权限收敛机制**：OSS 相关角色并非无条件放通，而是通过 Bucket 标签做条件限制。例如数据导入要求 `oss:BucketTag/bailian-datahub-access = read`，安全存储空间要求 `oss:BucketTag/bailian-safe-workspace-oss-access = ReadAndWrite`。未打标签的 Bucket 不会被访问。

**删除前置条件**（删除后对应功能立即不可用）：

- `AliyunServiceRoleForSFMAccessFC`：先删除所有已发布工作流应用/流程中的函数计算节点，并重新发布。
- `AliyunServiceRoleForSFMDataHubOSSImport`：确保没有进行中的 OSS 导入任务。
- `AliyunServiceRoleForAccessOSS` / `AliyunServiceRoleForSFMAccessADB`：先在安全存储空间中断开所有 OSS / ADB-PG 连接。

> **注意**：原文角色总表将 `AliyunServiceRoleForSFMAccessADB` 描述为「创建和使用知识库」与「安全存储空间」共用，但该角色的「应用场景」与「删除」章节仅提及安全存储空间。若知识库功能依赖该角色，删除前请一并确认知识库连接状态。

## 生成临时 API Key

### 接口与参数

```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `Authorization` | Header | `Bearer <永久 API Key>`，建议从环境变量 `DASHSCOPE_API_KEY` 读取 |
| `expire_in_seconds` | Query | 有效期（TTL），取值范围 `[1, 1800]` 秒，默认 **60 秒** |

响应字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `token` | String | 临时 API Key，形如 `st-****` |
| `expires_at` | Number | 过期时间，UNIX 时间戳（秒） |

失败时返回 `code`、`message`、`request_id`，例如 `InvalidApiKey` 表示永久 API Key 无效。

### 使用方式

1. 在对应地域的密钥管理页面创建永久 API Key，配置到后端环境变量。
2. 后端调用 `/api/v1/tokens` 签发临时 Key，下发给前端/移动端。
3. 客户端用临时 Key 调用模型服务，临近 `expires_at` 时向后端重新申领。

详细示例见 [生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md)。

> **注意**：原文声明「以下示例使用新加坡地域的 Endpoint」，但给出的 URL 与「北京地域替换地址」完全相同（均为 `https://dashscope.aliyuncs.com/api/v1/tokens`）。实际接入时请按目标地域选择正确的 Endpoint，不要直接照抄该说明；各地域的 API Key 互不通用。

### 限制

- 临时 API Key **继承签发它的全部权限**，包括对特定模型或知识库的访问限制——它不是降权凭证，仍需在后端做好权限边界控制。
- **无法手动删除或提前吊销**，只能等待到期自动失效。因此应尽量使用较短的 TTL。
- 签发接口必须由可信后端调用，永久 API Key 不得下发到客户端。

## 知识库 SearchFilters

在调用知识库 Retrieve 接口时传入 `searchFilters`，可对语义检索召回的切片做二次结构化过滤，尤其适合数据查询类知识库。

### 逻辑语义

- `searchFilters` 是数组，**子分组之间为 AND**。
- 子分组内多个字段**默认 AND**，可通过 `_operator: "OR"`（也接受小写 `or`）改为 OR。
- `_operator` 只影响其所在子分组，不改变子分组之间的 AND 关系。

```json
{
  "searchFilters": [
    { "_operator": "OR", "doc_name": "长上下文Qwen-Long", "title": "返回结果" },
    { "岗位": "技术员" }
  ]
}
```

上例语义为：（文档名为「长上下文Qwen-Long」 **或** 标题为「返回结果」）**且** 岗位为「技术员」。

### 不同调用方式的能力差异

| 调用方式 | 检索地址 | 嵌套 `_conditions` |
| --- | --- | --- |
| OpenAPI Retrieve 及其 SDK | `POST https://bailian.cn-beijing.aliyuncs.com/{WorkspaceId}/index/retrieve` | 不支持，仅平铺 Map |
| RAG API | `POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve` | 支持 `_operator` + `_conditions` |
| Spring AI Alibaba DashScope SDK | `/api/v1/indices/pipeline/{pipeline_id}/retrieve` | 支持 `_operator` + `_conditions` |

> **注意**：OpenAPI SDK 的 `SearchFilters` 为字符串值 Map。传入嵌套 `_conditions` 时**请求仍可能返回成功，但过滤条件不生效**，属于静默失败，排查困难。此外平铺 Map 中字段名不可重复，因此 OpenAPI 方式无法表达「同一字段的多个独立条件」，此类需求请改用 RAG API 或 Spring AI Alibaba。

同一字段多条件 OR（RAG API / SAA）示例：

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
| 单值查询 | `{"姓名": "张三"}` | long / double / string |
| 多值查询 | 字段值为数组 | 纯数值数组或纯字符串数组，不可混合 |
| 等值查询 | `eq`、`neq` | 数值、字符串；同一字段不可配置多个值 |
| 区间查询 | `gt`、`gte`、`lt`、`lte` | 仅数值（long / double） |
| 模糊查询 | `{"like": "%Research%"}` | 仅 string |
| 标签（Tag）查询 | — | 仅文档搜索、音视频搜索类知识库 |

### 前置条件

- 子账号需具备 `AliyunBailianDataFullAccess` 策略并加入业务空间；子账号只能操作已加入业务空间的知识库，主账号可操作全部。
- 获取业务空间 ID（WorkspaceId）与知识库 ID（IndexId）。
- 安装阿里云百炼 SDK，并将 `ALIBABA_CLOUD_ACCESS_KEY_ID` / `ALIBABA_CLOUD_ACCESS_KEY_SECRET` 配置到环境变量。
- 参与过滤的字段需在知识库索引设置中「参与检索」，字段名必须与实际 Schema 一致（示例中的 `department`、`document_type` 为自定义字段，需替换）。

完整 Python / Java 示例与各类查询用法见 [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md)。

## 通用注意事项

- **鉴权体系不同**：临时 API Key 走 DashScope 的 `Authorization: Bearer` 体系；知识库 OpenAPI Retrieve 走阿里云 AccessKey 签名体系，两者不可混用。
- **地域一致性**：API Key、Endpoint、业务空间需属于同一地域，跨地域调用会鉴权失败。
- **最小权限**：SLR 由平台自动创建并携带固定系统策略，不建议自行改写；如需收回权限，应通过删除 SLR 的方式，并先完成上文列出的前置清理动作。
- 示例代码仅供演示，生产环境请补充异常处理、凭证托管（推荐 STS）与重试逻辑。

## 来源文档

- [更多](../../raw/application-api-reference/more.md) · [官网](https://help.aliyun.com/zh/model-studio/more)
- [服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-service-linked-role)
- [生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md) · [官网](https://help.aliyun.com/zh/model-studio/application-obtain-temporary-authentication-token)
- [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md) · [官网](https://help.aliyun.com/zh/model-studio/how-to-use-search-filters)


