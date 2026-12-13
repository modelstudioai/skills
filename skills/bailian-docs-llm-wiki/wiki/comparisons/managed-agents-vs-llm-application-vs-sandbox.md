# 智能体开发路径对比：托管 Agent、LLM 应用与沙箱

百炼平台在「智能体开发」方向上提供了三条并行且互补的路径：**托管 Agent（Managed Agents）**、**LLM 应用（Flow Agent：智能体应用 / 工作流应用）** 与 **沙箱（Harness Sandbox）**。三者都能"让模型干活"，但抽象层级完全不同：托管 Agent 交付的是**带状态的智能体运行时**，LLM 应用交付的是**可视化编排的应用**，沙箱交付的是**隔离的执行环境**。

由于三者在文档中都出现"Agent""沙箱""工具"等词汇，开发者在选型时容易混淆：例如托管 Agent 的 Environment 与 Harness Sandbox 的实例并不是同一层资源；LLM 应用中的"脚本节点沙箱"也远不等于 Harness Sandbox 的完整容器。本页从输入输出契约、模型与计费、API 接入、运行限制等维度做横向对比，并给出面向开发者的选型决策路径与组合使用建议，帮助团队在项目启动阶段就选对底座，避免中途返工。

---

## 一、三条路径的一句话定位

| 路径 | 一句话定位 | 你负责什么 | 平台负责什么 |
| --- | --- | --- | --- |
| 托管 Agent（Managed Agents） | 服务端托管会话状态、沙箱环境与工具执行的智能体运行时 | 定义 Agent 配置（提示词、模型、工具、MCP、Skill）、驱动会话 | 会话状态持久化、工具执行、事件流、中断续接、产物管理 |
| LLM 应用（Flow Agent） | 可视化构建、调试、发布智能体应用与工作流应用 | 在画布上配置节点 / 用自然语言配置智能体 | 模型调度、RAG 检索、工具调用、流程执行与可观测 |
| 沙箱（Harness Sandbox） | 兼容 E2B 协议的云端隔离执行环境 | 自己写 Agent 循环、自己调模型、自己管实例生命周期 | 容器隔离、代码执行、浏览器、文件读写、暂停恢复 |

**抽象层级由高到低**：LLM 应用（零代码 / 低代码） → 托管 Agent（配置 + API 驱动） → 沙箱（纯代码，自由度最高）。自由度越高，需要自己实现的编排、状态、重试、可观测逻辑就越多。

---

## 二、关键维度对比

### 2.1 交互契约与状态

| 维度 | 托管 Agent | LLM 应用 | 沙箱 |
| --- | --- | --- | --- |
| 开发方式 | API / 控制台定义资源，代码驱动会话 | 智能体应用：自然语言零代码；工作流：可视化节点低代码 | 代码优先（E2B SDK + DashScope SDK / REST） |
| 核心资源 | Agent、Environment、Session、Event、Memory Store、Deployment、Vault/Credential、Webhook Endpoint | 应用（智能体 / 工作流）、节点、知识库、插件、记忆库 | 模版（`templateCode`）、实例（`sandboxID`） |
| 输入格式 | 会话事件 `content`；多模态图片**必须**以 `file_id` 传入且文件状态为 `available` | 开始节点预置 `query`(String)、`historyList`(Array)、`imageList`(Array)；自定义变量支持 String/Number/Boolean/Object/File/Array | 命令字符串、代码片段、文件写入；模版挂载文件最多 5 个，落在 `/home/user/workspace/uploads/` |
| 输出格式 | 会话级 **SSE 事件流**（消息 / 工具调用 / 状态变更）；`mark_artifacts` 标记产物并返回 `file_id`，经 Files API 取回 | 结束节点支持文本输出、JSON 输出、流式输出；**流式开关仅对文本输出生效，JSON 不支持流式** | `commands.run` 的 stdout/stderr、`run_code` 结果、文件系统产物、浏览器 CDP / VNC 画面 |
| 状态管理 | 服务端持久化事件历史，支持**中断与续接**；Session 创建时快照 Agent 配置 | 应用本身无长驻会话状态；靠节点记忆（本节点缓存 1–50 轮，默认 3）、`historyList` 自定义缓存、记忆库节点 / 长期记忆 API | 实例级文件系统与内存；`pause` 保留状态、`connect` 恢复、`kill` 释放即丢弃 |
| 中间输出 | 事件流天然逐步可见 | 流程输出节点可多处插入，但**仅在对话中展示，不作为变量供下游引用** | 由开发者自行打印 / 上报 |
| 可观测性 | 事件历史服务端留存，可回放 | Agent 2.0 完整展示每轮「规划-执行-反思」；Agent 1.0 只展示最终结果 | 命令输出、日志、VNC / VSCode Server 人工介入 |

### 2.2 模型与计费

| 维度 | 托管 Agent | LLM 应用 | 沙箱 |
| --- | --- | --- | --- |
| 模型选择方式 | `model: { "id": "..." }`，能力与计费档位由 ID 决定 | 模型选择器分「智能模式」与「指定模型」两类，智能模式四档需手动选定 | 基础镜像**不绑定模型**，由开发者自行调用；Harness 模版为全托管运行时 |
| 文档出现的模型 / 档位 | `qwen3.8-max`（旗舰）、`qwen3.7-max`、`qwen3.7-plus`、`qwen3.6-flash`（低成本），以及 `auto`、`performance` 等档位别名；实际列表以控制台下拉为准 | AUTO / 性能（1M 上下文、快速响应、工具调用）/ 均衡（推理增强、256K）/ 经济（标准推理、256K、高性价比） | 无模型档位概念，成本体现在实例资源规格 |
| 多模型混用 | 支持：多智能体编队中各成员按角色混用，实现「旗舰规划 + 廉价阅读」的成本分层 | 工作流中不同大模型节点可各自选模型 | 完全自定义 |
| 自动路由 | 通过 `auto` 等档位别名 | AUTO 按复杂度路由：简单→经济、中等→均衡、复杂→性能；上下文超 **200K** 时至少路由到性能档 | 不适用 |
| 计费方式 | 模型按 ID 对应档位计费；`web_search` **0.03 元/次**，`web_fetch` 限时免费；MCP 自定义脚本部署（`npx`/`uvx`）会真实部署到函数计算并计费，`http` 仅注册端点不产生部署费用 | 直选三档按对应档位计费；**AUTO 按统一刊例价计费，与实际路由到的模型无关** | 按实例资源规格（基础款 / 进阶款 / 旗舰款）与生命周期计费，具体单价以产品定价页为准 |
| 成本优化抓手 | 模型分层、按需启用工具、控制 `web_search` 次数、MCP 优先用 `http` 接入 | 简单任务走经济档、避免长上下文触发 AUTO 升档、批处理并行度控制 | 空闲超时 / 最大存活时间二选一（最长 7 天）、用完 `pause` 或 `kill` |

### 2.3 工具与执行能力

| 维度 | 托管 Agent | LLM 应用 | 沙箱 |
| --- | --- | --- | --- |
| 内置工具 | `bash`、`write`/`read`/`edit`、`glob`/`grep`、`web_search`/`web_fetch`、`todo_write`、`mark_artifacts`、`search_knowledgebases`（通过「知识库-检索策略」配置） | 节点体系：大模型、多模态生成、知识库、API、MCP、数据连接器、插件、应用组件、流程输出、记忆库、脚本、条件判断、意图分类、循环、批处理、变量处理/赋值、参数提取、文档/图片/音频/视频解析、智能体创建/群组、函数计算、AppFlow、**MA 同步执行 / MA 异步任务** | 终端命令、文件读写、Python RPC（`run_code`）、浏览器；Harness 模版另预置 Cron 定时调度、多平台消息（Telegram/Discord/Slack 等）、VNC、VSCode Server |
| 代码执行环境 | 会话绑定的 Environment 沙箱容器（预装包、网络策略可配） | 脚本节点：JavaScript(V8/ES2022) 或 Python，**沙箱隔离且无法访问公网**；函数计算节点需同主账号 FC，地域限杭州/北京/上海/深圳，**超时固定 60 秒不可修改** | 完整容器：`code-interpreter-v1`（Python/Node.js）、`browser`（3000 端口 CDP）、`all-in-one`（3000 浏览器 + 5000 Code Interpreter/envd） |
| 联网能力 | `web_search` / `web_fetch` 内置工具 + Environment 网络策略 | API 节点（GET/POST/PUT/PATCH/DELETE，超时 1–120 秒默认 5，失败重试默认开启最多 10 次）、插件、MCP；脚本节点不能直接联网 | 模版级网络白名单 / 黑名单规则 |
| 知识检索（RAG） | `search_knowledgebases` + 知识库检索策略 | 知识库节点 / 智能体应用中知识库统一为工具 | 需自行实现（挂载文件 + 自写检索代码） |
| 扩展机制 | MCP（`official` 市场 / `customer` 自定义：插件、脚本部署、AI 网关、阿里云 OpenAPI）、Skill（zip ≤10 MB，根目录含 `SKILL.md`）、多智能体 `coordinator` 编队（1–20 项） | 插件 / MCP / API / 应用组件 / 函数计算 / AppFlow | 自定义镜像与环境变量、Harness 模版（DeepSeek Harness、OpenClaw、Codex、Hermes Agent，API 中为 `MANAGED` 类型） |
| 多智能体 | `multiagent.type` 仅支持 `coordinator`；编排工具由平台自动注入（协调者 `create_agent`/`list_agents`/`wait_for_agents`，成员 `submit_result`） | 智能体创建 / 智能体群组节点 | 自行实现 |
| 定时 / 异步 | Deployment（控制台称「部署」）定时或手动触发；Webhook Endpoint 工作空间级事件推送 | MA 异步任务节点；工作流自身为请求驱动 | Harness 模版内置 Cron；实例最长存活 7 天 |

### 2.4 API 接入与工程约束

| 维度 | 托管 Agent | LLM 应用 | 沙箱 |
| --- | --- | --- | --- |
| 接入形态 | 资源管理 API（Agent / Environment / Session / Event / Files 等）+ 会话 SSE 订阅 | 应用调用 API；**Agent 2.0 目前仅支持 API 调用** | 数据面 E2B SDK / API；管控面 DashScope SDK 或 REST |
| 端点 | 以官方 API 文档为准（会话事件流 + Files API 取产物） | 以官方应用调用 API 文档为准 | 数据面 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox`；管控面 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（不带 sandbox 路径） |
| 鉴权 | 百炼 API Key | 百炼 API Key | `headers.Authorization: Bearer <百炼 API Key>` 为真实凭证；E2B SDK 的 `api_key` 只是必填占位（需满足 `e2b_` + 十六进制，推荐 `e2b_${ALIYUN_UID}`），平台侧不用它鉴权 |
| SDK / 版本 | REST + SSE | 控制台 + API | `e2b==2.31.0`、`e2b-code-interpreter==2.8.1`（需 `run_code` 时）；`dashscope>=2.1.5`（Python 3.9+）、`dashscope-sdk-java>=3.0.0`（JDK 8+） |
| 前置准备 | 创建 Agent → 创建 Environment → 创建 Session（绑定并挂载资源） | 控制台建应用、配知识库 / 工具、发布 | 服务授权（SLR：`AliyunServiceRoleForSFMSandbox` / `AliyunServiceRolePolicyForSFMSandbox`，勾选《数据访问授权协议》）→ 创建模版 → 取同工作空间 API Key → 创建实例；模版创建后需 `awaitReady()` / `wait_ready()` |
| 分享 / 渠道 | Webhook 事件推送、Deployment 触发 | 魔笔 UI、钉钉、微信、音视频实时互动等分享渠道**仅适用于 Agent 1.0** | Harness 模版支持聊天软件接入（如 OpenClaw） |
| 典型工程限制 | Skill `name` 仅小写字母/数字/连字符且 ≤64 字符，`description` ≤1024 字符且不含尖括号；包体 ≤10 MB；`download_file` 已下线 | 意图分类最多 60 个意图；循环指定次数 1–1000；批处理次数上限默认 30、并行默认 5，体内不能嵌套批处理/循环；大模型节点自带批量模式默认上限 50（范围 1–100）、并行 1–10，且不支持记忆/失败重试/异常处理 | 挂载文件最多 5 个且 `mntConfig.mountPath` 必须以 `/home/user/workspace/uploads/` 开头；空闲超时与最大存活时间**二选一**，最长 7 天 |

---

## 三、各方案的适用场景建议

### 3.1 优先选托管 Agent（Managed Agents）

适合"**任务开放式、步骤不确定、需要多步工具调用并可能跑很久**"的场景：

- **深度研究与报告**：联网搜索 → 抓取正文 → 交叉验证 → 撰写 → 产出文件，步数由模型自行决定。
- **数据分析与文件处理**：上传数据文件，`bash` + `read`/`write`/`edit` 反复迭代，`mark_artifacts` 输出图表与报告。
- **代码类任务**：在 Environment 中安装依赖、跑测试、按报错迭代修改。
- **需要人工介入的流程**：审批、中断后续接、长时任务进度订阅（SSE + Webhook）。
- **成本敏感的复杂任务**：用 `coordinator` 编队做「旗舰规划 + 廉价阅读」的模型分层。
- **周期性自动化**：Deployment 定时触发日报、巡检、监控汇总。

不太适合：只需要一次问答的简单客服；需要非技术同学在画布上频繁改流程的场景；需要魔笔/钉钉/微信等现成分享渠道的场景。

### 3.2 优先选 LLM 应用（Flow Agent）

**智能体应用（Agent 2.0）** 适合：

- 智能客服、基于私有资料的知识问答、任务助理。
- 开放式对话，工具调用顺序交给模型自主规划（知识库与 MCP 统一为工具）。
- 团队里有产品/运营需要直接参与配置与调试，追求零代码快速上线。

**工作流应用**适合：

- **步骤已知、要求可复现**的链路：报告生成、订单处理、多步骤审批。
- 需要明确分支与兜底：条件判断（条件组之间为「或」，保留默认 ELSE）、意图分类（单选/多选）。
- 需要结构化输出对接下游系统：结束节点 JSON 输出（注意不支持流式）。
- 需要批量处理：批处理节点并行遍历数组，或大模型节点的批量模式（二者默认值与能力不同，不要混用理解）。

版本选择提醒：若业务依赖魔笔 UI、钉钉、微信、音视频实时互动等分享渠道，需评估使用 **Agent 1.0**；Agent 2.0 目前仅支持 API 调用，但具备完整「规划-执行-反思」可观测链路。

### 3.3 优先选沙箱（Harness Sandbox）

适合"**执行环境本身就是核心需求**"或"**要自建 Agent 框架**"的场景：

- **数据分析 / 脚本运行 / 报表生成**：`code-interpreter-v1`，轻量 Python / Node.js 执行。
- **网页自动化、截图、UI 测试**：`browser` 镜像，3000 端口 CDP 接入。
- **浏览器产物需在同会话内继续用代码处理**：`all-in-one`（3000 浏览器 + 5000 Code Interpreter/envd）。
- **已有自研 Agent / 开源框架**：只缺一个安全、可暂停恢复的执行底座，兼容 E2B 协议可低成本迁移。
- **需要开箱即用的智能体运行时**：Harness 模版（DeepSeek Harness 通用办公/编程、OpenClaw 常驻个人助理、Codex 编程、Hermes Agent 跨会话记忆与技能积累），自带 Cron、消息平台、VNC、VSCode Server。
- **需要人工可视化接管**：VNC 看浏览器、VSCode Server 直接改文件。

不太适合：不想写编排代码的团队；只需要 RAG 问答；需要平台托管会话语义与事件历史（沙箱只托管环境，不托管"智能体思考过程"）。

---

## 四、面向开发者的技术选型参考

### 4.1 五问决策路径

1. **步骤是否已知且必须可复现？**
   - 是 → **工作流应用**（可视化编排 + 条件/意图分支 + JSON 输出）。
   - 否 → 进入第 2 问。

2. **是否需要多步工具调用、代码执行、文件处理，且希望平台托管会话状态与中断续接？**
   - 是 → **托管 Agent**。
   - 否 → 进入第 3 问。

3. **是否只是基于私有资料的问答 / 开放式对话，且希望零代码快速上线？**
   - 是 → **智能体应用（Agent 2.0）**；若必须用魔笔/钉钉/微信分享渠道，评估 **Agent 1.0**。
   - 否 → 进入第 4 问。

4. **是否已有自研 Agent 循环，只需要隔离执行环境（代码 / 浏览器 / 文件）？**
   - 是 → **沙箱基础镜像**（`code-interpreter-v1` / `browser` / `all-in-one`）。
   - 否 → 进入第 5 问。

5. **是否想直接复用一个成熟的智能体运行时（编程、办公、常驻助理、跨会话记忆）？**
   - 是 → **沙箱 Harness 模版**（`MANAGED` 类型，按 `harnessType` 选择）。

### 4.2 按团队画像推荐

| 团队画像 | 推荐路径 | 理由 |
| --- | --- | --- |
| 产品/运营主导，工程资源少 | 智能体应用 → 需要固定流程时补工作流 | 零代码/低代码，控制台即可迭代 |
| 后端团队，要把 Agent 嵌入现有系统 | 托管 Agent（SSE + Webhook + Files API） | 会话状态、工具执行、产物由平台托管，自己只做业务集成 |
| 已有 Agent 框架 / 迁移 E2B 生态 | 沙箱 + 自研编排 | 协议兼容，改造成本低，自由度最高 |
| 需要浏览器自动化 + 数据后处理 | 沙箱 `all-in-one`，外层用托管 Agent 或工作流驱动 | 同会话内浏览器与代码互通 |
| 强合规 / 流程审计要求 | 工作流应用（可复现链路）+ 托管 Agent（事件历史留存） | 流程确定性与过程可追溯兼顾 |

### 4.3 组合使用模式（推荐）

三条路径并非互斥，实践中常见以下组合：

- **工作流 + 托管 Agent**：工作流提供「MA 同步执行」「MA 异步任务」节点。用工作流做确定性外壳（参数校验、分支、结构化输出），把开放式子任务下沉给托管 Agent；短任务走同步、长任务走异步。
- **托管 Agent + 模型分层**：`coordinator` 编队中，协调者用旗舰档规划，成员用低成本档做阅读/抓取，显著压低长任务成本。
- **沙箱 + 自研 Agent + 平台模型 API**：沙箱只负责执行，模型调用与编排完全自控，适合需要精细控制上下文与重试策略的团队。
- **Harness 模版做能力验证**：先用 Harness 模版快速验证"某类智能体能否解决业务问题"，验证通过后再决定是落到托管 Agent（要平台托管状态）还是自研 + 沙箱（要极致控制）。

### 4.4 选型时容易踩的坑

**托管 Agent**

- `default_config.enabled` 的语义在文档中表述不一致（一处称设为 `true` 会启用工具包下全部 10 个内置工具，另一处称仅设它不会把工具发给模型）。**保守做法**：`default_config.enabled: false`，并在 `configs[]` 中逐工具显式 `enabled: true`。
- 多模态：`performance` 档实测不支持图片输入，`auto` / `qwen3.7-plus` / `qwen3.8-max` 可用；Base64 `image_data` 虽被接口接受但模型看不到图片，**当前只能用 `file_id`**。
- 更换模型不会改变已有会话锁定的版本，**需新建会话**。
- MCP 工具名与内置工具名不同，system prompt 中引用的名称必须与实际启用的一致；MCP 服务挂载后其下工具默认全部启用，可逐个关闭。
- Skill 上传后进入 `checking`，只有 `active` 才能挂载，`rejected` 需修包重传；运行时目录为 `/root/workspace/skills/<name>/`，通过 `activate_skill` 加载。
- 取产物走 Files API，`download_file` 已下线。
- 编队条目 `type` 为 `self` 时最多一个且不可传 `id`/`version`；传 `"agents": []` 会清空编队回退单智能体。

**LLM 应用**

- **JSON 输出不支持流式**，需要"结构化 + 打字机效果"时要重新设计契约。
- 流程输出节点内容仅在对话展示，**不能作为下游变量**；结束节点每个工作流仅一个。
- 脚本节点**无法访问公网**，外部请求改用 API / 插件 / MCP 节点；输出变量名必须与 return 对象键名完全一致。
- 函数计算节点**超时固定 60 秒**，长耗时逻辑不要放这里。
- 条件判断中每个满足的条件组分支都会执行，多分支后建议接变量处理节点的「聚合分组」取非空值，避免下游空值报错。
- 循环跨轮次传值需**中间变量 + 变量赋值节点**；批处理体内不能嵌套批处理或循环，也不支持流程输出节点。
- 意图分类节点的「思考模式」（快速/效果）是节点级配置，与模型参数 `enable_thinking` 不是同一开关。
- `historyList` / `imageList` 不在面板显示，需在支持记忆的节点中通过「自定义缓存」引用。

**沙箱**

- E2B SDK 的 `api_key` 是占位参数，**真实鉴权在 `headers.Authorization`**；漏传 header 会鉴权失败。
- 数据面与管控面 `base_url` 不同（前者带 `/api/v1/agentstudio/sandbox`，后者不带）。
- 模版创建后必须 `awaitReady()` / `wait_ready()` 等待构建完成再创建实例。
- 挂载文件最多 5 个，`mntConfig.mountPath` 必须以 `/home/user/workspace/uploads/` 开头。
- 空闲超时与最大存活时间**二选一**，最长 7 天；长驻助理类场景要显式设计续期或恢复策略。
- API Key 必须与模版属于**同一工作空间**；首次创建模版需完成 SLR 服务授权。
- 需要 `run_code` 时额外安装 `e2b-code-interpreter`。

### 4.5 迁移与演进建议

- **从沙箱走向托管 Agent**：若发现自己在反复实现会话状态、事件持久化、工具调度、中断续接，说明该上升到托管 Agent 层。
- **从托管 Agent 走向工作流外壳**：若业务方开始要求"流程必须固定、输出必须结构化、每步可审计"，用工作流做外壳、把不确定部分留给 MA 节点。
- **从智能体应用走向工作流**：当模型自主规划导致结果不稳定、复现困难时，把已知步骤显式编排为工作流。
- **成本控制通用原则**：先做模型分层（规划用强模型、执行/阅读用低成本档），再控工具调用次数（尤其按次计费的 `web_search`），最后管住实例存活时长（沙箱 `pause`/`kill`）。

---

## 五、速查结论

| 你的诉求 | 直接选 |
| --- | --- |
| 零代码做知识问答客服 | 智能体应用（Agent 2.0；需分享渠道则评估 1.0） |
| 固定流程、可复现、结构化输出 | 工作流应用 |
| 开放式长任务、多步工具、代码执行、可中断续接 | 托管 Agent |
| 定时跑日报 / 巡检 | 托管 Agent Deployment（或 Harness 模版 Cron） |
| 只要一个安全的代码执行环境 | 沙箱 `code-interpreter-v1` |
| 网页自动化 / 截图 / UI 测试 | 沙箱 `browser`（需后续代码处理选 `all-in-one`） |
| 复用成熟编程 / 办公 / 常驻助理运行时 | 沙箱 Harness 模版（Codex / DeepSeek Harness / OpenClaw / Hermes Agent） |
| 确定性外壳 + 开放式子任务 | 工作流 + MA 同步/异步节点 |

---

## 相关文档

- 智能体开发：托管 Agent（资源模型、模型与工具支持、关键参数、配额限制）
- 智能体开发：LLM 应用（应用类型选型、模型与节点参数、工作流节点体系、外部能力接入）
- 智能体开发：沙箱（模版与实例、基础镜像与 Harness 类型、E2B / DashScope SDK 接入）
- 托管 Agent 概述、Agent 工具配置、Agent Skills、多智能体协作
- 托管 Agent 最佳实践：搭一个数据分析 Agent、多模态输入与图片问答、联网研究与模型成本分层、多智能体定制复杂提案
- Flow Agent 概述、新版智能体应用（Agent 2.0）、分享智能体应用、工作流应用、大模型节点、开始和结束节点、批处理节点
- 沙箱概述、快速开始、实例管理与使用、使用 SDK

> 说明：文中模型 ID、档位名称、配额与单价均以控制台实际可选项与官方定价页为准；未在原始文档中明确给出的 API 路径与沙箱计费单价，本页不作推断，请查阅对应 API 文档与定价说明。

## 被对比主题页

- [agent development managed agents](../guides/agent-development-managed-agents.md)
- [agent development llm application](../guides/agent-development-llm-application.md)
- [agent development sandbox](../guides/agent-development-sandbox.md)


