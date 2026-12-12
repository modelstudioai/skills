# agent store

Agent Store 是阿里云百炼的应用能力市场，目前包含 **MCP**（模型上下文协议服务）与 **Skill**（智能体能力包）两大类，入口见 [Store](../../raw/application-user-guide/agent-store.md)。开发者可在广场中直接获取官方/第三方能力，也可部署自定义 MCP 服务或上传自定义 Skill，并将其挂载到智能体、工作流应用中，或通过 Endpoint、SDK、CLI 在平台外部调用。

## 一、能力构成

| 类别 | 内容 | 可见范围 |
| --- | --- | --- |
| 广场 MCP（One Key） | 无需开通，API Key 直接鉴权，按量后付费 | 全部账号 |
| 广场 MCP（需开通） | 控制台手动开通，部分需填第三方 API Key | 全部账号 |
| 自定义 MCP | 脚本部署 / AI 网关导入 / 阿里云 OpenAPI 导入 | 仅当前账号（含授权 RAM 用户） |
| 官方 Skill | 平台预置的文件处理等通用能力，免配置 | 全部账号 |
| 自定义 Skill | 上传 ZIP 技能包创建 | 当前账号的当前业务空间 |

## 二、MCP 服务

### 2.1 One Key Service

据 [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)，One Key MCP 的核心特性：

- **无需二次开通**：首次调用自动生效。
- **统一鉴权**：使用 `DASHSCOPE_API_KEY` 即可访问全部 One Key 服务。
- **按量后付费**：部分服务含免费额度，首次调用自动激活，用尽转按量计费。

未标识 One Key 的服务需在 MCP 广场点击**立即开通 → 确认开通**。以 Amap Maps 为例，平台已部署云端服务，试用无需填写 `AMAP_MAPS_API_KEY`；商业化定制可填自有 Key。敏感信息通过 KMS 凭据加密存储。

### 2.2 关键参数与计费

**联网搜索（WebSearch）MCP**

| 项 | 值 |
| --- | --- |
| 接入 | One Key，无需开通 |
| 免费额度 | 2000 次 |
| 超出计费 | 29 元/千次 |
| 限流 | 15 QPS（主账号与 RAM 子账号共享） |
| Endpoint | `https://dashscope.aliyuncs.com/api/v1/mcps/WebSearch/mcp` |

> **注意**：[外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md) 的常见问题称"联网搜索存在每月额度限制，额度用尽后自动停止"，与 MCP 简介中"额度用尽后按 29 元/千次计费"的描述不一致。以 MCP 广场服务卡片上的实际计费说明为准。

**自定义部署 MCP（npx/uvx 托管于函数计算 FC）**

| 模式 | 部署费 | 调用费 | 适用场景 |
| --- | --- | --- | --- |
| 基础模式 | 无 | 0.000156 元/秒 | 偶发调用，可容忍冷启动延迟 |
| 极速模式 | 0.000036 元/秒（在线即计费） | 0.000156 元/秒 | 长期在线、高频调用 |

广场 MCP 计费因服务而异，部分由第三方通过云市场提供，计量数据由服务商推送。

### 2.3 平台内使用

- **智能体应用**：由大模型自行判断是否调用，单个智能体最多同时添加 **5 个 MCP 服务**。
- **工作流应用**：每个 MCP 节点只能绑定**一个工具**，需手动指定输入参数。典型链路为「开始 → 大模型（信息提取，将自然语言转为工具入参）→ MCP 节点 → 大模型（结果总结）→ 输出」。信息提取节点的 System Prompt 中应写明工具名、描述、输入/输出参数，以约束输出格式。

配置步骤与示例详见 [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md)。

### 2.4 外部调用

**协议**：百炼 MCP 已从旧版 SSE 升级为 **Streamable HTTP**。已开通的旧服务需「取消开通 → 重新开通」完成协议升级。

> **注意**：[MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md) 中"已部署在远程服务器：通过 SSE 连接"等表述属旧协议遗留说明；新建连接优先使用 Streamable HTTP（路径 `/mcp`），仅当地址以 `/sse` 结尾时才选 SSE。

**方式一：一键安装到客户端**——支持 Qoder、Codex、Claude Code、Grok Build。在服务详情页**安装 → 客户端**复制命令，将 `${DASHSCOPE_API_KEY}` 替换为实际 Key 或设置同名环境变量后执行。

**方式二：手动添加**——Cherry Studio、Cline 等暂不支持一键安装。复制 MCP 服务地址，类型选 Streamable HTTP（地址以 `/sse` 结尾时选 SSE），请求头添加：

```
Authorization: Bearer ${DASHSCOPE_API_KEY}
```

**方式三：SDK 集成**——`pip install openai mcp`，用 MCP SDK 拉取工具列表并转成 OpenAI function calling 格式，再走多轮 tool_calls 循环：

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

模型侧使用 OpenAI 兼容接口 `https://dashscope.aliyuncs.com/compatible-mode/v1`（示例模型 `qwen-max`）。

**方式四：CLI / API**

```bash
bl mcp list                              # 已开通/已激活服务
bl mcp tools --server <Server Code>      # 列出工具
bl mcp call --target <Server Code>.<工具> # 直接调用
```

需程序化管理（查询、创建、开通、启停、调用）时使用 MCP API。

### 2.5 自定义 MCP 部署

三种方式（详见 [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md)）：

1. **使用脚本部署**：面向已有 MCP 代码包，由函数计算 FC 托管。
   - 安装方式：`npx`（Node.js）、`uvx`（Python）、`http`（连接远程 MCP Server）。
   - 配置模板：
     ```json
     {
       "mcpServers": {
         "memory": { "command": "npx", "args": ["-y", "@modelcontextprotocol/server-memory"] }
       }
     }
     ```
   - 部署地域建议靠近已有云服务，不确定时选「北京」。
   - 部署后**仅可编辑服务名称与描述**；修改部署方式、地域、安装方式、服务配置须先停止部署再重新部署。
2. **从 AI 网关导入**：把现成 RESTful API 通过 AI 网关封装为 MCP，再在百炼导入（配置网关区域、实例、MCP 服务、接入点）。
3. **从阿里云 OpenAPI 导入**：在 OpenAPI 开发者门户发布 MCP 服务后导入，需配置访问角色（如 `BailianMcpRoleFoross`）与 RAM 权限策略。

## 三、Skill

Skill 是可挂载到智能体的能力包，智能体依据 `description` 自动判断是否调用，无需额外编码。参见 [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md)。

### 3.1 自定义 Skill 包要求

| 要求 | 说明 |
| --- | --- |
| 必须包含 `SKILL.md` | 位于 ZIP 根目录，定义元信息 |
| 大小 | 整包 ≤ 10 MB |
| 名称唯一 | `name` 不可与当前账号下已有 Skill 重名 |

`SKILL.md` 使用 YAML frontmatter：

```yaml
---
name: my-custom-skill
description: "功能描述，包含触发条件、适用场景和不适用场景。"
---
```

- `name`（必填）：唯一标识，建议小写英文 + 连字符，如 `data-cleaner`。
- `description`（必填）：直接决定调用准确率，建议写明**支持的输入类型、可执行操作、触发关键词、不适用场景**（官方 `xlsx` Skill 的描述即为范式）。

### 3.2 上传与版本

1. 控制台 **Skill 管理 → 自定义 Skill → 上传 ZIP → 确认**。
2. 系统自动审查，约 2 分钟；未通过按提示修改 `SKILL.md` 后重传。
3. 重传**同名** ZIP 即创建新版本，审查通过后已挂载该 Skill 的智能体自动使用最新版本。官方 Skill 由平台维护并自动更新。

### 3.3 挂载方式

- Skill 详情页 → **添加到智能体** → 选择应用；
- 或应用配置页 → **技能**区域 → Skill 右侧加号 → 选择。

挂载后可在右侧对话窗格测试，例如「帮我创建一个包含本月销售数据的表格，按地区分列统计」触发 `xlsx` Skill 生成 .xlsx 文件。

### 3.4 计费

上传、存储、管理 Skill 不单独计费；调用时按会话运行时费、模型调用费、工具及 MCP 调用费计收。

## 四、限制与注意事项

**MCP**

- 智能体最多挂载 5 个 MCP 服务；工作流每个 MCP 节点仅一个工具。
- 云端 MCP **无法访问用户本地资源**（文件、硬件、本地数据库），此类服务请本地部署。
- 托管在 FC，**无固定出口公网 IP**；访问云数据库等远程资源需配置 FC IP 白名单或打通 VPC。
- 私有 npm 仓库的包不支持部署，需发布到公共 npm（或改用远程连接方式）。
- npx/uvx 部署的服务**不会自动跟随上游版本更新**，需手动重新部署。
- Java 开发的 MCP 服务需自行部署到函数计算，再以 `http` 方式托管。
- 第三方 MCP 服务可能被服务商修改或下线，平台不保证持续可用；务必核实来源与源码，防范钓鱼。
- 自定义 MCP 仅当前主账号及授权 RAM 用户可见，不会被他人使用。
- 模型不调用 MCP 时，先确认服务已开通/已升级协议、API Key 有效、额度充足；并在提示词中**显式写明工具名与能力**（如"调用 Amap Maps MCP 服务，规划杭州到上海的自驾路线"）。

**Skill**

- 自定义 Skill 仅在当前账号的当前业务空间可见，不支持公开发布或跨账号共享；跨账号需通过 Skill 版本下载接口导出 ZIP 后由对方上传。

**常见错误码速查**（完整列表见 MCP 常见问题）

| 错误码 | 含义 | 首要排查 |
| --- | --- | --- |
| 11200044 / 45 / 46 | 连接被拒 / 连接超时 / 响应超时 | `curl` 连通性、下游日志、白名单；46 可切极速模式减少冷启动 |
| 11200049 / 50 / 51 | 401 / 403 / 429 | 鉴权头、权限策略、降频或按 `Retry-After` 重试 |
| 11200054 / 58 / 59 | 协议解析失败 / 405 / 404 | `type` 与路径匹配：`sse`→GET `/sse`，`streamableHttp`→POST `/mcp` |
| 11200055 | 会话不存在或过期 | 下游是否异常重启、会话 ID 是否透传 |
| 11200057 | 初始化超时 | 核对接入地址与传输方式、反向代理长连接超时、FC 启动日志 |

> **注意**：外部调用文档中 Grok Build 的安装链接指向 `cursor.com`，与产品名称不符，疑为文档笔误；安装客户端时请以官方渠道为准。

## 来源文档

- [Store](../../raw/application-user-guide/agent-store.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-store)
- [模型上下文协议（MCP）](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-introduction)
- [MCP](../../raw/application-user-guide/agent-store/model-context-protocol.md) · [官网](https://help.aliyun.com/zh/model-studio/model-context-protocol)
- [外部调用](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-external-calls.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-external-calls)
- [官方 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/official-and-third-party-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/official-and-third-party-mcp)
- [自定义 MCP 服务](../../raw/application-user-guide/agent-store/model-context-protocol/custom-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-mcp)
- [MCP 常见问题](../../raw/application-user-guide/agent-store/model-context-protocol/mcp-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp-faq)
- [Skill](../../raw/application-user-guide/agent-store/skill/introduction-to-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/introduction-to-skill)
- [Skill](../../raw/application-user-guide/agent-store/skill.md) · [官网](https://help.aliyun.com/zh/model-studio/skill)


