# 托管 Agent、OpenAI 兼容 Agent 与 Flow Agent API 对比

## 背景与目的

百炼平台目前对外提供了三套「都能跑智能体」的 API 入口：**Managed Agents API**（平台托管的智能体运行时）、**OpenAI 兼容 Agents API**（语义对齐 OpenAI `client.beta.agents.*` 的兼容层）、**Flow Agent API**（应用调用 + 组件类 OpenAPI）。三者在名字上都带「Agent」，但资源模型、鉴权方式、域名、事件语义甚至工作空间 ID 的形态都不相同，开发者在选型时容易踩到「示例能跑通但工具不生效」「用 Bearer 调 OpenAPI 报签名错误」「POST 返回 200 却拿不到结果」这类问题。

本页从**接入方式、输入输出、能力边界、运维成本**四个角度做横向对比，给出面向开发者的选型建议与避坑清单。文中结论以三份 API 汇总文档为准；文档未明确说明的部分（如计费口径）会显式标注，不做推断。

---

## 一、三者定位速览

| 方案 | 一句话定位 | 心智模型 |
| --- | --- | --- |
| **Managed Agents API** | 平台托管会话、沙箱、工具执行与事件流的**智能体运行时** | 「我提交任务，平台负责跑完并推事件给我」 |
| **OpenAI 兼容 Agents API** | 用 OpenAI SDK 直接操作的 **Agent/Session 兼容接口** | 「换个 base_url，用熟悉的 OpenAI 写法跑 Agent」 |
| **Flow Agent API** | 调用**已发布应用** + 管理**平台组件**（Prompt 模板、长期记忆等） | 「编排留在控制台，代码只负责调用和配置」 |

关键分野：**前两者是「在代码里定义并运行 Agent」，Flow Agent 是「调用控制台里已经编排好的应用」**；而 Flow Agent 的组件类接口根本不是运行时，而是管理类 OpenAPI。

---

## 二、核心维度对比

| 维度 | Managed Agents API | OpenAI 兼容 Agents API | Flow Agent API |
| --- | --- | --- | --- |
| **API 端点** | `https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio` | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 应用调用：`https://{workspaceId}.cn-beijing.maas.aliyuncs.com`；组件类：`bailian.{regionId}.aliyuncs.com`（OpenAPI `2023-12-29`，路径 `/{workspaceId}/...`） |
| **地域** | 当前仅 `cn-beijing` | 当前 `cn-beijing` | 应用调用 `cn-beijing`；组件类按 `regionId` 拼装 |
| **工作空间 ID 形态** | `ws_xxxxxxxxxxxx` | `ws_xxxxxxxxxxxx` | 文档示例为 `llm-xxxxxxxxxxxx`（与前两者形态不同，需按实际业务空间取值） |
| **鉴权** | `Authorization: Bearer <API Key>` | `Authorization: Bearer <API Key>`；`OpenAI-Beta: agents=v1` 可省略 | 应用调用：Bearer API Key；**组件类：AccessKey 签名 `ACS3-HMAC-SHA256`，不支持 Bearer** |
| **SDK** | DashScope SDK（Python ≥ 1.26.2 / Java ≥ 2.22.24；会话级覆盖需 Python ≥ 1.27.7 / Java ≥ 2.23.2）或 REST | OpenAI SDK（Python 3.9+，`pip install openai`）或 HTTP | 应用调用走 DashScope 应用网关；组件类建议用阿里云 SDK / OpenAPI Explorer |
| **输入格式** | `POST /sessions/{id}/events`，事件数组：`{"role":"user","type":"message","content":[{"type":"text","text":"..."}]}` | `sessions.create(agent_id, environment, input=..., stream=True)`；续轮 `sessions.stream(session_id, input=...)`，`input` 可直接传字符串 | 应用调用：面向已发布应用的入参；组件类：标准 OpenAPI JSON 请求体（如 `description`、`content`） |
| **输出格式** | **仅 SSE**：`GET /sessions/{id}/events/stream`；POST 返回 200 只代表入队，结果不在 POST 响应中 | SSE 事件流（`stream=true` 时创建响应即返回首轮流）；另有 Turns / Items 历史查询接口 | 应用调用返回应用执行结果；组件类返回同步 JSON（含 `totalCount`、`nextToken` 等） |
| **事件语义** | 平台推送执行事件，会话状态含 `requires_action`（等待工具审批）等停止原因 | `agent.session.created` / `agent.session.turn.output_text.delta` / `agent.session.idle` 等 | 文档未定义统一事件流协议，以应用调用接口为准 |
| **支持模型** | Agent 的 `model` 字段；REST `{"id":"qwen-plus"}`，SDK 可传 `"qwen-plus"` | Agent 的 `model` 必填，缺失返回 `400`（`error.param=model`）；取值以工作空间可用模型列表为准 | 由控制台已发布应用的编排配置决定，API 侧不直接指定模型 |
| **系统提示词** | REST `system` / Python `system_prompt` / Java `systemPrompt` | `instructions` | 在控制台应用编排中配置 |
| **沙箱 / 工具执行** | Environment `config.type=cloud`，可预装 apt/pip/npm；平台负责工具执行与审批流转 | `environment.type=none` **不提供 Shell、文件读写、环境侧 MCP**；需要时创建托管环境 | 依赖应用编排；组件类接口本身不执行工具 |
| **资源模型** | Agent / Environment / Session and Event / Dynamic Workflow / File / Memory Store / Skill / Vault / Credential / Deployment / Webhook / Usage | Agents / Sessions / Environments / Vaults | 应用（智能体应用、工作流应用）+ 组件（Prompt 模板、长期记忆（旧）、其他） |
| **历史查询** | 通过 Session 与 Event 资源消费事件流 | `sessions.turns.list`、`sessions.turns.items.list`（`order=asc/desc`）；实时订阅**不补发历史** | 组件类提供 List 接口（`maxResults` + `nextToken`） |
| **分页约定** | `limit` 默认 20 / 最大 100，`page` 传 `next_page`；会话列表文档另写 1～1000（默认 100），存在不一致 | 列表接口 `limit` + `order` | `ListMemories`：`maxResults` ∈ [1,50]，默认 10；`ListMemoryNodes` 未给出范围与默认值 |
| **计费方式** | 三份文档均**未给出计费口径**；Managed 侧提供 Usage（用量统计）模块可用于对账，实际计费以控制台与官方计费说明为准 | 同左，文档未说明 | 同左，文档未说明 |
| **典型场景** | 长任务、需要沙箱与工具审批、需要部署/回调/用量统计的生产级 Agent | 已有 OpenAI 代码迁移、轻量多轮对话、快速原型 | 调用控制台已发布应用、Prompt 模板与记忆等组件的管理集成 |

---

## 三、接入与调用流程差异

### 3.1 Managed Agents：资源先建、SSE 先连、任务后提

标准顺序为五步，**顺序错了就会丢事件**：

1. `POST /agents` → `agent_xxx`（长期复用）
2. `POST /environments`（`config.type=cloud`）→ `env_xxx`（长期复用）
3. `POST /sessions` 绑定 `agent` 与 `environment_id` → `sesn_xxx`，业务侧保存「业务会话 ↔ Session ID」映射
4. `GET /sessions/{id}/events/stream`（`Accept: text/event-stream`），**确认 HTTP 2xx 且 `Content-Type: text/event-stream`**
5. `POST /sessions/{id}/events` 提交 `input`，异步进入 `running`，结果只从 SSE 读

> 这是三者中「异步语义」最强的一套：不要把 POST 200 当成执行成功。

### 3.2 OpenAI 兼容：一次调用拿到首轮流

```python
agent = client.beta.agents.create(model="<workspace 可用模型>", name="quickstart-agent", instructions="回答简洁。")
stream = client.beta.agents.sessions.create(
    agent_id=agent.id, environment={"type": "none"}, input="用一句话介绍你自己。", stream=True
)
```

续轮用 `sessions.stream(session_id, input=...)`，它**先订阅再提交**，避免漏掉快速回复；提交前确认 Session 已回到 `idle`。清理时注意语义差异：删除 Session 会停止执行并清理公开历史；删除 Agent 只影响后续新建 Session，不影响已有 Session 快照。

### 3.3 Flow Agent：先分清「哪一类接口」

接入前的第一个判断不是参数，而是**域名与鉴权**：

- 调已发布应用 → 应用网关 + API Key Bearer；
- 管 Prompt 模板 / 长期记忆 → `bailian.{regionId}.aliyuncs.com` + AccessKey 签名，且需 RAM 授权（权限点形如 `sfm:CreateMemory`、`sfm:ListMemoryNodes`，资源类型 `*`，不支持资源级授权）。

用 Bearer 调组件类接口必然失败；手工拼签名成本高，直接用阿里云 SDK 或 OpenAPI Explorer。

---

## 四、适用场景建议

### 4.1 优先选 Managed Agents API

- **需要真实沙箱**：代码执行、文件读写、apt/pip/npm 依赖预装。
- **长时任务与工具审批**：任务执行时间长、存在 `requires_action` 人工审批环节。
- **需要平台侧运维能力**：Deployment、Webhook 回调、Usage 用量统计、Skill / Vault / Credential 管理。
- **多语言后端**：需要 Java SDK（≥ 2.22.24）与 Python 双栈一致接入。
- **需要动态工作流**：Dynamic Workflow 资源在该模块下提供。

代价：资源概念多（Agent / Environment / Session 三层）、必须自行维护 SSE 连接与业务会话映射、SDK 版本门槛明确。

### 4.2 优先选 OpenAI 兼容 Agents API

- **存量 OpenAI 代码迁移**：只改 `base_url` 与 `api_key`，保留 `client.beta.agents.*` 写法。
- **轻量对话与快速原型**：`environment={"type":"none"}` 即可跑通，无需先建环境。
- **需要结构化历史回溯**：Turns / Items 列表接口比裸事件流更适合做「会话回放」「审计视图」。
- **团队熟悉 OpenAI 生态**：学习成本最低。

代价：`type=none` 下没有 Shell / 文件 / 环境侧 MCP，容易误判为「工具不生效」；实时订阅不补发历史，断线重连需自行用 Turns/Items 补齐。

### 4.3 优先选 Flow Agent API

- **编排已在控制台完成**：产品/运营在控制台维护智能体应用或工作流应用，代码只做调用。
- **需要工作流应用**：可视化编排的多节点流程，直接以应用形式发布调用。
- **组件管理与后台集成**：Prompt 模板管理、长期记忆体 / 记忆片段的 CRUD 与批量同步。

代价：两类接口双域名双鉴权，心智负担在「区分接口类别」；长期记忆接口已标注为「旧」版，且 API 侧**不支持存储与管理用户画像**（需在控制台操作），新项目应先评估控制台新版长期记忆能力。

---

## 五、面向开发者的选型参考

### 5.1 决策路径

| 判断点 | 是 | 否 |
| --- | --- | --- |
| Agent 编排是否已在控制台完成、只需调用？ | → **Flow Agent（应用调用）** | 继续 |
| 是否要复用现有 OpenAI SDK 代码 / 快速起原型？ | → **OpenAI 兼容 Agents** | 继续 |
| 是否需要沙箱、工具审批、部署回调、用量统计？ | → **Managed Agents** | 两者皆可，按团队栈选 |
| 是否需要 Java SDK？ | → **Managed Agents**（OpenAI 兼容侧文档以 Python 为主） | 按熟悉度选 |
| 只是要管理 Prompt 模板 / 记忆等组件？ | → **Flow Agent（组件类 OpenAPI）** | — |

### 5.2 工程落地检查清单

**通用**
- [ ] API Key 归属工作空间正确；按最严格假设保管（Managed 文档中「工作空间级」与「账号级」两种表述并存，以控制台实际配置为准）。
- [ ] RAM 子账号先授权；Flow 组件类按表格实际 `Action` 字符串（`sfm:` 前缀）配策略，不要按「访问级别」文字（Write/Read/List）配。
- [ ] 计费口径未在 API 文档中给出，上线前单独确认计费与配额；Managed 侧可用 Usage 模块做对账。

**Managed Agents**
- [ ] SSE 先建立并校验 `Content-Type: text/event-stream`，再 POST 输入。
- [ ] 业务侧持久化「业务会话 ↔ `sesn_xxx`」映射。
- [ ] 分页不要硬编码 100 上限（会话列表文档写 1～1000，错误码示例文案却是 1～100），以接口实际返回为准。
- [ ] 会话级 `agent` 覆盖 / `mcp_configs` 需 Python ≥ 1.27.7 / Java ≥ 2.23.2；REST 不受此限。
- [ ] 记录响应头 `x-request-id` 便于排障。

**OpenAI 兼容**
- [ ] 模型名以工作空间可用列表为准，**不要直接复制快速开始里的 `qwen3.8-max`**（疑为占位或过时值）。
- [ ] 需要工具能力时不要用 `environment={"type":"none"}`。
- [ ] 续轮前确认 Session 处于 `idle`；断线后用 Turns/Items 补历史。
- [ ] `OpenAI-Beta: agents=v1` 可省略，服务端不依赖它选默认值。

**Flow Agent**
- [ ] 先确认接口类别，再决定 Bearer 还是 AccessKey 签名。
- [ ] `workspaceId` 虽在 CreateMemoryNode 文档中标「可选」，但它是 URL 路径组成部分，**实际必填**。
- [ ] 字段校验按文字约束实现：`description` 1～50 字符、`content` 1～200 字符，字符集为中英文数字与 `: _ . -`；官方示例中的 `$APP_ID` 视为占位符，不要放行 `$`。
- [ ] `ListMemoryNodes` 未给出 `maxResults` 范围与默认值，分页请显式传值并以 `nextToken` 为空作为终止条件。
- [ ] 新项目优先评估新版长期记忆；用户画像相关能力目前只能在控制台操作。

### 5.3 组合与迁移建议

- **可以共存**：控制台编排的应用用 Flow Agent 调用，代码侧新建的长任务 Agent 用 Managed Agents，两者不冲突；但要注意工作空间 ID 形态与域名不同，配置项应分环境管理而非复用同一常量。
- **从 OpenAI 兼容迁到 Managed**：主要改造点在「输入结构」（字符串 → 事件数组）、「结果获取」（创建响应即带流 → 独立 SSE 通道）与「环境资源」（`type=none` → 显式创建 `env_xxx`）。
- **从 Managed 迁到 OpenAI 兼容**：需评估是否失去 Deployment / Webhook / Usage / Dynamic Workflow 等平台侧能力，这些在兼容层资源模型（Agents / Sessions / Environments / Vaults）中没有对应项。

---

## 六、已知文档不一致与风险提示

| 项 | 现象 | 处理建议 |
| --- | --- | --- |
| API Key 权限范围 | Managed 认证文档同时出现「工作空间级」与「账号级」表述 | 以控制台实际配置为准，按账号级最严格假设保管 |
| 分页上限 | 通用列表 1～100（默认 20）vs 会话列表 1～1000（默认 100）vs 错误文案 1～100 | 不硬编码上限，以接口返回为准 |
| 示例模型名 | OpenAI 兼容快速开始使用 `qwen3.8-max` | 视为占位，改用工作空间可用模型 |
| RAM 访问级别 | 文字写 Write/Read/List，表格取值 `create/get/update/delete/list`；前缀 `sfm:` 而非 `bailian` | 以表格 `Action` 字符串为准 |
| `workspaceId` 必填性 | CreateMemoryNode 标「可选」，其余标「必填」 | 一律按必填处理 |
| 字符约束与示例 | `description` 示例含 `$`，与字符集约束冲突；UpdateMemoryNode 未重申长度 | 按文字约束校验，示例中的 `$APP_ID` 当占位符 |
| 计费 | 三份文档均未描述计费方式 | 上线前单独确认，勿按 token 单价自行推算 |

---

## 七、小结

- **要沙箱、要审批、要平台运维能力** → Managed Agents API。
- **要迁移 OpenAI 代码、要最快跑通** → OpenAI 兼容 Agents API。
- **编排已在控制台、或只是管组件** → Flow Agent API（并先分清应用调用与组件类两套鉴权）。

三者不是替代关系，而是**运行时深度**与**接入成本**的不同取舍：Managed 最重也最完整，OpenAI 兼容最轻也最熟悉，Flow Agent 最贴近「控制台即产品」的协作模式。选型时先回答「Agent 定义放在代码里还是控制台里」，再回答「需不需要沙箱」，绝大多数场景就能落到唯一选项。

延伸阅读：Managed Agents API、OpenAI 兼容 Agents API、Flow Agent API 各自的概览、认证、快速开始与错误码文档。

## 被对比主题页

- [managed agents api](../api/managed-agents-api.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)
- [flow agent api](../api/flow-agent-api.md)


