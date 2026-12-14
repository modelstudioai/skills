# long term memory new

[长期记忆](../concepts/long-term-memory.md)（记忆库）API 提供基于对话或自定义内容的记忆抽取、检索与管理能力，支持事实记忆（observation）、技能记忆（skill）及用户画像（profile）三种核心数据类型。开发者可通过同步或异步接口写入记忆，利用语义搜索召回相关上下文，并管理画像模板以提取结构化用户属性。该服务采用业务空间专属域名部署，通过 API Key 进行鉴权，适用于构建具备持久化上下文的智能体应用。

## 支持的模型与功能

[长期记忆](../concepts/long-term-memory.md)服务主要包含**记忆管理**和**用户画像**两大模块，具体功能如下：

*   **记忆类型**：
    *   `observation`（事实记忆）：从对话中提取的关键事实信息，默认检索类型。
    *   `skill`（技能记忆）：从工具调用或特定对话中提取的技能流程，需配合 `tool_calls` 使用。
    *   `user_profile`（用户画像）：基于预定义模板提取的结构化用户属性。
*   **计费版本策略**：
    *   **Pro**：支持更高质量的记忆抽取模型，Search 接口开启 Rerank 重排序，支持 `min_score` 过滤。
    *   **Lite**：基础抽取能力，Search 接口不支持 `min_score` 参数。
    > **注意**：记忆库将于 **2026 年 8 月 20 日 10:00**（北京时间）正式商业化计费。Add 和 Search 调用均区分 Pro 和 Lite 版本，详见 [长期记忆API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md)。

## 关键参数说明

### 公共请求参数
所有接口均需携带以下 Header：
*   `Authorization`: `Bearer $DASHSCOPE_API_KEY`
*   `Content-Type`: `application/json`

Base URL 格式为 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/`，其中 `{WorkspaceId}` 需替换为真实的业务空间 ID。

### 核心接口参数
在调用添加记忆接口时，以下参数对行为有显著影响：

| 参数 | 适用接口 | 说明 |
| :--- | :--- | :--- |
| `user_id` | Add, Search, List | **必填**。子用户 ID，用于隔离不同用户的记忆数据。 |
| `messages` | Add, Search | 对话消息列表。支持多模态内容（文本+图片），但仅支持多模态能力的项目会解析图片。 |
| `custom_content` | Add | 自定义内容。传入后直接保存，不再基于 `messages` 进行抽取。不能与 `project_ids` 同时传入。 |
| `project_id` / `project_ids` | Add, Search | 项目 ID，用于二级隔离。`project_ids` 最多支持 5 个，与 `project_id` 互斥。 |
| `profile_schema` | Add | 用户画像模板 ID。传入此参数时，系统会额外尝试抽取用户画像。 |
| `extract_mode` | Add | 抽取模式。设为 `profile_only` 时仅抽取画像，此时必须同时传入 `profile_schema` 和 `messages`。 |
| `plan_version` | Search | 收费计划，可选 `pro` 或 `lite`，默认 `pro`。决定是否启用 Rerank 和分数过滤。 |
| `top_k` | Search | 最大召回数量，默认 10。 |
| `min_score` | Search | 最小分数阈值，默认 0.3。**仅在 `plan_version` 为 `pro` 时生效**。 |

详细参数定义请参考 [添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md) 和 [搜索记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/search-memory.md)。

## 使用方式

### 1. 认证与准备
获取 `DASHSCOPE_API_KEY` 和业务空间 ID (`WorkspaceId`)。建议将 API Key 配置到环境变量中，避免硬编码。
```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxx"
```
更多安全建议参见 [认证](../../raw/application-api-reference/long-term-memory-new/api-overview/authentication.md)。

### 2. 写入记忆
推荐使用**异步添加记忆** (`POST /add-async`)，以避免同步接口在复杂抽取场景下的超时风险。接口立即返回 `event_id`，后续通过 `GET /events/{event_id}` 查询结果。

**示例：异步添加对话记忆**
```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/add-async' \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
    "user_id": "user_001",
    "messages": [
      {"role": "user", "content": "每天上午11点提醒我点外卖。"},
      {"role": "assistant", "content": "没问题。"}
    ]
  }'
```

若需实时获取结果且内容简单，可使用同步接口 `POST /add`，响应中将直接返回 `memory_nodes` 列表。

### 3. 检索记忆
使用 `POST /memory_nodes/search` 进行语义检索。通常传入当前对话的 `messages` 作为查询条件。

**示例：搜索相关记忆**
```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/memory_nodes/search' \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
    "user_id": "user_001",
    "messages": [{"role": "user", "content": "明天上午十一点我有什么日程安排？"}],
    "top_k": 5,
    "plan_version": "pro"
  }'
```

### 4. 用户画像流程
1.  **创建模板**：调用 `POST /profile_schemas` 定义画像字段（如年龄、爱好）。
2.  **触发抽取**：在调用 `AddMemory` 时传入 `profile_schema` ID。
3.  **获取画像**：调用 `GET /profile_schemas/{id}/user_profile` 查询已提取的属性值。注意画像提取是异步过程，首次查询可能为空，需重试。

## 限制与注意事项

### 限流规则
阿里云账号级别的限流限制如下，超出将返回 HTTP 429 错误：
*   **全部接口总计**：不超过 3000 QPM
*   **Add 接口**：120 QPM
*   **Search 接口**：300 QPM

如需扩容，请提交工单申请。

### 数据生命周期
*   **无自动过期**：生成的记忆片段与用户画像暂无失效日期，不会自动删除。如需清理，必须显式调用 `DELETE /memory_nodes/{id}`。
*   **软删除标记**：查询单个节点时，`status` 字段可能显示为 `delete`，表示已被软删除，历史仍可查询但不可恢复。

### 常见错误处理
*   **401 Unauthorized**：检查 API Key 是否正确，以及 Key 所属的业务空间是否与请求 URL 中的 `WorkspaceId` 一致。
*   **403 Forbidden**：确认业务空间已开通记忆服务，且 RAM 子账号已获得相应权限。
*   **429 Too Many Requests**：实施指数退避重试策略（1s, 2s, 4s...）。

### 开发建议
*   **SDK 集成**：Python 开发者可使用 `agentscope-runtime` SDK，设置环境变量 `MEMORY_SERVICE_ENDPOINT` 即可简化调用。
*   **多模态支持**：虽然 `messages.content` 支持数组格式传入图片 URL，但仅当项目具备多模态能力时才会解析，否则会被忽略或报错。
*   **Skill 抽取**：若要抽取技能记忆，必须在 `messages` 中包含符合 OpenAI 格式的 `tool_calls`，或在异步添加时指定 `skill_name` 等元数据。

## 来源文档

- [长期记忆](../../raw/application-api-reference/long-term-memory-new.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-new)
- [长期记忆API 参考](../../raw/application-api-reference/long-term-memory-new/long-term-memory-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/long-term-memory-api-reference)
- [认证](../../raw/application-api-reference/long-term-memory-new/api-overview/authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/authentication)
- [错误码](../../raw/application-api-reference/long-term-memory-new/api-overview/errors.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/errors)
- [记忆管理](../../raw/application-api-reference/long-term-memory-new/fragments-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/fragments-overview)
- [添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/add-memory)
- [异步添加记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/add-memory-async.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/add-memory-async)
- [概览](../../raw/application-api-reference/long-term-memory-new/api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/api-overview)
- [列出记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/list-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/list-memory)
- [搜索记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/search-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/search-memory)
- [查询记忆节点](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-memory-node.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-memory-node)
- [导出技能记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-skill-export.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-skill-export)
- [更新记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/update-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/update-memory)
- [删除记忆](../../raw/application-api-reference/long-term-memory-new/fragments-overview/delete-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/delete-memory)
- [用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/profiles-overview)
- [创建画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/create-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/create-schema)
- [查询事件](../../raw/application-api-reference/long-term-memory-new/fragments-overview/get-event.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-event)
- [列出画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/list-schemas.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/list-schemas)
- [获取画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-schema)
- [获取用户画像](../../raw/application-api-reference/long-term-memory-new/profiles-overview/get-user-profile.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/get-user-profile)
- [更新画像模板](../../raw/application-api-reference/long-term-memory-new/profiles-overview/update-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/update-schema)


