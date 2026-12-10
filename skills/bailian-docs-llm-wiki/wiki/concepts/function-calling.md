# 函数调用与工具调用

函数调用（Function Calling）指模型根据用户输入与工具的名称、描述、参数 schema，自主判断是否调用某个外部工具并生成结构化调用参数；工具调用（Tool Calling）是其在百炼平台上的广义形态，除自定义函数外还涵盖内置工具、插件、MCP 服务与知识库检索。二者共同构成模型突破自身能力边界（实时信息、精确计算、代码执行、外部系统操作）的统一机制。

## 基本机制

一次完整的工具调用是一个闭环：

1. **声明工具**：请求中给出工具名称、自然语言描述、入参 schema（或平台侧已配置好的插件/MCP/内置工具）。
2. **模型决策**：模型结合「用户输入 + 工具名称 + 工具描述」判断是否召回、召回哪个工具，并抽取参数。
3. **执行工具**：由客户端代码执行（自定义 function），或由平台执行（内置工具、插件、MCP、Responses 内置工具）。
4. **回传结果**：工具返回值与用户内容合并再次输入模型。
5. **生成回复**：模型对结果筛选、重组后输出最终答案；必要时进入下一轮调用（多步规划）。

因此，**工具描述的质量直接决定召回准确率**，这是所有场景共通的第一优化点。

与之相对的是**编排式调用**：工作流应用中的插件/MCP 节点按可视化编排顺序执行，不由模型主动规划；知识库节点的「必定调用」也属于此类。选型时先确定需要「模型自主决策」还是「流程确定可复现」。

## 各场景中的使用方式

### 1. 模型 API 直调

四套文本生成接口共享同一套模型与 API Key，但工具能力覆盖不同：

| 接口 | 端点后缀 | 工具调用形态 |
| --- | --- | --- |
| OpenAI 兼容 Chat Completions | `/compatible-mode/v1/chat/completions` | 客户端声明函数、自行执行并回传结果，迁移成本最低 |
| OpenAI 兼容 Responses | `/compatible-mode/v1/responses` | 支持内置工具（联网搜索、代码解释器等）与服务端上下文托管，Agent 原生能力最完整 |
| Anthropic 兼容 Messages | `/apps/anthropic/v1/messages` | 支持思考与工具调用，用于迁移存量 Anthropic 应用 |
| DashScope | `/api/v1/services/aigc/...` | 原生接口，功能集与参数支持最完整 |

Responses 的支持模型为白名单制（`qwen4-max`、`qwen3.8-max`、`qwen3.7-plus`、`deepseek-v4-pro`、`glm-5.3`、`kimi-k3` 等）；**不在列表中的百炼直供文本模型仅具备基础兼容能力，内置工具等 Agent 能力受限**。需要服务端托管多轮工具调用历史时，可配合 Conversations 接口。

### 2. 托管智能体（Managed Agents）Agent API

工具以「工具包」形式按类型分组配置在 `tools[]` 中：`builtin_toolkit`（至多一项）与 `mcp_toolkit`（可多项）。内置工具包括 `bash`、`write`、`read`、`edit`、`glob`、`grep`、`web_search`、`web_fetch`、`todo_write`、`mark_artifacts`、`search_knowledgebases`。工具执行由平台负责，开发者只需配置开关与审批策略。

### 3. OpenAI 兼容 Agents API

Agent 对象保存工具配置，实际执行由 Session 负责。`tools[]` 每项必须有 `type`，取值 `function`、`mcp`、`web_search`、`automations`。请求需带 `OpenAI-Beta: agents=v1`。

### 4. Flow Agent 应用与插件

- **Agent 2.0**：知识库与 MCP 统一抽象为工具，由模型自主规划调用顺序，可完整展示每轮「规划-执行-反思」链路。
- **Agent 1.0**：先检索知识库，再决策是否调用其他工具。
- **工作流应用**：一个插件节点只接入一个工具，一个 MCP 节点只调用一个工具。
- **插件 = 工具集合**：插件定义域名与鉴权，工具定义 API 路径、入参与出参。官方插件如 `code_interpreter`、`calculator`、`text_to_image`、`quark_search`、`generate_qrcode`、`github_search` 开箱可用，支持在同一任务中组合调用多个工具。

### 5. 实时语音（Qwen-Audio-Live）

支持**前台函数调用**：在 `session.update` 中通过 `session.tools` 声明工具，服务端下发调用事件，客户端执行后经 `session.event` 以 `function_call_output` 回传结果。复杂任务另可委派给应用（Client 模式）或后台 Responses 模型（Responses 模式，`session.delegation.responses.model`）。

### 6. 框架集成

LangChain（Python / JS / Java）等框架可直接复用其 Tool / Agent 抽象，只需替换 `api_key`、`base_url`、`model` 三个参数即可把工具调用链路迁到百炼。

## 关键参数与配置

### 自定义函数声明（OpenAI 兼容 Agents API）

| 字段 | 约束 |
| --- | --- |
| `type` | 固定 `function` |
| `name` | 必填；同一 Agent 内不可重复 |
| `description` | 必填字段，可为 `null`；影响召回准确率 |
| `parameters` | 必填，且必须声明 `type: object` |

> `text.format`（`json_schema`）只约束**最终输出**，不影响 Function 调用参数的生成，二者不要混用。

### 工具包开关与审批（Managed Agents）

```json
{"tools": [{
  "type": "builtin_toolkit",
  "default_config": {"enabled": true, "permission_policy": {"type": "always_allow"}},
  "configs": [
    {"name": "bash", "enabled": true, "permission_policy": {"type": "always_ask"}},
    {"name": "search_knowledgebases", "enabled": true,
     "params": {"knowledge_application_id": "aid-xxxxxxxx"}}
  ]}]}
```

- `default_config.enabled=true`：未单独配置的工具默认启用；为 `false` 时仅启用 `configs` 中显式 `enabled: true` 的工具。
- `configs[]` 逐工具覆盖，`params` 与 `name`/`enabled`/`permission_policy` 同级。
- `permission_policy.type`：`always_allow`（直接执行）/ `always_ask`（调用前暂停等待人工确认）。
- `search_knowledgebases`：`params.knowledge_application_id` 必须非空，值为**知识检索服务 ID**（`aid-...`），不是单个知识库 ID；缺失返回 400，一个 Agent 最多配置一个。
- 更新 Agent 为**全量替换**语义，需一并保留其他仍在使用的工具配置。

### MCP 工具

| 场景 | 要点 |
| --- | --- |
| Managed Agents | `mcp_toolkit` 需填 `mcp_server_name`；`mcp_servers[]` 用 `type`（`official`/`customer`）+ `name` 引用服务 |
| OpenAI 兼容 Agents | `server_label` 必填且同 Agent 内唯一；`transport.type` 为 `http`（`server_url`、可选 `headers`）或 `stdio`（`command`、`cwd`，可选 `args`）；可选 `allowed_tools`（`null` 不过滤）、`required`、`connection_origin`（`service`/`environment`，默认 `service`） |

- `stdio` 的 `cwd` 必须为绝对路径，路径段不含 `.` / `..`。
- **不要在 `headers` 中放密钥。**
- Managed Agents 中 MCP 工具的审批策略必须写在 `tools[].type=mcp_toolkit` 的 `default_config` / `configs` 里，**不能**配置在 `mcp_servers[]` 中；工具审批仅支持主智能体，子智能体不支持。

### 自定义插件的工具级参数

| 参数 | 说明 |
| --- | --- |
| 工具名称 / 描述 | 名称 ≤20 字符；描述影响召回，建议给出使用示例 |
| 工具路径 | 必须以 `/` 开头，拼接到插件 URL 构成完整地址 |
| 请求方法 / 提交方式 | `GET`/`POST`；`application/json` 或 `application/x-www-form-urlencoded` |
| 输入参数 | 名称、描述、类型、传入位置、是否必填、传参方式 |
| 传参方式 | **大模型识别**：模型从用户输入抽取；**业务透传**：外部原样传入，不做处理 |
| 输出参数 | 全部必填；描述精简、嵌套层级尽量少，便于模型筛选重组 |
| 高级配置 | 提供 Query → 入参样例（如 `{"city":"杭州","date":"2025-04-25"}`），降低漏召回/误召回 |

Object 类型入参/出参的子属性不能为空，需显式新增。工具只有**已发布**（云市场导入还需启用且调试成功）才能被调用。

### 实时语音

`session.tools` 声明工具 → 服务端调用事件 → `session.event` 携带 `function_call_output` 回传。会话期间必须保持控制 WebSocket 连接。

## 模型与地域支持

工具调用能力**并非所有模型都具备**，且存在地域差异，接入前必须逐项核对：

| 模型 | Function Calling |
| --- | --- |
| `qwen3-vl-plus` | 支持，但**仅华北2（北京）**；新加坡、法兰克福、弗吉尼亚、中国香港均不支持 |
| `qwen-vl-ocr` / `qwen3.5-ocr` | 不支持 |
| `gui-plus`（稳定版） | 不支持 |
| `gui-plus-2026-02-26` | 支持 |

- 视觉理解类目中只有 `qwen3-vl-plus` 具备「工具调用 + 结构化输出 + 缓存 + 批量」的完整组合。
- 插件文档列出的兼容模型为 `qwen-plus`、`qwen-max`，但各模型兼容性存在差异，以控制台实际执行结果为准。
- 多步规划场景推荐工具调用能力强的千问 Max 系列；Agents API 的 `model` 必须命中当前工作空间可用模型，否则返回 `404 model_not_found`。

## 实践要点

- **描述即接口**：工具名称语义化、描述写清适用场景与示例，是提升召回率最低成本的手段；插件的「高级配置」样例同理。
- **区分工具调用与联网搜索开关**：`quark_search` 插件会返回搜索结果文本并用于生成；`enable_search` 同样基于夸克搜索，但模型仅参考互联网信息丰富内容，**不返回搜索结果本身**。需要可追溯的引用来源时选前者。
- **注意工具自身的能力边界**：`quark_search` / `github_search` 只返回标题、链接、摘要，不支持访问详情；`code_interpreter` 不支持外网访问与本地文件上传，依赖为白名单。
- **高危工具加审批**：`bash`、`write`、`edit` 等建议设为 `always_ask`；注意子智能体不支持审批。
- **凭证管理**：插件鉴权 Token、MCP 密钥不要下发到前端；不可信环境可配合临时 API Key（TTL 1–1800 秒，默认 60 秒，继承签发 Key 的全部权限）由后端代理调用。
- **接口选型**：只需模型输出调用意图、执行完全自控 → Chat Completions；希望平台执行内置工具并托管上下文 → Responses 或 Agents / Managed Agents；流程固定可复现 → 工作流节点编排。
- 各接口的模型支持列表与参数命名并不一致，示例中的模型 ID 也可能滞后，**以对应接口文档与控制台模型市场的实际列表为准**。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [plug in](../guides/plug-in.md)
- [more about models](../api/more-about-models.md)
- [get started with models model list visual understanding](../guides/get-started-with-models-model-list-visual-understanding.md)
- [managed agents api agent api](../api/managed-agents-api-agent-api.md)
- [openai compatible agents api openai compatible agents api agent](../api/openai-compatible-agents-api-openai-compatible-agents-api-agent.md)
- [realtime api directory qwen audio live api directory](../api/realtime-api-directory-qwen-audio-live-api-directory.md)
- [llm application](../guides/llm-application.md)


