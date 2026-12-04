# 函数调用与工具使用

函数调用（Function Calling）是指大模型根据用户输入、工具名称和工具描述，自主判断是否需要调用外部工具，并将工具返回结果融入生成过程的能力。在百炼平台中，这一机制通过插件（Plugin）、MCP 服务、Skill 能力包等多种载体实现，使模型能够突破自身知识边界，执行实时搜索、精确计算、代码运行、文件处理等任务。

---

## 核心调用机制

无论工具以何种形式接入，底层调用流程一致：

1. **意图识别**：大模型接收用户消息后，结合已注册工具的名称与描述，判断是否需要调用工具。
2. **工具选择与执行**：若需要调用，模型选择合适的工具并构造入参；应用层完成实际调用，获取返回结果。
3. **结果融合**：将工具返回结果与原始用户内容合并，再次输入大模型，生成最终输出。
4. **直接输出**：若无需调用任何工具，模型直接生成回复。

> **关键区别**：在智能体应用中，上述流程由大模型主动规划；在工作流应用中，工具作为节点按编排顺序执行，不由模型自主决策调用时机。

---

## 工具载体与适用场景

百炼平台提供四类工具载体，开发者根据场景选择：

| 载体 | 定位 | 典型场景 | 接入方式 |
|------|------|----------|----------|
| **插件（Plugin）** | 工具的集合，一个插件包含多个 API | 计算器、代码解释器、图片生成、搜索 | 控制台添加 / Assistant API `tools` 参数 |
| **MCP 服务** | 遵循 Model Context Protocol 的标准化外部工具服务 | 联网搜索、第三方 SaaS 对接、自定义 API 封装 | 控制台挂载 / Streamable HTTP 端点直调 |
| **Skill（技能包）** | 预封装的能力单元，以 ZIP 包形式上传 | 文件处理（xlsx）、数据分析等特定任务 | 控制台挂载 / Skill API 管理 |
| **Connector** | 企业系统与外部数据源的连接 | 数据库查询、内部 API 调用 | Agent 上下文配置 |

### 插件

平台内置官方插件（免费或限时免费），也支持三方插件和自定义插件。

**常用官方插件：**

| 工具 ID | 功能 | 计费 |
|---------|------|------|
| `code_interpreter` | Python 代码执行（数学计算、数据分析、可视化） | 免费 |
| `calculator` | 复杂数学计算 | 免费 |
| `text_to_image` | 文本生成图片 | 限时免费，需申请 |
| `quark_search` | 实时网络搜索（返回标题、关键词、摘要） | 限时免费，需申请 |
| `generate_qrcode` | URL 生成二维码 | 免费 |
| `github_search` | GitHub 项目搜索 | 免费 |

单个智能体最多添加 **10 个工具**。支持的模型包括 `qwen-plus`、`qwen-max`，具体兼容性以控制台为准。

### MCP 服务

MCP 分为广场 MCP（含 One Key MCP）和自定义 MCP。One Key MCP 无需二次开通，首次调用自动生效，统一使用 `DASHSCOPE_API_KEY` 鉴权。

- 智能体最多添加 **5 个 MCP 服务**。
- 工作流中每个 MCP 节点只能绑定 **1 个工具**，需手动指定输入参数。
- 传输协议已从旧版 SSE 升级为 **Streamable HTTP**（端点 `/mcp`，POST）。

自定义 MCP 支持三种创建方式：脚本部署（npx/uvx/http）、AI 网关导入、阿里云 OpenAPI 导入。

### Skill

Skill 以 ZIP 包上传，根目录必须包含 `SKILL.md`（Front Matter 含 `name` 和 `description`）。分官方 Skill（只读）和自定义 Skill，只有状态为 `active` 的 Skill 才能挂载到智能体。ZIP 包不超过 50MB，解压后累计不超过 100MB。

---

## 在不同应用模式中的使用

### 智能体应用（Agent）

大模型自主决定是否调用工具。开发者在控制台或通过 API 将插件/MCP/Skill 挂载到 Agent，模型根据对话上下文自动调度。

```
用户消息 → 模型判断 → 选择工具 → 执行 → 结果回传模型 → 最终回复
```

Managed Agent API 中，工具调用结果作为 Session Event 的一部分返回，开发者可通过事件流跟踪执行状态。

### 工作流应用（Flow Agent）

工具作为工作流节点，按编排逻辑顺序执行。典型模式：

1. 前置大模型节点：将自然语言解析为工具入参（在 System Prompt 中描述工具名称、输入输出）。
2. 工具节点：执行具体操作。
3. 后置大模型节点：总结工具返回结果，生成用户可读的输出。

### API 直调

**Chat Completions 接口**（OpenAI 兼容）：通过标准的 `tools` 参数传入函数定义，模型返回 `tool_calls`，开发者执行后将结果以 `tool` role 消息回传。

**Responses 接口**：支持内置工具（如 `web_search`），通过 `--tool '{"type":"web_search"}'` 启用。

**Assistant API**：通过 `tools` 参数传入插件工具 ID。

**MCP 外部调用**：直接请求 MCP 服务的 Streamable HTTP 端点：

```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/mcps/WebSearch/mcp" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"method": "tools/call", "params": {"name": "web_search", "arguments": {"query": "百炼平台"}}}'
```

### CLI

```bash
# 文本对话中启用联网搜索
bl text chat --message "今天的新闻" --enable-search

# Responses API 使用内置工具
bl text chat --tool '{"type":"web_search"}' --message "最新技术动态"

# MCP 相关命令
bl mcp list
bl mcp call <mcpCode> --tool <toolName> --args '{"key":"value"}'
```

---

## 关键参数与配置

### 自定义插件配置

| 参数 | 说明 |
|------|------|
| 插件 URL | API 域名地址，同一插件下所有工具共享 |
| 工具路径 | `/` 开头的相对路径，拼接构成完整请求地址 |
| 请求方法 | GET 或 POST |
| 提交方式 | `application/json` 或 `application/x-www-form-urlencoded` |
| 输入参数传参方式 | **大模型识别**（从用户输入提取）或 **业务透传**（通过 `biz_params` / `user_defined_params` 外部传入） |
| 鉴权类型 | 服务级（固定 Token）或用户级（每次对话传入） |
| 鉴权位置 | Header（默认 Authorization）或 Query（自定义参数名） |
| 鉴权 Type | `basic`（原样）、`bearer`（前缀 Bearer）、`appcode`（前缀 APPCODE） |

工具必须经过**在线调试成功**并**发布**后才能在应用中被调用。编辑 URL、Header 或鉴权信息后需重新测试并发布。

### MCP 服务关键参数

| 参数 | 说明 |
|------|------|
| `server_type` | `STDIO`（FC 托管）/ `HTTP`（远程 Streamable HTTP）/ `SSE`（旧版）/ `OPENAPI`（API 转换） |
| `server_status` | `INACTIVE` → `ACTIVATING` → `ACTIVATED`（或 `ACTIVATE_FAILED`） |
| `mcp_code` | 服务唯一标识，用于 API 路径参数 |
| `dashscope_endpoint` | 已启用服务的调用端点 |
| 鉴权头 | `Authorization: Bearer ${DASHSCOPE_API_KEY}` |

### Chat Completions 工具调用参数

在 [OpenAI 兼容接口](openai-compatible-interface.md)中，工具定义遵循标准格式：

```json
{
  "tools": [
    {
      "type": "function",
      "function": {
        "name": "get_weather",
        "description": "获取指定城市的天气信息",
        "parameters": {
          "type": "object",
          "properties": {
            "city": {"type": "string", "description": "城市名称"}
          },
          "required": ["city"]
        }
      }
    }
  ]
}
```

模型返回 `tool_calls` 后，开发者执行函数并将结果以 `role: "tool"` 消息回传，模型据此生成最终回复。

---

## 限制与注意事项

- **工具数量上限**：智能体最多 10 个插件工具、5 个 MCP 服务。
- **[业务空间隔离](workspace-isolation.md)**：官方插件只能与同一业务空间内的应用关联；子业务空间需单独授权。
- **夸克搜索 ≠ 联网搜索**：夸克搜索

## 关联主题页

- [plug in](../guides/plug-in.md)
- [mcp api overview](../api/mcp-api-overview.md)
- [skill api overview](../api/skill-api-overview.md)
- [agent store](../guides/agent-store.md)
- [managed agents api](../api/managed-agents-api.md)
- [get started with agents](../guides/get-started-with-agents.md)
- [cli capabilities](../guides/cli-capabilities.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)


