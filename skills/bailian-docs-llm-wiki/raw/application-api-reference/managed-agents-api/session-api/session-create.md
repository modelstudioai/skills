---
source_url: https://help.aliyun.com/zh/model-studio/session-create
---

# 创建 Session

创建一个会话实例：绑定智能体与运行环境。会话创建时拍摄智能体当时最新版本的完整快照，支持会话级智能体配置覆盖与 MCP 请求头。

<a id="前提"></a>

<a id="h-sc-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。创建会话前需先有智能体和运行环境，分别详见[Agent](../agent-api.md)与[Environment](../environment-api.md)。挂载百炼记忆库时，需已开通百炼记忆服务。

<a id="接口"></a>

<a id="h-sc-endpoint"></a>

## 接口

POST`/sessions`

<a id="请求体"></a>

<a id="h-sc-req"></a>

## 请求体

`agent`object必填

绑定的智能体引用对象，只传 `id` 即引用；可锁定版本，并按需建立会话级覆盖，见[会话级配置覆盖](#h-sc-override)

`id`string

Agent ID，格式 `agent_xxx`

`version`integer

要锁定的版本号；不传使用最新版本

`environment_id`string必填

绑定的运行环境 ID。环境配置预装包时创建后可能需要预热，准备中的环境不可被会话绑定（返回 invalid\_parameter），需等待预热完成

`sandbox`object可选

沙箱快照持久化配置。省略时保持原有会话创建行为

`enable_snapshot`boolean必填

是否为当前 Session 开启沙箱快照持久化。传入 `sandbox` 时必填；挂载 Git 仓库时必须为 `true`

`snapshot_persistent_seconds`integer条件必填

单份快照的保留时间，单位秒，取值 86400～2592000（1～30 天）。`enable_snapshot=true` 时必填；API 不会自动补齐

`title`string可选

会话标题，便于在列表中辨识

`resources`array可选

创建时挂载的资源列表。

<a id="accordion-文件项"></a>

文件项

-   `type`：固定为 `file`
-   `file_id`：已上传的文件 ID
-   `mount_path`：挂载路径，必须以 `/uploads/` 开头，实际路径会加上 `/mnt/session` 前缀

<a id="accordion-记忆项"></a>

记忆项

-   `type`：固定为 `memory_store`
-   `provider`：`default` / `agentstudio_memory`，省略时为 `default`
-   `memory_store_id`：必填
-   `entity_id`：百炼记忆必填
-   `access`：`read_only` / `read_write`，默认 `read_write`
-   `description`：百炼记忆的挂载用途描述
-   `project_ids`：百炼事实和技能记忆规则 ID，每条挂载合计最多 5 个
-   `profile_schema`：百炼画像模板 ID，最多一个
-   `instructions`：内置记忆的挂载说明，最长 4096 字符

内置记忆的挂载路径由服务端生成；百炼记忆无挂载路径。详见[记忆库](../../../application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-memory-store.md)

<a id="accordion-git-仓库项"></a>

Git 仓库项

-   `type`：固定为 `git_repository`
-   `url`：HTTPS 克隆地址。使用 `authorization_token` 时，地址必须包含用户名，例如 `https://username@gitlab.com/group/project.git`；不能包含密码或 Token
-   `authorization_token`：访问令牌或密码，公开仓库可省略；查询接口不返回该字段
-   `mount_path`：挂载路径，必须以 `/workspace/` 开头且 `/workspace/` 后不能为空；省略时由服务端按仓库名生成，实际路径以响应为准。同一会话内不能重复
-   `checkout`：检出模式，支持分支检出或提交检出；省略时使用仓库默认分支
    -   分支检出：`{"type":"branch","name":"main"}`
    -   提交检出：`{"type":"commit","sha":"<完整 SHA>"}`

> **说明**
>
> 挂载 Git 仓库的会话必须同时设置 `sandbox.enable_snapshot=true` 和整数 `snapshot_persistent_seconds`（86400～2592000 秒），API 不会自动补齐。Git 仓库只能在创建会话时绑定，创建后不能新增、删除或改绑 URL、`mount_path`、`checkout`；单个会话最多 10 个 Git 仓库。凭据可通过[更新 Git 仓库凭据](session-resources-api/session-resource-update.md)轮换。

`vault_ids`array of string可选

Vault ID 列表。将指定 Vault 中的 Credential 注入会话运行环境，使智能体可访问对应密钥

`metadata`object可选

业务自定义键值，不影响模型行为

`environment_variables`object可选

会话运行时注入的环境变量，字符串键值对，沙箱代码中可直接按名读取

`mcp_configs`array可选

会话级 MCP 请求头，独立于 `agent`，见[会话级 MCP 请求头](#h-sc-mcp)。配合注册 MCP 时声明的 `${Header名称}` 动态占位符，可按会话传入不同鉴权信息，步骤见[动态传入 MCP 鉴权 Header](../../../_short/managed-agents-custom-mcp-skills-bb2b03130058d257.md#h-cm-dynamic-header)。省略时为空数组

-   `provider`：只接受 `default` 或 `agentstudio_memory`，显式传 `null`、空串或其他值会返回参数错误。
-   `entity_id`：仅用于百炼记忆，是挂载绑定的实体 ID，不是云账号 UID，也不是 Session 顶层字段。
-   `project_ids`：省略或为空数组时使用记忆库预置的"默认项目"事实记忆规则（默认有效期 180 天，不可删除、可编辑）；空数组不表示关闭抽取。
-   `profile_schema`：省略时不启用画像能力，不自动补入默认模板，且不计入 5 条规则。
-   内置记忆：沿用 `memory_store_id`、`access` 和 `instructions` 字段。

> **说明**
>
> 同一会话绑定多个 Vault 时，不同 Vault 之间的 `secret_name` 不能重复，也不要使用前缀相同的名称（例如 `API_KEY` 与 `API_KEY_V2`），否则创建会话返回 400 `invalid_parameter`（Invalid request）。

`provider`string

`default` 或 `agentstudio_memory`

`entity_id`string

百炼记忆的挂载绑定实体 ID

`project_ids`array<string>

百炼事实和技能记忆规则 ID；省略或为空数组时使用预置的"默认项目"事实记忆规则（默认有效期 180 天，不可删除、可编辑）

`profile_schema`string

用户画像模板 ID；省略时不启用画像能力，不自动补入默认模板

`memory_store_id`string

记忆库 ID

`access`string

记忆库访问权限

`instructions`string

记忆使用说明

<a id="请求示例"></a>

<a id="h-sc-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/sessions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "agent": {"type": "agent", "id": "agent_xxx"},
    "environment_id": "env_xxx",
    "title": "Q3 销售数据分析",
    "resources": [
      {"type": "file", "file_id": "file_xxx", "mount_path": "/uploads/workspace/data.csv"}
    ],
    "vault_ids": ["vlt_xxx"],
    "metadata": {"biz_ticket_id": "1234"},
    "environment_variables": {"API_BASE_URL": "https://api.example.com", "LOG_LEVEL": "info"}
  }'
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
session = client.sessions.create(
    agent={"type": "agent", "id": "agent_xxx"},
    environment_id="env_xxx",
    title="Q3 销售数据分析",
    resources=[
        {"type": "file", "file_id": "file_xxx", "mount_path": "/uploads/workspace/data.csv"},
    ],
    vault_ids=["vlt_xxx"],
    metadata={"biz_ticket_id": "1234"},
    environment_variables={"API_BASE_URL": "https://api.example.com", "LOG_LEVEL": "info"},
)
print(session.id, session.status)
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
Map<String, String> metadata = new HashMap<>();
metadata.put("biz_ticket_id", "1234");

Map<String, String> environmentVariables = new HashMap<>();
environmentVariables.put("API_BASE_URL", "https://api.example.com");
environmentVariables.put("LOG_LEVEL", "info");

Session session = client.sessions().create(SessionCreateParam.builder()
    .agent(SessionAgent.ofOverride(Map.of("type", "agent", "id", "agent_xxx")))
    .environmentId("env_xxx")
    .title("Q3 销售数据分析")
    .resources(List.of(SessionResource.builder()
        .type("file")
        .fileId("file_xxx")
        .mountPath("/uploads/workspace/data.csv")
        .build()))
    .vaultIds(List.of("vlt_xxx"))
    .metadata(metadata)
    .environmentVariables(environmentVariables)
    .build());
System.out.println(session.getId() + " " + session.getStatus());
```

<a id="git-仓库挂载示例"></a>

<a id="h-sc-git"></a>

### Git 仓库挂载示例

挂载 Git 仓库时，必须同时设置 `sandbox.enable_snapshot=true` 和整数 `snapshot_persistent_seconds`（86400～2592000 秒），API 不会自动补齐。公开仓库可省略 `authorization_token`；私有仓库在 `resources` 中单独传 `authorization_token`，不要写进仓库地址。

<a id="code-block"></a>

```json
{
  "agent": {
    "type": "agent",
    "id": "agent_xxx"
  },
  "environment_id": "env_xxx",
  "sandbox": {
    "enable_snapshot": true,
    "snapshot_persistent_seconds": 259200
  },
  "resources": [
    {
      "type": "git_repository",
      "url": "https://gitlab.com/group/project.git",
      "mount_path": "/workspace/project",
      "checkout": {
        "type": "branch",
        "name": "main"
      }
    }
  ]
}
```

<a id="百炼记忆挂载示例"></a>

<a id="h-sc-memory-bailian"></a>

### 百炼记忆挂载示例

挂载百炼记忆库时，将 `provider` 设为 `agentstudio_memory`，并填写 `entity_id`：

<a id="code-block-2"></a>

```json
{
  "agent": {
    "type": "agent",
    "id": "agent_xxx"
  },
  "environment_id": "env_xxx",
  "resources": [
    {
      "type": "memory_store",
      "provider": "agentstudio_memory",
      "memory_store_id": "0123456789abcdef0123456789abcdef",
      "entity_id": "customer_001",
      "access": "read_write",
      "description": "保存客户确认的业务约定、可复用经验和沟通偏好",
      "project_ids": ["fact_rule_demo", "skill_rule_demo"],
      "profile_schema": "profile_schema_demo"
    }
  ]
}
```

`memory_store_id` 是百炼记忆库 ID，不要求 `memstore_` 前缀。规则与画像模板的默认行为详见[记忆库](../../../application-user-guide/agent-development/managed-agents/managed-agents-context/managed-agents-memory-store.md#h-ms-bailian)。

需要开启沙箱持久化时，在请求体中增加 `sandbox` 字段，例如：

<a id="code-block-3"></a>

```json
{
  "sandbox": {
    "enable_snapshot": true,
    "snapshot_persistent_seconds": 172800
  }
}
```

省略该字段时默认不开启。保留期内的恢复规则与到期行为见[沙箱持久化](../../../application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-session-operations.md#h-sandbox-persistence)。

<a id="会话级配置覆盖"></a>

<a id="h-sc-override"></a>

## 会话级配置覆盖

`agent` 对象可仅引用智能体，也可附带覆盖字段建立会话级覆盖：覆盖只修改本会话的配置快照，不改动智能体本身，多个会话可基于同一智能体各自定制。对象字段如下：

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `type` | 否 | string | `agent`（仅引用）或 `agent_with_overrides`（引用并覆盖）。携带覆盖字段时必须显式传 `agent_with_overrides`，否则返回 invalid\_parameter |
| `id` | 是 | string | 智能体 ID |
| `version` | 否 | integer | 锁定的智能体版本号，省略时使用当前最新版本；版本不存在时返回 not\_found |
| `system` | 否 | string / null | 覆盖系统提示词。省略时继承智能体源配置；空字符串明确使用空提示词 |
| `tools` | 否 | array / null | 覆盖工具包配置，结构与[创建 Agent](../agent-api/agent-create.md)的 `tools` 一致 |
| `mcp_servers` | 否 | array / null | 覆盖挂载的 MCP Server 列表，结构与创建 Agent 的 `mcp_servers` 一致 |
| `skills` | 否 | array / null | 覆盖挂载的技能列表，结构与创建 Agent 的 `skills` 一致 |

自定义工具（`type=function`）在 Agent 版本中声明。创建使用自定义工具的会话时，将 `agent.version` 锁定到包含该函数的版本；不要在会话的 `agent.tools` 中新增函数。

覆盖字段的取值语义（createSession 与[更新 Session](session-update.md)一致）：

| 取值 | 效果 |
| --- | --- |
| 省略 | 继承智能体源配置 |
| `null` | 不建立覆盖，继承源配置 |
| `[]`（数组字段） | 明确覆盖为空 |
| `""`（仅 `system`） | 明确使用空提示词 |

<a id="会话级-mcp-请求头"></a>

<a id="h-sc-mcp"></a>

## 会话级 MCP 请求头

`mcp_configs` 为指定 MCP Server 的全部请求注入自定义 Header，常用于透传租户 ID、鉴权 token。每项含 `mcp_server_name`（MCP Server 名称）与 `headers`（键值对，key 与 value 均为字符串）。传入不存在的 MCP Server 名称不报错，该配置不生效。按会话动态传值的接入方法与示例见[自定义 MCP 与 Skills](../../../_short/managed-agents-custom-mcp-skills-bb2b03130058d257.md#h-cm-dynamic-header)。

创建会话的完整请求示例：

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-curl-tab"></a>

curl

<a id="code-code-group-2-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/sessions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "agent": {
      "type": "agent_with_overrides",
      "id": "agent_xxx",
      "system": "你是本会话专用的数据核对助手，只输出核对结论。"
    },
    "environment_id": "env_xxx",
    "mcp_configs": [
      {"mcp_server_name": "crm", "headers": {"X-Tenant-Id": "tenant-demo"}}
    ]
  }'
```

<a id="fig-code-group-2-python-tab"></a>

Python

<a id="code-code-group-2-python"></a>

```python
session = client.sessions.create(
    agent={"type": "agent_with_overrides", "id": "agent_xxx",
           "system": "你是本会话专用的数据核对助手，只输出核对结论。"},
    environment_id="env_xxx",
    mcp_configs=[{"mcp_server_name": "crm", "headers": {"X-Tenant-Id": "tenant-demo"}}],
)
```

<a id="fig-code-group-2-java-tab"></a>

Java

<a id="code-code-group-2-java"></a>

```java
Map<String, Object> agentOverride = Map.of(
    "type", "agent_with_overrides",
    "id", "agent_xxx",
    "system", "你是本会话专用的数据核对助手，只输出核对结论。");
Map<String, String> headers = Map.of("X-Tenant-Id", "tenant-demo");

Session session = client.sessions().create(SessionCreateParam.builder()
    .agent(agentOverride)
    .environmentId("env_xxx")
    .mcpConfigs(List.of(Map.of(
        "mcp_server_name", "crm",
        "headers", headers)))
    .build());
```

<a id="响应字段"></a>

<a id="h-sc-dto"></a>

## 响应字段

响应为 Session 对象。字段如下：

`id`string

会话 ID，格式 `sesn_<ULID>`

`type`string

固定为 `session`

`status`string

会话状态：`idle` / `running` / `terminated`。新建会话为 `idle`

`agent`object

智能体配置完整快照，含 `id` / `version` / `name` / `model` / `system` / `tools` 等；会话级覆盖已并入快照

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

`resources`array

挂载的资源列表。

<a id="accordion-文件项-2"></a>

文件项

-   `id`：资源 ID
-   `type`：资源类型
-   `file_id`：内部副本 ID
-   `mount_path`：含前缀的完整路径

<a id="accordion-记忆项-2"></a>

记忆项

-   `id`：服务端生成的挂载 ID，与 `memory_store_id` 不同，创建时不传
-   `type`：资源类型
-   `provider`：记忆提供方
-   `memory_store_id`：记忆库 ID
-   `name`：可选，可能为空
-   `access`：访问权限

<a id="accordion-百炼记忆项"></a>

百炼记忆项

-   `entity_id`：百炼记忆实体 ID
-   `project_ids`：百炼事实和技能记忆规则 ID
-   `profile_schema`：百炼画像模板 ID
-   `description`：创建时保存的挂载描述，未填时可为空
-   不返回 `mount_path`

<a id="accordion-内置记忆项"></a>

内置记忆项

-   `file_id`：固定为 `null`
-   `description`：记忆库元数据
-   `instructions`：挂载说明
-   `mount_path`：服务端生成，如 `/mnt/memory/<名称>`

<a id="accordion-git-仓库项-2"></a>

Git 仓库项

-   `id`：资源 ID，格式 `sesrsc_<ULID>`
-   `type`：固定为 `git_repository`
-   `url`：仓库的 HTTPS 地址；不含凭据
-   `mount_path`：仓库在会话沙箱中的实际挂载路径，例如 `/workspace/project`
-   `checkout`：创建时指定的检出目标，包含 `type` 与 `name`（分支）或 `sha`（提交）；省略时为 `null`
-   不返回 `authorization_token`

`title`string

会话标题

`metadata`object

业务自定义键值

`sandbox`object

沙箱快照持久化配置；未配置时省略

`enable_snapshot`boolean

当前 Session 是否开启快照持久化

`snapshot_persistent_seconds`integer

单份快照配置的保留时间，单位秒；未配置时不返回

`archived_at`string / null

归档时间，未归档时为 `null`

`created_at`string

创建时间，ISO 8601

`updated_at`string

最近更新时间，ISO 8601

`request_id`string

本次请求的唯一标识

`environment_variables`object

会话运行时注入的环境变量，字符串键值对，沙箱代码中可直接按名读取

`usage`object

会话用量统计，包含 `input_tokens`、`output_tokens`、`cache_read_input_tokens` 与 `cache_creation_input_tokens`。启用 Advisor 时，Advisor 咨询产生的 Token 计入同一组总用量字段，不新增独立的顶层字段

百炼记忆挂载只返回创建时选择的规则和画像模板 ID，不补入默认规则或模板；不返回记忆正文、画像值或完整规则定义。

本响应不含 `mcp_configs`；通过[获取 Session](session-get.md)查询。

<a id="响应示例"></a>

<a id="h-sc-resp"></a>

## 响应示例

会话详情嵌入完整的智能体快照。

<a id="code-block-4"></a>

```json
{
  "id": "sesn_xxx",
  "type": "session",
  "status": "idle",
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
      "id": "sesrsc_xxx",
      "type": "file",
      "file_id": "file_xxx",
      "mount_path": "/mnt/session/uploads/workspace/data.csv",
      "created_at": "2026-05-28T08:23:11Z",
      "updated_at": "2026-05-28T08:23:11Z"
    }
  ],
  "metadata": {"biz_ticket_id": "1234"},
  "archived_at": null,
  "created_at": "2026-05-28T08:23:11Z",
  "updated_at": "2026-05-28T08:23:11Z",
  "request_id": "xxx",
  "environment_variables": {"API_BASE_URL": "https://api.example.com", "LOG_LEVEL": "info"},
  "usage": {
    "input_tokens": 0,
    "output_tokens": 0,
    "cache_read_input_tokens": 0,
    "cache_creation_input_tokens": 0
  }
}
```

<a id="沙箱配置响应示例"></a>

### 沙箱配置响应示例

创建成功且开启沙箱持久化时，`sandbox` 只返回配置：

<a id="code-block-5"></a>

```json
{
  "sandbox": {
    "enable_snapshot": true,
    "snapshot_persistent_seconds": 172800
  }
}
```

当前快照状态和统计字段通过[获取 Session](session-get.md)查询。

<a id="配置锁定"></a>

<a id="h-sc-lock"></a>

## 配置锁定

会话创建时拍摄智能体当时最新版本的完整快照（嵌入到会话详情的 `agent` 字段）。后续编辑智能体只影响新建会话，已有会话继续使用快照中的配置。会话级配置目前仅支持通过 API 设置，控制台创建的会话为只读快照。会话创建后可继续修改会话级配置，见[更新 Session](session-update.md)。
