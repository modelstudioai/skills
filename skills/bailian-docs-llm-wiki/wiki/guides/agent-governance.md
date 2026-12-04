# agent governance

百炼平台的 Agent 治理（agent governance）由两大模块组成：**Evolution**（Agent 全生命周期管理与智能分析，覆盖自进化、观测、评测、优化）和 **Security**（内生安全防护，覆盖资产盘点、风险拦截与审计留痕）。两者均面向企业级 Agent 开发者与运营人员，可在控制台独立使用，也可通过 CLI / API 集成到自动化流程中。

## 模块与支持范围

### Evolution

一站式 Agent 全生命周期管理平台，基于 OpenTelemetry GenAI 开放标准，框架中立、即插即用。四大能力可独立使用，不要求按固定顺序完成（见 [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md)）：

| 能力 | 说明 |
| --- | --- |
| 自进化 | 分析调用记录与业务反馈，定位反复出现的问题，生成并验证 Prompt / Skill 改进方案 |
| 应用观测 | 全链路 Trace 可视化，记录 Prompt 解析、模型调用、工具执行、记忆读写，捕获耗时、Token 消耗与异常 |
| 应用评测 | 多维自动化评测（准确性、简洁性、合规性等），支持轨迹评测、多模态评测与多版本对比 |
| 应用优化 | 基于调试结果、评测数据与线上 Trace 反馈优化 Prompt，支持多版本对比与一键采纳 |

**观测支持的对象**分为两个页签：

- **Flow Agent**：智能体应用（Agent 1.0 / Agent 2.0）和工作流应用，需已发布；提供 Trace 列表、监控统计、限流统计（分钟级更新）。
- **Managed Agent**：观测对象是 Agent 本身，展示 Agent 总量、创建会话数、Token 总量、工具调用次数、RunTime 时长；Trace 列表仅展示调用链路，不提供监控与限流统计。

> **注意**：Flow Agent 页签暂不支持通过 Assistant API 创建的智能体应用；应用观测目前暂无 API，只能通过控制台操作（见 [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md)）。

### Security

安全能力与平台深度融合，Agent 上线即获得默认防护，无需额外接入或改造。整体遵循"量 → 挡 → 记"闭环（见 [概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md)）：

| 支柱 | 功能 |
| --- | --- |
| 量 · 发现与盘点 | Agent 资产：盘点 Agent 关联的模型、工具、技能、知识库、记忆、渠道等资产 |
| 挡 · 拦截与防护 | 默认防护实时拦截；高级防护提供 7 项策略配置与风险监测 |
| 记 · 审计与留痕 | 风险与审计：记录风险事件与操作日志，支持回溯与证据导出 |

**默认防护范围**（随 Agent 使用对应模块自动生效）：

| 模块 | 防护内容 |
| --- | --- |
| Flow Agent | 输入输出内容安全检测 |
| Managed Agent | 沙箱隔离、工具调用拦截、凭证隔离 |
| RAG | 上传文件预扫描、知识库内容检测 |
| Memory | 记忆读写内容安全检测 |
| Store | MCP / Skill 供应链静态扫描 |

**高级防护策略**共 7 项：提示词攻击、敏感数据外泄、工具调用安全、RAG 数据投毒、知识库与记忆窃取、身份与安全凭证、内容安全。完成服务授权开通时默认启用前 6 项，**内容安全需手动开启**。

> **注意**：高级防护当前主要支持策略配置与风险监测，**暂不支持自动阻断或拦截风险**；风险与审计页面同样只提供查看、分析和证据导出，不支持自动处置（见 [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md)）。这与默认防护的"实时拦截"能力不同，勿混淆。

## 关键参数与限制

### Evolution

**自进化 / 进化项目**（[进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md)）：

- 项目名称最多 50 字符；一个智能体只能关联一个进化项目，且须为当前业务空间内已发布的智能体。
- 优化策略至少开启一项（提示词优化 / Skill 优化），每项可选**自动生效**或**人工确认**。
- 触发周期支持每天 / 每周定时；`案例上限`控制单次分析量（如填 200 则随机抽取最多 200 条）。
- 场景体验的应用和优化策略由模板指定，不支持替换。

**评测集**：

- 名称最多 50 字符，描述最多 200 字符；本地上传支持 .xls / .xlsx / .csv，单文件最大 20 MB。
- 版本 ID 从 V1 递增，最多保存 10 个版本，超出自动覆盖；**草稿状态不能用于评测，须先发布**。
- 已有数据后，列的数据类型与必填设置不可修改。
- 轨迹数据为 JSON（schema_version 如 `ATIF-v1.8`），核心字段含 `steps`、`extra`、`final_metrics`；可通过 Trace ID 导入。
- 多模态数据统一存储为 `Array<Object>`，元素以 `type` 声明（text / image_url / audio_url / video_url）；校验限制：文本 ≤10000 字符，图片 JPG/JPEG/PNG ≤20 MB，音频 MP3 ≤100 MB，视频 MP4/MOV ≤100 MB，本期仅支持上传本地文件。

**评测任务**：

- 每个任务最多添加 10 个评估器，建议 3–5 个组合（LLM + Code）；评估器变量与映射字段的数据类型必须一致。
- **任务创建后配置（应用、评测集）不可修改**，仅可追加人工标签。
- 评测调用大模型产生的 Token 费用正常计费。

**告警管理**：

- 告警规则：名称 ≤50 字符，最多选择 50 个应用，检查周期默认 60 秒，告警内容 ≤200 字符。
- 告警模板：名称 ≤20 字符，最多 10 个参数（AND / OR 组合），统计周期 1~10080 分钟；预置模板不可编辑删除。

**标签**：支持分类（≤20 选项）、布尔值、数字（Double）、文本四种类型，用于评测与观测数据的人工标注。

### Security

- **作用域差异**：安全策略配置对账号下**全部 Agent 全局生效，不区分业务空间**；而 Agent 资产、防护总览按业务空间统计。修改策略前需评估影响范围。
- 资产统计规则：Flow Agent 统计草稿态 + 发布态（同时存在时仅计发布态）；Managed Agent 统计发布态 + 归档态。外部未纳管 Agent 不会被自动识别。
- 防护总览数据约每 2 分钟刷新；风险累计数追溯一年；风险等级分高 / 中 / 低三档。
- 只有开通了安全策略防护，风险与审计模块才会有数据。

## 使用方式

### 控制台入口

- Evolution：`bailian.console.aliyun.com/loop/...`（quick-start、app-observe、app-evaluate、evolution-project、alert-manage 等页面）。
- Security：控制台导航栏 **Security**，左侧菜单分**默认防护**（防护总览、Agent 资产）与**高级防护**（安全策略、风险与审计）。

### 前置准备

- **应用观测首次使用**：在"应用观测配置"中依次完成 ① 授权 OpenTelemetry 服务角色 ② 开通可观测链路 OpenTelemetry 服务 ③ 初始化 LogStore。须使用主账号操作（子账号需主账号配置权限），开通通常分钟级生效。
- **高级防护**：需完成服务授权后开通，当前处于限时免费阶段。
- **应用优化 / 自进化**：应用需已创建并发布成功；关联应用即授权进化引擎分析其调用数据，并默认开启观测。

### CLI（Security）

安装阿里云百炼 CLI 并配置 API Key 与 `BAILIAN_WORKSPACE_ID` 后（见 [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md)）：

```bash
# 查询最近 24 小时防护统计与资产分布
bl agents security overview

# 查询高风险告警
bl agents security alerts --risk-level high
```

查询命令不会开通或配置防护，也不会发起新的代码扫描；结果为空不代表资产已通过安全认证。

### API（Security）

接口路径前缀 `/api/v1/agentstudio/security`，共 7 个接口（详见 [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md)）：

| 接口 | 路径 | 方法 |
| --- | --- | --- |
| 防护总览 | /[overview](../api/overview.md) | GET |
| Agent 资产 | /asset_summary | GET |
| 安全策略 | /policies | GET |
| 告警列表（游标分页） | /agent_logs | GET |
| 告警详情 | /agent_logs/{alert_id} | GET |
| 导出告警 | /export_agent_logs | POST |
| 导出状态 | /export_status | GET |

响应统一为 `{"success": true, "data": {...}}`；单项数据不可用时对应字段返回 `null` 或 `available: false`，不影响整体响应。

### 典型工作流

1. **观测**：开启观测 → 发送测试请求 → 在 Trace 列表按 Request ID / Trace ID / Span ID 检索核对（Flow Agent 最长可查 30 天）。
2. **评测**：规划评测集字段（先确认评估器必选参数，如"问答相关性"需要 `query` 和 `response`）→ 创建并发布评测集 → 创建评测任务并映射评估器变量 → 查看评分与指标统计。线上 Trace 可回流为评测集数据。
3. **优化**：调试对话暴露问题 → 选择代表性调试结果 + 输入具体人工反馈 → 生成优化 Prompt → 对比后采纳。**采纳仅更新编辑中的 Prompt，不会自动发布应用**。
4. **自进化**：关联应用 → 设定进化目标 / 策略 / 周期 → 查看每轮进化报告 → 确认或驳回候选改动。

## 限制与注意事项

> **注意**：限时免费期间，自进化每个客户每日可分析的进化案例数有上限，全部项目和业务空间共享额度，达到上限后新的进化分析将受限，具体额度以控制台显示为准。

- 自进化验证问题案例和执行回归测试时，系统会按需创建数据集、评估器和评测任务，评测任务调用 Agent API 会产生**额外的模型费用**。
- 观测开关关闭后停止同步数据；重新开启后仅同步新增数据（Managed Agent 仅统计新创建的会话），历史数据保留。
- 评测任务的 LLM 评估器消耗 Token 正常计费，用量可在评测任务页面查看。
- 告警联系人 / 联系人组来源于云监控；告警历史列表仅展示联系人信息，不展示通知渠道。
- Security 当前版本暂不支持点击下钻查看 Agent 列表与节点详情；如已完成自建内容安全审批，防护总览中内容安全项将显示为"关闭"。
- 快速开始文档中评测部分的"最小准备"说明在原始文档中被截断，完整前置条件请以 [评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md) 与评测集文档为准。

## 来源文档

- [Evolution](../../raw/application-user-guide/agent-governance/agenteval.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval)
- [开始使用](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-start-using)
- [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-introduction)
- [自进化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution)
- [快速开始](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-quick-start)
- [场景体验](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-scenarios.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution-scenarios)
- [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution-projects)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-observability)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-observation)
- [应用评测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation)
- [告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-alert-management)
- [创建与管理](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set)
- [评测集](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-set-index.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-index)
- [添加轨迹评测数据](../../raw/_short/agenteval-evaluation-set-trajectory-data-7bbfb9904b121823.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-trajectory-data)
- [添加多模态评测数据](../../raw/_short/agenteval-evaluation-set-multimodal-data-660c12b477900b3c.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-multimodal-data)
- [评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-grader)
- [应用优化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-optimization)
- [评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-task)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tags)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags/agenteval-tag-management.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tag-management)
- [Security](../../raw/application-user-guide/agent-governance/security-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/security-guide)
- [概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/security/introduction)
- [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/security/cli)
- [开始使用](../../raw/application-user-guide/agent-governance/security-guide/section-gs.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-gs)
- [Agent 资产](../../raw/application-user-guide/agent-governance/security-guide/section-assets/assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/assets)
- [防护总览](../../raw/application-user-guide/agent-governance/security-guide/section-assets/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security/overview)
- [资产盘点](../../raw/application-user-guide/agent-governance/security-guide/section-assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-assets)
- [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md) · [官网](https://help.aliyun.com/zh/model-studio/security/policy)
- [高级防护](../../raw/application-user-guide/agent-governance/security-guide/section-adv.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-adv)
- [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md) · [官网](https://help.aliyun.com/zh/model-studio/security/api)
- [参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-ref)
- [风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md) · [官网](https://help.aliyun.com/zh/model-studio/security/audit)


