# 函数调用与工具集成

函数调用（Function Calling）是让大模型在对话过程中自主判断是否需要调用外部工具、提取参数并基于工具返回结果生成最终回答的机制。百炼平台通过插件（Plugin）、MCP 服务、Skill 能力包和 Connector 等多种载体实现工具集成，弥补模型无法获取实时信息、执行精确计算或访问业务系统等局限。

## 核心调用机制

百炼平台的工具调用分为两种模式：

| 模式 | 决策方 | 典型场景 |
|------|--------|----------|
| **模型自主调用** | 大模型根据用户输入、工具名称和描述自主判断是否调用及调用哪个工具 | 智能体应用、Assistant API、Managed Agent |
| **编排顺序执行** | 开发者在工作流中预定义节点顺序，工具按编排逻辑执行 | Flow Agent、工作流应用 |

模型自主调用的完整流程：用户输入 → 模型判断需要调用工具 → 平台执行工具 → 将工具返回结果与用户内容合并再次输入模型 → 生成最终输出。支持在同一任务中组合调用多个工具完成链式任务。

## 工具集成的四种载体

### 1. 插件（Plugin）

插件是工具的集合，一个插件下可包含多个工具（API）。分三类：

- **官方插件**：平台预置，无需配置即可调用。包括 Python 代码解释器（`code_interpreter`）、计算器（`calculator`）、图片生成（`text_to_image`）、夸克搜索（`quark_search`）、生成二维码（`generate_qrcode`）、GitHub 搜索（`github_search`）。
- **三方插件**：来自云市场，开通后直接调用。
- **自定义插件**：用户自行创建或从云市场导入 API，需配置、调试并发布后使用。

支持的模型：`qwen-plus`、`qwen-max`，各模型兼容性以控制台实际执行结果为准。

### 2. MCP 服务（Model Context Protocol）

MCP 是 Anthropic 提出的开源标准协议，为模型与外部工具建立标准化信息传递通道。开发者无需为每个工具单独编写接口。

| 类别 | 说明 | 鉴权方式 |
|------|------|----------|
| One Key MCP | 首次调用自动生效，无需手动开通 | 百炼 API Key，按量后付费 |
| 需开通的广场 MCP | 需手动开通，部分需填写第三方 API Key | 视服务而定 |
| 自定义 MCP | 部署自有代码或从开源社区接入 | 自行配置 |

自定义 MCP 支持三种部署途径：脚本部署到函数计算 FC（npx/uvx/http）、从 AI 网关导入 RESTful API、从阿里云 OpenAPI 导入。

智能体应用中最多同时添加 **5 个** MCP 服务；工作流中每个 MCP 节点只能绑定**一个工具**。

### 3. Skill（能力包）

面向特定任务的复合能力组合包，可包含多个工具和预设逻辑。与 MCP 的区别在于粒度——单工具调用用 MCP，复合能力用 Skill。

### 4. Connector（外部连接）

连接企业系统（数据库、CRM、ERP）与外部工具，让 Agent 能读写业务数据，适用于需要深度业务集成的场景。

## 关键参数与配置

### 自定义插件配置

**插件级：**
- **插件 URL**：API 域名地址，同一插件下所有工具共用。
- **鉴权配置**：支持服务级 / 用户级鉴权；信息放在 Header（默认 `Authorization`）或 Query 中；Type 支持 `basic`、`bearer`、`appcode`。

**工具级：**
- **工具路径**：以 `/` 开头的相对路径，拼接到插件 URL 构成完整地址。
- **请求方法**：GET 或 POST；提交方式支持 `application/json` 和 `application/x-www-form-urlencoded`。
- **输入参数**：需定义名称、描述、类型。传参方式分为"大模型识别"（模型从用户输入提取）和"业务透传"（通过 `biz_params` / `user_defined_params` 传入）。
- **输出参数**：均为必填，模型据此对返回结果筛选重组后作答。

### API 调用中的工具参数

不同协议的工具传递方式：

| 协议 | 工具声明方式 | 备注 |
|------|-------------|------|
| OpenAI 兼容 Chat | `tools` 数组 | 标准 Function Calling 格式 |
| OpenAI 兼容 Responses | 内置工具 + `tools` | 支持联网搜索、代码解释器等内置工具，服务端管理上下文 |
| Assistant API | `tools` 参数 | 传入工具 ID 列表 |
| DashScope | `tools` 参数 | 原生 SDK 格式 |

### MCP 外部调用

MCP Endpoint 格式：`https://dashscope.aliyuncs.com/api/v1/mcps/{ServerCode}/mcp`

```python
from mcp.client.streamable_http import streamablehttp_client
from mcp import ClientSession

async with streamablehttp_client(mcp_url, headers={"Authorization": f"Bearer {api_key}"}) as (read, write, _):
    async with ClientSession(read, write) as session:
        await session.initialize()
        tools = await session.list_tools()
        result = await session.call_tool(tool_name, arguments)
```

CLI 快捷操作：`bl mcp list` 查看已激活服务，`bl mcp tools --server <ServerCode>` 列出工具，`bl mcp call --target <ServerCode>.<工具>` 直接调用。

## 在不同 Agent 类型中的使用

| Agent 类型 | 工具集成方式 |
|------------|-------------|
| **Managed Agent** | 平台托管工具调度，开发者配置 [prompt](../guides/prompt.md) 和工具列表，模型自主决策调用 |
| **Flow Agent** | 工具作为工作流节点，按编排顺序执行；典型流程：开始 → 大模型提取参数 → 工具节点执行 → 大模型整理结果 → 输出 |
| **Harness Agent** | 沙箱环境中执行代码、浏览器操作与文件处理，适合不可信代码运行场景 |

## 提高调用准确率的实践建议

1. **工具描述要清晰**：在提示词中明确工具名称和能力描述，帮助模型准确判断何时调用。
2. **选择强推理模型**：若调用效果不佳，尝试更换更强的推理模型（如千问 Max 或千问 3 系列）。
3. **提供调用示例**：自定义插件的高级配置中可提供 Query → 入参的示例，减少漏召回和误召回。
4. **输出参数层级尽量少**：嵌套过深会影响模型对结果的解析质量。
5. **先 Playground 验证再上线**：在控制台完成原型验证，确认工具调用行为符合预期后再通过 API 接入生产系统。

## 注意事项

- 夸克搜索插件与 `enable_search` 参数不同：插件模式下模型直接调用搜索并将结果用于生成；`enable_search` 仅利用互联网信息丰富内容，不完全依赖搜索结果。
- 自定义插件必须经过"测试工具 → 发布"流程，只有已发布且启用的工具才能被应用调用。
- 含业务透传参数或用户级鉴权的插件，API 调用时需通过 `biz_params` 传递鉴权 Token。
- MCP 服务已从旧版 SSE 协议升级为 Streamable HTTP，外部客户端接入时类型应选 Streamable HTTP。
- 首次使用插件需授权服务关联角色 `AliyunServiceRoleForSFMAccessCloudAPI`，RAM 子账号需主账号授予相应权限。

## 关联主题页

- [plug in](../guides/plug-in.md)
- [agent store](../guides/agent-store.md)
- [get started with agents](../guides/get-started-with-agents.md)
- [qwen api reference](../api/qwen-api-reference.md)
- [agent development](../guides/agent-development.md)
- [more about models](../api/more-about-models.md)


