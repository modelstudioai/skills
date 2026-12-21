---
source_url: https://help.aliyun.com/zh/model-studio/managed-agents-mcp
---

# Agent MCP

MCP（Model Context Protocol）是大模型与外部工具之间的标准协议。在控制台 MCP 管理页面按服务卡片浏览与管理。

<a id="类型"></a>

<a id="h-mcp-type"></a>

## 类型

-   **市场**：阿里云百炼托管，覆盖联网搜索、文档处理、地理数据可视化、图像服务、地图服务、数据库等分类，开箱即用。
-   **自定义**：点击**创建MCP服务**接入自有 MCP 服务器或第三方服务。支持四种类型：插件、脚本部署、AI 网关、阿里云 OpenAPI。

<a id="服务卡片"></a>

<a id="h-mcp-card"></a>

## 服务卡片

每张卡片显示名称、描述、服务 ID、分类标签、使用人数与调用次数。

<a id="挂载到智能体"></a>

<a id="h-mcp-attach"></a>

## 挂载到智能体

在智能体编辑页的**MCP 服务器**区点击**添加 MCP 服务**，从下拉选择已开通的服务。挂载后该服务下的全部工具默认启用，可在工具列表中按需关闭单个工具。通过 API 创建或更新智能体时，在 `mcp_servers` 字段中指定服务名称与类型，详见[创建 Agent API](../../../../application-api-reference/managed-agents-api/agent-api/agent-create.md)。

<a id="fig-code-group"></a>

<a id="fig-code-group-bash-tab"></a>

bash

<a id="code-code-group-bash"></a>

```bash
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agents" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my-agent",
    "model": {"id": "qwen3.8-max"},
    "mcp_servers": [
      {"type": "official", "name": "web_search"}
    ]
  }'
```

<a id="fig-code-group-python-tab"></a>

python

<a id="code-code-group-python"></a>

```python
agent = client.agents.create(
    name="my-agent",
    model="qwen3.8-max",
    mcp_servers=[
        {"type": "official", "name": "web_search"},
    ],
)
print(agent.id)
```

<a id="fig-code-group-java-tab"></a>

java

<a id="code-code-group-java"></a>

```java
Agent agent = client.agents().create(AgentCreateParam.builder()
    .name("my-agent")
    .model("qwen3.8-max")
    .mcpServers(List.of(McpServerConfig.builder()
        .type("official")
        .name("web_search")
        .build()))
    .build());
System.out.println(agent.getId());
```

<a id="调用与审批"></a>

<a id="h-mcp-call"></a>

## 调用与审批

智能体调用 MCP 工具时，事件面板会展示工具调用与执行结果。审批机制与内置工具相同，详见[发起会话](../managed-agents-session/managed-agents-session-event.md)。

<a id="下一步"></a>

## 下一步

-   [定义 Agent](managed-agents-agent-definition.md)：在智能体上挂载 MCP 服务。
-   [发起会话](../managed-agents-session/managed-agents-session-event.md)：观察智能体如何调用 MCP 工具。
