# agent governance

百炼平台的 Agent 治理（Agent Governance）由 **Evolution**（全生命周期管理与智能分析）和 **Security**（内生安全防护）两大模块组成，覆盖 Agent 从开发、观测、评测、优化到线上安全运维的完整链路。Evolution 基于 OpenTelemetry GenAI 开放标准提供框架中立的接入能力；Security 采用"量·发现与盘点 → 挡·拦截与防护 → 记·审计与留痕"的安全闭环，默认防护随 Agent 使用自动生效。整体入口参见 [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md)。

## 支持的对象与功能范围

### Evolution

| 能力 | 说明 |
| --- | --- |
| 自进化 | 分析调用记录与业务反馈，定位反复出现的问题，生成并验证 Prompt / Skill 改进方案 |
| 应用观测 | 全链路 Trace 可视化（Prompt 解析、模型调用、工具执行、记忆读写），耗时 / Token / 异常统计，告警管理 |
| 应用评测 | 评测集 + 评估器（LLM / Code）多维自动化评分，支持轨迹评测、多模态评测、多版本对比 |
| 应用优化 | 基于调试结果、人工反馈与评测数据优化 Prompt，多版本对比后一键采纳 |
| 标签管理 | 分类 / 布尔值 / 数字 / 文本四类标签，用于评测与观测数据的人工标注 |

各能力可独立使用，不要求按固定顺序完成，详见 [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md) 与 [快速开始](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-quick-start.md)。

观测对象分两个页签：

- **Flow Agent**：智能体应用（Agent 1.0、Agent 2.0）和工作流应用，需已发布；提供 Trace 列表、监控统计、限流统计（分钟级更新）。
- **Managed Agent**：观测对象是 Agent 本身，展示 Agent 总量、创建会话数、Token 总量、工具调用次数、RunTime 时长；Trace 列表仅提供调用链路，无监控 / 限流统计。

> **注意**：Flow Agent 页签暂不支持通过 Assistant API 创建的智能体应用；应用观测目前暂无 API，只能通过控制台操作。

### Security

安全纳管的 Agent 包括 Flow Agent 和 Managed Agent 两类，防护范围按模块划分：

| 模块 | 防护内容 |
| --- | --- |
| Flow Agent | 输入输出内容安全检测 |
| Managed Agent | 运行时行为安全（沙箱隔离、工具调用拦截、凭证隔离） |
| RAG | 上传文件预扫描、知识库内容检测 |
| Memory | 记忆读写内容安全检测 |
| Store | MCP / Skill 供应链静态扫描、组件安全检测 |

资产盘点指标包括 Agent 数、身份数、模型数、工具数、技能数、知识库数、记忆数、渠道数。统计规则：Flow Agent 统计草稿态 + 发布态（同时存在时仅计发布态）；Managed Agent 统计发布态 + 归档态。未接入百炼纳管的外部 Agent 不会被自动识别为资产。详见 [概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md) 与 [Agent 资产](../../raw/application-user-guide/agent-governance/security-guide/section-assets/assets.md)。

## 关键参数与限制

### 评测相关

- **评测集**：名称最多 50 字符；本地上传支持 .xls / .xlsx / .csv，单文件最大 20 MB；最多保存 10 个版本，超出自动覆盖；**草稿状态不能用于评测任务，须先发布**。数据类型支持 String、Number、Boolean、Object、Array、轨迹、多模态。已有数据后列的数据类型与必填设置不可修改。参见 [创建与管理](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md)。
- **评测任务**：每个任务最多添加 10 个评估器（建议 3–5 个组合使用）；评估器变量与映射字段的数据类型必须一致（轨迹对轨迹、多模态对多模态）；**任务发起后无法修改配置**。参见 [评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md)。
- **轨迹数据**：JSON 格式，核心字段 `schema_version`（如 ATIF-v1.8）、`session_id`、`trajectory_id`、`agent`、`steps`、`extra`、`final_metrics`；input / reference_output 单条最多 10000 字符。参见 [添加轨迹评测数据](../../raw/_short/agenteval-evaluation-set-trajectory-data-7bbfb9904b121823.md)。
- **多模态数据**：服务端统一存储为 `Array<Object>`，元素通过 `type`（text / image_url / audio_url / video_url）声明。校验限制：文本非空且 ≤10000 字符；图片 JPG/JPEG/PNG ≤20 MB；音频 MP3 ≤100 MB；视频 MP4/MOV ≤100 MB；当前仅支持上传本地文件。参见 [添加多模态评测数据](../../raw/_short/agenteval-evaluation-set-multimodal-data-660c12b477900b3c.md)。

### 自进化相关

- 项目名称最多 50 字符；**一个智能体只能关联一个进化项目**，且须为当前业务空间内已发布的智能体。
- 优化策略至少开启一项（提示词优化 / Skill 优化），生效方式可选**自动生效**或**人工确认**。
- 触发周期支持每天 / 每周定时，可设置单次分析的案例上限（随机抽样）。
- 场景体验的应用和优化策略由模板指定，不支持替换。
- 限时免费期间每日可分析的进化案例数有上限，全部项目和业务空间共享额度。

详见 [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md)。

### 告警相关

- 告警规则：名称 ≤50 字符，最多选择 50 个应用，告警内容 ≤200 字符（支持变量占位符），检查周期默认 60 秒。
- 告警模板：名称 ≤20 字符，最多 10 个参数（AND / OR 组合），统计周期 1~10080 分钟；预置模板不可编辑删除，仅可复制。
- 预置模板覆盖 QPM 限流、应用调用错误、MCP 调用错误、知识库检索错误、记忆查询错误等指标。

详见 [告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md)。

### 安全策略相关

高级防护共 7 项策略：提示词攻击、敏感数据外泄、工具调用安全、RAG 数据投毒、知识库与记忆窃取、身份与安全凭证、内容安全。完成服务授权开通时默认启用前 6 项，**内容安全需手动开启**。参见 [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md)。

> **注意**：安全策略配置对账号下**全部 Agent 全局生效，不区分业务空间**；风险与审计页面同样展示账号级数据。而防护总览、Agent 资产、Evolution 各项功能均按业务空间隔离，两者口径不同，排查问题时需注意区分。

> **注意**：高级防护当前主要支持策略配置与风险监测，**暂不支持自动阻断或拦截风险**（默认防护中的内容安全 I/O 拦截、Skill 静态扫描、文件预扫描仍会实时拦截）；风险与审计页面暂不支持自动处置风险，仅提供查看、分析与证据导出。

## 使用方式

### 控制台

1. **观测接入**：首次使用在应用观测页面右上角**应用观测配置**中，用主账号完成 OpenTelemetry 服务角色授权、开通服务、初始化 LogStore（分钟级生效）。随后在 Flow Agent / Managed Agent 列表点击**开启观测**，产生调用后进入 Trace 列表核对数据，支持按 Request ID / Trace ID / Span ID 搜索，最长可查 30 天。详见 [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md)。
2. **评测流程**：创建并发布评测集 → 创建 / 选用评估器（建议先确认评估器必选参数再规划评测集字段）→ 创建评测任务并配置参数映射 → 查看数据明细与指标统计，结合标签进行人工标注。线上 Trace 可批量回流为评测数据（含多模态内容）。
3. **Prompt 优化**：在应用优化页面发起对比模式（1 组基准 + 最多 2 组对照），或选择调试结果 + 输入人工反馈生成优化 Prompt。**采纳仅更新编辑区草稿，不会自动发布应用**。参见 [应用优化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-optimization.md)。
4. **安全查看**：控制台导航栏 **Security** → 默认防护（防护总览 / Agent 资产）或高级防护（安全策略 / 风险与审计）。防护总览数据约每 2 分钟刷新；风险累计数追溯一年，等级分高 / 中 / 低。参见 [风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md)。

### CLI

安装百炼 CLI 并配置 API Key 与 `BAILIAN_WORKSPACE_ID` 后，可在终端查询安全数据：

```bash
bl agents security overview                # 最近 24 小时防护统计与资产分布
bl agents security alerts --risk-level high  # 高风险告警
```

查询命令不会开通或配置防护，结果为空不代表资产已通过安全认证。详见 [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md)。

### API

Security 模块提供 7 个只读 / 导出接口，路径前缀 `/api/v1/agentstudio/security`：

| 接口 | 路径 | 方法 |
| --- | --- | --- |
| 防护总览 | /overview | GET |
| Agent 资产 | /asset_summary | GET |
| 安全策略 | /policies | GET |
| 告警列表（游标分页） | /agent_logs | GET |
| 告警详情 | /agent_logs/{alert_id} | GET |
| 导出告警 | /export_agent_logs | POST |
| 导出状态 | /export_status | GET |

响应统一为 `{"success": true, "data": {...}}`；单项数据不可用时对应字段返回 `null` 或 `available: false`，不影响整体响应。详见 [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md)。

> **注意**：Security 有查询类 API，但 Evolution 的应用观测暂无 API，不要混淆两个模块的编程接入能力。

## 计费与注意事项

- **默认防护**免费内置，使用百炼 Agent Studio 即自动获得；**高级防护**需服务授权后开通，当前限时免费。
- 评测任务调用大模型产生的 Token 费用正常计费；自进化验证问题案例和执行回归测试时会自动创建评测任务并调用 Agent API，产生额外模型费用。
- 自进化关联应用即授权进化引擎分析该应用的调用数据，并默认开启该应用的观测。
- Managed Agent 开启观测后仅统计新创建的会话；关闭后历史数据保留。
- 如已完成自建内容安全审批，防护总览中内容安全项将显示为"关闭"。
- Agent 资产页面当前暂不支持点击下钻查看 Agent 列表与节点详情。

## 来源文档

- [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-governance)
- [Evolution](../../raw/application-user-guide/agent-governance/agenteval.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval)
- [开始使用](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-start-using)
- [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-introduction)
- [快速开始](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-quick-start)
- [自进化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution)
- [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution-projects)
- [场景体验](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-scenarios.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution-scenarios)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-observability)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-observation)
- [告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-alert-management)
- [应用评测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation)
- [评测集](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-set-index.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-index)
- [创建与管理](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set)
- [添加轨迹评测数据](../../raw/_short/agenteval-evaluation-set-trajectory-data-7bbfb9904b121823.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-trajectory-data)
- [添加多模态评测数据](../../raw/_short/agenteval-evaluation-set-multimodal-data-660c12b477900b3c.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-multimodal-data)
- [评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-task)
- [应用优化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-optimization)
- [评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-grader)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags/agenteval-tag-management.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tag-management)
- [Security](../../raw/application-user-guide/agent-governance/security-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/security-guide)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tags)
- [开始使用](../../raw/application-user-guide/agent-governance/security-guide/section-gs.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-gs)
- [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/security/cli)
- [概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/security/introduction)
- [资产盘点](../../raw/application-user-guide/agent-governance/security-guide/section-assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-assets)
- [高级防护](../../raw/application-user-guide/agent-governance/security-guide/section-adv.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-adv)
- [Agent 资产](../../raw/application-user-guide/agent-governance/security-guide/section-assets/assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/assets)
- [防护总览](../../raw/application-user-guide/agent-governance/security-guide/section-assets/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security/overview)
- [参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-ref)
- [风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md) · [官网](https://help.aliyun.com/zh/model-studio/security/audit)
- [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md) · [官网](https://help.aliyun.com/zh/model-studio/security/policy)
- [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md) · [官网](https://help.aliyun.com/zh/model-studio/security/api)


