# agent governance

Agent Governance 是百炼平台面向 Agent 全生命周期的治理能力集合，由 **Evolution**（自进化、应用观测、应用评测、应用优化、标签管理）和 **Security**（资产盘点、安全防护、风险审计）两个模块组成。前者解决"运行链路看不清、输出质量无法量化、优化缺少依据"的问题，后者提供随 Agent 使用自动生效的原生安全防护与可按需启用的高级策略。两者均以业务空间内的百炼应用/Agent 为治理对象，可独立使用，无固定先后顺序。

## 模块与入口

| 模块 | 子能力 | 控制台入口 |
| --- | --- | --- |
| Evolution | 自进化（场景体验 / 进化项目） | `/loop/scenario-experience`、`/loop/evolution-project` |
| Evolution | 应用观测、告警管理 | `/loop/app-observe`、`/loop/alert-manage` |
| Evolution | 评测集、评估器、评测任务 | `/loop/app-evaluate/*` |
| Evolution | 应用优化、标签管理 | 应用优化页、`/loop/app-evaluate/annotation` |
| Security | 防护总览、Agent 资产 | 控制台 **Security > 默认防护** |
| Security | 安全策略、风险与审计 | 控制台 **Security > 高级防护** |

能力全景见 [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md) 与 [概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md)。

## 支持的对象

| 对象 | Evolution 观测 | Evolution 评测 | Security 纳管 |
| --- | --- | --- | --- |
| 智能体应用（Agent 1.0 / 2.0，Flow Agent） | 支持（需已发布） | 支持 | 草稿态 + 发布态，同时存在时只统计发布态 |
| 工作流应用 | 支持 | 支持 | — |
| Managed Agent | 支持（会话 + Trace，无监控/限流统计） | 通过轨迹数据评测 | 发布态 + 归档态 |
| Assistant API 创建的智能体 | **不支持** | — | — |
| 外部未纳管 Agent | 不支持 | — | 不自动识别为资产 |

观测基于 OpenTelemetry GenAI 标准，框架中立。详见 [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md) 与 [Agent 资产](../../raw/application-user-guide/agent-governance/security-guide/section-assets/assets.md)。

## Evolution

### 应用观测

首次使用需在页面右上角 **应用观测配置** 中完成三步：授权可观测链路 OpenTelemetry 服务角色 → 开通服务 → 初始化 LogStore。建议使用主账号操作，子账号需主账号预先授权；开通后通常分钟级生效。

- Flow Agent：列表中点击 **开启观测**，详情页默认展示 Trace 列表（最长可选 30 天），支持按 Request ID / Trace ID / Span ID 搜索与时间筛选；提供监控统计（请求数、Tokens、模型与工具调用）与限流统计（QPM、限流次数），数据同步为分钟级。
- Managed Agent：点击 **查看会话** → 会话 **查看详情** 进入 Trace 列表，仅有调用链路，无监控/限流统计。开启观测后**仅统计新创建的会话**。
- 关闭观测后停止同步，历史数据保留，重新开启只同步新增数据。
- Trace 可批量回流为评测集数据（配置输入/输出字段映射）。

> **注意**：应用观测目前**暂无 API**；而 Security 模块提供 REST 接口（见下文）。两者不要混用。

### 告警管理

分为告警规则、告警模板、告警历史三个页签，仅面向 Flow Agent 应用。关键参数（详见 [告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md)）：

| 字段 | 约束 |
| --- | --- |
| 告警名称 | ≤ 50 字符 |
| 应用选择 | 最多 50 个应用 |
| 告警检查周期 | 默认 60 秒，非负整数 |
| 告警内容 | ≤ 200 字符，支持变量占位符 |
| 告警等级 | 普通 / 警告 / 错误 / 紧急，默认普通 |
| 通知时段 | 24 小时内任意区间，可跨天 |
| 重复策略 | 不升级（未恢复只发一次）或按小时+分钟重复 |
| 模板名称 | ≤ 20 字符 |
| 模板参数 | 最多 10 个，条件关系 AND / OR |
| 统计周期 | 1~10080 分钟 |

预置模板覆盖 QPM 限流、应用调用错误次数/错误率、MCP 调用、知识库检索、记忆查询等指标；预置模板只能查看和复制，不可编辑删除。

### 应用评测

三件套：**评测集**（数据）+ **评估器**（打分逻辑）+ **评测任务**（执行）。

- 评测集：名称 ≤ 50 字符，描述 ≤ 200 字符；支持空评测集或上传 `.xls/.xlsx/.csv`（单文件 ≤ 20 MB）。场景分智能体、工作流、轨迹、自定义；列类型支持 String、Number、Boolean、Object、Array、轨迹、多模态。列名只能字母/数字/下划线且以字母或下划线开头。**已有数据后列的数据类型与必填设置不可修改**。
- 版本：版本 ID 从 V1 递增，最多保留 10 个版本，超出自动覆盖。**草稿态评测集不能用于评测任务，必须发布**。参见 [创建与管理](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md)。
- 评估器：分 LLM 与 Code 两类，评估对象覆盖文本、Agent、轨迹、多模态。轨迹预置评估器包括轨迹准确性、动作循环检测、回答忠实度、执行成功性与错误定位、观察信息增益、检索有效性、工具调用成功率等（多为 ATIF 规范）。**先确认评估器必选参数再规划评测集字段**，例如"问答相关性"需要 `query` 与 `response`。见 [评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md)。
- 评测任务：任务名 ≤ 50 字符，描述 ≤ 200 字符；应用关联方式为「不关联应用（纯人工标注）/ 工作流 / 智能体」；建议配置 3–5 个评估器，**单任务最多 10 个**。评估器变量必须全部完成映射，且**变量类型与映射列类型必须一致**（轨迹→轨迹列，多模态→多模态列）。**任务发起后配置不可修改**，只能追加人工标签。见 [评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md)。

轨迹与多模态数据要点：

| 数据 | 结构与限制 |
| --- | --- |
| 轨迹 | JSON 对象，`schema_version`（如 `ATIF-v1.8`）、`session_id`、`trajectory_id`、`agent`、`steps`、`extra`、`final_metrics`；支持插入轨迹样例、按 TraceID 导入、预览为 Trace 视图；单条大小有上限，须为合法 JSON |
| 多模态 | 服务端统一存为 `Array<Object>`，元素以 `type` 声明（`text` / `image_url` / `audio_url` / `video_url`），媒体载荷为 URL，数组顺序即内容顺序 |
| 多模态校验 | 文本非空 ≤ 10000 字符；图片 JPG/JPEG/PNG ≤ 20 MB；音频 MP3 ≤ 100 MB；视频 MP4/MOV ≤ 100 MB |

> **注意**：多模态数据结构以 URL 描述载荷，但控制台单条新增**本期仅支持上传本地文件**，直接填写外链 URL 的方式请以控制台实际能力为准。参见 [添加多模态评测数据](../../raw/_short/agenteval-evaluation-set-multimodal-data-660c12b477900b3c.md)。

### 应用优化与自进化

- **应用优化**：面向 Prompt 的人工驱动优化。支持对比模式（1 组基准 + 最多 2 组对照）、多轮调试、选择一条或多条调试结果 + 人工反馈生成新 Prompt。**采纳仅写入编辑区，不会自动发布应用**。见 [应用优化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-optimization.md)。
- **自进化**：面向线上调用记录与业务反馈的周期性自动优化。项目名称 ≤ 50 字符；一个智能体只能关联一个进化项目，且必须是当前业务空间内**已发布**的百炼智能体；关联即授权分析调用数据并默认开启观测。策略至少开启「提示词优化」或「Skill 优化」之一，生效方式分**自动生效**与**人工确认**；触发周期为每天/每周 + 运行时间，`案例上限` 控制单次随机抽样量（如 200 条）。见 [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md)。
- 场景体验提供通用 AI 助手、智能客服、风控审核、内容创造助手、BI 分析、路由决策 6 个预设场景，**应用与优化策略由模板指定，不支持替换**。

> **注意**：自进化的「自动生效」指通过验证与回归测试的方案由系统应用到进化版本；而应用优化的「采纳」只更新草稿 Prompt。两者都不等于自动发布线上应用，上线仍需走应用发布流程。

### 标签管理

用于评测数据与观测数据的人工标注，四种类型：分类（最多 20 个选项，下拉多选）、布尔值（True/False）、数字（Double）、文本（String）。标签名 1–50 字，描述 0–200 字。评测任务详情支持「普通模式」逐条标注与「快速标注」即时保存。见 [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags/agenteval-tag-management.md)。

## Security

### 默认防护（无需开通）

使用百炼 Agent Studio 即自动获得，Agent 使用到对应模块后防护自动生效（如接入 RAG 后知识库内容安全自动启用）。

| 模块 | 防护内容 |
| --- | --- |
| Flow Agent | 输入输出内容安全检测 |
| Managed Agent | 沙箱隔离、工具调用拦截、凭证隔离、Session 生命周期治理 |
| RAG | 上传文件预扫描、知识库内容检测 |
| Memory | 记忆读写内容安全检测 |
| Store | MCP/Skill 供应链静态扫描 |

防护总览页数据约每 2 分钟刷新；风险拦截卡片（内容安全 I/O、Skill 静态扫描、上传文件预扫描）展示的是**自 Agent 开始使用起的累计值**。若已完成自建内容安全审批，内容安全项显示为"关闭"。

### 高级防护（需授权开通，限时免费）

7 项策略：提示词攻击、敏感数据外泄、工具调用安全、RAG 数据投毒、知识库与记忆窃取、身份与安全凭证、内容安全。**开通时默认启用前 6 项，内容安全需手动开启**；调整需点击「前往安全配置」跳转 Agent 安全中心。风险与审计页展示风险累计数（回溯一年）与高/中/低分级，支持按风险等级与节点类型（Agent、身份、模型、工具、技能、知识库、记忆、渠道）筛选，并记录输入/输出/工具调用及参数结果的审计日志。

> **注意**：[概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md) 中"实时拦截风险"描述的是**默认防护**；[安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md) 明确说明高级防护当前**只做策略配置与风险监测，不支持自动阻断**，风险与审计页也**不支持自动处置**。设计风控链路时不要依赖高级防护做在线拦截。

> **注意**：作用域不一致——防护总览与 Agent 资产按**当前业务空间**统计，而安全策略配置与风险与审计对**账号下全部 Agent 全局生效、不区分业务空间**。修改策略前需评估跨业务空间影响。此外，风险与审计页**只有开通安全策略后才有数据**。

### CLI 与 API

CLI（需先安装并配置 API Key，通过 `BAILIAN_WORKSPACE_ID` 或 CLI 配置指定业务空间，确保 API Key、工作空间、Endpoint 指向同一目标）：

```bash
bl agents security overview                 # 最近 24 小时防护统计与资产分布
bl agents security alerts --risk-level high # 高风险告警与日志详情
```

查询类命令不会开通/配置防护，也不发起新的代码扫描；**结果为空不代表资产已通过安全认证**。见 [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md)。

REST 接口前缀 `/api/v1/agentstudio/security`，共 7 个：

| 接口 | 路径 | 方法 | 分页 |
| --- | --- | --- | --- |
| 防护总览 | `/overview` | GET | 否 |
| Agent 资产 | `/asset_summary` | GET | 否 |
| 安全策略 | `/policies` | GET | 否 |
| 告警列表 | `/agent_logs` | GET | 游标 |
| 告警详情 | `/agent_logs/{alert_id}` | GET | 否 |
| 导出告警 | `/export_agent_logs` | POST | 否 |
| 导出状态 | `/export_status` | GET | 否 |

统一响应结构 `{"success": true, "data": {}}` / `{"success": false, "errorCode": "...", "errorMsg": "..."}`。单项数据不可用时不报错，对应字段返回 `null` 或 `available: false`。见 [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md)。

## 典型使用路径

1. **接入观测**：授权 OpenTelemetry → 发布应用 → 开启观测 → 用一条测试问题验证 Trace 上报。
2. **建立基线**：规划评估器必选参数 → 创建并发布评测集（可从 Trace 回流）→ 创建评测任务（3–5 个评估器）→ 查看指标统计与人工标注。
3. **持续改进**：应用优化做人工 Prompt 对比调试；自进化项目按周期分析线上案例，人工确认或自动生效。
4. **安全治理**：防护总览确认覆盖模块 → Agent 资产盘点攻击面 → 按需开通高级防护策略 → 风险与审计回溯，或用 CLI/API 集成到自有监控。

## 限制与计费

- 应用观测无 API；Flow Agent 不支持 Assistant API 创建的智能体；Managed Agent 无监控/限流统计。

## 来源文档

- [Evolution](../../raw/application-user-guide/agent-governance/agenteval.md)
- [开始使用](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using.md)
- [快速开始](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-quick-start.md)
- [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md)
- [自进化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution.md)
- [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md)
- [场景体验](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-scenarios.md)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability.md)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md)
- [告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md)
- [应用评测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation.md)
- [添加轨迹评测数据](../../raw/_short/agenteval-evaluation-set-trajectory-data-7bbfb9904b121823.md)
- [评测集](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-set-index.md)
- [创建与管理](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md)
- [添加多模态评测数据](../../raw/_short/agenteval-evaluation-set-multimodal-data-660c12b477900b3c.md)
- [评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md)
- [评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md)
- [应用优化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-optimization.md)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags/agenteval-tag-management.md)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags.md)
- [Security](../../raw/application-user-guide/agent-governance/security-guide.md)
- [开始使用](../../raw/application-user-guide/agent-governance/security-guide/section-gs.md)
- [概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md)
- [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md)
- [防护总览](../../raw/application-user-guide/agent-governance/security-guide/section-assets/overview.md)
- [Agent 资产](../../raw/application-user-guide/agent-governance/security-guide/section-assets/assets.md)
- [资产盘点](../../raw/application-user-guide/agent-governance/security-guide/section-assets.md)
- [风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md)
- [高级防护](../../raw/application-user-guide/agent-governance/security-guide/section-adv.md)
- [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md)
- [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md)
- [参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref.md)


