# 工具调用、Function Calling 与 MCP

工具调用（Tool Calling）指大模型在推理过程中输出结构化的调用意图，由客户端或平台执行外部能力后将结果回传模型，从而突破模型自身的知识与能力边界。在百炼体系中，**Function Calling** 是模型 API 层的协议机制（声明工具 schema → 模型返回调用意图 → 执行 → 回传结果），**MCP（模型上下文协议）** 则是工具供给侧的标准化协议，负责把外部工具、API 与数据源封装成可被模型发现和调用的服务。

## 三者的分层关系

| 层次 | 承担角色 | 百炼对应能力 |
| --- | --- | --- |
| 工具供给 | 提供可调用能力及其输入输出描述 | MCP 服务（Agent Store）、官方/自定义插件、Skill、Connector、CLI 命令 |
| 调用协议 | 让模型"看懂"工具并产出调用意图 | Function Calling（Chat Completions / Messages / DashScope） |
| 执行与编排 | 决定谁执行工具、谁维护多轮循环 | 客户端自编码循环、智能体应用、工作流 MCP 节点、Managed Agent、Responses 内置工具、Sandbox |

一句话区分：**Function Calling 解决"模型怎么表达要调用工具"，MCP 解决"工具从哪来、怎么连"，编排层解决"谁来执行、循环几轮"。** 三者可组合，也可单独使用。

## 在百炼平台各场景中的使用

### 1. 模型 API 层：四套接口的工具能力差异

| 接口 | 工具调用方式 |
| --- | --- |
| OpenAI 兼容 Chat Completions | 标准 function call 回路，客户端执行工具并回传 |
| Anthropic 兼容 Messages | 支持思考（thinking）与工具调用，同样走客户端回路 |
| DashScope 原生 | 标准 function call 回路，参数覆盖最完整 |
| OpenAI 兼容 Responses | 内置联网搜索、代码解释器、网页内容提取，**由服务端执行并自动编排**，同时自动管理对话历史 |

> **重要**：千问 API 本身**不提供 MCP 参数**，不能在请求体里直接塞一个 MCP Server 地址。要在裸模型 API 上用 MCP 工具，必须在客户端侧完成"拉取 MCP 工具列表 → 转成 function calling 格式 → 多轮循环"。这与"MCP 不能接入千问 API"的 FAQ 表述并不冲突。

### 2. MCP 服务（Agent Store）

MCP 服务分为广场 MCP 与自定义 MCP：

- **One Key MCP**：无需手动开通，首次调用自动生效，统一用百炼 API Key 鉴权，按量后付费，部分含免费额度。
- **需开通的广场 MCP**：在 MCP 广场点击「立即开通」；部分服务需填第三方 API Key（Firecrawl、Notion、GitHub 等）。Amap Maps 试用无需填写 `AMAP_MAPS_API_KEY`。
- **自定义 MCP**：托管于函数计算 FC，仅当前账号及授权 RAM 用户可见；可通过脚本部署、AI 网关导入、阿里云 OpenAPI 导入创建。第三方密钥通过 KMS 加密管理。

### 3. 智能体应用与工作流应用（Flow Agent）

| 形态 | 工具选择方式 | 参数填充 | 上限 |
| --- | --- | --- | --- |
| 智能体应用 | 大模型根据对话自主决定是否调用、调用哪个工具 | 模型自动抽取 | 最多同时添加 **5 个** MCP 服务 |
| 工作流应用 | 由编排显式指定 | **每个 MCP 节点只能绑定一个工具**，需手动指定输入参数 | 按节点计 |

工作流典型链路：`开始 → 大模型节点（提取参数）→ MCP 节点 → 大模型节点（总结）→ 输出`。前置大模型节点的 System Prompt 中需描述该工具的输入输出 schema，以约束输出格式，否则 MCP 节点易因参数不匹配失败。

### 4. Managed Agent 与 Harness Agent（Sandbox）

- **Managed Agent**：平台托管运行时，工具 / MCP 调用独立计费（如 `web_search` 0.03 元/次，`web_fetch` 限时免费），与会话运行时费、模型调用费分开出账。
- **Harness Agent（Sandbox）**：在隔离沙箱中执行代码与工具，适合需要文件系统、命令执行等重工具场景。
- 三类 Agent 形态（Managed / Flow / Harness）的请求结构与运行时约束**不共享同一套接口**，工具与插件声明方式需分别查阅各自子文档，不要跨形态复用参数假设。

### 5. 插件与 Skill

- **官方插件**（旧版 Agent 1.0 / 应用中心）：Python 代码解释器、计算器、图片生成、夸克搜索、生成二维码、GitHub 搜索，部分需申请通过后使用。
- **自定义插件**：按协议把 API 与参数描述交给模型理解并调用；自定义函数

## 关联主题页

- [agent store](../guides/agent-store.md)
- [agent development](../guides/agent-development.md)
- [agent context](../guides/agent-context.md)
- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [agent billing](../guides/agent-billing.md)
- [application support](../guides/application-support.md)
- [agent legacy](../guides/agent-legacy.md)
- [getting started](../guides/getting-started.md)
- [token plan best practice](../guides/token-plan-best-practice.md)


