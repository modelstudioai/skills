# MCP 协议（模型上下文协议）

MCP（Model Context Protocol）是 Anthropic 提出的开源标准协议，用于在大模型与外部工具之间建立标准化的信息传递通道。在百炼平台中，MCP 是 Agent Store 的核心能力类型之一：开发者无需为每个工具单独编写接口，即可让智能体、工作流和外部客户端接入官方预置或自定义的工具服务。

## 概念定位

- **粒度**：MCP 面向单个工具服务的标准接入；Skill 是面向特定任务的能力组合包（可含多个工具与预设逻辑）。单工具调用选 MCP，复合能力选 Skill。
- **角色**：MCP Server 提供工具清单与执行入口，大模型根据用户输入自动判断是否调用、调用哪个工具。
- **传输协议**：百炼 MCP 服务已从旧版 SSE 升级为 **Streamable HTTP**，手动配置客户端时类型需选 Streamable HTTP。

## 服务分类与鉴权

| 类别 | 说明 | 鉴权方式 |
| --- | --- | --- |
| One Key MCP | 广场中标识为 One Key，无需手动开通，首次调用自动生效 | 百炼 API Key（`DASHSCOPE_API_KEY`），按量后付费 |
| 需开通的广场 MCP | 需在 MCP 广场点击「立即开通」，部分服务需填写第三方 API Key | 视服务而定 |
| 自定义 MCP | 部署自有代码或从开源社区接入，仅当前账号可见 | 自行配置 |

### 自定义 MCP 的三种部署途径

1. **脚本部署**：将遵循 MCP 协议的代码包托管到函数计算 FC，安装方式支持 `npx`（Node.js）、`uvx`（Python）、`http`（连接远程服务）。
2. **从 AI 网关导入**：把已有 RESTful API 通过 AI 网关封装为 MCP 服务后导入百炼。
3. **从阿里云 OpenAPI 导入**：将 OSS、ECS 等产品的官方 OpenAPI 发布为 MCP 服务后导入，需配置 RAM 角色与权限策略。

## 在百炼各场景中的使用

### 智能体应用（Managed Agent）

在应用配置中添加 MCP 服务，**最多同时添加 5 个**。建议在提示词中明确工具名称与能力描述以提高调用准确率；若调用效果不佳，可更换更强的推理模型（如千问 3 系列）。

### 工作流（Flow Agent）

每个 MCP 节点只能绑定**一个工具**，且需手动指定输入参数。典型编排：

```
开始节点 → 大模型节点（提取参数）→ MCP 节点（执行工具）→ 大模型节点（整理结果）→ 输出节点
```

### 知识库接入

Knowledge（原 RAG）除 REST API 外，也提供 MCP 渠道，可将知识检索/问答能力作为工具挂载到自有 Agent 框架中。

### AIGC 模型自动路由

CLI 的 image / video / speech 命令支持 `--model auto`，由百炼自研 MCP 自动路由模型。**注意**：该模式只接受 MCP 工具支持的参数，传入 `--seed`、`--watermark`、`--async`、`--format` 等不兼容参数会直接返回用法错误，不会回退到 REST 调用。

### 外部客户端与 SDK

- **一键安装**：控制台支持 Qoder、Codex、Claude Code、Grok Build 快捷安装。
- **手动配置**（Cherry Studio、Cline 等）：填入 MCP 服务地址，类型选 Streamable HTTP，请求头添加 `Authorization: Bearer ${DASHSCOPE_API_KEY}`。
- **SDK 编程集成**：MCP SDK + OpenAI SDK 实现多轮工具调用。Endpoint 格式：

```
https://dashscope.aliyuncs.com/api/v1/mcps/{ServerCode}/mcp
```

```python
from mcp.client.streamable_http import streamablehttp_client
from mcp import ClientSession

async with streamablehttp_client(
    mcp_url, headers={"Authorization": f"Bearer {api_key}"}
) as (read, write, _):
    async with ClientSession(read, write) as session:
        await session.initialize()
        tools = await session.list_tools()
        result = await session.call_tool(tool_name, arguments)
```

### CLI（`bl mcp`）

```bash
bl mcp list                                  # 查看已激活服务
bl mcp tools --server <ServerCode>           # 列出某服务的工具
bl mcp call --target <ServerCode>.<工具>      # 直接调用工具
```

CLI 2.14.0 起支持 MCP/Skill 云端目录管理（含不兼容变更），升级前请核对更新日志。

## 关键参数与计费

**自定义部署（npx / uvx）**

| 模式 | 部署费 | 调用费 | 适用场景 |
| --- | --- | --- | --- |
| 基础模式 | 无 | 0.000156 元/秒 | 偶尔调用，可接受冷启动延迟 |
| 极速模式 | 0.000036 元/秒 | 0.000156 元/秒 | 高频调用，需持续在线 |

**联网搜索 MCP**：免费额度 2000 次，超出后 29 元/千次；限流 15 QPS（主账号与 RAM 子账号共享）。

**其他约束速查**

| 项 | 取值 |
| --- | --- |
| 智能体可挂载 MCP 服务数 | ≤ 5 |
| 工作流单 MCP 节点工具数 | 1 |
| 传输类型 | Streamable HTTP |
| 鉴权头 | `Authorization: Bearer ${DASHSCOPE_API_KEY}` |
| Endpoint | `https://dashscope.aliyuncs.com/api/v1/mcps/{ServerCode}/mcp` |

## 注意事项

- **额度耗尽行为存在文档冲突**：MCP 常见问题描述联网搜索"每月额度限制，额度用尽后自动停止"，而 MCP 介绍页描述为"额度用尽后按 29 元/千次计费"。请以 MCP 广场服务详情页的最新说明为准。
- 自定义 MCP 仅当前账号可见，跨账号复用需重新部署或改用广场服务。
- 从阿里云 OpenAPI 导入时，RAM 权限策略决定工具可操作的资源范围，建议按最小权限原则配置。

## 关联主题页

- [agent store](../guides/agent-store.md)
- [changelog group](../guides/changelog-group.md)
- [capabilities](../guides/capabilities.md)
- [get started with agents](../guides/get-started-with-agents.md)
- [knowledge base](../guides/knowledge-base.md)
- [agent context](../guides/agent-context.md)


