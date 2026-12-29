---
source_url: https://help.aliyun.com/zh/model-studio/agent-versions
---

# 列出 Agent 版本

分页列出某智能体的全部历史版本，按版本号倒序返回。会话创建时锁定当时 version，会话详情中也会嵌入该版本的完整智能体快照。

<a id="前提"></a>

<a id="h-ver-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-ver-endpoint"></a>

## 接口

GET`/agents/{agent_id}/versions`

<a id="路径参数"></a>

<a id="h-ver-path"></a>

## 路径参数

`agent_id`string必填

Agent ID，格式 `agent_<ULID>`

<a id="查询参数"></a>

<a id="h-ver-query"></a>

## 查询参数

`limit`int可选

单页条数，默认 20，最大 100

`page`string可选

分页游标。首次不传，后续传上一次响应的 `next_page` 翻下一页

<a id="请求示例"></a>

<a id="h-ver-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/agents/agent_xxx/versions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
for version in client.agents.list_versions("agent_xxx", limit=10):
    print(version.version, version.created_at)
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
CursorPage<AgentVersion> versions = client.agents().listVersions(
    "agent_xxx", AgentListParam.builder().limit(10).build());
```

<a id="响应字段"></a>

<a id="h-ver-dto"></a>

## 响应字段

响应包含 `data`（Agent 对象数组，每项为一个版本摘要对象，按版本号倒序排列）、`next_page`（下一页游标，无更多数据时为 `null`）与 `request_id`。版本对象为摘要，沿用既有版本历史字段，不保证包含 `multiagent.workflows` 与 `multiagent.reuse_workflows` 的完整配置。需要完整配置时，调用获取 Agent 接口并传入 `version` 参数读取固定版本。字段说明如下：

`data`array<object>

版本记录数组。每项为以下结构：

<a id="accordion-data-版本记录"></a>

data\[\] 版本记录

`version`integer

版本号

`agent_id`string

Agent ID

`created_at`string

版本创建时间，ISO 8601

`config`object

该版本摘要中的模型、工具包、MCP 引用、技能、多智能体协作配置、业务元数据；版本摘要可能不包含 Workflow 配置。包含以下子字段：

`id`string

Agent ID

`name`string

Agent 名称

`source`object

来源信息，包含 `apiType`

`system`string

系统提示词

`model`object

模型配置，包含 `id`

`tools`array<object>

工具快照，包含工具包配置与自定义工具定义，结构与[创建 Agent](agent-create.md)的 `tools` 一致

`mcpServers`array<object>

MCP Server 快照

`skills`array<object>

技能快照

`multiagent`object / null

该版本的多智能体协作配置摘要；启用 Advisor 时包含 `advisor` 对象，仅返回 `type` 与 `model`。未配置时为 `null`

`metadata`object

业务元数据

`version`integer

该快照对应的版本号

`gmtCreate`string

创建时间

`gmtModified`string

修改时间

`userId`string

用户 ID

`workspaceId`string

工作空间 ID

`status`string

状态

`next_page`string / null

下一页游标；无更多数据时为 `null`

`request_id`string / null

本次请求的唯一标识

<a id="响应示例"></a>

<a id="h-ver-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "data": [
    {
      "version": 2,
      "agent_id": "agent_xxx",
      "created_at": "2026-05-28T16:30:00+08:00",
      "config": {
        "id": "agent_xxx",
        "name": "data-analyst",
        "source": {
          "apiType": "dash"
        },
        "system": "你是数据分析专家。",
        "model": {
          "id": "qwen3.8-max"
        },
        "tools": [],
        "mcpServers": [],
        "skills": [],
        "multiagent": {
          "type": "coordinator",
          "agents": [],
          "advisor": {
            "type": "enabled",
            "model": "qwen3.8-max"
          }
        },
        "metadata": {},
        "version": 2,
        "gmtCreate": "2026-05-28T16:23:11+08:00",
        "gmtModified": "2026-05-28T16:30:00+08:00",
        "userId": "user_xxx",
        "workspaceId": "ws_xxx",
        "status": "active"
      }
    }
  ],
  "next_page": "1",
  "request_id": null
}
```
