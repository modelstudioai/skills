# agent governance

Agent 治理是百炼平台面向企业级 Agent 开发与运维的治理能力集合，由 **Evolution**（全生命周期观测、评测、优化、自进化）和 **Security**（内生安全防护、资产盘点、风险审计）两大模块组成。Evolution 基于 OpenTelemetry GenAI 开放标准接入链路数据，把线上 Trace 沉淀为评测集并驱动 Prompt/Skill 迭代；Security 在 Agent 使用对应模块时自动生效默认防护，并按需开通高级防护策略。两者均以控制台为主要入口，Security 额外提供 API 与 CLI。

## 模块构成

| 模块 | 子能力 | 入口 |
| --- | --- | --- |
| Evolution | 自进化、应用观测、应用评测、应用优化、标签管理 | 控制台 `loop/*` 系列页面 |
| Security | 防护总览、Agent 资产（默认防护）；安全策略、风险与审计（高级防护） | 控制台导航栏 **Security** |

模块划分见 [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) 与 [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md)。四项 Evolution 能力可独立使用，不要求按固定顺序完成。

## 支持的对象与范围

- **Flow Agent**：智能体应用（Agent 1.0、Agent 2.0）与工作流应用。观测支持 Trace 列表、监控统计、限流统计；安全防护覆盖输入输出内容安全。
- **Managed Agent**：观测对象是 Agent 本身（非应用），提供会话、Token、工具调用、RunTime 指标；安全防护覆盖沙箱隔离、工具调用拦截、凭证隔离。
- **RAG / Memory / Store**：分别对应知识库内容安全（上传文件预扫描）、记忆读写内容安全、MCP/Skill 组件供应链静态扫描。

> **注意**：Flow Agent 页签**暂不支持通过 Assistant API 创建的智能体应用**；Managed Agent 的 Trace 列表仅展示调用链路，不提供监控统计与限流统计。详见 [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md)。

## Evolution

### 应用观测

首次使用需在页面右上角 **应用观测配置** 中完成三步：授权可观测链路 OpenTelemetry 服务角色 → 开通服务 → 初始化 LogStore。建议使用主账号操作，子账号需主账号预先配置权限；开通通常分钟级生效。

使用流程：

1. 在 Flow Agent / Managed Agent 页签找到目标对象，点击 **开启观测**（Flow Agent 应用需已发布且属于当前业务空间）。
2. 发起一次调用产生数据，Flow Agent 数据同步为分钟级。
3. 进入 **Trace 列表**，按 Request ID / Trace ID / Span ID 搜索或按时间范围筛选（最长可选 30 天），查看输入、输出、延时、Token 量与节点原始数据。
4. Managed Agent 通过 **查看会话** → **查看详情** 进入 Trace 列表；观测开关关闭后历史数据保留，重新开启仅统计新会话。

Trace 可批量回流为评测集数据（含多模态图片内容），配置字段映射后导入，用于回归用例。

### 告警管理

面向 Flow Agent 应用，包含告警规则、告警模板、告警历史三个页签。关键参数：

| 字段 | 约束 |
| --- | --- |
| 告警名称 | 必填，≤ 50 字符 |
| 应用选择 | 必选，最多 50 个应用 |
| 告警检查周期 | 默认 60 秒，非负整数 |
| 告警内容 | ≤ 200 字符，支持业务空间/应用/值等变量占位符 |
| 告警等级 | 普通 / 警告 / 错误 / 紧急，默认普通 |
| 通知时段 | 24 小时内任意区间，可跨天 |
| 重复策略 | “不升级”仅发送一次，或按小时+分钟间隔重复 |

模板参数最多 10 个，支持 AND/OR 组合；比较符 `>`、`>=`、`<`、`<=`、`==`、`!=`；统计周期 1~10080 分钟。预置模板覆盖 QPM 限流、应用/MCP/知识库检索/记忆查询的错误次数与错误率，仅支持查看与复制，不可编辑删除。字段定义见 [告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md)。

### 应用评测

由**评测集 → 评估器 → 评测任务**三段构成。

- **评测集**：空评测集或本地上传（.xls/.xlsx/.csv，单文件 ≤ 20 MB）。场景分为智能体、工作流、轨迹、自定义；列数据类型支持 String、Number、Boolean、Object、Array、轨迹、多模态；列名只能含字母/数字/下划线且以字母或下划线开头。**草稿态不可用于评测，必须发布**；版本 ID 从 V1 递增，最多保留 10 个版本，超出自动覆盖。已有数据后列的数据类型与必填设置不可修改。
- **轨迹数据**：JSON 结构，核心字段 `schema_version`（如 `ATIF-v1.8`）、`session_id`、`trajectory_id`、`agent`、`steps`、`extra`、`final_metrics`。默认表结构为 `input`(String, 必填) / `reference_output`(String) / `trajectory`(轨迹, 必填)，文本字段上限 10000 字符。结构定义见 [添加轨迹评测数据](../../raw/_short/agenteval-evaluation-set-trajectory-data-7bbfb9904b121823.md)。
- **多模态数据**：服务端统一存储为 `Array<Object>`，元素以 `type` 声明（`text` / `image_url` / `audio_url` / `video_url`），媒体载荷为 URL，数组顺序即内容顺序。校验限制：文本 ≤ 10000 字符；图片 JPG/JPEG/PNG ≤ 20 MB；音频 MP3 ≤ 100 MB；视频 MP4/MOV ≤ 100 MB；当前仅支持上传本地文件。
- **评估器**：分 LLM 与 Code 两类，评估对象覆盖文本、Agent、轨迹、多模态。预置轨迹评估器包括轨迹准确性、动作循环检测、回答忠实度、执行成功性与错误定位、观察信息增益、检索有效性、工具调用成功率等。**先确认评估器必选参数再规划评测集字段**（如“问答相关性”需要 `query` 与 `response`）。
- **评测任务**：映射数据源为评测集字段或应用输出；所有变量必须完成映射且**数据类型一致**（轨迹变量映射轨迹列、多模态变量映射多模态列）才能保存。建议 3–5 个评估器组合，单任务最多 10 个。任务发起后配置不可修改。

详见 [评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md) 与 [评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md)。

### 应用优化

三种路径：多版本对比、调试+人工反馈优化、基于优质评测数据优化。

- 对比模式默认一组基准组 + 一组对照组，**最多添加两组对照组**，初始配置与当前应用草稿态一致。
- 调试反馈优化可选择一条或多条调试结果，配合具体的“人工评估的反馈”生成新 Prompt；多条结果应围绕同一优化目标，避免冲突反馈。
- **采纳仅写入编辑区 Prompt，不会自动发布应用**，采纳后仍可继续人工修改。

### 自进化

分析调用记录与业务反馈，定位反复出现的问题并生成 Prompt / Skill 改进方案。

- **场景体验**：预置通用 AI 助手、智能客服、风控审核、内容创造助手、BI 分析、路由决策等场景，应用与优化策略由模板指定，**不支持替换**。
- **进化项目**：关联当前业务空间内**已发布**的百炼智能体，**一个智能体只能关联一个进化项目**；关联即授权分析调用数据并默认开启观测。
- 优化策略：提示词优化 / Skill 优化，至少开启一项；生效方式分**自动生效**（通过验证与回归测试后系统应用）与**人工确认**。
- 触发设置：定时进化按天或按周，指定运行时间（按周还需选星期）；**案例上限**控制单次分析量，从该时段调用中随机抽取。
- 快速体验中的采纳仅更新体验版本，正式统计以 **进化记录** 为准。

配置细节见 [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md)。

### 标签管理

支持分类（最多 20 个选项，下拉多选）、布尔值（True/False）、数字（Double）、文本（String）四种类型，用于评测数据与观测数据的人工标注。评测任务详情页提供普通模式与快速标注模式，后者修改后立即保存。

## Security

### 默认防护

使用百炼 Agent Studio 即自动获得，无需额外开通；防护在 Agent 使用对应模块后自动生效（如接入 RAG 后知识库内容安全自动启用）。防护总览页面数据约每 2 分钟刷新，展示防护全景、累计拦截次数（内容安全 I/O 拦截、Skill 静态扫描、上传文件预扫描拦截）与关键防护能力（Agent 身份签发、内容安全、供应链静态扫描、凭证隔离与 Session 生命周期治理）。

**Agent 资产**统计口径：

| Agent 类型 | 统计范围 |
| --- | --- |
| Flow Agent | 草稿态 + 发布态；同时存在时仅统计发布态 |
| Managed Agent | 发布态 + 归档态 |

指标包含 Agent 数、身份数、模型数、工具数、技能数、知识库数、记忆数、渠道数。未纳入百炼纳管的外部 Agent 不会被自动识别；当前版本不支持点击下钻查看 Agent 列表与节点详情。

### 高级防护策略

需完成服务授权并开通，当前**限时免费**。共 7 项策略：提示词攻击、敏感数据外泄、工具调用安全、RAG 数据投毒、知识库与记忆窃取、身份与安全凭证、内容安全。开通时默认启用前 6 项，**内容安全需手动开启**。调整入口为页面中的 **前往安全配置**（跳转 Agent 安全中心）。

> **注意**：Security 概述将高级防护归入“挡 · 拦截与防护”，但 [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md) 明确说明当前高级防护**仅支持策略配置与风险监测，暂不支持自动阻断或拦截**。实际具备实时拦截能力的是默认防护，设计风控链路时不要依赖高级策略做在线阻断。

> **注意**：作用域不一致——安全策略配置对**账号下全部 Agent 全局生效，不区分业务空间**；而防护总览与 Agent 资产按**当前业务空间**统计，风险与审计页面则展示**账号下全部 Agent**且不区分业务空间。跨空间修改策略前需评估影响范围。

### 风险与审计

只有开通安全策略防护后该模块才有数据。风险累计数追溯一年，等级分高/中/低（按置信度与危害程度联合研判）。支持按风险等级与风险节点类型（Agent、身份、模型、工具、技能、知识库、记忆、渠道）筛选，可对风险项处理或忽略；同时记录输入、输出、工具调用及参数结果的审计日志。当前仅提供查看、分析与证据导出，**不支持自动处置**。

### API 与 CLI

Security 提供 7 个接口，路径前缀 `/api/v1/agentstudio/security`：

| 接口 | 路径 | 方法 | 分页 |
| --- | --- | --- | --- |
| 防护总览 | `/overview` | GET | 否 |
| Agent 资产 | `/asset_summary` | GET | 否 |
| 安全策略 | `/policies` | GET | 否 |
| 告警列表 | `/agent_logs` | GET | 游标 |
| 告警详情 | `/agent_logs/{alert_id}` | GET | 否 |
| 导出告警 | `/export_agent_logs` | POST | 否 |
| 导出状态 | `/export_status` | GET | 否 |

统一响应结构 `{"success": true, "data": {...}}` / `{"success": false, "errorCode": "...", "errorMsg": "..."}`；单项数据不可用时返回 `null` 或 `available: false`，不影响整体响应。见 [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md)。

CLI 侧需先安装并配置 API Key，通过 `BAILIAN_WORKSPACE_ID` 或 CLI 工作空间配置指定目标，确保 API Key、工作空间与 Endpoint 指向同一目标：

```bash
bl agents security overview                    # 最近 24 小时防护统计与资产分布
bl agents security alerts --risk-level high    # 高风险告警与日志详情
```

> **注意**：**应用观测目前暂无 API**，链路数据只能通过控制台查看；Security 则同时提供 API 与 CLI。此外 CLI 查询不会开通或配置防护、不会发起新的代码扫描，**结果为空不代表资产已通过安全认证**。

## 限制与计费注意事项

- **计费**：评测任务调用大模型产生的 Token 费用正常计费；自进化在验证问题案例与执行回归测试时会按需创建数据集/评估器/评测任务，调用 Agent API 产生额外模型费用。高级防护当前限时免费。
- **配额**：自进化限时免费期间，每客户每日可分析的进化案例数有上限，**全部项目与业务空间共享额度**，达上限后新的进化分析受限，具体额度以控制台为准。
- **不可逆操作**：评测任务发起后配置不可修改；评测集超过 10 个版本自动覆盖旧版本；插入轨迹样例会覆盖已有轨迹内容（需二次确认）。
- **前置依赖**：Flow Agent 观测与自进化关联均要求应用**已发布**且属于当前业务空间；评测集必须**已发布**才能被任务引用。
- **权限**：OpenTelemetry 服务授权与开通建议主账号操作；子账号需主账号预先授予必要权限。

## 来源文档

- [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-governance)
- [Evolution](../../raw/application-user-guide/agent-governance/agenteval.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval)
- [开始使用](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-start-using)
- [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-introduction)
- [自进化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution)
- [快速开始](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-quick-start)
- [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution-projects)
- [场景体验](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-scenarios.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution-scenarios)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-observability)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-observation)
- [告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-alert-management)
- [应用评测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation)
- [评测集](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-set-index.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-index)
- [创建与管理](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set)
- [添加多模态评测数据](../../raw/_short/agenteval-evaluation-set-multimodal-data-660c12b477900b3c.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-multimodal-data)
- [添加轨迹评测数据](../../raw/_short/agenteval-evaluation-set-trajectory-data-7bbfb9904b121823.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-trajectory-data)
- [评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-task)
- [评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-grader)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags/agenteval-tag-management.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tag-management)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tags)
- [开始使用](../../raw/application-user-guide/agent-governance/security-guide/section-gs.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-gs)
- [Security](../../raw/application-user-guide/agent-governance/security-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/security-guide)
- [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/security/cli)
- [概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/security/introduction)
- [资产盘点](../../raw/application-user-guide/agent-governance/security-guide/section-assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-assets)
- [防护总览](../../raw/application-user-guide/agent-governance/security-guide/section-assets/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security/overview)
- [高级防护](../../raw/application-user-guide/agent-governance/security-guide/section-adv.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-adv)
- [Agent 资产](../../raw/application-user-guide/agent-governance/security-guide/section-assets/assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/assets)
- [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md) · [官网](https://help.aliyun.com/zh/model-studio/security/policy)
- [参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-ref)
- [风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md) · [官网](https://help.aliyun.com/zh/model-studio/security/audit)
- [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md) · [官网](https://help.aliyun.com/zh/model-studio/security/api)
- [应用优化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-optimization)


