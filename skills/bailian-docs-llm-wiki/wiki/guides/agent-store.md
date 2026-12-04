# agent store

Agent Store 是百炼平台的应用能力市场，为智能体（Agent）和工作流应用提供两类可复用的能力扩展：**MCP 服务**（连接外部工具与数据源）和 **Skill**（文件处理、数据分析等能力包）。两者均支持官方预置与自定义扩展，可在控制台一键添加到应用，也可通过 SDK、CLI 或 MCP API 在外部项目中调用。

## 能力构成

| 能力 | 定位 | 官方来源 | 自定义方式 |
| --- | --- | --- | --- |
| MCP 服务 | 通过 MCP 协议连接外部工具/API | MCP 广场 | 脚本部署、AI 网关导入、阿里云 OpenAPI 导入 |
| Skill | 智能体内置的任务处理能力包 | Skill 管理页官方 Skill | 上传 ZIP 技能包（含 `SKILL.md`） |

## MCP 服务

### 服务分类与鉴权

根据 [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)，MCP 服务分为广场 MCP 与自定义 MCP：

- **One Key MCP**：无需手动开通，首次调用自动生效；统一使用百炼 API Key（`DASHSCOPE_API_KEY`）鉴权，按量后付费，部分服务含免费额度。
- **需开通的广场 MCP**：在 MCP 广场点击「立即开通」后使用；部分服务需填写第三方服务商 API Key（如 Firecrawl、Notion、GitHub）。Amap Maps 试用无需填写 `AMAP_MAPS_API_KEY`。
- **自定义 MCP**：仅当前账号（及授权 RAM 用户）可见，托管于函数计算 FC。

敏感信息（第三方 API Key 等）在创建云部署 MCP Server 时通过 KMS 加密管理。

### 关键参数

**外部调用端点**

```
https://dashscope.aliyuncs.com/api/v1/mcps/<ServerCode>/mcp
Authorization: Bearer ${DASHSCOPE_API_KEY}
```

- 传输协议：`streamableHttp` 对应 `POST /mcp`；`sse` 对应 `GET /sse`。二者与 URL 路径必须匹配，否则报 405/404。
- 百炼 MCP 已从旧版 SSE 升级为 Streamable HTTP。**已开通的服务需先「取消开通」再「立即开通」**才能完成协议升级，否则外部调用可能连接失败。

**自定义部署配置项**（见 [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)）

| 配置项 | 取值 / 说明 |
| --- | --- |
| 安装方式 | `npx`（Node.js）、`uvx`（Python）、`http`（连接远程 MCP Server） |
| 部署方式 | 基础模式（按调用时长计费，有冷启动延迟）/ 极速模式（常驻，响应快） |
| 部署地域 | 建议靠近已有云服务，默认推荐「北京」 |
| MCP 服务配置 | 标准 `mcpServers` JSON，含 `command`/`args`/`env` 或 `type`/`url` |

部署后仅可编辑**服务名称**和**描述**；修改部署方式、地域、安装方式或服务配置必须先停止部署再重新部署。

**计费参考**

- 自定义部署基础模式：调用 0.000156 元/秒，无调用不计费。
- 自定义部署极速模式：部署 0.000036 元/秒 + 调用 0.000156 元/秒。
- 联网搜索（WebSearch）：免费额度 2000 次，超出后 29 元/千次，限流 15 QPS（主账号与 RAM 子账号共享）。
- 其他广场服务计费方式各异，以服务卡片说明为准。

### 使用方式

1. **智能体应用**：在应用配置中添加 MCP 服务，最多同时添加 **5 个**；由大模型根据对话自主决定是否调用及调用哪个工具。
2. **工作流应用**：每个 MCP 节点**只能绑定一个工具**，需手动指定输入参数。典型链路为「开始 → 大模型节点（提取参数）→ MCP 节点 → 大模型节点（总结）→ 输出」，前置大模型节点的 System Prompt 中需描述工具的输入输出 schema 以约束输出格式。
3. **第三方客户端**：控制台支持一键安装到 Qoder、Codex、Claude Code、Cursor；Cherry Studio、Cline 等需手动复制服务地址并添加 `Authorization` 请求头。
4. **SDK 集成**：`pip install openai mcp`，用 `streamablehttp_client` 连接 MCP Server，`list_tools()` 转换为 OpenAI function calling 格式后进入多轮工具调用循环。详见 [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md)。
5. **CLI / API**：`bl mcp list` 查看已开通服务，`bl mcp tools --server <ServerCode>` 列出工具，`bl mcp call --target <ServerCode>.<工具>` 直接调用；程序化管理可使用 MCP API。

> **注意**：[MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md) 中「MCP 服务不能在调用千问 API 时接入」指的是**千问 API 本身不提供 MCP 参数**；而 [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md) 的 SDK 示例是通过客户端侧的 function calling 循环把 MCP 工具喂给 `qwen-max`，两者并不冲突。自行编码时请采用后者模式。

## Skill

Skill 是可添加到智能体应用的能力包，智能体在对话中根据 `description` 自动匹配并调用，无需额外编码。详见 [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)。

### 官方 Skill

平台预置并统一维护（如 `xlsx`），无需配置，添加后即用；已添加到智能体的官方 Skill 会自动使用最新版本。最新列表见控制台 **Skill 管理** 页。

### 自定义 Skill

上传 ZIP 技能包，约束如下：

| 要求 | 说明 |
| --- | --- |
| 必须包含 `SKILL.md` | 位于 ZIP 根目录，定义元信息 |
| 大小 | 整包 ≤ 10 MB |
| 名称唯一 | `name` 不可与当前账号下已有 Skill 重名 |

`SKILL.md` 使用 YAML frontmatter：

```yaml
---
name: my-custom-skill
description: "Skill 的功能描述，包含触发条件、适用场景和不适用场景。"
---
```

- `name`：建议小写英文 + 连字符，如 `data-cleaner`。
- `description`：直接决定调用准确率，应写明**输入类型、支持操作、触发关键词、不适用场景**四要素。

上传后系统自动审查（约 2 分钟），通过后出现在「自定义 Skill」标签页。重新上传同名 ZIP 会创建新版本，已添加该 Skill 的智能体自动使用最新版本。

### 添加与测试

- 方式一：Skill 详情页 → **添加到智能体** → 选择应用。
- 方式二：智能体 **应用配置** → **技能** 区域 → Skill 右侧加号。

添加后在右侧对话窗格测试，例如「帮我创建一个包含本月销售数据的表格，按地区分列统计」应触发 `xlsx` Skill 并产出可下载的 .xlsx 文件。

## 限制和注意事项

**MCP**

- 云端 MCP 服务**无法访问用户本地资源**（文件、硬件、本地数据库），此类服务建议本地部署。
- 函数计算 FC **无固定出口公网 IP**，访问云数据库等远程资源需配置 IP 白名单或打通 VPC。
- 私有 npm 仓库的包不支持部署，需发布到公共 npm（Python 对应 PyPI），或改用远程连接方式。
- 通过 npx/uvx 部署的服务**不会自动跟随上游版本更新**，需手动重新部署。
- 第三方 MCP 服务可能被服务商修改或下线，平台不保证长期可用。
- 调用 MCP 会增加模型输入 Token（工具返回内容进入上下文），并可能间接增加输出 Token。
- 模型不调用工具或参数报错时，先优化提示词（明确工具名与能力），再考虑更换更强推理模型（如千问 3 系列）。

> **注意**：[MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md) 中「已部署在远程服务器：通过 SSE 连接」为旧版表述，当前自定义部署已支持 `streamableHttp`，新建服务应优先使用 Streamable HTTP。

> **注意**：联网搜索的免费额度在计费文档中表述为「2000 次」，而 FAQ 中提及「每月额度限制，额度用尽后自动停止」，两处口径不一致，实际额度与重置周期请以 MCP 广场服务卡片为准。

**Skill**

- 上传、存储、管理 Skill 不单独计费；调用时按会话运行时费、模型调用费、工具及 MCP 调用费计费。
- 自定义 Skill 仅在**当前账号的当前业务空间**内可见，不支持公开发布或跨账号共享；可通过下载 Skill 包接口导出 ZIP 后由其他账号上传。

**常见 MCP 错误码速查**（完整列表见 [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md)）

| 错误码 | 含义 | 首要排查方向 |
| --- | --- | --- |
| 11200044 / 45 | 连接被拒绝 / 连接超时 | 服务是否启动、防火墙与 IP 白名单 |
| 11200046 / 57 | 请求超时 / 初始化超时 | 基础模式冷启动，可切换极速模式；开 FC 日志 |
| 11200049 / 50 | 401 / 403 | 鉴权头缺失或权限不足 |
| 11200051 | 429 限流 | 降低频率，按 `Retry-After` 重试 |
| 11200054 / 58 / 59 | 协议错误 / 405 / 404 | `type` 与端点路径是否匹配（`sse`→`/sse`，`streamableHttp`→`/mcp`） |
| 11200055 | 会话不存在 | 下游服务重启或会话 ID 丢失 |

## 来源文档

- [MCP](../../raw/application-user-guide/agent-store/model-context-protocol.md)
- [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)
- [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)
- [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md)
- [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)
- [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md)
- [Skill](../../raw/application-user-guide/agent-store/skill.md)
- [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)


