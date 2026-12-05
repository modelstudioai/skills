# 函数调用与工具接入

函数调用（Function Calling）是让大模型在对话中识别何时需要外部能力、并输出结构化工具名与参数的机制；工具接入则是把这些能力（API、MCP 服务、Skill、官方插件）注册到百炼平台并交由模型调度的完整链路。二者共同构成 Agent 从"只会说话"到"能干活"的基础：模型负责决策，平台或你的代码负责执行。

---

## 一、四种接入形态

百炼提供四条互补的工具接入路径，按集成成本和控制粒度选择：

| 形态 | 定义方式 | 谁执行 | 典型场景 |
| --- | --- | --- | --- |
| **原生 Function Calling** | Chat Completions 的 `tools` 参数传入 JSON Schema | 开发者自己的代码 | 已有业务函数、需要完全掌控执行逻辑 |
| **MCP 服务** | Agent Store 开通官方 MCP 或部署自定义 MCP | 平台托管（FC / 远程 HTTP） | 复用生态工具、操作阿里云 OpenAPI |
| **Skill 技能包** | 上传含 `SKILL.md` 的 ZIP | 平台运行时 | 文件处理等封装好的复合能力 |
| **官方/自定义插件** | 应用中心配置 | 平台 | Python 解释器、计算器、夸克搜索、图片生成、二维码、GitHub 搜索 |

此外，Responses 接口（`/compatible-mode/v1/responses`）提供内置工具与 `previous_response_id` 续接，属于 Agent 原生能力，仅部分模型（qwen4-max、qwen3.x max/plus/flash 系列、deepseek-v4、glm-5.x、kimi-k3 等）完整支持；列表外的直供文本模型只有基础兼容能力。

---

## 二、各场景中的使用方式

### 1. 直接调用模型 API（Chat Completions）

标准 OpenAI 兼容流程：请求携带 `tools`（工具名 / description / parameters JSON Schema）→ 模型返回 `tool_calls` → 本地执行 → 将结果以 `role: "tool"` 消息回传 → 模型生成最终回复。迁移现有 OpenAI 代码只需替换 `api_key`、`base_url`、`model` 三个参数。LangChain / LangChain4j 可直接复用其 Tool 绑定机制，DashScope 独有能力改用原生协议或 `ChatTongyi`。

```text
base_url = https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
```

> API Key 按地域绑定，跨地域调用会返回 401 `invalid_api_key`，这不是权限问题。排查顺序：endpoint 地域 → Key 所属地域 → `base_url` 是否带 `/compatible-mode/v1` → 模型是否在该地域上线。

### 2. 意图理解模型做前置路由（tongyi-intent-detect-v3）

用于在百毫秒级延迟内完成"选哪个工具"的判断，适合放在 Agent 入口做轻量路由，避免每轮都让大模型跑完整 Function Calling。

**它与标准 Function Calling 不兼容，注意两点差异：**

- 工具定义通过 **System Message** 内联 JSON 数组（`name` / `description` / `parameters`）传入，**不是** `tools` 参数；
- 输出是带标签的文本，**不是** `tool_calls` 结构，需自行解析。

```text
You are Qwen, created by Alibaba Cloud. You are a helpful assistant. You may call one or more tools to assist with the user query. The tools you can use are as follows:
{工具信息}
Response in INTENT_MODE.
```

响应形如：

```text
<tags>[function call, json response]</tags>
<tool_call>[{"name": "get_current_weather", "arguments": {"location": "杭州市"}}]</tool_call>
<content></content>
```

用正则分别提取三个标签，`tool_call` 内容再做一次 `json.loads`。若只需分类不需参数，改为在 System Message 给出「标签 → 描述」字典并要求 `Just reply with the chosen tag.`，模型仅返回一个标签字符串。

约束：上下文 8,192 Token，**最大输出仅 1,024 Token**，工具列表不宜过长。可用地

## 关联主题页

- [more models](../api/more-models.md)
- [mcp api overview](../api/mcp-api-overview.md)
- [skill api overview](../api/skill-api-overview.md)
- [agent store](../guides/agent-store.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [managed agents api](../api/managed-agents-api.md)
- [application support](../guides/application-support.md)
- [decision model](../api/decision-model.md)
- [get started with agents](../guides/get-started-with-agents.md)



