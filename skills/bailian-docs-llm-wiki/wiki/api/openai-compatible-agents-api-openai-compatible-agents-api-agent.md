# openai compatible agents api openai compatible agents api agent

Agents API 提供对可复用 Agent 配置的完整 CRUD 操作，包括创建、获取、列出、更新和删除。Agent 配置保存模型选择、自定义指令、工具定义及多 Agent 协作设置，供后续 Session 执行时引用。所有接口兼容 OpenAI SDK 调用风格，需携带 `OpenAI-Beta: agents=v1` 请求头。

## 接口总览

| 操作 | 方法 | 路径 | 成功状态码 |
|------|------|------|-----------|
| [创建 Agent](../../raw/_short/openai-compatible-agents-api-agent-create-49e111e036159fc7.md) | POST | `/agents` | 201 |
| [获取 Agent](../../raw/_short/openai-compatible-agents-api-agent-get-bbb6d8d376949d00.md) | GET | `/agents/{agent_id}` | 200 |
| [列出 Agent](../../raw/_short/openai-compatible-agents-api-agent-list-acb0f64a308a130e.md) | GET | `/agents` | 200 |
| [更新 Agent](../../raw/_short/openai-compatible-agents-api-agent-update-d58f45a61b382db0.md) | POST | `/agents/{agent_id}` | 200 |
| [删除 Agent](../../raw/_short/openai-compatible-agents-api-agent-delete-dc1ac5e5dd03a58d.md) | DELETE | `/agents/{agent_id}` | 200 |

## 支持的模型

`model` 字段必须命中当前工作空间可用的模型，否则返回 `404 model_not_found`。当前可选模型：

| 品牌 | 模型 ID | 能力 |
|------|---------|------|
| 千问 | qwen4-max | 推理、视觉理解、文本生成 |
| 千问 | qwen3.8-max | 推理、视觉理解、文本生成 |
| 千问 | qwen3.7-max | 推理、文本生成 |
| 千问 | qwen3.7-plus | 推理、视觉理解、文本生成 |
| 千问 | qwen3.6-plus | 推理、视觉理解、文本生成 |
| DeepSeek | deepseek-v4-pro | 推理、文本生成 |
| 智谱 AI | glm-5.3 / glm-5.2 | 推理、文本生成 |
| 月之暗面 | kimi-k3 | 推理、视觉理解、文本生成 |

具备视觉理解能力的模型可处理创建会话时传入的图片。模型列表持续更新，以控制台下拉列表为准。

## 关键参数

### 核心字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `model` | string（必填） | 模型 ID |
| `name` | string/null | 展示名称，最多 128 字符 |
| `instructions` | string/null | 自定义指令，最多 1,048,576 字符 |
| `metadata` | object/null | 字符串键值对，建议最多 16 项 |
| `reasoning` | object/null | 含 `effort`（none/minimal/low/medium/high/xhigh/max）和 `summary`（concise/detailed/auto/null） |
| `text` | object/null | 输出格式配置，支持 `text` 或 `json_schema`；`verbosity` 执行侧当前只接受 `medium` |
| `tools` | array/null | 工具列表，支持 function、mcp、web_search、automations |
| `multi_agent` | object/null | 子 Agent 配置，`enabled` 必填，`max_concurrent_subagents` 范围 1..32，默认 6 |

### 工具类型详情

**function**：需提供 `name`、`description`（可为 null）、`parameters`（JSON Schema，type: object）。同一 Agent 内函数名不能重复。

**mcp**：需提供 `server_label`（同 Agent 内唯一）和 `transport` 对象。传输类型为 `http`（需 `server_url`）或 `stdio`（需 `command` + `cwd`，cwd 必须绝对路径且不含 `.`/`..`）。可选 `allowed_tools`、`required`、`connection_origin`。

**web_search / automations**：仅需声明 `type` 字段。

## 使用方式

### 鉴权与请求头

```bash
-H "Authorization: Bearer $DASHSCOPE_API_KEY"
-H "OpenAI-Beta: agents=v1"
-H "Content-Type: application/json"
```

### Python SDK 示例

```python
# 创建
agent = client.beta.agents.create(
    model="qwen3.8-max",
    name="support-agent",
    instructions="回答简洁，必要时给出操作步骤。",
    metadata={"team": "support"},
)

# 获取
agent = client.beta.agents.retrieve("agent_xxx")

# 列出（分页）
page = client.beta.agents.list(limit=20, order="desc")

# 更新
agent = client.beta.agents.update(
    "agent_xxx",
    reasoning={"effort": "medium", "summary": "auto"},
    tools=[{"type": "web_search"}],
)

# 删除
client.beta.agents.delete("agent_xxx")
```

### 分页机制

列出接口使用游标分页：首次不传 `after`，后续传上一页响应的 `last_id`。`has_more` 标识是否有下一页。排序按 Agent ID 字典序，不保证按 `created_at` 稳定排序。

## 限制和注意事项

> **注意**：更新接口的 `text` 字段描述为"只支持固定 text 输出"，但创建接口明确支持 `json_schema` 格式。实际使用时请以创建时的格式配置为准，更新 `text` 字段时注意验证行为是否一致。详见[更新 Agent](../../raw/_short/openai-compatible-agents-api-agent-update-d58f45a61b382db0.md)与[创建 Agent](../../raw/_short/openai-compatible-agents-api-agent-create-49e111e036159fc7.md)。

- **创建不等于执行**：创建/更新只保存配置，不启动 Session、模型或 MCP 服务。相同请求体重复提交会创建新资源（非幂等）。
- **更新语义**：顶层字段替换，非递归 Merge Patch。省略字段保持原值，显式传入的对象/数组整体替换，`null` 清除可空字段。`metadata:{"a":"new"}` 会丢失未出现的旧 key。
- **model 不可置 null**：更新时可省略 `model`，但显式传 `null` 返回 400。
- **删除为软归档**：已有 Session 使用创建时的 Agent 快照，不受删除影响；删除不停止运行中的 Session。
- **未知字段静默过滤**：未知顶层字段不报错但可能被丢弃，不能以请求未报错判断字段已生效。
- **并发更新**：服务端最多重试 3 次合并冲突，耗尽返回 500；不提供 version/ETag 条件更新。
- **MCP headers 安全**：不要在 `headers` 中放置密钥。

## 来源文档

- [Agents](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent)
- [创建 Agent](../../raw/_short/openai-compatible-agents-api-agent-create-49e111e036159fc7.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-create)
- [获取 Agent](../../raw/_short/openai-compatible-agents-api-agent-get-bbb6d8d376949d00.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-get)
- [列出 Agent](../../raw/_short/openai-compatible-agents-api-agent-list-acb0f64a308a130e.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-list)
- [更新 Agent](../../raw/_short/openai-compatible-agents-api-agent-update-d58f45a61b382db0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-update)
- [删除 Agent](../../raw/_short/openai-compatible-agents-api-agent-delete-dc1ac5e5dd03a58d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-delete)


