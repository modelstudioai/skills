# agent governance

Agent 治理是百炼平台为 Agent 全生命周期提供的治理体系，包含 **Evolution**（观测、评测、优化、自进化）和 **Security**（资产盘点、安全防护、风险审计）两大模块。前者帮助开发者量化并持续提升 Agent 输出质量，后者提供内生安全防护与合规留痕能力。两者均可在百炼控制台直接使用，Security 另提供 CLI 与 API 查询入口。

## 模块结构

| 模块 | 子能力 | 定位 |
| --- | --- | --- |
| Evolution | 自进化、应用观测、应用评测、应用优化、标签管理 | Agent 全生命周期管理与智能分析 |
| Security | 防护总览、Agent 资产、安全策略、风险与审计 | "量 → 挡 → 记" 安全闭环 |

详见 [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) 的导航结构。Evolution 基于 OpenTelemetry GenAI 开放标准，框架中立；四项核心能力可独立使用，不要求按固定顺序完成（见 [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md)）。

## Evolution：支持的对象与功能

### 应用观测

分为两个页签，观测对象和指标口径不同：

- **Flow Agent**：智能体应用（Agent 1.0 / Agent 2.0）和工作流应用，需已发布且属于当前业务空间。提供 Trace 列表、监控统计（请求数、Tokens、模型/工具调用）、限流统计（QPM、限流次数），数据同步为分钟级。
- **Managed Agent**：观测对象是 Agent 本身，展示 Agent 总量、创建会话数、Token 总量、工具调用次数、RunTime 时长；通过"查看会话 → 查看详情"进入 Trace 列表，不提供监控统计和限流统计。开启观测后仅统计新创建的会话。

首次使用需在"应用观测配置"中完成三步：授权 OpenTelemetry 服务角色 → 开通服务 → 初始化 LogStore。须使用主账号操作（子账号需主账号预先配权），开通通常分钟级生效。Trace 支持按 Request ID / Trace ID / Span ID 搜索，最长可查 30 天，并可回流为评测集数据。详见 [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md)。

> **注意**：Flow Agent 页签暂不支持通过 Assistant API 创建的智能体应用；应用观测目前暂无 API。

### 告警管理

面向 Flow Agent 应用，含告警规则、告警模板、告警历史三个页签。关键参数（见 [告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md)）：

| 参数 | 约束 |
| --- | --- |
| 告警名称 | ≤ 50 字符 |
| 应用选择 | 每条规则最多 50 个应用 |
| 告警检查周期 | 默认 60 秒，非负整数 |
| 告警内容 | ≤ 200 字符，支持变量占位符 |
| 模板参数 | 最多 10 个，条件组合支持 AND / OR |
| 统计周期 | 1~10080 分钟 |
| 通知时段 | 24 小时内任意区间，可跨天 |

预置模板覆盖 QPM 限流、应用/MCP/知识库检索/记忆查询的错误次数与错误率等指标；预置模板不可编辑删除，仅可复制。联系人来源于云监控联系人/联系人组。

### 应用评测

由评测集、评估器、评测任务三部分组成：

- **评测集**：空评测集或本地上传（.xls/.xlsx/.csv，单文件 ≤ 20 MB）创建。场景分智能体、工作流、轨迹、自定义；列数据类型含 String、Number、Boolean、Object、Array、轨迹、多模态。**草稿状态不能用于评测，必须发布**；版本从 V1 递增，最多保留 10 个版本，超出自动覆盖。已有数据后列类型与必填设置不可修改。详见 [创建与管理](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md)。
- **评估器**：分 LLM 与 Code 两类，评估对象覆盖文本、Agent、轨迹、多模态。支持基于预置模板创建或完全自定义。构建评测集前应先确认目标评估器的必选参数（如"问答相关性"需要 `query` 和 `response` 字段），提前规划表结构。
- **评测任务**：选择不关联应用（纯人工标注）、工作流或智能体；每个任务最多 10 个评估器，建议 3-5 个多维度组合。评估器变量必须全部完成映射且数据类型一致（轨迹变量映射轨迹列、多模态变量映射多模态列）。**任务发起后无法修改配置**。调用大模型的 Token 费用正常计费。详见 [评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md)。

**轨迹数据**：JSON 格式（schema_version 如 `ATIF-v1.8`），核心字段包括 `session_id`、`trajectory_id`、`agent`、`steps`、`extra`、`final_metrics`。预置轨迹评估器含动作循环检测、回答忠实度、执行成功性与错误定位、工具调用成功率等（见 [添加轨迹评测数据](../../raw/_short/agenteval-evaluation-set-trajectory-data-7bbfb9904b121823.md) 与 [评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md)）。

**多模态数据**：服务端统一存储为 `Array<Object>`，元素通过 `type` 声明（`text` / `image_url` / `audio_url` / `video_url`），媒体载荷为 URL，支持混排。校验限制：文本 ≤ 10000 字符；图片 JPG/JPEG/PNG ≤ 20 MB；音频 MP3 ≤ 100 MB；视频 MP4/MOV ≤ 100 MB。当前单条新增仅支持上传本地文件。

### 应用优化与自进化

- **应用优化**：多版本 Prompt 对比（1 组基准 + 最多 2 组对照）、基于调试结果与人工反馈生成优化 Prompt、基于优质评测数据优化。**采纳仅更新编辑区 Prompt，不会自动发布应用**。
- **自进化**：分析调用记录与业务反馈，自动生成并验证 Prompt / Skill 改进方案。可从预设场景（通用 AI 助手、智能客服、风控审核、内容创造、BI 分析、路由决策）体验，或自定义创建进化项目。关键约束（见 [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md)）：
  - 一个智能体只能关联一个进化项目，且须为已发布的百炼智能体。
  - 至少开启提示词优化或 Skill 优化之一；每项策略可选"自动生效"或"人工确认"。
  - 定时进化按天/周触发，可设案例上限控制单次分析量。
  - 验证与回归测试会按需创建数据集、评估器和评测任务，调用 Agent API 产生额外模型费用。
  - 限时免费期间每客户每日进化案例分析数有上限，全部项目和业务空间共享额度。

### 标签管理

支持分类（≤ 20 个选项，多选）、布尔值、数字（Double）、文本四种标签类型，用于评测数据与观测数据的人工标注。评测任务详情提供普通模式与快速标注两种标注方式。

## Security：防护能力与使用方式

### 默认防护与高级防护

默认防护为百炼原生能力，使用 Agent Studio 即自动获得，随 Agent 使用对应模块自动生效（如接入 RAG 后知识库内容安全自动启用），无需额外开通。防护范围（见 [防护总览](../../raw/application-user-guide/agent-governance/security-guide/section-assets/overview.md)）：

| 对象 | 防护内容 |
| --- | --- |
| Flow Agent | 输入输出内容安全检测 |
| Managed Agent | 沙箱隔离、工具调用拦截、凭证隔离 |
| RAG | 上传文件预扫描、知识库内容检测 |
| Memory | 记忆读写内容安全检测 |
| Store | MCP/Skill 供应链静态扫描 |

高级防护需完成服务授权后开通，当前**限时免费**，提供 7 项策略：提示词攻击、敏感数据外泄、工具调用安全、RAG 数据投毒、知识库与记忆窃取、身份与安全凭证、内容安全。开通时默认启用前 6 项，内容安全需手动开启。详见 [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md)。

> **注意**：高级防护当前主要支持策略配置与风险监测，**暂不支持自动阻断或拦截风险**；风险与审计页面同样暂不支持自动处置，仅提供查看、分析与证据导出。实时拦截由默认防护承担。

> **注意**：安全策略配置对账号下**全部 Agent 全局生效，不区分业务空间**；而防护总览、Agent 资产的统计以业务空间为口径，风险与审计则展示账号级数据。修改策略前请评估影响范围。

### 资产盘点与风险审计

- **Agent 资产**：统计 Agent 数、身份数及关联的模型/工具/技能/知识库/记忆/渠道数量。Flow Agent 统计草稿态+发布态（同时存在时仅计发布态），Managed Agent 统计发布态+归档态。未纳管的外部 Agent 不会被识别；当前版本暂不支持点击下钻查看详情。
- **风险与审计**：风险累计数追溯一年，等级分高/中/低（按置信度和危害程度联合研判）。支持按等级和节点类型筛选，可对风险项处理或忽略；审计日志记录输入、输出、工具调用及参数结果。**只有开通了安全策略防护，此模块才有数据**。

### CLI 与 API

CLI（需先安装并配置 API Key 与 `BAILIAN_WORKSPACE_ID`）：

```bash
bl agents security overview              # 最近 24 小时防护统计与资产分布
bl agents security alerts --risk-level high   # 高风险告警
```

查询命令不会开通或配置防护；结果为空不代表资产已通过安全认证。

API 共 7 个接口，路径前缀 `/api/v1/agentstudio/security`（见 [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md)）：

| 接口 | 路径 | 方法 |
| --- | --- | --- |
| 防护总览 | /overview | GET |
| Agent 资产 | /asset_summary | GET |
| 安全策略 | /policies | GET |
| 告警列表（游标分页） | /agent_logs | GET |
| 告警详情 | /agent_logs/{alert_id} | GET |
| 导出告警 | /export_agent_logs | POST |
| 导出状态 | /export_status | GET |

响应统一为 `{"success": true, "data": {...}}`；单项数据不可用时对应字段返回 `null` 或 `available: false`，不影响整体响应。

## 限制与注意事项汇总

- 观测：无 API；Assistant API 创建的智能体不支持；Flow Agent 应用需已发布；数据同步分钟级。
- 评测：评测集须发布后使用；评测任务创建后配置不可修改；评估器变量类型必须与映射列一致；LLM 评估与自进化验证均产生模型 Token 费用。
- 自进化：一个智能体仅能关联一个进化项目；场景体验的应用与策略由模板指定，不可替换；每日案例分析额度受限（限时免费期）。
- 安全：高级防护与风险审计不自动处置风险；策略全局生效需谨慎；外部 Agent 不在纳管范围内；防护总览页面约每 2 分钟刷新，拦截次数为累计值。

## 来源文档

- [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-governance)
- [开始使用](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-start-using)
- [Evolution](../../raw/application-user-guide/agent-governance/agenteval.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval)
- [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-introduction)
- [快速开始](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-quick-start)
- [自进化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution)
- [场景体验](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-scenarios.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution-scenarios)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-observability)
- [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution-projects)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-observation)
- [告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-alert-management)
- [评测集](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-set-index.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-index)
- [应用评测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation)
- [创建与管理](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set)
- [添加多模态评测数据](../../raw/_short/agenteval-evaluation-set-multimodal-data-660c12b477900b3c.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-multimodal-data)
- [添加轨迹评测数据](../../raw/_short/agenteval-evaluation-set-trajectory-data-7bbfb9904b121823.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-trajectory-data)
- [评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-task)
- [评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-grader)
- [应用优化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-optimization)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tags)
- [Security](../../raw/application-user-guide/agent-governance/security-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/security-guide)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags/agenteval-tag-management.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tag-management)
- [概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/security/introduction)
- [开始使用](../../raw/application-user-guide/agent-governance/security-guide/section-gs.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-gs)
- [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/security/cli)
- [防护总览](../../raw/application-user-guide/agent-governance/security-guide/section-assets/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security/overview)
- [资产盘点](../../raw/application-user-guide/agent-governance/security-guide/section-assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-assets)
- [高级防护](../../raw/application-user-guide/agent-governance/security-guide/section-adv.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-adv)
- [Agent 资产](../../raw/application-user-guide/agent-governance/security-guide/section-assets/assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/assets)
- [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md) · [官网](https://help.aliyun.com/zh/model-studio/security/policy)
- [风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md) · [官网](https://help.aliyun.com/zh/model-studio/security/audit)
- [参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-ref)
- [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md) · [官网](https://help.aliyun.com/zh/model-studio/security/api)



