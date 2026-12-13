# agent store

Agent Store 是百炼平台的应用能力市场，当前包含 **MCP**（模型上下文协议服务）与 **Skill**（智能体能力包）两类资源。开发者可在 MCP 广场开通或自建 MCP 服务、在 Skill 管理中选用官方或自定义 Skill，并将其挂载到智能体、工作流应用，或通过 Endpoint / SDK / CLI 在平台外部调用。本页汇总服务类型、关键配置参数、接入方式与已知限制。

## 组成与入口

| 模块 | 内容 | 控制台入口 |
| --- | --- | --- |
| MCP | 广场 MCP（官方/第三方）、自定义 MCP | MCP 广场、MCP 管理 |
| Skill | 官方 Skill、自定义 Skill（ZIP 包） | Skill 管理 |

目录结构见 [Store](../../raw/application-user-guide/agent-store.md)。

## MCP 服务

MCP 用于打通大模型与外部工具，避免为每个工具单独编写接口。协议本身是 Anthropic 提出的开源标准，实现细节参考 MCP 官网。

### 服务分类与鉴权

按可见性与来源划分（见 [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)）：

- **广场 MCP**：对全部账号可见，分两类：
  - **One Key MCP**：无需手动开通，首次调用自动生效；统一使用百炼 API Key（`DASHSCOPE_API_KEY`）鉴权；按量后付费，有免费额度的服务首次调用自动激活。典型代表：联网搜索（WebSearch）。
  - **需开通的广场 MCP**：在 MCP 广场点击「立即开通 → 确认开通」后使用，部分服务需填写第三方服务商 API Key（如 Firecrawl、Notion、GitHub）。Amap Maps 试用无需填写 `AMAP_MAPS_API_KEY`，商业化定制可填自有 Key。
- **自定义 MCP**：仅当前账号（及授权 RAM 用户）可见，支持脚本部署、AI 网关导入、阿里云 OpenAPI 导入。

敏感信息（第三方 API Key 等）在云部署 MCP Server 创建时通过 KMS 加密管理。

### 自定义部署方式

详见 [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)。

| 方式 | 面向对象 | 前置条件 |
| --- | --- | --- |
| 使用脚本部署 | 已有 MCP 代码包（自研或开源） | 由函数计算 FC 托管；npx（Node.js）/ uvx（Python）/ http（远程） |
| 从 AI 网关导入 | 现成的非 MCP RESTful API | 已在 AI 网关托管 MCP 服务 |
| 从阿里云 OpenAPI 导入 | 操作 OSS / ECS 等云资源 | 已在 OpenAPI 开发者门户创建 MCP 服务，并配置 RAM 角色与权限策略 |

**脚本部署关键配置项**

| 配置项 | 说明 |
| --- | --- |
| 服务名称 / 描述 | 仅用于区分服务，不影响模型判断与调用 |
| 安装方式 | `npx` / `uvx`（本地 stdio 托管）、`http`（连接远程服务） |
| 部署方式 | 基础模式（按需启动，有冷启动延迟）/ 极速模式（常驻，响应快、成本高），仅 npx/uvx |
| 部署地域 | 建议靠近已有云服务，不确定时选「北京」，仅 npx/uvx |
| MCP 服务配置 | JSON 配置代码，见下方模板 |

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

`type` 必须与端点路径匹配：`sse` → GET `/sse`，`streamableHttp` → POST `/mcp`，否则会出现 405 / 404 / 协议解析错误。

部署后仅可编辑**服务名称**和**描述**；修改部署方式、地域、安装方式或服务配置，必须先停止当前部署再重新部署。Java 实现的 MCP 服务需自行部署到函数计算，再以 http 方式托管。

### 在智能体与工作流中使用

参考 [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)：

- **智能体应用**：最多同时添加 **5 个 MCP 服务**，由大模型根据对话自行决定是否调用、调用哪个服务，可多服务组合（如 Amap Maps + QuickChart 完成天气查询与绘图）。
- **工作流应用**：每个 MCP 节点**只能绑定一个工具**，需手动指定输入参数并将输出传递给下游节点。典型编排：
  1. 开始节点（保留系统变量 `query`）；
  2. 大模型节点「信息提取」：在 System Prompt 中写明目标工具的名称、描述、输入输出 schema，约束模型只输出参数值（如城市名）；
  3. MCP 节点：选择工具（如 `maps_weather`），输入设为「引用：信息提取/result」；
  4. 大模型节点「信息总结」：将工具结果整理为自然语言；
  5. 结束节点输出「信息总结/result」。

> **注意**：只绑定单个工具（如 `maps_weather`）的工作流无法回答与该工具无关的问题；通用问答场景应使用智能体应用。

### 外部调用

详见 [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md)。

- **一键安装客户端**：Qoder、Codex、Claude Code、Grok Build。在服务详情页「安装 → 客户端」复制命令，将 `${DASHSCOPE_API_KEY}` 替换为真实 Key 或先设置同名环境变量。
- **手动添加客户端**（Cherry Studio、Cline 等）：复制 MCP 服务地址，类型选 Streamable HTTP（地址以 `/sse` 结尾时选 SSE），请求头添加 `Authorization: Bearer ${DASHSCOPE_API_KEY}`。
- **SDK 集成**：`pip install openai mcp`，用 MCP SDK 拉取工具列表并转成 OpenAI function calling 格式，再由模型驱动多轮工具调用：

```python
mcp_url = "https://dashscope.aliyuncs.com/api/v1/mcps/WebSearch/mcp"
headers = {"Authorization": f"Bearer {os.getenv('DASHSCOPE_API_KEY')}"}
async with streamablehttp_client(mcp_url, headers=headers) as (read, write, _):
    async with ClientSession(read, write) as session:
        await session.initialize()
        tools = (await session.list_tools()).tools
        # 转 OpenAI tools → client.chat.completions.create(model="qwen-max", tools=...)
        # 收到 tool_calls 后 await session.call_tool(name, args)，结果以 role="tool" 回传
```

模型侧使用 OpenAI 兼容端点 `https://dashscope.aliyuncs.com/compatible-mode/v1`。

- **CLI**：`bl mcp list` 查看已开通服务，`bl mcp tools --server <Server Code>` 列出工具，`bl mcp call --target <Server Code>.<工具>` 直接调用。
- **API**：通过 MCP API 查询、创建、开通、启停服务与调用工具。

> **注意**：百炼 MCP 服务已从旧版 SSE 协议升级为 Streamable HTTP。此前已开通的服务需在广场「取消开通 → 立即开通」重新开通才能升级，否则外部调用可能连接失败。[MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md) 中「远程服务通过 SSE 连接」的表述属于旧协议描述，新建服务应优先使用 Streamable HTTP。

### 计费

| 类型 | 计费 |
| --- | --- |
| One Key MCP | 按实际调用量后付费，无需预付或资源包；部分服务含免费额度 |
| 联网搜索 WebSearch | 免费额度 2000 次，用尽后 29 元/千次；限流 15 QPS（主账号与 RAM 子账号共享） |
| 其他广场 MCP | 因服务而异，以广场服务卡片为准；部分由第三方通过云市场提供并推送计量数据 |
| 自定义部署 · 基础模式 | 部署费 0；调用 0.000156 元/秒，无调用不计费 |
| 自定义部署 · 极速模式 | 部署 0.000036 元/秒（无调用也计）+ 调用 0.000156 元/秒 |

> **注意**：自定义部署配置界面将基础模式标注为「按次计费」，但 [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md) 的计费说明为**按调用时长（秒）计费**，以计费说明为准。此外，外部调用文档提到联网搜索存在「每月额度限制，额度用尽后自动停止」，与「2000 次免费额度用尽后转按量计费」的描述不一致，实际行为请以控制台服务卡片与账单为准。

## Skill

Skill 是可添加到智能体应用的能力包，让智能体在对话中自动识别并处理特定任务（文件处理、数据分析等），无需额外编码。详见 [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)。

- **官方 Skill**：平台预置并统一维护，无需配置，添加后自动使用最新版本（如 `xlsx`）。列表在 Skill 管理页持续更新。
- **自定义 Skill**：上传 ZIP 技能包创建，仅当前账号的当前业务空间可见。

### ZIP 包与 SKILL.md 规范

| 要求 | 说明 |
| --- | --- |
| 必须包含 `SKILL.md` | 位于 ZIP 根目录，定义元信息 |
| 大小限制 | 整包 ≤ 10 MB |
| 名称唯一 | `name` 不可与当前账号下已有 Skill 重名 |

```yaml
---
name: my-custom-skill
description: "Skill 的功能描述，包含触发条件、适用场景和不适用场景。"
---
```

`name`、`description` 均为必填。`name` 建议小写英文加连字符；`description` 直接决定调用准确率，应写明：适用输入类型（文件格式/数据类型）、支持的操作、触发关键词、**不适用场景**（避免误触发）。

### 创建、更新与挂载

1. Skill 管理 → 右上角「自定义 Skill」→ 上传 ZIP → 确认。
2. 系统自动审查，约 2 分钟；通过后出现在「自定义 Skill」页，未通过按提示修改 `SKILL.md` 重传。
3. 重新上传**同名** ZIP 即创建新版本，审查通过后已挂载该 Skill 的智能体自动使用最新版本。
4. 挂载方式二选一：Skill 详情页「添加到智能体」，或在应用配置页「技能」区域点击加号添加。
5. 在应用配置页右侧对话窗格测试，例如「帮我创建一个包含本月销售数据的表格，按地区分列统计」，智能体调用 xlsx Skill 生成 .xlsx 并提供下载。

详情页「概览」可切换历史版本，「更新记录」展示各版本发布时间与变更内容。CLI 亦支持本地 Skill 的安装、查看、更新与移除。

**计费**：Skill 的上传、存储、管理无独立计费项；调用时按会话运行时费、模型调用费、工具及 MCP 调用费计费。

## 限制与注意事项

**MCP**

- 智能体最多同时添加 5 个 MCP 服务；工作流每个 MCP 节点仅一个工具。
- 云端 MCP **无法访问用户本地资源**（文件、硬件、本地数据库），此类服务应在本地部署。
- 函数计算 FC 托管**无固定出口公网 IP**，访问云数据库等远程资源需配置 FC IP 白名单或打通 VPC。
- 私有 npm 仓库的包暂不支持部署，需发布到公共 npm（Node.js）或 PyPI（Python），或改用远程连接方式。
- npx/uvx 部署的服务**不会自动跟随上游版本更新**，需手动重新部署。
- 并非所有开源 MCP 服务都提供 npx/uvx/http 配置，缺少配置代码则无法直接部署；部署前务必核实来源与源码，防范钓鱼攻击。
- 百炼仅提供获取渠道，不保证第三方 MCP 服务长期可用。
- 模型能正常对话但未调用 MCP 时，在提示词中明确工具名称与能力（例如「调用 Amap Maps MCP 服务规划杭州到上海的自驾路线」）。
- 连接失败优先排查：服务未开通/未升级协议、API Key 无效、免费额度用尽。

**Skill**

- 自定义 Skill 暂不支持公开发布或跨账号共享；跨账号使用需通过 Skill 版本下载接口导出 ZIP，由目标账号重新上传。

**常见错误码**（完整列表见 [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md)）

| 错误码 | 含义 | 首要排查方向 |
| --- | --- | --- |
| 11200044 / 11200045 | 连接被拒绝 / 连接超时 | 服务是否启动、端口与防火墙、IP 白名单 |
| 11200046 / 11200057 | 请求超时 / 初始化超时 | 冷启动延迟，可切极速模式；开启 FC 日志服务 |
| 11200049 / 11200050 | 401 / 403 | 鉴权头缺失或过期、账号权限不足 |
| 11200051 | 429 限流 | 降低频率，按 `Retry-After` 重试或申请配额 |
| 11200054 / 11200058 / 11200059 | 协议错误 / 405 / 404 | `type` 与端点路径不匹配（`sse`→`/sse`，`streamableHttp`→`/mcp`） |
| 11200055 | 会话不存在 | 下游服务重启或路由未命中同一实例 |

> **注意**：外部调用文档中「Grok Build」的安装链接指向 `cursor.com`，与其他客户端命名不一致，疑为文档笔误；安装时请以 MCP 服务详情页「安装」区域给出的客户端图标与命令为准。

## 来源文档

- [Store](../../raw/application-user-guide/agent-store.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-store)
- [MCP](../../raw/application-user-guide/agent-store/model-context-protocol.md) · [官网](https://help.aliyun.com/zh/model-studio/model-context-protocol)
- [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/official-and-third-party-mcp)
- [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-introduction)
- [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-mcp)
- [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-external-calls)
- [Skill](../../raw/application-user-guide/agent-store/skill.md) · [官网](https://help.aliyun.com/zh/model-studio/skill)
- [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-faq)
- [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/introduction-to-skill)


