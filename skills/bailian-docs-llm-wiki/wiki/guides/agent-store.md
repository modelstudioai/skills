# agent store

Agent Store 是阿里云百炼平台的应用能力市场，为智能体和工作流提供可即插即用的外部工具与技能扩展。当前包含两类核心能力：**MCP 服务**（通过模型上下文协议接入第三方工具）和 **Skill**（面向文件处理等场景的能力包）。两者均可在控制台添加到智能体应用，也支持通过 CLI、SDK 或 API 在外部项目中调用。

## MCP 服务

MCP（Model Context Protocol）是 Anthropic 提出的开源标准协议，用于在大模型与外部工具之间建立标准化的信息传递通道。开发者无需为每个工具单独编写接口，即可让百炼应用接入海量第三方能力。详见 [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)。

### 服务分类

| 类别 | 说明 | 鉴权方式 |
| --- | --- | --- |
| **One Key MCP** | 广场中标识为 One Key 的服务，无需手动开通，首次调用自动生效 | 百炼 API Key（`DASHSCOPE_API_KEY`），按量后付费 |
| **需开通的广场 MCP** | 需在 MCP 广场手动点击「立即开通」，部分服务需填写第三方 API Key | 视服务而定 |
| **自定义 MCP** | 部署自有代码或从开源社区接入，仅当前账号可见 | 自行配置 |

### 自定义 MCP 部署方式

支持三种途径，详见 [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)：

1. **使用脚本部署**：将遵循 MCP 协议的代码包托管到函数计算 FC。安装方式支持 `npx`（Node.js）、`uvx`（Python）和 `http`（连接远程服务）。
2. **从 AI 网关导入**：将已有的 RESTful API 通过 AI 网关封装为 MCP 服务后导入百炼。
3. **从阿里云 OpenAPI 导入**：将阿里云产品（OSS、ECS 等）的官方 OpenAPI 发布为 MCP 服务后导入，需配置 RAM 角色与权限策略。

### 关键参数与计费

**自定义部署计费**（npx/uvx 方式）：

| 模式 | 部署费 | 调用费 | 适用场景 |
| --- | --- | --- | --- |
| 基础模式 | 无 | 0.000156 元/秒 | 偶尔调用，可接受冷启动延迟 |
| 极速模式 | 0.000036 元/秒 | 0.000156 元/秒 | 高频调用，需持续在线 |

**联网搜索 MCP 服务**：免费额度 2000 次，超出后 29 元/千次；限流 15 QPS（主账号与 RAM 子账号共享）。

> **注意**：[MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md) 中提到联网搜索存在"每月额度限制，额度用尽后自动停止"，而 [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md) 中描述为"免费额度 2000 次，额度用尽后按 29 元/千次计费"。两处对额度耗尽后的行为描述不一致，请以 MCP 广场服务详情页的最新说明为准。

### 使用方式

#### 在智能体中集成

创建智能体后，在应用配置中添加 MCP 服务（最多同时添加 **5 个**）。大模型根据用户输入自动判断是否调用及调用哪个服务。建议在提示词中明确工具名称和能力描述，以提高调用准确率。若调用效果不佳，可尝试更换更强的推理模型（如千问 3 系列）。

#### 在工作流中集成

每个 MCP 节点只能绑定**一个工具**，需手动指定输入参数。典型流程：开始节点 → 大模型节点（提取参数）→ MCP 节点（执行工具）→ 大模型节点（整理结果）→ 输出节点。详见 [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md) 中的工作流示例。

#### 外部调用

支持两种路径，详见 [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md)：

- **一键安装到客户端**：控制台支持 Qoder、Codex、Claude Code、Grok Build 的快捷安装。其他客户端（Cherry Studio、Cline 等）需手动添加 MCP 服务地址，类型选 Streamable HTTP，请求头添加 `Authorization: Bearer ${DASHSCOPE_API_KEY}`。
- **SDK 编程集成**：通过 MCP SDK + OpenAI SDK 实现多轮工具调用。MCP Endpoint 格式为 `https://dashscope.aliyuncs.com/api/v1/mcps/{ServerCode}/mcp`。

```python
# 核心连接逻辑（Python）
from mcp.client.streamable_http import streamablehttp_client
from mcp import ClientSession

async with streamablehttp_client(mcp_url, headers={"Authorization": f"Bearer {api_key}"}) as (read, write, _):
    async with ClientSession(read, write) as session:
        await session.initialize()
        tools = await session.list_tools()
        result = await session.call_tool(tool_name, arguments)
```

- **CLI 调用**：`bl mcp list` 查看已激活服务，`bl mcp tools --server <ServerCode>` 列出工具，`bl mcp call --target <ServerCode>.<工具>` 直接调用。

> **注意**：百炼 MCP 服务已从旧版 SSE 协议升级为 Streamable HTTP 协议。已开通旧版服务的用户需在 MCP 广场先「取消开通」再重新「立即开通」以完成协议升级。配置中 `type` 与端点路径须匹配：`"sse"` 对应 `/sse`，`"streamableHttp"` 对应 `/mcp`。

## Skill

Skill 是可添加到智能体的能力包，让智能体在对话中自动处理特定任务（如文件处理、数据分析），无需额外编码。详见 [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)。

### 分类

- **官方 Skill**：平台预置并维护，覆盖常见文件处理场景（如 xlsx），添加即用，自动更新。
- **自定义 Skill**：上传 ZIP 技能包创建，适用于官方未覆盖的业务场景。

### 自定义 Skill 规范

ZIP 包要求：

| 约束 | 说明 |
| --- | --- |
| 必须包含 `SKILL.md` | 根目录下，使用 YAML frontmatter 定义 `name` 和 `description` |
| 大小限制 | ≤ 10 MB |
| 名称唯一 | `name` 不可与当前账号下已有 Skill 重名 |

`SKILL.md` 示例：

```yaml
---
name: data-cleaner
description: "处理 CSV/TSV 文件的数据清洗任务。支持去重、缺失值填充、格式标准化。当用户提到清洗数据、整理表格时触发。不适用于生成图表或数据库操作。"
---
```

`description` 的质量直接影响智能体的调用准确率，建议明确：适用输入类型、支持的操作、触发关键词、不适用场景。

### 使用方式

1. 在 **Skill 管理** 页面上传 ZIP 包，系统自动审查（约 2 分钟）。
2. 审查通过后，从 Skill 详情页点击「添加到智能体」，或在智能体应用配置的「技能」区域添加。
3. 更新时重新上传同名 ZIP 包，审查通过后已关联的智能体自动使用新版本。

Skill 管理本身不收费，调用时按会话运行时费、模型调用费和工具/MCP 调用费计费。

## 限制与注意事项

- **MCP 不能直接接入千问 API**：MCP 服务必须集成在智能体或工作流应用中使用，不支持在裸调千问 API 时直接接入。
- **Token 开销**：调用 MCP 会将工具返回内容注入上下文，增加输入 Token；更丰富的上下文也可能导致输出 Token 增加。
- **云端环境限制**：自定义 MCP 托管在函数计算 FC，无法访问用户本地资源（文件、硬件、本地数据库）。访问远程数据库需配置 FC 的 IP 白名单或 VPC 打通。
- **私有 npm 仓库不支持**：需发布到公共 npm 仓库，或改用 http/SSE 连接方式。
- **版本不自动更新**：通过 npx/uvx 部署的自定义 MCP 服务，上游版本更新后需手动停止并重新部署。
- **自定义 Skill 不跨账号**：仅当前账号当前业务空间可见，如需跨账号使用可通过下载接口导出 ZIP 后由对方上传。
- **敏感数据加密**：云部署 MCP Server 的敏感数据（如第三方 API Key）使用 KMS 加密管理。
- **服务可用性不保证**：第三方 MCP 服务商可能修改或关闭服务，百炼仅提供获取渠道。

## 来源文档

- [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)
- [MCP](../../raw/application-user-guide/agent-store/model-context-protocol.md)
- [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)
- [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)
- [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md)
- [Skill](../../raw/application-user-guide/agent-store/skill.md)
- [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md)
- [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)


