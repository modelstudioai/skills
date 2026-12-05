# agent store

Agent Store 是阿里云百炼平台的能力市场，包含 **MCP**（模型上下文协议服务）和 **Skill**（智能体技能包）两大模块。开发者可通过 Agent Store 为智能体和工作流应用快速接入外部工具与专业能力，无需逐一编写接口代码。

---

## 核心模块

### MCP（Model Context Protocol）

[MCP](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md) 旨在搭建大模型与外部工具之间的标准化信息传递通道。百炼支持两类 MCP 服务：

| 类型 | 说明 |
|------|------|
| **广场 MCP** | MCP 广场上架的服务，对全部账号可见。分为 One Key MCP（API Key 直接调用）和需手动开通的 MCP |
| **自定义 MCP** | 部署自有或开源社区的 MCP 服务，仅当前账号可见 |

#### One Key Service

[官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md) 中的 One Key MCP 具备以下特性：

- **无需二次开通**：首次调用自动生效
- **统一鉴权**：使用 `DASHSCOPE_API_KEY` 即可访问全部 One Key MCP 服务
- **按量后付费**：部分服务提供免费额度，用完后转为按量计费

#### 自定义 MCP 部署方式

[自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md) 支持三种部署途径：

1. **使用脚本部署**：通过函数计算 FC 托管 npx（Node.js）/ uvx（Python）/ http（远程 SSE）方式的 MCP 服务
2. **从 AI 网关导入**：将已有的 RESTful API 封装为 MCP 服务
3. **从阿里云 OpenAPI 导入**：让大模型操作 OSS、ECS 等阿里云产品

自定义部署提供两种计费模式：

| 模式 | 部署费用 | 调用费率 | 适用场景 |
|------|----------|----------|----------|
| 基础模式 | 无 | 0.000156 元/秒 | 偶尔调用，可接受冷启动延迟 |
| 极速模式 | 0.000036 元/秒 | 0.000156 元/秒 | 频繁调用，需要低延迟 |

### Skill（技能包）

[Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md) 是可添加到智能体的能力包，智能体在对话中自动识别匹配任务并调用对应 Skill 处理。

- **官方 Skill**：平台预置，覆盖文件处理等通用场景，添加即用
- **自定义 Skill**：上传 ZIP 技能包创建，ZIP 包根目录须包含 `SKILL.md`（YAML frontmatter 定义 name 和 description），整包不超过 10 MB

---

## 关键参数与配置

### MCP 服务配置模板

```json
{
  "mcpServers": {
    "本地服务": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "@your_acc_name/your_pkg_name"],
      "env": { "YOUR_ENV_KEY": "YOUR_ENV_VALUE" }
    },
    "远程服务": {
      "type": "sse/streamableHttp",
      "url": "https://your-mcp-server/sse"
    }
  }
}
```

### SKILL.md 规范

```yaml
---
name: my-custom-skill
description: "功能描述，包含触发条件、适用场景和不适用场景。"
---
```

`description` 的质量直接影响智能体调用准确率，建议明确输入类型、支持操作、触发关键词及不适用场景。

---

## 使用方式

### 在智能体中使用

- **MCP**：在智能体配置中添加 MCP 服务（最多 5 个），大模型根据对话自动判断是否调用
- **Skill**：在应用配置的「技能」区域添加，智能体自动匹配任务并执行

### 在工作流中使用

每个 MCP 节点只能绑定一个工具，需手动指定输入参数。通常需要前置一个大模型节点将自然语言解析为工具所需的结构化参数。

### 外部调用

支持将 MCP 服务集成至第三方客户端或自有项目：

- **一键安装**：控制台支持快捷安装到 Qoder、Codex、Claude Code、Grok Build
- **手动添加**：复制 MCP 服务地址，配置请求头 `Authorization: Bearer ${DASHSCOPE_API_KEY}`
- **SDK 集成**：通过 MCP SDK + OpenAI SDK 编码调用，示例端点格式为 `https://dashscope.aliyuncs.com/api/v1/mcps/{ServerCode}/mcp`
- **CLI 管理**：`bl mcp list` 查看服务、`bl mcp call --target <名称>.<工具>` 直接调用

> **注意**：百炼 MCP 服务已从旧版 SSE 协议升级为 Streamable HTTP 协议。已开通的旧服务需在 MCP 广场取消开通后重新开通以完成升级。外部客户端连接时，`streamableHttp` 类型对应 POST `/mcp` 路径，`sse` 类型对应 GET `/sse` 路径，混用会导致 405/404 错误。

---

## 限制与注意事项

| 约束项 | 说明 |
|--------|------|
| 智能体 MCP 数量上限 | 单个智能体最多添加 5 个 MCP 服务 |
| 联网搜索限流 | 15 QPS，主账号与 RAM 子账号共享 |
| 联网搜索免费额度 | 2000 次，超出后 29 元/千次 |
| 自定义 Skill 包大小 | ≤ 10 MB |
| 自定义 MCP 可见性 | 仅限当前阿里云主账号及授权 RAM 用户 |
| 自定义 Skill 可见性 | 仅当前账号当前业务空间内可见，不支持跨账号共享 |
| 本地资源访问 | 云部署 MCP 无法访问用户本地文件/硬件/数据库 |
| 私有 npm 仓库 | 不支持，需发布到公共 npm 或改用 SSE 连接 |
| 版本更新 | npx/uvx 部署的 MCP 服务不会自动更新，需手动重新部署 |
| Skill 管理计费 | 上传/存储不收费，调用时按会话运行时费 + 模型调用费 + 工具调用费计费 |

> **注意**：自定义 MCP 服务部署后，仅支持修改服务名称和描述。如需变更部署方式、地域、安装方式或配置代码，必须先停止当前部署再重新部署。

## 来源文档

- [Store](../../raw/application-user-guide/agent-store.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-store)
- [MCP](../../raw/application-user-guide/agent-store/model-context-protocol.md) · [官网](https://help.aliyun.com/zh/model-studio/model-context-protocol)
- [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-introduction)
- [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/official-and-third-party-mcp)
- [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-mcp)
- [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-faq)
- [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-external-calls)
- [Skill](../../raw/application-user-guide/agent-store/skill.md) · [官网](https://help.aliyun.com/zh/model-studio/skill)
- [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/introduction-to-skill)



