# agent store

Agent Store 是阿里云百炼平台的能力市场，为智能体和工作流应用提供可复用的扩展能力。当前包含两类资源：**MCP**（模型上下文协议服务，用于接入外部工具）和 **Skill**（能力包，用于让智能体自动处理文件、数据等特定任务）。两者均可在控制台添加到应用中，也支持通过 CLI、SDK 或 API 在平台外调用。

## 组成与适用范围

| 类别 | 定位 | 可见范围 |
| --- | --- | --- |
| 广场 MCP | MCP 广场上架的服务，含 One Key MCP 与需手动开通的 MCP | 全部账号 |
| 自定义 MCP | 脚本部署、AI 网关导入、阿里云 OpenAPI 导入 | 仅当前账号及授权 RAM 用户 |
| 官方 Skill | 平台预置的通用能力包（如 xlsx），无需配置 | 全部账号 |
| 自定义 Skill | 上传 ZIP 技能包创建 | 仅当前账号的当前业务空间 |

整体入口见 [Store](../../raw/application-user-guide/agent-store.md)，MCP 子目录见 [MCP](../../raw/application-user-guide/agent-store/model-context-protocol.md)。

## MCP 服务

### One Key Service

One Key MCP 的核心特性（详见 [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)）：

- **无需二次开通**：首次调用自动生效。
- **统一鉴权**：使用 `DASHSCOPE_API_KEY` 即可访问全部 One Key MCP 服务。
- **按量后付费**：部分服务提供免费额度，首次调用自动激活，用尽后转按量计费。

未标识 One Key 的广场 MCP 需在广场手动开通，部分服务需填写第三方服务商 API Key（如 Firecrawl、Notion、GitHub）。敏感信息通过 KMS 凭据加密管理。开通与集成步骤见 [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)。

### 关键参数与限制

| 项 | 值 |
| --- | --- |
| 鉴权头 | `Authorization: Bearer ${DASHSCOPE_API_KEY}` |
| 传输协议 | Streamable HTTP（端点 `/mcp`，POST）；旧版 SSE（端点 `/sse`，GET） |
| 智能体可添加 MCP 数 | 最多 5 个 |
| 工作流 MCP 节点 | 每个节点只能绑定 1 个工具，需手动指定输入参数 |
| 联网搜索（WebSearch） | 免费额度 2000 次，超出 29 元/千次；限流 15 QPS，主账号与 RAM 子账号共享 |
| WebSearch Endpoint | `https://dashscope.aliyuncs.com/api/v1/mcps/WebSearch/mcp` |

> **注意**：[模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md) 将联网搜索免费额度描述为一次性 2000 次，而 [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md) 的常见问题称"存在每月额度限制，额度用尽后自动停止"。两处口径不一致，实际额度周期请以 MCP 广场服务卡片为准。

> **注意**：MCP 服务已从旧版 SSE 升级为 Streamable HTTP。已开通的旧服务需在广场先"取消开通"再"立即开通"才能完成协议升级，否则外部调用可能连接失败。客户端手动配置时，地址以 `/sse` 结尾选 SSE，否则选 Streamable HTTP。

### 计费模式

- **广场 MCP**：因服务而异，以广场服务卡片为准；部分由第三方经云市场提供并计量。
- **自定义部署（npx/uvx）**：
  - 基础模式：无部署费，调用 0.000156 元/秒，无调用不计费，首次调用有冷启动延迟。
  - 极速模式：部署 0.000036 元/秒（持续计费）+ 调用 0.000156 元/秒，适合高频、低延迟场景。

### 自定义 MCP 的三种方式

详见 [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)：

1. **使用脚本部署**：面向代码包，由函数计算 FC 托管。安装方式支持 `npx`（Node.js）、`uvx`（Python）、`http`（连接远程服务）。配置示例：

```json
{
  "mcpServers": {
    "memory": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-memory"]
    }
  }
}
```

2. **从 AI 网关导入**：把已有 RESTful API 在 AI 网关封装为 MCP 后导入，需指定网关地域、实例、服务与接入点。
3. **从阿里云 OpenAPI 导入**：在 OpenAPI 开发者门户发布 MCP 服务后导入，需配置访问角色（如 `BailianMcpRoleFoross`）与 RAM 权限策略。

部署后仅可编辑**服务名称**和**描述**；修改部署方式、地域、安装方式或服务配置必须先停止部署再重新部署。

### 使用方式

**平台内**：智能体应用中由大模型自行判断是否调用 MCP；工作流中通常需前置一个大模型节点，把自然语言解析为 MCP 工具的入参（在 System Prompt 中描述工具的名称、输入输出），再用后置节点总结结果。

**平台外**（详见 [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md)）：

- 一键安装到 Qoder、Codex、Claude Code、Grok Build：在服务详情页**安装 → 客户端**复制命令，替换 `${DASHSCOPE_API_KEY}` 后执行。
- Cherry Studio、Cline 等需手动添加服务地址与 Authorization 请求头。
- SDK 集成：`pip install openai mcp`，用 `streamablehttp_client` 连接 MCP Server，`session.list_tools()` 转换为 OpenAI function calling 格式，再循环 `session.call_tool()` 完成多轮工具调用。
- CLI：`bl mcp list`、`bl mcp tools --server <Server Code>`、`bl mcp call --target <Server Code>.<工具>`。
- API：通过 MCP API 查询、创建、开通、启停服务和调用工具。

## Skill

Skill 是添加到智能体的能力包，智能体依据 `description` 自动匹配并调用，无需额外编码。完整说明见 [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)。

### 自定义 Skill 包要求

| 要求 | 说明 |
| --- | --- |
| 必须包含 `SKILL.md` | 位于 ZIP 根目录，定义元信息 |
| 大小限制 | ZIP 包 ≤ 10 MB |
| 名称唯一 | `name` 不可与当前账号下已有 Skill 重名 |

`SKILL.md` 使用 YAML frontmatter，必填字段为 `name`（建议小写英文加连字符）和 `description`：

```yaml
---
name: data-cleaner
description: "描述触发条件、支持的输入类型与操作、触发关键词，以及不适用场景。"
---
```

`description` 直接决定调用准确率，应明确：适用输入类型、支持的操作、触发关键词、**不适用场景**（避免误调用）。

### 生命周期

- 上传后系统自动审查，约 2 分钟；未通过需按提示修改后重传。
- 重新上传同名 ZIP 会创建新版本，审查通过后已引用该 Skill 的智能体自动使用最新版本。
- 官方 Skill 由平台维护并自动更新；详情页可查看版本号与更新记录。
- 添加方式：Skill 详情页"添加到智能体"，或在应用配置的**技能**区域添加。

### 计费与共享

上传、存储、管理 Skill 不单独计费；调用时按会话运行时费、模型调用费、工具及 MCP 调用费结算。自定义 Skill 不支持跨账号共享，可通过 Skill 版本下载接口导出 ZIP 后由其他账号上传。

## 限制与注意事项

- **本地资源不可达**：云端 MCP 无法访问用户本地文件、硬件或本地数据库；此类服务应在本地部署。
- **无固定出口 IP**：自定义 MCP 托管于函数计算 FC，访问云数据库等远程资源需配置 IP 白名单或打通 VPC。
- **仓库限制**：私有 npm 仓库暂不支持，需发布到公共 npm/PyPI，或改用远程连接方式。Java 服务需自行部署到 FC 后以 http 接入。
- **版本不自动跟随**：npx/uvx 部署的上游服务更新后，需手动重新部署。
- **可用性不保证**：第三方 MCP 服务商可能修改或下线服务，平台仅提供获取渠道。
- **安全**：务必核实自定义 MCP 的来源与源代码，防范钓鱼攻击。
- **调用不触发**：若模型正常对话但未调用 MCP/Skill，请在提示词中明确工具名称与能力，或完善 Skill 的 `description`。

常见错误码（`11200044`~`11200060`）覆盖连接拒绝、超时、鉴权失败、限流、协议不匹配等场景，排查方案见 [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md)。其中 `MCP_PROTOCOL_ERROR`、`MCP_SERVER_HTTP_METHOD_NOT_ALLOWED`、`MCP_SERVER_HTTP_NOT_FOUND` 多由 `type` 与端点路径不匹配引起，需确认 `sse → GET /sse`、`streamableHttp → POST /mcp`。

## 来源文档

- [Store](../../raw/application-user-guide/agent-store.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-store)
- [MCP](../../raw/application-user-guide/agent-store/model-context-protocol.md) · [官网](https://help.aliyun.com/zh/model-studio/model-context-protocol)
- [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-introduction)
- [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/official-and-third-party-mcp)
- [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-mcp)
- [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-external-calls)
- [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-faq)
- [Skill](../../raw/application-user-guide/agent-store/skill.md) · [官网](https://help.aliyun.com/zh/model-studio/skill)
- [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/introduction-to-skill)



