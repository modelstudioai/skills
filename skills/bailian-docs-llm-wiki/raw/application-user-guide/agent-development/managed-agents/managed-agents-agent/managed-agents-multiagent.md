---
source_url: https://help.aliyun.com/zh/model-studio/managed-agents-multiagent
---

# 多智能体协作

通过 coordinator 编队，让一个协调者智能体编排多个成员智能体协同完成任务。

<a id="多智能体协作"></a>

## 多智能体协作

多智能体协作让一个 **coordinator（协调者）** 智能体编排一组成员智能体。不配置 `multiagent` 或编队为空时，智能体按单智能体运行。Advisor 与编队相互独立，可单独启用，也可与编队组合使用。

<a id="编队配置"></a>

## 编队配置

在创建或更新 Agent 时通过 `multiagent` 字段配置编队。

| 字段 | 说明 |
| --- | --- |
| `type` | 协作拓扑类型，当前仅支持 `coordinator`。 |
| `agents` | 编队条目列表，1-20 个。传空数组表示清空编队。 |

`agents` 中每个条目的字段：

| 字段 | 说明 |
| --- | --- |
| `type` | 条目类型：`agent`（引用另一个 Agent）或 `self`（coordinator 自身，编队中最多一个）。 |
| `id` | 被引用的智能体 ID，`type=agent` 时必填（最长 64 字符）；`type=self` 时不可传。 |
| `version` | 被引用的智能体版本号，`type=agent` 时可选（>=1，不传取最新）；`type=self` 时不可传。 |

> **说明**
>
> 传空数组 `"agents": []` 表示清空编队，智能体回退为单智能体运行。

<a id="advisor-同步咨询"></a>

## Advisor 同步咨询

Advisor 让主智能体在复杂任务中向指定模型咨询建议，适合规划、遇到卡点或交付前需要二次判断的场景。

**开启 Advisor**

1.  进入智能体的创建或编辑页。
2.  在 **Multi-agent模式** 区域打开 **Advisor** 开关。
3.  在 Advisor 卡片中选择模型，然后保存智能体。

**修改或移除**

-   在 Advisor 卡片的 **模型** 下拉框中更换模型。
-   点击卡片右侧的移除图标删除 Advisor；开关仍开启时可重新添加。
-   模型不可用时，控制台会提示更换或移除后保存。

> **说明**
>
> 最多添加 1 个 Advisor。Advisor 可与 SubAgent 编队、动态工作流同时使用。

完整的配置字段、更新规则、事件与用量说明见[创建 Agent API](../../../../application-api-reference/managed-agents-api/agent-api/agent-create.md)。

<a id="配置示例"></a>

## 配置示例

下面创建一个含 coordinator 编队的智能体：编队包含 coordinator 自身（`self`）以及一个被引用的成员智能体（`agent`）。完整参数与响应字段详见[创建 Agent API](../../../../application-api-reference/managed-agents-api/agent-api/agent-create.md)。

<a id="fig-code-group"></a>

<a id="fig-code-group-bash-tab"></a>

bash

<a id="code-code-group-bash"></a>

```bash
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agents" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my-coordinator",
    "model": {"id": "qwen3.8-max"},
    "multiagent": {
      "type": "coordinator",
      "agents": [
        {"type": "self"},
        {"type": "agent", "id": "agent_researcher", "version": 3}
      ]
    }
  }'
```

<a id="fig-code-group-python-tab"></a>

python

<a id="code-code-group-python"></a>

```python
agent = client.agents.create(
    name="my-coordinator",
    model="qwen3.8-max",
    multiagent={
        "type": "coordinator",
        "agents": [
            {"type": "self"},
            {"type": "agent", "id": "agent_researcher", "version": 3},
        ],
    },
)
print(agent.id)
```

<a id="fig-code-group-java-tab"></a>

java

<a id="code-code-group-java"></a>

```java
Agent agent = client.agents().create(AgentCreateParam.builder()
    .name("my-coordinator")
    .model("qwen3.8-max")
    .multiagent(MultiAgentConfig.builder()
        .type("coordinator")
        .agents(List.of(
            RosterEntry.builder().type("self").build(),
            RosterEntry.builder().type("agent").id("agent_researcher").version(3L).build()))
        .build())
    .build());
System.out.println(agent.getId());
```

<a id="下一步"></a>

## 下一步

-   [定义 Agent](managed-agents-agent-definition.md)：在智能体上配置编队。
-   [动态工作流](managed-agents-dynamic-workflow.md)：用 JavaScript 编排多个 Agent 的执行流程。
-   [发起会话](../managed-agents-session/managed-agents-session-event.md)：用配好编队的智能体发起会话。
