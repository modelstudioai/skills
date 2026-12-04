# agent governance

Agent 治理与进化是百炼平台面向 Agent 全生命周期的治理能力集合，由 **Evolution**（观测、评测、优化、自进化）和 **Security**（资产盘点、风险防护、审计留痕）两大模块组成。前者解决"看清链路、量化质量、持续改进"的问题，后者以"量 → 挡 → 记"闭环覆盖提示词、内容、工具调用、知识与记忆等关键环节。两者均以控制台为主要入口，Security 额外提供 CLI 与 API。

## 模块总览与支持范围

| 模块 | 核心能力 | 支持对象 |
| --- | --- | --- |
| Evolution · 应用观测 | Trace 链路、监控统计、限流统计、告警 | Flow Agent 页签：智能体应用（Agent 1.0 / Agent 2.0）、工作流应用；Managed Agent 页签：Agent |
| Evolution · 应用评测 | 评测集 + 评估器 + 评测任务，自动评分与人工标注 | 智能体应用、工作流应用；文本、轨迹、多模态数据 |
| Evolution · 应用优化 | 多版本 Prompt 对比、基于调试/反馈/评测数据的 Prompt 优化 | 已发布的百炼应用 |
| Evolution · 自进化 | 分析调用记录与业务反馈，生成并验证 Prompt / Skill 改进方案 | 已发布的百炼智能体应用 |
| Security · 默认防护 | 随模块使用自动生效，无需开通 | Flow Agent（输入输出内容安全）、Managed Agent（沙箱隔离、工具调用拦截、凭证隔离）、RAG、Memory、Store |
| Security · 高级防护 | 7 项按需启用的策略 + 风险与审计 | 账号下全部 Agent（全局生效） |

> **注意**：[应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md) 明确说明 Flow Agent 页签**暂不支持通过 Assistant API 创建的智能体应用**，且应用观测目前**暂无 API**；而 Security 模块提供完整 API。两个模块的编程接入能力不对等，做自动化集成时需区分。

Evolution 基于 OpenTelemetry GenAI 开放标准设计，框架中立；观测数据同时可沉淀为评测集与回归用例，形成"观测 → 评测 → 优化 → 自进化"的数据回路。详见 [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md)。

## 关键参数与配额

### 评测相关

| 项目 | 限制 |
| --- | --- |
| 评测集名称 / 描述 | 50 字符 / 200 字符 |
| 本地上传文件 | .xls / .xlsx / .csv，单文件 ≤ 20 MB |
| 评测集版本 | 最多保留 10 个版本，超出自动覆盖；草稿态不可用于评测 |
| 列数据类型 | String、Number、Boolean、Object、Array、轨迹、多模态 |
| 列名规则 | 仅字母、数字、下划线，须以字母或下划线开头 |
| 单个评测任务评估器数 | 最多 10 个（建议 3–5 个，多维度组合） |
| 轨迹 / 文本字段 | input、reference_output 各 ≤ 10000 字符 |
| 多模态文件 | 图片 JPG/JPEG/PNG ≤ 20 MB；音频 MP3 ≤ 100 MB；视频 MP4/MOV ≤ 100 MB |

评估器分 LLM 与 Code 两类，按评估对象分为文本、Agent、轨迹、多模态。**评估器变量与映射字段的数据类型必须一致**——轨迹变量只能映射轨迹列，多模态变量只能映射多模态列，否则无法保存配置。构建评测集前应先确认目标评估器的必选参数（如"问答相关性"需要 `query` 与 `response`），参见 [评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md)。

轨迹数据为 JSON，遵循 `ATIF-v1.8` schema，核心字段包括 `schema_version`、`session_id`、`trajectory_id`、`agent`、`steps`、`extra`、`final_metrics`。预置轨迹评估器覆盖动作循环检测、执行成功性与错误定位、工具调用成功率、检索有效性、回答忠实度等维度。

### 观测与告警

- 数据同步频率：分钟级；Trace 列表最长可查询 30 天。
- 支持按 Request ID / Trace ID / Span ID 搜索。
- 告警规则：名称 ≤ 50 字符，最多关联 50 个应用，检查周期默认 60 秒，告警内容 ≤ 200 字符（支持变量占位符）。
- 告警模板：名称 ≤ 20 字符，最多 10 个参数，支持 AND / OR 组合；统计周期 1–10080 分钟。
- 预置模板覆盖 QPM 限流、应用调用错误次数/错误率、MCP 调用错误、知识库检索错误、记忆查询错误等指标。

### 自进化

- 项目名称 ≤ 50 字符；**一个智能体只能关联一个进化项目**。
- 优化策略：提示词优化、Skill 优化，至少开启一项，可同时开启。
- 生效方式：每项策略独立选择「自动生效」或「人工确认」。
- 触发周期：每天或每周定时；案例上限控制单次分析量（如填 200 则随机抽取最多 200 条）。

> **注意**：[进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md) 指出限时免费期间**每个客户每日可分析的进化案例数有上限，全部项目和业务空间共享额度**，达到上限后新的进化分析将受限。这与自进化"按周期持续优化"的宣传预期存在落差，规划定时任务频率时需考虑额度约束，具体数值以控制台显示为准。

### Security 策略

高级防护共 7 项：提示词攻击、敏感数据外泄、工具调用安全、RAG 数据投毒、知识库与记忆窃取、身份与安全凭证、内容安全。完成服务授权开通时**默认开通前 6 项，内容安全需手动开启**。

## 使用方式

### 控制台入口

| 功能 | 路径 |
| --- | --- |
| Evolution 快速开始 | `bailian.console.aliyun.com/loop/quick-start` |
| 应用观测 | `/loop/app-observe` |
| 告警管理 | `/loop/alert-manage` |
| 评测集 / 评估器 / 评测任务 | `/loop/app-evaluate/...` |
| 场景体验 / 进化项目 | `/loop/scenario-experience`、`/loop/evolution-project` |
| Security | 控制台导航栏 **Security**，分「默认防护」与「高级防护」两组菜单 |

### 观测首次开通

首次使用应用观测需在页面右上角**应用观测配置**中依次完成：

1. 授权可观测链路 OpenTelemetry 服务角色权限；
2. 开通可观测链路 OpenTelemetry 服务；
3. 初始化 LogStore。

须使用主账号操作，子账号需主账号预先配置权限。开通后通常分钟级生效。随后在应用列表点击**开启观测**，发起一次测试请求即可在 Trace 列表核对数据。Flow Agent 应用需**已发布**且属于当前业务空间，否则不会出现在列表中。

### 评测流程

创建评测集（空集或本地上传）→ 配置表结构 → 添加数据 → **发布** → 创建评测任务并选择评测集版本 → 配置评估器参数映射 → 完成创建 → 查看数据明细与指标统计。

线上 Trace 可批量回流到评测集：在 Trace 列表选择记录，配置输入输出字段与评测集列的映射关系后导入，多模态图片内容同样支持回流。

### 自进化两种起点

- **场景体验**：从通用 AI 助手、智能客服、风控审核、内容创造助手、BI 分析、路由决策等预设场景创建项目，系统按模板新建百炼智能体。场景模板指定的应用与优化策略**不支持替换**。
- **自定义创建**：关联当前业务空间中已发布的智能体，填写进化目标与自定义约束，选择策略、生效方式与触发周期。关联即授权进化引擎分析该应用调用数据，并默认开启该应用的观测。

### Security CLI 与 API

CLI 需先完成安装与 API Key 鉴权，并通过 `BAILIAN_WORKSPACE_ID` 指定业务空间：

```bash
bl agents security overview              # 最近 24 小时防护统计与资产分布
bl agents security alerts --risk-level high   # 高风险告警
```

API 路径前缀 `/api/v1/agentstudio/security`，共 7 个接口：

| 接口 | 路径 | 方法 | 分页 |
| --- | --- | --- | --- |
| 防护总览 | `/overview` | GET | 否 |
| Agent 资产 | `/asset_summary` | GET | 否 |
| 安全策略 | `/policies` | GET | 否 |
| 告警列表 | `/agent_logs` | GET | 游标 |
| 告警详情 | `/agent_logs/{alert_id}` | GET | 否 |
| 导出告警 | `/export_agent_logs` | POST | 否 |
| 导出状态 | `/export_status` | GET | 否 |

统一响应结构为 `{"success": true, "data": {...}}`；失败返回 `errorCode` 与 `errorMsg`。单项数据不可用时不报错，对应字段返回 `null` 或 `available: false`。详见 [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md)。

## 限制与注意事项

**作用域差异**是最容易踩坑的一点：

> **注意**：Evolution 的观测、评测集、标签等资源按**业务空间**隔离；而 Security 的安全策略配置对账号下**全部 Agent 全局生效，不区分业务空间**，[风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md) 页面同样展示账号下全部 Agent 的数据。修改安全策略前必须评估跨业务空间的影响范围。

其他要点：

- **高级防护不阻断**：当前高级防护主要提供策略配置与风险监测，**暂不支持自动阻断或拦截风险**；风险与审计页面也仅支持查看、分析与证据导出，不支持自动处置。实时拦截能力来自默认防护（内容安全 I/O 拦截、Skill 静态扫描、上传文件预扫描）。
- **资产纳管边界**：未接入百炼纳管的外部 Agent 不会被识别为资产。Flow Agent 统计草稿态 + 发布态（同时存在时只算发布态），Managed Agent 统计发布态 + 归档态。当前版本不支持点击下钻查看 Agent 列表与节点详情。
- **Managed Agent 观测口径不同**：其 Trace 列表仅展示调用链路，**不提供监控统计和限流统计**；开启观测后仅统计新创建的会话，关闭后历史数据保留。
- **评测任务不可改**：任务发起后无法修改配置，需在创建前确认评测集版本、评估器与映射关系。
- **优化采纳不等于发布**：应用优化中「采纳当前组的配置项」仅更新编辑区 Prompt，不会自动发布应用；自进化快速体验中的采纳仅更新体验版本，正式定时任务结果需在「进化记录」查看。
- **计费**：评测任务调用大模型产生的 Token 正常计费；自进化在验证问题案例和执行回归测试时会按需创建数据集、评估器和评测任务，调用 Agent API 产生额外模型费用。Security 高级防护处于限时免费阶段。
- **CLI 查询语义**：`security overview` 固定查询最近 24 小时数据，查询命令不会开通或配置防护，也不发起代码扫描。**结果为空不代表资产已通过安全认证**。
- **风险数据前提**：只有开通了安全策略防护，风险与审计模块才会有数据；风险累计数统计范围为当前日期往前追溯一年。
- **内容安全审批影响**：若已发起并完成自建内容安全审批，防护总览中的内容安全项将显示为「关闭」。

更多模块导航见 [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) 与 [Security](../../raw/application-user-guide/agent-governance/security-guide.md)。

## 来源文档

- [Evolution](../../raw/application-user-guide/agent-governance/agenteval.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval)
- [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-governance)
- [开始使用](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-start-using)
- [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-introduction)
- [快速开始](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-quick-start)
- [自进化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution)
- [场景体验](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-scenarios.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution-scenarios)
- [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution-projects)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-observability)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-observation)
- [告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-alert-management)
- [应用评测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation)
- [创建与管理](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set)
- [评测集](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-set-index.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-index)
- [添加轨迹评测数据](../../raw/_short/agenteval-evaluation-set-trajectory-data-7bbfb9904b121823.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-trajectory-data)
- [添加多模态评测数据](../../raw/_short/agenteval-evaluation-set-multimodal-data-660c12b477900b3c.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-multimodal-data)
- [评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-task)
- [评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-grader)
- [应用优化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-optimization)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tags)
- [Security](../../raw/application-user-guide/agent-governance/security-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/security-guide)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags/agenteval-tag-management.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tag-management)
- [概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/security/introduction)
- [开始使用](../../raw/application-user-guide/agent-governance/security-guide/section-gs.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-gs)
- [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/security/cli)
- [资产盘点](../../raw/application-user-guide/agent-governance/security-guide/section-assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-assets)
- [防护总览](../../raw/application-user-guide/agent-governance/security-guide/section-assets/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security/overview)
- [Agent 资产](../../raw/application-user-guide/agent-governance/security-guide/section-assets/assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/assets)
- [高级防护](../../raw/application-user-guide/agent-governance/security-guide/section-adv.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-adv)
- [风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md) · [官网](https://help.aliyun.com/zh/model-studio/security/audit)
- [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md) · [官网](https://help.aliyun.com/zh/model-studio/security/policy)
- [参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-ref)
- [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md) · [官网](https://help.aliyun.com/zh/model-studio/security/api)



