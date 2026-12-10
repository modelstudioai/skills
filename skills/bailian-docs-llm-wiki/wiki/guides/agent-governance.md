# agent governance

Agent 治理是百炼平台围绕 Agent 全生命周期提供的两块能力：**Evolution**（观测、评测、优化、自进化）与 **Security**（资产盘点、风险防护、审计留痕）。Evolution 基于 OpenTelemetry GenAI 标准记录调用链路，用评测集与评估器量化输出质量，并把线上 Trace 与调试反馈回流为 Prompt/Skill 的改进方案；Security 则随 Agent 使用模块自动生效默认防护，并可选开通高级防护策略。两者均以控制台为主要入口，Security 额外提供 CLI 与 REST API。

## 能力构成与支持范围

治理入口见 [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md)，分为 Evolution 与 Security 两个子模块。

| 模块 | 子能力 | 主要用途 |
| --- | --- | --- |
| Evolution | 自进化、应用观测、应用评测、应用优化、标签管理 | 定位反复出现的问题并生成/验证改进方案 |
| Security | 防护总览、Agent 资产、安全策略、风险与审计 | 盘点攻击面、拦截风险、留痕回溯 |

观测与防护的对象口径不同，开发时需注意区分：

| 对象 | Evolution 观测 | Security 防护 |
| --- | --- | --- |
| Flow Agent（Agent 1.0 / Agent 2.0、工作流应用） | Trace 列表、监控统计、限流统计 | 输入输出内容安全 |
| Managed Agent | 会话列表 → Trace 列表；Agent 总量、会话数、Token 总量、工具调用次数、RunTime 时长 | 运行时行为安全（沙箱隔离、工具调用拦截、凭证隔离） |
| RAG / Memory / Store | — | 知识库内容安全 / 记忆读写检测 / MCP、Skill 供应链静态扫描 |

> **注意**：Flow Agent 页签**暂不支持通过 Assistant API 创建的智能体应用**；Managed Agent 的 Trace 列表仅展示调用链路，不提供监控统计与限流统计。详见 [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md)。

## Evolution

### 前置准备

- 使用阿里云账号登录 Evolution 控制台。
- 观测首次使用需在**应用观测配置**中：授权可观测链路 OpenTelemetry 服务角色 → 开通服务 → 初始化 LogStore。建议用主账号操作，子账号需主账号授予必要权限；开通通常分钟级生效。
- Flow Agent 应用需**已发布**且属于当前业务空间，否则不会出现在观测列表中。

### 自进化

自进化分析调用记录与业务反馈，定位反复出现的问题，生成并验证 Prompt 或 Skill 的改进方案。可从预设场景（通用 AI 助手、智能客服、风控审核、内容创造助手、BI 分析、路由决策）体验，也可自定义关联百炼智能体应用。

关键配置（见 [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md)）：

| 参数 | 约束 / 取值 |
| --- | --- |
| 项目名称 | 最多 50 字符 |
| 关联应用 | 当前业务空间中**已发布**的智能体；一个智能体只能关联一个进化项目 |
| 进化目标 / 其他自定义要求 | 自然语言描述期望行为与需保留的业务约束 |
| 优化策略 | 提示词优化、Skill 优化，至少开启一项，可同时开启 |
| 生效方式 | 每项策略独立选择：自动生效 / 人工确认 |
| 触发设置 | 定时进化：每天或每周（按周需选星期）+ 运行时间 |
| 案例上限 | 单次定时任务的分析量，从该时段调用中随机抽取（如 200 条） |

使用要点：

- 关联应用即授权进化引擎分析其调用数据，并默认开启该应用的观测。
- 每天 08:00 运行会分析前一天 00:00–24:00 的调用案例与反馈。
- **快速体验**中的采纳仅更新体验版本；正式定时任务与统计在**进化记录**查看（覆盖案例、进化次数、进化采纳次数）。
- 场景体验的应用与优化策略由模板指定，**不支持替换**；需用自己的应用请走「自定义创建」。

> **注意**：验证问题案例与回归测试会按需创建数据集、评估器和评测任务，评测任务调用 Agent API 会产生**额外模型费用**；限时免费期间每日可分析的进化案例数有上限，全部项目与业务空间共享额度。

### 应用观测与告警

- 在应用列表点击**开启观测**后数据自动上报，Flow Agent 数据同步与指标更新为**分钟级**。
- Trace 列表最长可选 **30 天**，支持按 Request ID / Trace ID / Span ID 搜索及时间范围筛选，可查看节点详情、原始数据、标注记录。
- Managed Agent 的观测开关：开启后**仅统计新创建的会话**；关闭后历史数据保留。
- Trace 可批量回流为评测集（含多模态图片内容），配置字段映射后导入。

告警基于模板配置，字段约束见 [告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md)：

| 字段 | 约束 |
| --- | --- |
| 告警名称 | ≤ 50 字符 |
| 应用选择 | 最多 50 个应用 |
| 告警检查周期 | 默认 60 秒，非负整数 |
| 告警内容 | ≤ 200 字符，支持变量占位符 |
| 告警等级 | 普通 / 警告 / 错误 / 紧急（默认普通） |
| 通知时段 | 24 小时内任意区间，可跨天 |
| 重复策略 | 不升级（未恢复只发一次）或按小时+分钟重复 |
| 模板名称 / 参数 | ≤ 20 字符；最多 10 个参数，条件 AND / OR |
| 统计周期 | 1~10080 分钟 |

预置模板覆盖 QPM 限流、应用调用错误次数/错误率、MCP 调用错误、知识库检索错误、记忆查询错误等指标；预置模板仅支持查看与复制，不可编辑删除。

> **注意**：应用观测**目前暂无 API**，只能通过控制台操作；需要程序化查询安全数据时请使用 Security 的 CLI/API。

### 应用评测

评测由**评测集 + 评估器 + 评测任务**三部分组成。

**评测集**（[创建与管理](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md)）：

- 创建方式：空评测集（先定表结构）或本地上传 `.xls/.xlsx/.csv`，单文件 ≤ 20 MB。
- 场景与默认表结构：智能体 / 工作流（输入、理想输出）、轨迹（`input`、`reference_output`、`trajectory`）、自定义。
- 列数据类型：String、Number、Boolean、Object、Array、轨迹、多模态；列名仅字母数字下划线且以字母或下划线开头。
- 版本从 V1 递增，最多保存 **10 个版本**，超出自动覆盖；**草稿状态不可用于评测，必须发布**。
- 已有数据后，列的数据类型与必填设置不可修改（可改列名、描述、新增列）。

**轨迹数据**为 JSON，`schema_version` 形如 `ATIF-v1.8`，核心字段 `session_id`、`trajectory_id`、`agent`、`steps`、`extra`、`final_metrics`；单条新增时可点击**轨迹样例**插入模板（会覆盖已有内容）。

**多模态数据**统一存储为 `Array<Object>`，按 `type` 声明元素类型，媒体载荷均为 URL，数组顺序即内容顺序：

```json
[
  {"type": "text", "text": "请描述这张图片。"},
  {"type": "image_url", "image_url": {"url": "https://example.com/image.png"}},
  {"type": "audio_url", "audio_url": {"url": "https://example.com/audio.mp3"}},
  {"type": "video_url", "video_url": {"url": "https://example.com/video.mp4"}}
]
```

校验限制（[添加多模态评测数据](../../raw/_short/agenteval-evaluation-set-multimodal-data-660c12b477900b3c.md)）：文本 ≤ 10000 字符；图片 JPG/JPEG/PNG ≤ 20 MB；音频 MP3 ≤ 100 MB；视频 MP4/MOV ≤ 100 MB；本期仅支持上传本地文件。

**评估器**（[评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md)）分 LLM 与 Code 两类，评估对象覆盖文本、Agent、轨迹、多模态。轨迹类预置评估器包括轨迹准确性、动作循环检测（ATIF）、回答忠实度、执行成功性与错误定位、观察信息增益、检索有效性、工具调用成功率等。

> 建议先确认评估器的必选参数再设计评测集字段。例如「问答相关性」要求 `query` 与 `response`，评测集需提前包含对应列。

**评测任务**（[评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md)）：

- 应用关联方式：不关联应用（纯人工标注）/ 工作流 / 智能体。
- 参数映射数据源：评测集字段、应用输出（含多模态图片、轨迹）；**所有变量必须完成映射**且类型一致（轨迹变量→轨迹列，多模态变量→多模态列），否则无法保存。
- 建议 3–5 个评估器组合（LLM + Code），**单任务最多 10 个**。
- **任务发起后无法修改配置**；调用大模型的 Token 费用正常计费。

### 应用优化与标签

[应用优化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-optimization.md) 支持两种路径：

1. **多版本对比**：对比模式默认 1 个基准组 + 1 个对照组，最多再加 2 组对照组；输入问题并行调试，点击「采纳当前组的配置项」写回编辑区。
2. **调试 & 反馈优化**：选择一条或多条调试结果 + 人工反馈，系统结合当前 Prompt 生成新版本并给出 diff。

> **注意**：采纳仅更新当前编辑中的 Prompt，**不会自动发布应用**，需自行发布。

[标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags/agenteval-tag-management.md) 提供分类（最多 20 个选项，多选）、布尔值、数字（Double）、文本四种类型，用于评测与观测数据的人工标注；评测任务详情页支持「普通模式」逐条标注与「快速标注」即时保存。

## Security

### 默认防护与高级防护

Security 采用「量·发现与盘点 → 挡·拦截与防护 → 记·审计与留痕」的闭环（[概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md)）：

- **默认防护**：百炼原生能力，使用 Agent Studio 即自动获得，无需开通；Agent 使用某模块后对应防护自动生效（如接入 RAG 后知识库内容安全自动启用）。
- **高级防护**：需完成服务授权并开通，当前**限时免费**；开通时默认启用前 6 项策略，**内容安全需手动开启**。

防护总览页面数据约每 2 分钟刷新；风险拦截卡片展示内容安全 I/O 拦截、Skill 静态扫描、上传文件预扫描拦截的**累计**拦截/检测次数。

Agent 资产统计规则（[Agent 资产](../../raw/application-user-guide/agent-governance/security-guide/section-assets/assets.md)）：

| Agent 类型 | 统计范围 |
| --- | --- |
| Flow Agent | 草稿态 + 发布态；同时存在时**仅统计发布态** |
| Managed Agent | 发布态 + 归档态 |

指标包括 Agent 数、身份数、模型数、工具数、技能数、知识库数、记忆数、渠道数。未纳入百炼纳管的外部 Agent 不会被识别为资产；当前版本不支持点击下钻查看 Agent 列表与节点详情。

### 安全策略

[安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md) 提供 7 项：提示词攻击、敏感数据外泄、工具调用安全、RAG 数据投毒、知识库与记忆窃取、身份与安全凭证、内容安全。调整需点击**前往安全配置**跳转 Agent 安全中心。

> **注意**：安全策略配置对账号下**全部 Agent 全局生效，不区分业务空间**，修改前需评估影响范围。

> **注意**：文档中「挡·拦截与防护」的表述指默认防护的实时拦截；**高级防护当前仅支持策略配置与风险监测，暂不支持自动阻断或拦截风险**，不要据此认为开启策略即可阻断攻击。

> **注意**：内容安全在默认防护中随使用自动生效，但在高级防护中需手动开启；若已完成自建内容安全审批，防护总览中的内容安全项会显示为「关闭」。

### 风险与审计

[风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md) 展示风险事件与操作日志（输入、输出、工具调用及参数结果）：

- 风险等级按置信度与危害程度联合研判，分高/中/低；风险累计数追溯**近一年**。
- 筛选维度：风险等级、风险节点类型（Agent、身份、模型、工具、技能、知识库、记忆、渠道）。
- 支持处理/忽略风险项、查看 Trace、导出证据。

> **注意**：只有开通安全策略防护后该模块才有数据；页面展示**账号下全部 Agent**、暂不区分业务空间，与防护总览/Agent 资产的业务空间口径不同。当前仅支持查看、分析与导出，**不支持自动处置**。

### CLI

完成 CLI 安装与 API Key 鉴权，并通过 `BAILIAN_WORKSPACE_ID` 或 CLI 工作空间配置指定目标（API Key、工作空间、Endpoint 需指向同一目标）：

```bash
# 防护统计与资产分布（固定最近 24 小时）
bl agents security overview

# 高风险告警与日志详情
bl agents security alerts --risk-level high
```

任意命令追加 `--help` 查看完整参数。查询类命令不会开通或配置防护，也不会发起新的代码扫描；**结果为空不代表资产已通过安全认证**。参见 [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md)。

### API

接口前缀 `/api/v1/agentstudio/security`，共 7 个接口（[API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md)）：

| 接口 | 路径 | 方法 | 分页 |
| --- | --- | --- | --- |
| 防护总览 | `/overview` | GET | 否 |
| Agent 资产 | `/asset_summary` | GET | 否 |
| 安全策略 | `/policies` | GET | 否 |
| 告警列表 | `/agent_logs` | GET | 游标 |
| 告警详情 | `/agent_logs/{alert_id}` | GET | 否 |
| 导出告警 | `/export_agent_logs` | POST | 否 |
| 导出状态 | `/export_status` | GET | 否 |

统一响应结构：

```json
{"success": true, "data": { }}
{"success": false, "errorCode": "12000092", "errorMsg": "无权限创建服务关联角色"}
```

单项数据不可用时不报错：对应字段返回 `null`，部分场景返回 `available: false`，客户端需做空值兜底。

## 限制与注意事项汇总

- **发布依赖**：观测的 Flow Agent 应用、自进化关联的智能体、评测使用的评测集都必须处于已发布状态。
- **不可逆操作**：评测任务发起后不可修改配置；评测集有数据后列类型/必填不可改；版本超过 10 个自动覆盖。
- **配额**：告警规则最多 50 个应用、模板最多 10 个参数；评测任务最多 10 个评估器；自进化每日案例额度全账号共享（限时免费）。
- **计费**：评测任务与自进化回归测试调用模型的 Token 正常计费；高级防护当前限时免费，后续以计费说明为准。
- **数据时效**：Flow Agent 观测指标分钟级同步，防护总览约 2 分钟刷新，Trace 查询窗口最长 30 天，风险累计统计追溯一年。
- **作用域差异**：观测/资产按业务空间；安全策略与风险审计按账号全局生效。
- **API 覆盖**：Security 有 REST API 与 CLI，应用观测暂无 API。

## 来源文档

- [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-governance)
- [Evolution](../../raw/application-user-guide/agent-governance/agenteval.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval)
- [开始使用](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-start-using)
- [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-introduction)
- [快速开始](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-quick-start)
- [自进化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution)
- [场景体验](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-scenarios.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution-scenarios)
- [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution-projects)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-observation)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-observability)
- [告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-alert-management)
- [应用评测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation)
- [评测集](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-set-index.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-index)
- [创建与管理](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set)
- [添加多模态评测数据](../../raw/_short/agenteval-evaluation-set-multimodal-data-660c12b477900b3c.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-multimodal-data)
- [评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-grader)
- [添加轨迹评测数据](../../raw/_short/agenteval-evaluation-set-trajectory-data-7bbfb9904b121823.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-trajectory-data)
- [评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-task)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags/agenteval-tag-management.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tag-management)
- [应用优化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-optimization)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tags)
- [开始使用](../../raw/application-user-guide/agent-governance/security-guide/section-gs.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-gs)
- [概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/security/introduction)
- [Security](../../raw/application-user-guide/agent-governance/security-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/security-guide)
- [资产盘点](../../raw/application-user-guide/agent-governance/security-guide/section-assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-assets)
- [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/security/cli)
- [防护总览](../../raw/application-user-guide/agent-governance/security-guide/section-assets/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security/overview)
- [高级防护](../../raw/application-user-guide/agent-governance/security-guide/section-adv.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-adv)
- [Agent 资产](../../raw/application-user-guide/agent-governance/security-guide/section-assets/assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/assets)
- [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md) · [官网](https://help.aliyun.com/zh/model-studio/security/policy)
- [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md) · [官网](https://help.aliyun.com/zh/model-studio/security/api)
- [风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md) · [官网](https://help.aliyun.com/zh/model-studio/security/audit)
- [参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-ref)


