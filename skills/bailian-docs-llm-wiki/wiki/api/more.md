# more

本页汇总百炼平台应用 API 参考中的辅助功能，包括服务关联角色（SLR）管理、临时 API Key 生成以及知识库 SearchFilters 检索过滤。这些功能分别解决跨云服务授权、客户端安全鉴权和结构化数据精准检索的需求。

## 服务关联角色（SLR）

百炼通过服务关联角色获取对 FC、OSS、ADB-PG、内容安全等云服务的访问权限。首次开通相关功能时系统自动创建对应角色，无需手动配置。详见 [服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md)。

### 角色列表

| 角色名称 | 用途 |
|---|---|
| `AliyunServiceRoleForSFMAccessFC` | 工作流/流程编排调用函数计算节点 |
| `AliyunServiceRoleForSFMDataHubOSSImport` | 数据管理 OSS 导入 |
| `AliyunServiceRoleForAccessOSS` | 安全存储空间读写 OSS |
| `AliyunServiceRoleForSFMAccessADB` | 知识库及安全存储空间访问 ADB-PG |
| `AliyunServiceRoleForSFMAccessingMNS` | 数据管理监听 OSS 变更消息 |
| `AliyunServiceRoleForSFMTelemetry` | 用量监控访问 OpenTelemetry |
| `AliyunServiceRoleForSFMAccessingCIP` | 应用调用内容安全服务 |
| `AliyunServiceRoleForSFMAccessSLS` / `CMS` | 模型监控访问 SLS / CMS |
| `AliyunServiceRoleForAccessCusOss` | 平台托管 OSS 操作 |
| `AliyunServiceRoleForSFMConnectorAccessDTS` | 通过 DTS 接入外部数据源 |
| `AliyunServiceRoleForSFMFineTuning` | 模型调优访问 CPFS/OSS |

### 删除注意事项

- 删除前必须清理依赖该角色的资源（如已发布的函数计算节点、OSS 连接、ADB-PG 连接等），否则相关功能将不可用。
- OSS 类角色通过 Bucket Tag 控制权限范围：数据导入要求 `bailian-datahub-access=read`，安全存储要求 `bailian-safe-workspace-oss-access=ReadAndWrite`。
- 可在 [RAM 控制台](https://ram.console.aliyun.com/) 查看和管理所有 SLR。

## 临时 API Key

在浏览器、移动端等不可信环境中，应通过后端服务生成临时 API Key，避免永久 Key 泄露。详见 [生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md)。

### 请求方式

```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 关键参数

| 参数 | 说明 |
|---|---|
| `expire_in_seconds` | TTL，范围 [1, 1800] 秒，默认 60 秒 |

### 响应字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `token` | String | 临时 Key，格式 `st-****` |
| `expires_at` | Number | 过期 UNIX 时间戳（秒） |

### 限制

- 临时 Key **继承**生成它的永久 Key 的全部权限（含模型/知识库访问限制）。
- 无法提前删除，到期自动失效。
- 各地域 Endpoint 和 API Key 独立，不可混用。

> **注意**：原文档中北京和新加坡地域的示例 URL 相同（均为 `dashscope.aliyuncs.com`），实际使用时请根据所在地域确认正确的 Endpoint。

## 知识库 SearchFilters

在调用 Retrieve 接口时传入 `searchFilters`，可对语义检索结果进行结构化过滤，排除无关切片。尤其适合数据查询类知识库。详见 [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md)。

### 语法结构

```json
{
  "searchFilters": [
    { "姓名": "张三", "性别": "男" },
    { "岗位": "技术员" }
  ]
}
```

- **子分组之间**：AND 关系
- **同一子分组内**：默认 AND，可通过 `_operator: "OR"` 切换为 OR

### 支持的查询类型

| 类型 | 说明 | 字段类型 |
|---|---|---|
| 单值查询 | `{"field": "value"}` | string / long / double |
| 多值查询 | `{"field": ["v1", "v2"]}` | 纯 string 或纯数值数组 |
| 等值查询 | `eq` / `neq` | string / long / double |
| 区间查询 | `gt` / `gte` / `lt` / `lte` | long / double |
| 模糊查询 | `{"field": {"like": "%keyword%"}}` | string |
| 标签查询 | 仅文档搜索/音视频搜索类知识库 | — |

### 不同调用方式的差异

| 调用方式 | 嵌套 `_conditions` | 同字段多条件 OR |
|---|---|---|
| OpenAPI Retrieve SDK | ❌ 不支持，仅平铺 Map | ❌ |
| RAG API (`maas.aliyuncs.com`) | ✅ | ✅ |
| Spring AI Alibaba DashScope SDK | ✅ | ✅ |

> **注意**：OpenAPI SDK 传入嵌套 `_conditions` 时请求可能返回成功，但不会按预期过滤。需要同一字段多条件 OR 时，请使用 RAG API 或 Spring AI Alibaba SDK。

### RAG API 嵌套示例

```json
{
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

1. 子账号需授予 `AliyunBailianDataFullAccess` 策略并加入业务空间。
2. 获取业务空间 ID 和知识库 Index ID。
3. 配置 AccessKey 环境变量（`ALIBABA_CLOUD_ACCESS_KEY_ID` / `SECRET`）。
4. 知识库字段的索引设置需开启"参与检索"。

## 来源文档

- [服务关联角色](../../raw/application-api-reference/more/bailian-service-linked-role.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-service-linked-role)
- [生成临时API Key](../../raw/application-api-reference/more/application-obtain-temporary-authentication-token.md) · [官网](https://help.aliyun.com/zh/model-studio/application-obtain-temporary-authentication-token)
- [知识库SearchFilters](../../raw/application-api-reference/more/how-to-use-search-filters.md) · [官网](https://help.aliyun.com/zh/model-studio/how-to-use-search-filters)


