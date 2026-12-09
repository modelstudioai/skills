# agent store

Agent Store 是阿里云百炼平台的能力市场，为智能体和工作流应用提供可复用的工具与技能扩展。它包含两大模块：**MCP（模型上下文协议）服务**用于接入外部工具和 API，**Skill（技能包）**用于赋予智能体文件处理、数据分析等专业能力。开发者无需为每个工具编写复杂接口，即可通过 Agent Store 快速增强应用功能。

## MCP 服务

### 服务类型

百炼支持两类 MCP 服务：

- **广场 MCP**：平台预置的官方及第三方服务，对所有账号可见
  - **One Key MCP**：无需手动开通，使用 `DASHSCOPE_API_KEY` 直接调用，按量后付费
  - **需开通的广场 MCP**：需在控制台手动开通，部分服务需要填写第三方 API Key
  
- **自定义 MCP**：仅当前账号可见，支持三种部署方式：
  - 使用脚本部署（npx/uvx/http）
  - 从 AI 网关导入 RESTful API
  - 从阿里云 OpenAPI 导入云产品操作能力

详见 [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md) 和 [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)。

### 关键参数与配置

#### One Key MCP 鉴权

所有 One Key MCP 服务统一使用百炼 API Key 鉴权：

```bash
export DASHSCOPE_API_KEY="your-api-key"
```

请求头格式：
```
Authorization: Bearer ${DASHSCOPE_API_KEY}
```

#### 自定义 MCP 部署配置

使用脚本部署时，需提供标准 MCP 配置代码：

```json
{
  "mcpServers": {
    "服务名称": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "@package/name"],
      "env": {
        "ENV_KEY": "ENV_VALUE"
      }
    }
  }
}
```

远程服务配置：
```json
{
  "mcpServers": {
    "远程服务": {
      "type": "sse/streamableHttp",
      "url": "https://your-server/sse"
    }
  }
}
```

> **注意**：百炼已从旧版 SSE 协议升级为 Streamable HTTP 协议。已开通的服务需取消开通后重新开通以升级协议。

### 计费模式

#### 广场 MCP

- **联网搜索 MCP**：免费额度 2000 次，超出后 29 元/千次，限流 15 QPS
- 其他服务计费标准因服务而异，详见各服务详情页

#### 自定义部署 MCP

| 模式 | 部署费用 | 调用费率 | 适用场景 |
|------|---------|---------|---------|
| 基础模式 | 无 | 0.000156 元/秒 | 偶尔调用，可接受启动延迟 |
| 极速模式 | 0.000036 元/秒 | 0.000156 元/秒 | 频繁调用，需快速响应 |

### 使用方式

#### 在智能体中集成

1. 创建智能体应用
2. 在配置面板添加 MCP 服务（最多 5 个）
3. 大模型根据对话自动判断是否调用

示例场景：
- 路程规划：添加 Amap Maps MCP
- 逻辑推理：添加 Sequential Thinking MCP
- 数据可视化：组合 Amap Maps + QuickChart MCP

#### 在工作流中集成

工作流中每个 MCP 节点只能使用一个工具，需手动指定输入输出参数：

1. 拖入 MCP 节点，选择具体工具
2. 配置输入参数（通常需前置大模型节点提取参数）
3. 将输出传递给下游节点

详见 [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)。

#### 外部调用

支持两种外部集成方式：

**集成至第三方应用**：
- 一键安装：Qoder、Codex、Claude Code、Grok Build
- 手动添加：Cherry Studio、Cline 等客户端

**通过 SDK 开发集成**：

```python
from mcp.client.streamable_http import streamablehttp_client
from mcp import ClientSession

mcp_url = "https://dashscope.aliyuncs.com/api/v1/mcps/WebSearch/mcp"
headers = {"Authorization": f"Bearer {api_key}"}

async with streamablehttp_client(mcp_url, headers=headers) as (read, write, _):
    async with ClientSession(read, write) as session:
        await session.initialize()
        tools = await session.list_tools()
        result = await session.call_tool("tool_name", args)
```

完整示例见 [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md)。

### 限制与注意事项

- **网络访问**：自定义 MCP 托管在函数计算 FC，无固定出口 IP，访问云数据库需配置 IP 白名单或 VPC 打通
- **本地资源**：不支持访问用户本地文件、硬件等资源
- **私有仓库**：暂不支持私有 npm 仓库，需发布到公共仓库或使用 SSE 连接
- **版本更新**：npx/uvx 部署的服务不会自动更新，需手动重新部署
- **权限隔离**：自定义 MCP 仅限主账号及授权 RAM 用户访问
- **智能体限制**：单个智能体最多添加 5 个 MCP 服务

常见错误码：
- `11200044`：连接被拒绝，检查服务是否启动
- `11200046`：请求超时，可切换极速模式减少冷启动
- `11200049`：认证失败，检查 API Key 配置
- `11200051`：限流，降低调用频率

完整错误码列表见 [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md)。

## Skill 技能包

### 功能概述

Skill 是可添加到智能体的能力包，让智能体自动处理特定任务（如文件处理、数据分析），无需额外编码。

两类 Skill：
- **官方 Skill**：平台预置，覆盖常见文件处理场景，添加即用
- **自定义 Skill**：上传 ZIP 技能包创建，适用于特定业务场景

### 创建自定义 Skill

#### ZIP 包要求

| 要求 | 说明 |
|------|------|
| 必须包含 SKILL.md | 根目录下定义 Skill 元信息 |
| 大小限制 | 不超过 10 MB |
| 名称唯一 | 不可与当前账号已有 Skill 重名 |

#### SKILL.md 规范

使用 YAML frontmatter 定义：

```yaml
---
name: my-custom-skill
description: "Skill 功能描述，包含触发条件、适用场景和不适用场景"
---
```

**description 编写建议**：
1. 明确支持的输入类型（文件格式、数据类型）
2. 列出可执行的操作
3. 包含触发关键词
4. 标注不适用场景

示例（xlsx Skill）：
```yaml
---
name: xlsx
description: "Use this skill any time a spreadsheet file is the primary input or output. Support .xlsx, .xlsm, .csv, .tsv files. Operations: read, edit, create, format conversion, data cleaning. Do NOT trigger when deliverable is Word, HTML, or Python script."
---
```

#### 上传流程

1. 进入 **Skill 管理** → **自定义 Skill**
2. 上传 ZIP 包
3. 系统自动审查（约 2 分钟）
4. 审查通过后即可添加到智能体

更新 Skill：重新上传同名 ZIP 包，系统创建新版本，已添加的智能体自动使用最新版。

### 使用方式

两种添加方式：
1. **从 Skill 详情页**：点击"添加到智能体"，选择目标应用
2. **从应用配置**：在技能区域点击加号，选择 Skill

添加后，智能体在对话中遇到匹配任务时自动调用 Skill。

测试示例：
```
用户：帮我创建一个包含本月销售数据的表格，按地区分列统计
智能体：[调用 xlsx Skill] 生成 .xlsx 文件并提供下载
```

### 计费与限制

- **管理费用**：上传、存储和管理 Skill 不单独计费
- **调用费用**：按实际发生的会话运行时费、模型调用费和工具调用费计费
- **可见范围**：自定义 Skill 仅在当前账号的当前业务空间可见，不支持跨账号共享
- **导出方式**：可通过 API 下载 Skill 包，由其他账号上传创建

详见 [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)。

## CLI 支持

百炼 CLI 提供 MCP 和 Skill 的命令行管理能力：

```bash
# MCP 管理
bl mcp list                          # 查看已激活服务
bl mcp tools --server <ServerCode>   # 列出可用工具
bl mcp call --target <Server>.<Tool> # 直接调用工具

# Skill 管理
bl skill install <skill-name>        # 安装 Skill
bl skill list                        # 查看已安装 Skill
bl skill update <skill-name>         # 更新 Skill
bl skill remove <skill-name>         # 移除 Skill
```

## 最佳实践

1. **优先使用 One Key MCP**：无需开通，统一鉴权，按量计费
2. **合理选择部署模式**：低频调用用基础模式节省成本，高频调用用极速模式提升响应
3. **优化 Skill description**：详细描述触发条件和适用场景，提高调用准确率
4. **工作流参数提取**：使用 MCP 节点前，先用大模型节点将自然语言转换为结构化参数
5. **错误排查**：开启函数计算日志服务，便于实时查看运行状态和排查错误

## 来源文档

- [MCP](../../raw/application-user-guide/agent-store/model-context-protocol.md) · [官网](https://help.aliyun.com/zh/model-studio/model-context-protocol)
- [Store](../../raw/application-user-guide/agent-store.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-store)
- [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-introduction)
- [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-mcp)
- [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/official-and-third-party-mcp)
- [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-external-calls)
- [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-faq)
- [Skill](../../raw/application-user-guide/agent-store/skill.md) · [官网](https://help.aliyun.com/zh/model-studio/skill)
- [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/introduction-to-skill)


