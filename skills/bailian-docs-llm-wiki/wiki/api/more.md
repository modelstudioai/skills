# more

本页汇总百炼平台应用 API 参考中的辅助功能，包括服务关联角色（SLR）管理、临时 API Key 生成以及知识库检索过滤（SearchFilters）。这些功能为应用开发提供权限管理、安全鉴权和精细化检索能力。

## 服务关联角色

百炼通过服务关联角色获取对其他云服务的访问权限。首次授权开通相关功能时，系统自动创建对应角色。详见 [服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md)。

### 角色列表

| 角色名称 | 用途 |
|---|---|
| `AliyunServiceRoleForSFMAccessFC` | 工作流应用 / 流程编排访问 FC 资源 |
| `AliyunServiceRoleForSFMDataHubOSSImport` | 数据管理导入 OSS 数据 |
| `AliyunServiceRoleForAccessOSS` | 安全存储空间读写 OSS |
| `AliyunServiceRoleForSFMAccessADB` | 知识库 / 安全存储空间访问 ADB-PG |
| `AliyunServiceRoleForSFMAccessingMNS` | 数据管理监听 MNS 队列中的 OSS 变更消息 |
| `AliyunServiceRoleForSFMTelemetry` | 用量监控与性能分析访问 OpenTelemetry |
| `AliyunServiceRoleForSFMAccessingCIP` | 应用访问内容安全服务 |
| `AliyunServiceRoleForSFMAccessSLS` | 模型监控访问 SLS |
| `AliyunServiceRoleForSFMAccessCMS` | 模型监控访问 CMS |
| `AliyunServiceRoleForAccessCusOss` | 平台托管操作 OSS 文件 |
| `AliyunServiceRoleForSFMConnectorAccessDTS` | 通过 DTS 接入外部数据源 |
| `AliyunServiceRoleForSFMFineTuning` | 模型调优 / 数据管理访问 CPFS 和 OSS |

### 删除注意事项

- 删除角色前必须先清理依赖该角色的资源（如删除函数计算节点并重新发布应用、断开 OSS/ADB-PG 连接等）。
- 可在 [RAM 控制台](https://ram.console.aliyun.com/) 角色管理页面查看和管理所有服务关联角色。

## 生成临时 API Key

在浏览器、移动 App 等不可信环境中调用模型服务时，应通过后端生成临时 API Key，避免永久 Key 泄露。详见 [生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md)。

### 关键参数

| 参数 | 说明 |
|---|---|
| `expire_in_seconds` | 有效期（秒），范围 `[1, 1800]`，默认 60 秒 |

### 请求方式

```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 响应

```json
{
  "token": "st-****",
  "expires_at": 1744080369
}
```

- `token`：临时 API Key，以 `st-` 开头。
- `expires_at`：过期时间，UNIX 时间戳（秒）。

### 限制

- 临时 Key **继承**生成它的永久 Key 的全部权限（含模型/知识库访问限制）。
- 无法手动提前删除，到期自动失效。
- 各地域的 API Key 不同，需使用对应地域的 Endpoint。

> **注意**：原文档中北京和新加坡地域使用了相同的 URL `https://dashscope.aliyuncs.com/api/v1/tokens`，实际使用时请确认各地域 Endpoint 是否有差异，以官方最新文档为准。

## 知识库 SearchFilters

通过 Retrieve 接口的 `searchFilters` 参数对语义检索结果进行结构化过滤，排除无关信息，尤其适合结构化数据场景。详见 [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md)。

### 语法结构

```json
{
  "searchFilters": [
    { "姓名": "张三", "性别": "男" },
    { "岗位": "技术员" }
  ]
}
```

- **子分组之间**：AND 关系。
- **同一子分组内多字段**：默认 AND，可通过 `_operator: "OR"` 切换为 OR。

### 支持的查询类型

| 查询类型 | 支持字段类型 | 说明 |
|---|---|---|
| 单值查询 | long / double / string | `{"姓名": "张三"}` |
| 多值查询 | 纯数值或纯字符串数组 | 匹配数组中任一值 |
| 等值查询 | long / double / string | `eq`、`neq` |
| 区间查询 | long / double | `gt`、`gte`、`lt`、`lte` |
| 模糊查询 | string | `like`，如 `{"department": {"like": "%Research%"}}` |
| 标签查询 | — | 仅文档搜索、音视频搜索类知识库 |

### 不同调用方式的差异

| 调用方式 | 嵌套 `_conditions` | 同字段多条件 OR |
|---|---|---|
| OpenAPI Retrieve SDK | ❌ 不支持，仅平铺 Map | ❌ |
| RAG API | ✅ 支持 `_operator` + `_conditions` | ✅ |
| Spring AI Alibaba DashScope SDK | ✅ 支持 | ✅ |

> **注意**：OpenAPI SDK 传入嵌套 `_conditions` 时请求可能返回成功，但**不会按嵌套条件过滤**，结果未经预期筛选。需要复杂过滤逻辑时请使用 RAG API 或 Spring AI Alibaba SDK。

### RAG API 示例（同字段多条件 OR）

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

### 前置条件

1. 子账号需获取 `AliyunBailianDataFullAccess` 策略并加入业务空间。
2. 获取业务空间 ID。
3. 安装阿里云百炼 SDK 并配置 AccessKey 环境变量。

## 来源文档

- [更多](../../raw/application-api-reference/more.md) · [官网](https://help.aliyun.com/zh/model-studio/more)
- [服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-service-linked-role)
- [生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md) · [官网](https://help.aliyun.com/zh/model-studio/application-obtain-temporary-authentication-token)
- [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md) · [官网](https://help.aliyun.com/zh/model-studio/how-to-use-search-filters)



