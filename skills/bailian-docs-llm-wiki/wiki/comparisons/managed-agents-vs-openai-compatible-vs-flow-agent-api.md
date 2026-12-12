# Agent 调用方案对比：Managed Agents API、OpenAI 兼容 Agents API 与 Flow Agent API

## 背景与目的

百炼平台目前提供了三条都能"调用智能体"的接口路径，但它们的抽象层级并不相同：

- **Managed Agents API**：平台托管的智能体运行时，开发者用 REST 或 DashScope SDK 自行创建 Agent / Environment / Session，平台负责沙箱、工具执行与事件流。
- **OpenAI 兼容 Agents API**：与上者能力相近的托管运行时，但接口形态对齐 OpenAI Agents 风格，可直接用 `openai` SDK 的 `client.beta.agents.*` 调用。
- **Flow Agent API**：面向**控制台已编排好的应用**（智能体应用、工作流应用）的调用接口集合，另含一组基于阿里云 OpenAPI 的组件类接口（Prompt 模板、长期记忆、临时文件等）。

三者容易被混为一谈，实际在**输入格式、结果获取方式、会话管理归属、鉴权体系**上差异明显，选错会导致返工（例如按"同步返回文本"的假设去接 Managed Agents，会发现 POST 响应里根本没有结果）。本文从开发者选型视角横向对比关键维度，并给出场景建议与踩坑提示。

> 本文结论基于三篇接口汇总文档，凡文档未明确给出的内容（如完整模型清单、计费口径）均标注为"文档未给出"，不做推断。

---

## 一、方案速览

| 方案 | 一句话定位 | 谁来定义智能体 | 主要客户端 |
| --- | --- | --- | --- |
| Managed Agents API | 代码托管式 Agent 运行时，资源化程度最高 | 开发者通过 API 创建 Agent / Environment | REST、DashScope Python/Java SDK |
| OpenAI 兼容 Agents API | 同样托管运行时，OpenAI 生态友好 | 开发者通过 API 创建 Agent / Session | `openai` Python SDK、标准 HTTP |
| Flow Agent API | 调用控制台已发布的应用（含工作流） | 控制台可视化编排，API 只负责调用 | DashScope SDK、OpenAI SDK（Responses）、阿里云 SDK（组件类） |

---

## 二、关键维度对比

| 维度 | Managed Agents API | OpenAI 兼容 Agents API | Flow Agent API |
| --- | --- | --- | --- |
| **API 端点（Base URL）** | `https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio` | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 应用调用：`https://dashscope.aliyuncs.com/api/v1/apps/{APP_ID}/completion`；Responses：`https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1`；组件类：`bailian.{regionId}.aliyuncs.com` |
| **地域限制** | 当前仅 `cn-beijing` | 当前 `cn-beijing` | 应用调用走 dashscope 公共域名；组件类按 `regionId` 拼装 |
| **鉴权方式** | `Authorization: Bearer <API Key>` | `Authorization: Bearer <API Key>`，可选 `OpenAI-Beta: agents=v1`（服务端不依赖该 Header） | 应用调用：Bearer API Key；**组件类：AccessKey 签名 `ACS3-HMAC-SHA256`，不支持 Bearer** |
| **工作空间参数** | 域名中的 `workspace_id`（`ws_xxx`） | 域名中的 `workspace_id`（`ws_xxx`） | 子业务空间应用需 Workspace ID，HTTP 通过 Header `X-DashScope-WorkSpace` 指定；默认业务空间只需 APP ID |
| **核心标识** | `agent_xxx` / `env_xxx` / `sesn_xxx` | Agent ID、Session ID | `APP_ID`（应用标识） |
| **输入格式** | `POST /sessions/{id}/events`，结构化事件：`input` 含 `role=user`、`type=message`、`content=[{"type":"text","text":...}]` | `sessions.create` / `sessions.stream` 的 `input`（本轮用户输入） | DashScope：`prompt`（HTTP 置于 `input` 对象内）；Responses：`input` 为 string 或消息数组（多轮/多模态，支持 System Message） |
| **输出格式** | **仅 SSE 事件流**；POST 返回 200 只代表入队，结果不在 POST 响应中 | SSE 事件流；`stream=true` 时创建 Session 的响应直接返回首轮 SSE | DashScope 应用调用返回 completion 结果；Responses 同步返回响应体，异步返回任务 ID 后轮询 `retrieve` |
| **结束判定** | `session_status` 事件的 `session_status` + `stop_reason`（`running`/`idle` 需结合判断） | `agent.session.idle` 事件表示本轮结束 | 同步：响应返回即结束；异步：状态 `completed` / `failed` / `cancelled` |
| **会话与上下文** | 平台托管 Session，同一 Session 多轮保留上下文；业务侧需保存「业务会话 ↔ `sesn_xxx`」映射 | 平台托管 Session，可查 Turns / Items 历史，`sessions.stream` 在已有会话上续聊 | DashScope 传 `session_id` 自动携带云端历史（**连续 1 小时无请求失效**）；Responses 的 `pre_response_id` / `conversation_id` 标注"后续支持"，当前需自行传完整历史 |
| **沙箱 / 工具执行** | Environment（`config.type=cloud`），支持 `apt`/`pip`/`npm` 预装包 | Environments 托管沙箱（Shell、文件读写、环境侧 MCP）；`{"type":"none"}` 表示不创建沙箱 | 由控制台应用编排决定（工具、工作流节点），API 侧不单独创建沙箱 |
| **资源模型丰富度** | 最全：Agent、Environment、Session/Event、Dynamic Workflow、File/Memory Store、Skill/Vault/Credential、Deployment/Webhook/Usage | 中等：Agents、Sessions、Environments、Vaults | 应用侧无资源创建概念；组件类提供 Prompt 模板、长期记忆、临时文件上传等 |
| **支持模型** | Agent 的 `model` 字段（REST `model.id`，SDK 可传字符串）；文档仅示例 `qwen-plus`，**未给出完整清单** | 创建 Agent 时 `model` 必填，缺失返回 400（`param=model`）；需为当前工作空间可用模型 | 模型在控制台应用中配置，调用参数不含 `model` |
| **系统提示词字段** | REST `system` / Python `system_prompt` / Java `systemPrompt` | `instructions` | 在控制台应用中配置；Responses 可通过消息数组传 System Message |
| **SDK 与版本要求** | DashScope Python ≥ 1.26.2、Java ≥ 2.22.24；会话级配置覆盖与 `mcp_configs` 需 Python ≥ 1.27.7 / Java ≥ 2.23.2；REST 不受限 | `pip install openai requests`，Python ≥ 3.9 | DashScope Python/Java SDK（默认 endpoint 正确，可用 `base_url` 覆盖）；组件类推荐阿里云 SDK / OpenAPI Explorer |
| **分页约定** | `limit` 默认 20、最大 100；`page` 传上次 `next_page`；**Session 列表例外：1～1000、默认 100** | Turns / Items 用 `limit` + `order`（`asc` 为时间正序） | 文档未给出统一分页约定，以各接口页为准 |
| **异步长任务** | 天然异步：入队 + SSE 消费 | 流式为主，`sessions.stream` 先订阅再提交 | Responses `background=true` 提交后轮询，适合报告生成等长耗时任务；**异步不支持 `stream=true`** |
| **请求追踪** | 响应头 `x-request-id` 与错误体 `request_id` 一致 | 见认证文档的请求标识说明 | 两类接口错误结构不同，需分别处理 |
| **RAM 授权** | 主账号可直接调用；子账号需授权，权限范围由控制台配置 | 同上 | 授权点统一 `sfm:*` 前缀，资源类型「全部资源」，**不支持资源级授权** |
| **计费方式** | 文档未给出计费口径；资源模型中含 **Usage**（用量）资源可用于查询 | 文档未给出计费口径 | 文档未给出计费口径 |
| **典型场景** | 需要代码级掌控沙箱、技能、记忆、部署与回调的自建 Agent 平台 | 已有 OpenAI Agents 代码/心智，想低成本迁到百炼托管运行时 | 控制台已编排好智能体或工作流，只需一个"调用入口" |

> **计费提示**：三篇文档均未描述单价、计费项与免费额度。Managed Agents 提供 Usage 资源便于对账，其余方案请以控制台账单与官方计费文档为准，不要在选型阶段假设三者计费口径一致。

---

## 三、差异最大的三处细节

### 1. 结果获取方式：SSE 是硬约束还是可选项

| 方案 | 是否必须消费 SSE | 关键约束 |
| --- | --- | --- |
| Managed Agents | **是** | 必须**先建立 SSE 连接并确认 HTTP 就绪**（2xx 且 `Content-Type: text/event-stream`），再 `POST` 提交任务，否则可能漏事件 |
| OpenAI 兼容 Agents | 基本是 | `stream=true` 时创建响应即首轮 SSE；续聊用 `sessions.stream`（内部先订阅再提交）；`GET /agents/sessions/{id}/events` **不补发历史事件** |
| Flow Agent | 否 | DashScope 同步 completion 可直接拿结果；Responses 异步用轮询替代流式 |

如果你的后端是"请求—响应"式短连接架构（如某些 Serverless / 网关有响应超时限制），Flow Agent 的同步或异步轮询模式改造成本最低；Managed Agents 需要额外维护长连接与事件消费 worker。

### 2. 会话状态归属

- **Managed Agents**：Session 由平台托管，但**映射关系要业务侧自己存**；`idle` 既可能是任务完成，也可能是新建会话的空闲态，必须结合 `stop_reason` 判定。
- **OpenAI 兼容 Agents**：Session 托管且可回查 Turns / Items，续聊前需确认 Session 已回到 `idle`。
- **Flow Agent（DashScope）**：`session_id` 即云端历史句柄，传了它就必须传 `prompt`；**1 小时无请求即失效**，长间隔会话要设计重建逻辑。
- **Flow Agent（Responses）**：当前**无服务端上下文续接**，每轮需自带完整历史，Token 成本与实现复杂度都更高。

### 3. 鉴权体系是否统一

Managed Agents 与 OpenAI 兼容 Agents 全程 Bearer API Key，一套凭证即可。Flow Agent 是**混合体系**：应用调用用 API Key，组件类接口（Prompt 模板、长期记忆等）必须走 AccessKey 签名。若你的系统同时需要"调用应用 + 管理 Prompt 模板/记忆"，就要同时管理两套凭证与两套错误结构。

---

## 四、各方案适用场景建议

### Managed Agents API 适合

- 需要**用代码完整定义并长期复用** Agent 与沙箱环境（预装 `apt`/`pip`/`npm` 依赖）的场景。
- 需要平台侧的**技能、密钥库/凭证、文件与记忆存储、动态工作流**等进阶资源。
- 需要 **Deployment / Webhook / Usage**：做部署管理、回调集成与用量对账。
- 需要**会话级配置覆盖**（`agent` 对象与 patch）或会话级 MCP 请求头（`mcp_configs`）——注意 SDK 版本门槛（Python ≥ 1.27.7 / Java ≥ 2.23.2）。
- 团队已使用 DashScope Python/Java SDK，或愿意直接写 REST。

**不适合**：只想"一次 HTTP 拿到一段文本"的轻量集成；无法维护 SSE 长连接的运行环境。

### OpenAI 兼容 Agents API 适合

- 已有基于 **OpenAI SDK / Agents 风格**的代码或工程习惯，希望最小改动迁移到百炼。
- 需要**沙箱可选**：纯对话场景用 `environment={"type":"none"}` 免建沙箱，需要 Shell/文件/环境侧 MCP 时再开沙箱。
- 需要清晰的**执行历史审计**：Turns / Items 可按 `order="asc"` 正序回放。
- 希望"创建会话即拿首轮流式结果"，减少一次往返（`stream=true`）。

**不适合**：需要 Managed Agents 独有的 Skill / Memory Store / Deployment / Webhook / Usage 等资源的场景；Python 之外的语言若强依赖官方 SDK 生态，需评估 HTTP 直连成本。

### Flow Agent API 适合

- 智能体/工作流已在**控制台可视化编排完成**，工程侧只做调用，不想用代码维护 Agent 定义。
- 需要**工作流应用**能力（多节点编排），这是托管 Agents API 资源模型之外的形态。
- 需要**长耗时异步任务**（报告生成、多步骤工具调用）：用 Responses `background=true` + 轮询规避超时。
- 需要配套**组件类能力**：Prompt 模板管理、长期记忆、临时文件上传（走阿里云 OpenAPI）。
- 已有 OpenAI 生态代码但只想调用现成应用：用 Responses 兼容入口。

**不适合**：需要在运行时动态创建/修改 Agent 定义与沙箱；需要细粒度资源级 RAM 授权（`sfm:*` 不支持资源级授权）；需要 Responses 的服务端多轮上下文（当前尚未支持）。

---

## 五、面向开发者的选型参考

### 决策路径

1. **智能体在哪里定义？**
   - 控制台已编排好（尤其含工作流）→ **Flow Agent API**
   - 需要用 API 创建与迭代 → 进入第 2 步
2. **客户端生态偏好？**
   - `openai` SDK / OpenAI Agents 心智 → **OpenAI 兼容 Agents API**
   - DashScope SDK / REST，或需要 Skill、Memory Store、Deployment、Webhook、Usage → **Managed Agents API**
3. **结果获取形态能否接受 SSE？**
   - 不能，且必须同步/轮询 → 回到 **Flow Agent API**（DashScope 同步或 Responses 异步）
4. **是否需要组件类接口（Prompt 模板 / 长期记忆）？**
   - 需要 → 选 Flow Agent 时同步规划 **AccessKey 签名**链路与 `sfm:*` 授权
5. **地域是否可接受 `cn-beijing`？**
   - 托管 Agents 两条路径当前均为 `cn-beijing`；有强地域约束需提前确认。

### 选型自检清单

| 检查项 | Managed Agents | OpenAI 兼容 Agents | Flow Agent |
| --- | --- | --- | --- |
| 能否维护 SSE 长连接与事件消费 | 必须 | 基本必须 | 可不必须 |
| 是否愿意自存业务会话 ↔ Session 映射 | 必须 | 建议（可回查 Turns/Items） | DashScope 用 `session_id`；Responses 自管历史 |
| 是否需要沙箱预装依赖 | 支持（Environment） | 支持（Environments） | 由应用编排决定 |
| 是否需要两套凭证 | 否 | 否 | 组件类需要 AK 签名 |
| 是否有 SDK 版本硬门槛 | 有（1.26.2 / 2.22.24 起，进阶能力更高） | Python ≥ 3.9 | 组件类依赖阿里云 SDK |
| 长耗时任务方案 | 入队 + SSE | 流式 | Responses 异步轮询 |

### 迁移与混用建议

- **Managed Agents ↔ OpenAI 兼容 Agents**：资源概念（Agent / Session / Environment）高度相似，迁移主要成本在**字段名与事件名**（`system`/`system_prompt` vs `instructions`；`session_status` + `stop_reason` vs `agent.session.idle`）以及客户端替换，业务语义改动较小。
- **托管 Agents → Flow Agent**：属于抽象层级切换，需把代码里的 Agent 定义搬到控制台编排，改造量最大，不建议作为"顺手替换"。
- **混用是合理的**：例如用 Flow Agent 调用已发布的工作流应用，同时用 Managed Agents 承载需要自定义沙箱与技能的探索型任务；但要分别管理端点、凭证与错误结构。

---

## 六、已知文档差异与踩坑提示

选型评估时请一并核对以下已在文档中标注的问题，避免照抄示例导致联调失败：

1. **模型名不要照抄示例**
   - Managed Agents 文档仅以 `qwen-plus` 举例，未给出完整可用模型清单。
   - OpenAI 兼容 Agents 快速开始中的 `qwen3.8-max` 与常见命名不一致，疑为笔误或过时值。
   - 两者均应以**控制台"当前工作空间可用模型"** 为准。
2. **Flow Agent 的 Base URL 存在文档不一致**：概览给出 `https://{workspaceId}.cn-beijing.maas.aliyuncs.com`，而应用 API 与 Responses 文档实际使用 `https://dashscope.aliyuncs.com/...`。**以具体接口页面的 Endpoint 为准。**
3. **Managed Agents SDK 版本**：概览的安装命令未固定版本，快速开始固定使用 Python 1.27.7 / Java 2.23.2。复现示例请显式指定版本，避免落到仅满足最低版本的旧包。
4. **分页校验不要一刀切**：Managed Agents 普通列表 `limit` 为 1～100（默认 20），**Session 列表为 1～1000（默认 100）**；错误码文档中 `limit must be between 1 and 100` 的通用提示不适用于 Session 列表。
5. **`idle` 不等于完成**：Managed Agents 中新建会话可能即为 `idle`，必须结合 `stop_reason` 判定任务是否真正结束。
6. **事件不补发**：OpenAI 兼容 Agents 的 `GET /agents/sessions/{id}/events` 不补发历史事件；Managed Agents 必须"先订阅再提交"。历史回放请走 Turns / Items 查询。
7. **Responses 的能力边界**：`pre_response_id` / `conversation_id` 标注"后续支持"，异步任务不支持 `stream=true`；官方建议需要更完整功能与更高性能时改用 DashScope API。
8. **`session_id` 时效**：Flow Agent DashScope 的云端历史在连续 1 小时无请求后失效，需设计失效重建。
9. **凭证安全**：三者 API Key 均为账号级权限，禁止入库/公开分享；建议统一通过 `DASHSCOPE_API_KEY` 环境变量注入，RAM 子账号需先授权。

---

## 七、延伸阅读

- Managed Agents API：概览、认证、快速开始、Managed Agent API 接口目录
- OpenAI 兼容 Agents API：概览、认证、快速开始、Agents API 接口索引
- Flow Agent API：概览、认证、获取 APP ID 和 Workspace ID、新版智能体应用 API 参考、工作流与旧版智能体应用 API、Responses 同步/异步调用 API 参考

> 上述文档中的原始接口清单为最终依据；本文的横向结论用于选型阶段的快速判断，具体字段、取值与限制请以对应接口页面为准。

## 被对比主题页

- [managed agents api](../api/managed-agents-api.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)
- [flow agent api](../api/flow-agent-api.md)


