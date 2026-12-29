---
source_url: https://help.aliyun.com/zh/model-studio/session-get
---

# 获取 Session

返回会话元数据、嵌入的智能体快照与资源列表。事件历史与消息内容通过事件 API 获取。

<a id="前提"></a>

<a id="h-sg-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-sg-endpoint"></a>

## 接口

GET`/sessions/{session_id}`

<a id="路径参数"></a>

<a id="h-sg-path"></a>

## 路径参数

`session_id`string必填

Session ID，格式 `sesn_<ULID>`

<a id="响应字段"></a>

<a id="h-sg-dto"></a>

## 响应字段

响应为 Session 对象。字段如下：

`id`string

会话 ID，格式 `sesn_<ULID>`

`type`string

固定为 `session`

`status`string

会话状态：`idle` / `running` / `terminated`

`stop_reason`object / null

会话回到 `idle` 的原因，判别联合。`null`（`running`，或 `idle` 刚创建尚未产生结束原因）/ `{"type":"end_turn"}`（模型主动结束）/ `{"type":"retries_exhausted"}`（重试耗尽）/ `{"type":"requires_action",...}`（等待客户端响应）。等待工具审批时包含 `pending_batch_id` 与 `pending_call_ids`；等待自定义工具结果回填时包含 `pending_function_call_ids`，两者可以同时出现。仅在 `status=idle` 时用于判断交互状态；`running` 时为 `null`；`terminated` 是终态，客户端不应依赖其 `stop_reason`

`type`string

`end_turn` / `requires_action` / `retries_exhausted`

`pending_batch_id`string

待处理的工具审批批次 ID；仅等待工具审批时出现

`pending_call_ids`array<string>

待裁决的工具调用 ID 列表；仅等待工具审批时出现

`pending_function_call_ids`array<string>

待回填的自定义工具调用 ID 列表；仅等待自定义工具结果时出现。每个 ID 对应一条 `function_call`

`agent`object

智能体配置完整快照，含 `id` / `version` / `name` / `model` / `system` / `tools` 等；会话级覆盖（若已设置）已并入快照

`id`string

Agent ID，格式 `agent_xxx`

`version`integer

要锁定的版本号；不传使用最新版本

`multiagent.advisor`object

当前 Session 生效的 Advisor 快照，仅返回 `type` 与 `model`；未配置或已降级关闭时不返回或为 `null`

`capabilities.advisor`object

Advisor 冻结状态，包含 `configured`（是否配置有效 Advisor）、`enabled`（是否启用）与 `reason`（未启用或降级原因，正常为 `null`，声明不可用时为 `invalid_declared`）

`environment_id`string

绑定的运行环境 ID

`sandbox`object

沙箱快照持久化配置与当前快照状态；未配置时省略

`enable_snapshot`boolean

当前 Session 是否开启快照持久化

`snapshot_persistent_seconds`integer

单份快照配置的保留时间，单位秒；未配置时不返回

`is_persisting`boolean

当前 Session 是否正在保留可用快照；尚未取得统计时可能不返回

`predict_release_time`string / null

当前快照预计释放时间，ISO 8601 UTC；没有当前快照时为 `null`

`usage`object

会话 token 用量统计，包含 `input_tokens`、`output_tokens`、`cache_read_input_tokens` 与 `cache_creation_input_tokens`。启用 Advisor 时，Advisor 咨询产生的 Token 计入同一组总用量字段，不新增独立的顶层字段，也不修改 `stats.active_seconds`

`usage.sandbox`object

沙箱快照时长统计。创建响应中可能省略；已开启快照但尚未生成快照时，内部时长字段为 `null`。

`session_total_persisted_hours`integer / null

历史快照累计保留小时数；尚无统计时为 `null`

`latest_snapshot_persisted_hours`integer / null

当前最新快照已保留小时数；没有当前快照时为 `null`

`title`string

会话标题

`metadata`object

业务自定义键值

`resources`array of object

挂载的资源列表。按 `type` 区分文件、记忆库和 Git 仓库；Git 仓库不返回 `authorization_token`。

-   `id`：资源 ID，格式 `sesrsc_<ULID>`
-   `type`：`file` / `memory_store` / `git_repository`
-   `file_id`：文件资源返回内部副本 ID；记忆库资源为 `null`
-   `memory_store_id` / `name` / `access` / `instructions`：记忆库资源的元数据与挂载配置
-   `url`：Git 仓库的 HTTPS 地址，不含凭据
-   `mount_path`：挂载路径。文件带 `/mnt/session/uploads` 前缀；Git 仓库为实际检出路径，例如 `/workspace/project`
-   `checkout`：Git 仓库创建时指定的检出目标，包含 `type` 与 `name`（分支）或 `sha`（提交）；省略时为 `null`
-   `created_at` / `updated_at`：资源创建与最近更新时间，ISO 8601

`archived_at`string / null

归档时间，未归档时为 `null`

`created_at`string

创建时间，ISO 8601

`updated_at`string

最近更新时间，ISO 8601

`environment_variables`object

会话运行时注入的环境变量，字符串键值对，沙箱代码中可直接按名读取

`vault_ids`array of string

绑定的 Vault ID 列表

`mcp_configs`array of object

会话级 MCP 请求头，每项含 `mcp_server_name` 与 `headers`；未配置时为空数组

`provider`string

`default` 或 `agentstudio_memory`

`entity_id`string

百炼记忆的挂载绑定实体 ID

`project_ids`array<string>

百炼记忆项目 ID；省略或为空时使用默认规则

`profile_schema`string

用户画像模板 ID

`memory_store_id`string

记忆库 ID

`access`string

记忆库访问权限

`instructions`string

记忆使用说明

<a id="请求示例"></a>

<a id="h-sg-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/sessions/sesn_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
session = client.sessions.retrieve("sesn_xxx")
print(session.id, session.status, session.title)
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
Session session = client.sessions().retrieve("sesn_xxx");
System.out.println(session.getId() + " " + session.getStatus() + " " + session.getTitle());
```

<a id="响应示例"></a>

<a id="h-sg-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "sesn_xxx",
  "type": "session",
  "status": "idle",
  "stop_reason": {
    "type": "requires_action",
    "pending_batch_id": "response_xxx:9f2c...",
    "pending_call_ids": [
      "call_xxx"
    ]
  },
  "agent": {
    "id": "agent_xxx",
    "type": "agent",
    "version": 1,
    "name": "data-analyst",
    "description": null,
    "model": {"id": "qwen3.7-max"},
    "system": "你是数据分析专家，使用 pandas 处理 CSV 文件。",
    "tools": [],
    "multiagent": {
      "type": "coordinator",
      "agents": [],
      "advisor": {
        "type": "enabled",
        "model": "qwen3.8-max"
      }
    }
  },
  "capabilities": {
    "advisor": {
      "configured": true,
      "enabled": true,
      "reason": null
    }
  },
  "environment_id": "env_xxx",
  "title": "Q3 销售数据分析",
  "resources": [
    {
      "id": "sesrsc_zzz",
      "type": "git_repository",
      "url": "https://gitlab.com/group/project",
      "mount_path": "/workspace/project",
      "checkout": {"type": "branch", "name": "main"},
      "created_at": "2026-11-28T02:00:55Z",
      "updated_at": "2026-11-28T02:00:55Z"
    }
  ],
  "metadata": {"biz_ticket_id": "1234"},
  "archived_at": null,
  "created_at": "2026-05-28T08:23:11Z",
  "updated_at": "2026-05-28T08:23:25Z",
  "request_id": "xxx",
  "environment_variables": {"API_BASE_URL": "https://api.example.com", "LOG_LEVEL": "info"},
  "vault_ids": ["vlt_xxx"],
  "mcp_configs": [{"mcp_server_name": "crm", "headers": {"X-Tenant-Id": "tenant-demo"}}]
}
```

<a id="沙箱快照响应示例"></a>

### 沙箱快照响应示例

当前存在可用快照时：

<a id="code-block-2"></a>

```json
{
  "sandbox": {
    "enable_snapshot": true,
    "snapshot_persistent_seconds": 172800,
    "is_persisting": true,
    "predict_release_time": "2026-11-17T06:09:50Z"
  },
  "usage": {
    "sandbox": {
      "session_total_persisted_hours": 3,
      "latest_snapshot_persisted_hours": 1
    }
  }
}
```

已开启快照但尚未生成快照时：

<a id="code-block-3"></a>

```json
{
  "sandbox": {
    "enable_snapshot": true,
    "snapshot_persistent_seconds": 172800,
    "is_persisting": false,
    "predict_release_time": null
  },
  "usage": {
    "sandbox": {
      "session_total_persisted_hours": null,
      "latest_snapshot_persisted_hours": null
    }
  }
}
```
