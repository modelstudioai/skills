# agent store

Agent Store 是阿里云百炼平台的能力市场，包含 **MCP（模型上下文协议）服务**和 **Skill（技能包）**两大模块。开发者可通过 Agent Store 为智能体和工作流应用快速接入外部工具与专业能力，无需逐一编写接口代码。MCP 服务支持广场一键开通、自定义部署及外部 SDK 调用；Skill 则以 ZIP 技能包形式挂载到智能体，实现文件处理、数据分析等任务的自动识别与执行。

---

## MCP 服务

### 概述

MCP（Model Context Protocol）是 Anthropic 提出的开源标准协议，用于搭建大模型与外部工具之间的信息传递通道。百炼平台基于该协议提供统一的工具接入层，详见 [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)。

### 服务分类

| 类别 | 说明 | 可见范围 |
|------|------|----------|
| **One Key MCP** | 无需手动开通，使用 `DASHSCOPE_API_KEY` 直接鉴权，按量后付费 | 全部账号 |
| **需开通的广场 MCP** | 需在 MCP 广场手动开通，部分服务需填写第三方 API Key | 全部账号 |
| **自定义 MCP** | 通过脚本部署、AI 网关导入或阿里云 OpenAPI 导入 | 仅当前账号 |

### One Key Service 机制

- **统一鉴权**：一个百炼 API Key 即可访问所有 One Key MCP 服务，无需为每个服务单独获取密钥。
- **首次调用自动生效**：无需预开通或订阅。
- **免费额度**：部分服务提供免费额度（如联网搜索 2000 次），用完后转为按量计费。

### 关键参数与计费

#### 广场 MCP 示例：联网搜索

| 参数 | 值 |
|------|-----|
| 免费额度 | 2000 次 |
| 超额费率 | 29 元/千次 |
| QPS 限制 | 15（主账号与 RAM 子账号共享） |

#### 自定义部署 MCP 计费

| 模式 | 部署费 | 调用费 | 适用场景 |
|------|--------|--------|----------|
| **基础模式** | 无 | 0.000156 元/秒 | 偶尔调用，可接受冷启动延迟 |
| **极速模式** | 0.000036 元/秒 | 0.000156 元/秒 | 高频调用，需持续在线 |

### 自定义 MCP 部署方式

根据 [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)，支持三种部署途径：

1. **使用脚本部署**：将遵循 MCP 协议的代码包托管到函数计算 FC。支持 `npx`（Node.js）、`uvx`（Python）和 `http`（远程连接）。配置模板：

```json
{
  "mcpServers": {
    "本地 MCP 服务": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "@your_acc_name/your_pkg_name"],
      "env": { "YOUR_ENV_KEY": "YOUR_ENV_VALUE" }
    },
    "远程 MCP 服务": {
      "type": "sse/streamableHttp",
      "url": "https://your-mcp-server/sse"
    }
  }
}
```

2. **从 AI 网关导入**：将已有的 RESTful API 通过 AI 网关封装为 MCP 服务后导入百炼。
3. **从阿里云 OpenAPI 导入**：将 OSS、ECS 等阿里云产品的 OpenAPI 发布为 MCP 服务，需配置 RAM 角色和权限策略。

> **注意**：部署后仅支持编辑服务名称和描述。修改部署方式、地域、安装方式或配置代码必须先停止当前部署再重新部署。npx/uvx 部署的服务版本更新后不会自动同步，需手动重新部署。

### 在智能体与工作流中使用

- **智能体应用**：最多可同时添加 **5 个 MCP 服务**，大模型根据对话内容自动判断是否调用。
- **工作流应用**：每个 MCP 节点只能绑定一个工具，需手动指定输入输出参数。通常需要前置一个大模型节点将自然语言解析为工具所需的结构化参数。

详细配置步骤参见 [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)。

### 外部调用

百炼 MCP 服务支持集成至第三方应用和个人项目，详见 [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md)：

- **一键安装客户端**：Qoder、Codex、Claude Code、Grok Build。
- **手动添加**：Cherry Studio、Cline 等客户端需复制 MCP 服务地址，类型选择 Streamable HTTP（地址以 `/sse` 结尾时选 SSE），请求头添加 `Authorization: Bearer ${DASHSCOPE_API_KEY}`。
- **SDK 集成**：通过 MCP SDK + OpenAI SDK 编码调用，示例端点：`https://dashscope.aliyuncs.com/api/v1/mcps/WebSearch/mcp`。
- **CLI 管理**：`bl mcp list` 查看已激活服务，`bl mcp tools --server <Server Code>` 列出工具，`bl mcp call --target <Server Code>.<工具>` 直接调用。

> **注意**：百炼 MCP 服务已从旧版 SSE 协议升级为 Streamable HTTP 协议。已开通的旧版服务需先取消开通再重新开通以完成升级。配置中 `type` 与端点路径必须匹配：`"sse"` 对应 `/sse`，`"streamableHttp"` 对应 `/mcp`，否则会出现 405/404 错误。

---

## Skill（技能包）

### 概述

Skill 是可添加到智能体应用的能力包，智能体在对话中自动识别匹配任务并调用对应 Skill 处理，无需额外编码。分为**官方 Skill**（平台预置，如 xlsx 处理）和**自定义 Skill**（上传 ZIP 技能包）。

### 自定义 Skill 规范

ZIP 技能包要求：

| 约束 | 说明 |
|------|------|
| 必须包含 `SKILL.md` | 根目录下，定义元信息 |
| 大小上限 | 10 MB |
| 名称唯一 | `name` 字段不可与当前账号下已有 Skill 重名 |

`SKILL.md` 格式（YAML frontmatter）：

```yaml
---
name: my-custom-skill
description: "触发条件、适用场景和不适用场景的描述"
---
```

`description` 的质量直接影响智能体的调用准确率，建议明确：适用的输入类型、支持的操作、触发关键词、不适用场景。

### 使用方式

1. **上传创建**：控制台 → Skill 管理 → 自定义 Skill → 上传 ZIP，系统自动审查（约 2 分钟）。
2. **添加到智能体**：从 Skill 详情页点击"添加到智能体"，或在应用配置的"技能"区域添加。
3. **版本更新**：重新上传同名 ZIP 包即创建新版本，已关联的智能体自动使用最新版本。

### 计费

Skill 管理本身不收费。调用时按实际发生的会话运行时费、模型调用费和工具/MCP 调用费计费。

---

## 限制与注意事项

1. **MCP 服务可用性**：第三方 MCP 服务商可能修改或关闭服务，百炼仅提供获取渠道，不保证持续可用。
2. **本地资源不可达**：云端托管的 MCP 服务无法访问用户本地文件、硬件或本地数据库。需要本地资源的服务应在本地部署。
3. **私有 npm 仓库不支持**：自定义部署仅支持公共 npm/PyPI 仓库，私有仓库需改用 http/SSE 连接方式。
4. **网络出口 IP 不固定**：函数计算 FC 托管的 MCP 服务无固定公网 IP，访问云数据库等远程资源需配置 VPC 打通或动态白名单。
5. **数据安全**：敏感数据（如第三方 API Key）在云部署 MCP Server 创建时使用 KMS 加密管理。
6. **Skill 跨账号共享**：自定义 Skill 仅当前账号当前业务空间可见，不支持公开发布。跨账号使用需导出 ZIP 后由目标账号重新上传。
7. **模型调用 MCP 失败排查**：若模型正常对话但未触发 MCP 调用，需在提示词中明确工具名称和能力描述，帮助模型准确匹配。

## 来源文档

- [MCP](../../raw/application-user-guide/agent-store/model-context-protocol.md) · [官网](https://help.aliyun.com/zh/model-studio/model-context-protocol)
- [Store](../../raw/application-user-guide/agent-store.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-store)
- [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-introduction)
- [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/official-and-third-party-mcp)
- [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-mcp)
- [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-external-calls)
- [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-faq)
- [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/introduction-to-skill)
- [Skill](../../raw/application-user-guide/agent-store/skill.md) · [官网](https://help.aliyun.com/zh/model-studio/skill)


