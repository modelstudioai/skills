# agent store

Agent Store（百炼控制台中的 Store）是阿里云百炼提供的能力市场，目前包含 **MCP**（模型上下文协议服务）与 **Skill**（智能体能力包）两大类。开发者可以从广场直接获取第三方工具能力，也可以部署自有 MCP 服务或上传自定义 Skill，并将其挂载到智能体、工作流应用中，或通过 Endpoint / SDK / CLI 在外部项目中调用。目录结构见 [Store](../../raw/application-user-guide/agent-store.md)。

## 一、组成与能力概览

| 类别 | 内容 | 可见范围 | 典型用途 |
| --- | --- | --- | --- |
| 广场 MCP | 官方及第三方上架的 MCP 服务（One Key MCP / 需开通 MCP） | 全部账号 | 联网搜索、地图、图表、逻辑推理等外部工具 |
| 自定义 MCP | 脚本部署（FC 托管）、AI 网关导入、阿里云 OpenAPI 导入 | 仅当前账号 | 自有服务、内部 RESTful API、云资源操作 |
| 官方 Skill | 平台预置能力包（如 xlsx 等文件处理） | 平台统一维护 | 文件处理、数据分析 |
| 自定义 Skill | 上传 ZIP 技能包 | 当前账号当前业务空间 | 行业数据处理、自定义格式解析 |

MCP 子文档索引见 [MCP](../../raw/application-user-guide/agent-store/model-context-protocol.md)，Skill 说明见 [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)。

## 二、MCP 服务

### 2.1 服务分类与鉴权

- **One Key MCP**：广场中带 One Key 标识的服务，无需手动开通，首次调用自动生效；统一使用百炼 API Key（`DASHSCOPE_API_KEY`）鉴权，按量后付费，免费额度首次调用自动激活。
- **需开通的广场 MCP**：需在 MCP 广场点击「立即开通 → 确认开通」；部分服务需填写第三方服务商 API Key（如 Firecrawl、Notion、GitHub）。Amap Maps 由百炼部署云端试用实例，试用无需填写 `AMAP_MAPS_API_KEY`。
- **自定义 MCP**：仅当前阿里云主账号及授权 RAM 用户可见，不会被其他账号使用。

敏感信息（如第三方 API Key）在云部署 MCP Server 创建时通过 KMS 加密管理。详见 [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)。

> **注意**：[官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md) 开篇表述为「官方 MCP 服务开通后即可使用」，但同文与 [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md) 明确 One Key MCP 无需开通。以「是否带 One Key 标识」为准判断是否需要手动开通。

### 2.2 关键参数与计费

**广场 MCP**：计费模式因服务而异，以 MCP 广场服务卡片为准；部分服务由第三方通过云市场提供，计量数据由服务商推送。

以联网搜索（WebSearch）为例：

| 项 | 值 |
| --- | --- |
| 是否 One Key | 是，无需手动开通 |
| 免费额度 | 2000 次 |
| 超出计费 | 29 元 / 千次 |
| 限流 | 15 QPS（主账号与 RAM 子账号共享） |
| Endpoint | `https://dashscope.aliyuncs.com/api/v1/mcps/WebSearch/mcp` |

> **注意**：[模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md) 说明联网搜索额度用尽后转为按量计费（29 元/千次），而 [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md) 的常见问题称「部分 MCP（如联网搜索）存在每月额度限制，额度用尽后自动停止」。两处口径不一致，实际以控制台服务卡片与账单为准。

**自定义部署 MCP（npx/uvx，FC 托管）**：

| 模式 | 部署费用 | 调用费用 | 适用场景 |
| --- | --- | --- | --- |
| 基础模式 | 无 | 0.000156 元/秒（按调用时长） | 偶发调用，可容忍冷启动延迟 |
| 极速模式 | 0.000036 元/秒（按部署时长，常驻计费） | 0.000156 元/秒 | 高频调用、要求低延迟 |

无调用时基础模式不计费；FC 日志服务另行计费。

### 2.3 传输协议

百炼 MCP 已从旧版 **SSE** 升级为 **Streamable HTTP**。已开通的旧服务需在服务详情页「取消开通 → 立即开通 → 确认开通」完成协议升级，否则外部调用可能连接失败。

配置中的 `type` 必须与端点路径匹配：

- `"sse"` → `GET /sse`
- `"streamableHttp"` → `POST /mcp`

> **注意**：[MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md) 中「已部署在远程服务器：通过 SSE 连接」为旧版表述；新建服务优先使用 Streamable HTTP，SSE 仅用于兼容以 `/sse` 结尾的存量端点。

## 三、使用方式

### 3.1 智能体应用

创建智能体后在配置中添加 MCP 服务，**单个智能体最多添加 5 个 MCP 服务**。大模型根据对话内容自主判断是否调用、调用哪个工具，可多轮串联多个服务（如 Amap Maps + QuickChart 完成天气查询与图表绘制）。

### 3.2 工作流应用

**每个 MCP 节点只能绑定一个工具**，需手动指定输入参数并传递输出。典型链路：

```
开始节点(query) → 大模型节点「信息提取」 → MCP 节点(maps_weather)
              → 大模型节点「信息总结」 → 结束节点
```

关键点：在「信息提取」节点的 System Prompt 中写明目标工具的名称、描述、输入输出 schema，约束模型只输出工具所需的参数（如城市名），MCP 节点输入设为「引用：信息提取/result」。

### 3.3 外部调用

**一键安装客户端**：服务详情页「安装 → 客户端」，支持 Qoder、Codex、Claude Code、Grok Build，复制安装命令后替换 `${DASHSCOPE_API_KEY}` 或预先设置同名环境变量。

**手动添加**（Cherry Studio、Cline 等暂不支持一键安装）：复制 MCP 服务地址，类型选 Streamable HTTP（地址以 `/sse` 结尾时选 SSE），请求头添加：

```
Authorization: Bearer ${DASHSCOPE_API_KEY}
```

**SDK 集成**：`pip install openai mcp`，用 MCP SDK 连接 Server 拉取工具列表，转换为 OpenAI function calling 格式后交给百炼 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)做多轮工具调用。核心片段（完整示例见 [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md)）：

```python
from mcp.client.streamable_http import streamablehttp_client
from mcp import ClientSession

mcp_url = "https://dashscope.aliyuncs.com/api/v1/mcps/WebSearch/mcp"
headers = {"Authorization": f"Bearer {api_key}"}
async with streamablehttp_client(mcp_url, headers=headers) as (read, write, _):
    async with ClientSession(read, write) as session:
        await session.initialize()
        tools = (await session.list_tools()).tools
        # tool.inputSchema → OpenAI tools[].function.parameters
        result = await session.call_tool(name, args)
```

模型侧 `base_url` 使用 `https://dashscope.aliyuncs.com/compatible-mode/v1`。

### 3.4 CLI 与 API

```bash
bl mcp list                              # 查看已开通/已激活服务
bl mcp tools --server <Server Code>      # 列出服务的工具
bl mcp call --target <Server Code>.<工具> # 直接调用工具
```

需要程序化管理（查询、创建、开通、启停、调用工具）时使用 MCP API；Skill 亦可通过 CLI 安装、查看、更新与移除。

## 四、自定义 MCP 部署

三种方式（详见 [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)）：

1. **使用脚本部署**：面向代码包，由函数计算 FC 托管。
   - 安装方式：`npx`（Node.js）、`uvx`（Python）、`http`（连接已有远程 Server）。
   - 配置项：服务名称/描述、安装方式、部署方式（基础/极速）、部署地域（建议靠近既有云服务，默认推荐北京）、MCP 服务配置 JSON。
   - 配置模板：
     ```json
     {
       "mcpServers": {
         "memory": { "command": "npx", "args": ["-y", "@modelcontextprotocol/server-memory"] }
       }
     }
     ```
   - 部署后仅可编辑名称与描述；修改部署方式、地域、安装方式、服务配置须先停止部署再重新部署。
2. **从 AI 网关导入**：先在 AI 网关将 RESTful API 托管为 MCP 服务，再选择网关地域、实例、MCP 服务与接入点导入。
3. **从阿里云 OpenAPI 导入**：先在 OpenAPI 开发者门户创建 MCP 服务，导入时配置访问角色（如 `BailianMcpRoleFoross`）与 RAM 权限策略。

Java 开发的 MCP 服务需自行部署到函数计算，再以 `http` 方式托管到百炼。

## 五、Skill

Skill 是挂载到智能体的能力包，智能体依据 `description` 自动匹配并调用，无需额外编码。

### 5.1 自定义 Skill 包要求

| 要求 | 说明 |
| --- | --- |
| 必须包含 `SKILL.md` | 位于 ZIP 根目录，定义元信息 |
| 大小 | 整包 ≤ 10 MB |
| 名称唯一 | `name` 不可与当前账号下已有 Skill 重名 |

`SKILL.md` 使用 YAML frontmatter：

```yaml
---
name: my-custom-skill
description: "触发条件、适用输入类型、支持的操作、不适用场景。"
---
```

`name` 建议小写英文加连字符；`description` 直接决定调用准确率，应写明输入格式、可执行操作、触发关键词以及**不应触发**的场景（参考官方 xlsx Skill 的写法）。

### 5.2 上传、更新与挂载

- 上传：Skill 管理 → 自定义 Skill → 上传 ZIP → 确认，系统自动审查约 2 分钟；未通过按提示修改后重传。
- 更新：重新上传**同名** ZIP 即创建新版本，审查通过后已挂载的智能体自动使用最新版本；官方 Skill 由平台维护并自动更新。
- 挂载：Skill 详情页「添加到智能体」，或在应用配置「技能」区域点击加号添加。
- 详情页含「概览」（名称、版本号、描述，可切换历史版本）与「更新记录」。

### 5.3 计费与共享

上传、存储、管理 Skill 不单独计费；调用时按会话运行时费、模型调用费、工具及 MCP 调用费计费。自定义 Skill 仅在当前账号当前业务空间可见，不支持公开发布或跨账号共享，可通过 Skill 版本下载接口导出 ZIP 后由其他账号上传。

## 六、限制与注意事项

- 智能体最多添加 5 个 MCP 服务；工作流每个 MCP 节点仅一个工具。
- 云端 MCP **无法访问用户本地资源**（文件、硬件、本地数据库），此类服务请本地部署。
- FC 托管无固定出口公网 IP，访问云数据库等远程资源需配置 IP 白名单或打通 VPC。
- 私有 npm 仓库的包不支持部署，需发布到公共 npm（Node.js）或 PyPI（Python），或改用远程连接方式。
- npx/uvx 部署的服务**不会自动跟随上游版本更新**，需手动重新部署。
- 百炼仅提供获取渠道，不保证第三方 MCP 服务长期可用（服务商可能修改或下线）。
- 部署前务必核实 MCP 服务来源与源代码，防范钓鱼攻击；并非所有 MCP 服务都支持 npx/uvx/http 部署。
- 部署失败排查顺序：本地可运行 → 可云端托管（不依赖浏览器/本地应用通信）→ 安装方式与配置正确 → 已开通 FC 及权限、主账号未欠费。
- 模型能对话但不调用 MCP 时，在提示词中显式写出工具名称与能力（例如「调用 Amap Maps MCP 规划杭州到上海的自驾路线」）。
- 连接失败优先检查：服务是否已开通/已升级协议、API Key 是否有效、额度是否耗尽。

> **注意**：[外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md) 中 Grok Build 的安装链接指向 `cursor.com`，与客户端名称不符，疑为文档笔误，安装前请以实际客户端官网为准。

## 七、常见错误码速查

| 错误码 | 含义 | 首要排查 |
| --- | --- | --- |
| 11200044 MCP_CONNECTION_REFUSED | 连接被拒绝 | `curl <地址>`、服务是否启动、防火墙/白名单 |
| 11200045 / 11200046 | 连接超时 / 响应超时 | 重试 2~3 次；拆分耗时业务；切极速模式减少冷启动 |
| 11200047 MCP_NETWORK_ERROR | DNS/链路异常 | `nslookup`、检查 `url` |
| 11200048 MCP_SSL_ERROR | 证书校验失败 | 证书过期/域名不匹配、代理改写证书 |
| 11200049 / 11200050 | 401 / 403 | 鉴权头是否正确、Key 权限是否充足 |
| 11200051 MCP_HTTP_RATE_LIMIT | 429 限流 | 降频，按 `Retry-After` 重试，申请配额 |
| 11200054 MCP_PROTOCOL_ERROR | 协议解析失败 | `type` 与路径匹配（sse↔/sse，streamableHttp↔/mcp） |
| 11200055 MCP_SESSION_NOT_FOUND | 会话过期/丢失 | 下游是否重启、会话 ID 是否透传 |
| 11200057 MCP_INIT_TIMEOUT | 初始化未就绪 | 核对接入地址与传输方式、长连接代理超时 |
| 11200058 / 11200059 | 405 / 404 | 传输方式与端点路径不匹配、服务未部署 |

完整错误码与排查方案见 [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md)。

## 来源文档

- [Store](../../raw/application-user-guide/agent-store.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-store)
- [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-introduction)
- [MCP](../../raw/application-user-guide/agent-store/model-context-protocol.md) · [官网](https://help.aliyun.com/zh/model-studio/model-context-protocol)
- [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/official-and-third-party-mcp)
- [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-external-calls)
- [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-mcp)
- [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-faq)
- [Skill](../../raw/application-user-guide/agent-store/skill.md) · [官网](https://help.aliyun.com/zh/model-studio/skill)
- [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/introduction-to-skill)


