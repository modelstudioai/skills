# agent governance

Agent 治理是百炼平台面向 Agent 全生命周期的治理能力集合，由 **Evolution**（观测、评测、优化、自进化、标签）和 **Security**（资产盘点、安全防护、风险审计）两大模块组成。前者解决"看得清、量得准、持续优化"的问题，后者以"量 → 挡 → 记"的闭环覆盖提示词、内容、工具调用、知识与记忆等关键环节。两者均以控制台为主要入口，Security 额外提供 API 与 CLI。

## 模块导航

| 模块 | 子能力 | 入口文档 |
| --- | --- | --- |
| Evolution | 自进化、应用观测、应用评测、应用优化、标签管理 | [Evolution](../../raw/application-user-guide/agent-governance/agenteval.md) |
| Security | 防护总览、Agent 资产、安全策略、风险与审计、API/CLI | [Security](../../raw/application-user-guide/agent-governance/security-guide.md) |

各能力可独立使用，不要求按固定顺序完成（见[快速开始](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-quick-start.md)）。

## 支持的对象与范围

### Evolution 观测/评测对象

- **Flow Agent 页签**：智能体应用（Agent 1.0、Agent 2.0）与工作流应用，支持 Trace 列表、监控统计、限流统计。应用需**已发布**且属于当前业务空间。
- **Managed Agent 页签**：观测对象是 Agent 本身，展示 Agent 总量、创建会话数、Token 总量、工具调用次数、RunTime 时长；仅有 Trace 列表，**不提供**监控统计与限流统计。
- 评测任务支持智能体应用、工作流应用，也可"不关联应用"用于纯人工标注。

> **注意**：Flow Agent 页签暂不支持通过 **Assistant API** 创建的智能体应用；应用观测目前**暂无 API**，而 Security 模块提供 7 个 REST 接口，两者的可编程能力不对等。

### Security 防护范围

| 对象 | 防护内容 |
| --- | --- |
| Flow Agent | 输入输出内容安全检测 |
| Managed Agent | 沙箱隔离、工具调用拦截、凭证隔离 |
| RAG | 上传文件预扫描、知识库内容检测 |
| Memory | 记忆读写内容安全检测 |
| Store | MCP/Skill 供应链静态扫描、组件安全检测 |

资产统计规则（见[Agent 资产](../../raw/application-user-guide/agent-governance/security-guide/section-assets/assets.md)）：

- Flow Agent：草稿态 + 发布态；同时存在时**仅统计发布态**。
- Managed Agent：发布态 + 归档态。
- 未接入百炼纳管的外部 Agent 不会被自动识别为资产；当前版本不支持点击下钻查看 Agent 列表与节点详情。

## Evolution 使用方式

### 1. 应用观测

首次使用需在页面右上角 **应用观测配置** 中完成三步（详见[应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md)）：

1. 授权可观测链路 OpenTelemetry 服务角色权限；
2. 开通可观测链路 OpenTelemetry 服务；
3. 初始化 LogStore。

需使用**主账号**操作，子账号需主账号预先配置权限；开通后通常分钟级生效。

使用流程：

- Flow Agent：列表中点击 **开启观测** → **查看详情** → **Trace 列表**（最长可选 30 天），查看 Prompt、输出、延时、Token 量。
- Managed Agent：**开启观测** → **查看会话** → 会话 **查看详情** → Trace 列表。
- Trace 支持按 **Request ID / Trace ID / Span ID** 搜索及时间范围筛选；点击节点的 Trace ID 查看详情、原始数据与标注记录。
- 线上 Trace 可批量回流为评测集数据（配置输入/输出字段与评测集列的映射）。

观测开关语义：Managed Agent 开启后**仅统计新创建的会话**；关闭后历史数据保留，重新开启继续观测。Flow Agent 数据同步与指标更新频率为分钟级。

### 2. 告警管理

面向 Flow Agent 应用，包含告警规则、告警模板、告警历史三个页签。关键参数（见[告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md)）：

| 参数 | 约束 |
| --- | --- |
| 告警名称 | 必填，≤ 50 字符 |
| 应用选择 | 必选，最多 50 个应用 |
| 持续时间 | 必填，单位分钟 |
| 告警检查周期 | 默认 60 秒，非负整数 |
| 告警内容 | ≤ 200 字符，支持变量占位符 |
| 告警等级 | 普通 / 警告 / 错误 / 紧急，默认普通 |
| 通知时段 | 24 小时内任意区间，可跨天 |
| 重复策略 | "不升级"仅发送一次，或按小时+分钟间隔重复 |
| 模板名称 | ≤ 20 字符 |
| 模板参数 | 最多 10 个，条件组合支持 AND / OR |
| 统计周期 | 1 ~ 10080 分钟 |

预置模板覆盖 QPM 限流、应用调用错误次数/错误率、MCP 调用错误、知识库检索错误、记忆查询错误等指标；预置模板仅支持查看与复制，**不支持编辑和删除**。联系人来源于云监控联系人/联系人组。

### 3. 应用评测

三件套：**评测集 → 评估器 → 评测任务**。

**评测集**（[创建与管理](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md)）：

- 创建方式：空评测集 / 本地上传（.xls、.xlsx、.csv，单文件 ≤ 20 MB）。
- 场景：智能体、工作流、轨迹、自定义；前两者可按应用出入参自动生成表结构。
- 数据类型：String、Number、Boolean、Object、Array、轨迹、多模态。列名仅允许字母、数字、下划线，且以字母或下划线开头。
- 名称 ≤ 50 字符，描述 ≤ 200 字符；版本 ID 从 V1 递增，**最多保存 10 个版本，超出自动覆盖**。
- **草稿状态不可用于评测，必须发布**；已有数据后，列的数据类型与必填设置不可修改。

**轨迹数据**：JSON 结构，核心字段 `schema_version`、`session_id`、`trajectory_id`、`agent`、`steps`、`extra`、`final_metrics`（总步数、Token、工具调用次数、首字延迟等）。单条新增时可点击 **轨迹样例** 插入模板，注意插入会覆盖已有内容。

**多模态数据**：服务端统一存储为 `Array<Object>`，元素以 `type` 声明类型，媒体载荷均为 URL：

```json
[
  {"type": "text", "text": "请描述这张图片。"},
  {"type": "image_url", "image_url": {"url": "https://example.com/image.png"}},
  {"type": "audio_url", "audio_url": {"url": "https://example.com/audio.mp3"}},
  {"type": "video_url", "video_url": {"url": "https://example.com/video.mp4"}}
]
```

校验限制：文本 ≤ 10000 字符；图片 JPG/JPEG/PNG ≤ 20 MB；音频 MP3 ≤ 100 MB；视频 MP4/MOV ≤ 100 MB。单条新增**本期仅支持上传本地文件**。

**评估器**（[评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md)）：分 LLM 与 Code 两类，评估对象覆盖文本、Agent、轨迹、多模态。轨迹类预置评估器包括轨迹准确性、动作循环检测、回答忠实度、执行成功性与错误定位、最终回答有害性、观察信息增益、检索有效性、工具调用成功率、轨迹帮助性等（多数带 ATIF 标识）。

> **注意**：先确认评估器的必选参数再规划评测集字段。例如"问答相关性"要求 `query` 与 `response`；轨迹评估器要求评测集含**轨迹**类型列，多模态评估器要求含**多模态**类型列，且任务中变量与映射列的数据类型必须一致，否则无法保存配置。

**评测任务**（[评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation-task.md)）：

- 任务名称 ≤ 50 字符，描述 ≤ 200 字符；只能选择**已发布**的评测集及版本。
- 映射数据源：评测集字段 / 应用输出（含多模态图片内容、轨迹）。
- 建议配置 3–5 个评估器（LLM + Code 组合），**单任务最多 10 个**。
- **任务发起后无法修改配置**。
- 详情页含数据明细（评分、轨迹结果、标注）与指标统计（综合得分、进度、得分汇总/明细）。
- 计费：评测任务调用大模型产生的 Token 费用正常计费。

### 4. 应用优化

面向 Prompt 的迭代（[应用优化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-optimization.md)）：

- **多版本对比**：对比模式默认 1 个基准组 + 1 个对照组，**最多添加两组对照组**；初始配置与当前应用草稿态一致。确认后点击"采纳当前组的配置项"写入编辑区。
- **调试 & 反馈优化**：在调试窗口发起多轮对话，选择一条或多条代表性调试结果，填写具体的人工反馈（说明"哪里有问题""希望如何调整"），点击 **开始优化** 生成新 Prompt 并对比采纳。
- 多条结果应围绕同一优化目标，避免冲突反馈降低可执行性。

> **注意**：应用优化的"采纳"**仅更新编辑中的 Prompt，不会自动发布应用**；而自进化项目中的"自动生效"策略会由系统直接应用通过验证的方案，二者语义不同，集成时勿混淆。

### 5. 自进化

分析调用记录与业务反馈，定位反复出现的问题，生成并验证 Prompt / Skill 改进方案。

- **场景体验**：预置通用 AI 助手、智能客服、风控审核、内容创造助手、BI 分析、路由决策等场景；场景模板指定应用与优化策略，**不支持替换**。需要自有应用时走"自定义创建"。
- **进化项目**（[进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md)）关键配置：

| 配置项 | 说明 |
| --- | --- |
| 项目名称 | ≤ 50 字符 |
| 关联应用 | 当前业务空间内**已发布**的百炼智能体；**一个智能体只能关联一个进化项目** |
| 进化目标 | 描述期望改善的行为，可补充"其他自定义要求" |
| 优化策略 | 提示词优化 / Skill 优化，至少开启一项，可同时开启 |
| 生效方式 | 每项策略独立选择"自动生效"或"人工确认" |
| 触发设置 | 定时进化：每天 / 每周（按周需选星期）+ 运行时间 |
| 案例上限 | 单次定时任务分析量，从时段调用中随机抽取 |

关联应用即授权进化引擎分析其调用数据，并默认开启该应用的观测。定时任务分析前一周期（如每天 08:00 分析前一天 00:00–24:00）的案例。

**快速体验**中的采纳仅更新体验版本；正式定时任务与统计需在 **进化记录** 查看（覆盖案例、进化次数、进化采纳次数）。

> **注意**：限时免费期间，每个客户**每日可分析的进化案例数有上限**，全部项目与业务空间共享额度，达到上限后新的进化分析受限，具体额度以控制台为准。此外，验证问题案例与回归测试会按需创建数据集、评估器和评测任务，调用 Agent API 会产生**额外模型费用**。

### 6. 标签管理

用于评测数据与观测数据的自定义标注，四种类型：

| 类型 | 取值 | 筛选条件 |
| --- | --- | --- |
| 分类 | 自定义选项，最多 20 个，下拉多选 | 属于 / 不属于 |
| 布尔值 | 固定 True / False | 属于 / 不属于 |
| 数字 | Double，可整数或小数 | =、!=、>、>=、<、<= |
| 文本 | String | 包含 / 不包含 |

标签名称 1–50 字，描述 0–200 字。评测任务详情页通过 **标签配置** 引入标签，支持"普通模式"（逐条打标）与"快速标注"（行内编辑、即时保存）。

## Security 使用方式

### 默认防护

默认防护为百炼原生能力，使用 Agent Studio 即自动获得，**无需额外开通或改造**；防护在 Agent 使用对应模块后自动生效（如接入 RAG 后知识库内容安全自动启用）。详见[概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md)。

[防护总览](../../raw/application-user-guide/agent-governance/security-guide/section-assets/overview.md)页面数据约每 2 分钟刷新一次，展示：

- **防护全景**：防护中 / 当前未使用的模块数、已自动防护的 Agent 数。
- **风险拦截**：内容安全 I/O 拦截、Skill 静态扫描、上传文件预扫描拦截，均为**累计值**（自 Agent 开始使用起）。
- **防护能力**：Agent 身份签发、内容安全、供应链静态扫描、凭证隔离与 Session 生命周期治理。

如已完成自建内容安全审批，内容安全项显示为"关闭"。该页面不提供高级防护开通入口。

### 高级防护策略

需完成**服务授权并开通**后使用，当前处于**限时免费**阶段。共 7 项策略：提示词攻击、敏感数据外泄、工具调用安全、RAG 数据投毒、知识库与记忆窃取、身份与安全凭证、内容安全。开通时默认启用前 6 项，**内容安全需手动开启**。调整入口为页面中的 **前往安全配置**（跳转 Agent 安全中心）。

> **注意**：默认防护具备实时拦截能力，但[安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md)明确说明高级防护"当前主要支持策略配置与风险监测，**暂不支持自动阻断或拦截风险**"。不要将高级防护当作阻断层使用。

> **注意**：安全策略配置对**账号下全部 Agent 全局生效，不区分业务空间**；而防护总览、Agent 资产页面按业务空间统计。修改策略前需评估跨业务空间影响。

### 风险与审计

[风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md)展示账号下全部 Agent 的风险事件与操作日志（同样不区分业务空间）。

- **只有开通了安全策略防护，该模块才会有数据。**
- 风险累计数统计口径为**从当前日期往前追溯一年**；风险分高/中/低三档，由置信度与危害程度联合研判。
- 筛选维度：风险等级、风险节点类型（Agent、身份、模型、工具、技能、知识库、记忆、渠道）。
- 列表字段：级别、风险名称、Agent 名称、Agent 节点、状态（未处理/已处理）、操作（处理/忽略）。
- 审计日志记录输入、输出、工具调用及其参数与结果，可用于回溯与合规审计。
- 当前仅支持查看、分析与证据导出，**暂不支持自动处置风险**。

### API

接口前缀 `/api/v1/agentstudio/security`，共 7 个（见[API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md)）：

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

单项数据不可用时接口不报错：对应字段返回 `null`，部分场景返回 `available: false`，不影响整体响应。调用方需做空值兜底。

### CLI

完成 CLI 安装与 API Key 鉴权后（见[使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md)），通过 `BAILIAN_WORKSPACE_ID` 或 CLI 工作空间配置指定目标，确保 API Key、工作空间与 Endpoint 指向同一目标：

```bash
# 防护统计与资产分布（固定最近 24 小时）
bl agents security overview

# 高风险告警与日志详情
bl agents security alerts --risk-level high
```

任意命令追加 `--help` 查看完整参数。

> **注意**：CLI 总览固定查询**最近 24 小时**，与控制台防护总览的**累计拦截次数**口径不同，数值不可直接比对。查询命令不会开通或配置防护，也不会发起新的代码扫描；**结果为空不代表资产已通过安全认证**。

## 限制与注意事项汇总

- **权限**：观测开通需主账号（或主账号授权的子账号）；Security 高级防护需服务授权，未授权时 API 返回 `无权限创建服务关联角色`。
- **发布态依赖**：Flow Agent 观测、评测集使用、自进化关联应用均要求应用/评测集处于已发布状态。
- **不可变配置**：评测任务发起后不可修改；评测集有数据后列类型与必填不可改；评测集版本超过 10 个自动覆盖旧版本。
- **容量上限**：告警规则最多 50 个应用、模板最多 10 个参数；评测任务最多 10 个评估器；对比模式最多 2 个对照组；分类标签最多 20 个选项。
- **计费**：评测任务与自进化回归测试调用模型的 Token 正常计费；Security 高级防护与自进化当前为限时免费，规则可能变化，以控制台与计费文档为准。
- **能力边界**：应用观测无 API；高级防护不自动阻断；风险与审计不自动处置；外部未纳管 Agent 不进入资产清单；Agent 资产暂不支持下钻。

## 来源文档

- [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-governance)
- [Evolution](../../raw/application-user-guide/agent-governance/agenteval.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval)
- [快速开始](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-quick-start)
- [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-introduction)
- [开始使用](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-start-using)
- [自进化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution)
- [场景体验](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-scenarios.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution-scenarios)
- [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution-projects)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-observation)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-observability)
- [告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-alert-management)
- [应用评测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation)
- [评测集](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-set-index.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-index)
- [添加多模态评测数据](../../raw/_short/agenteval-evaluation-set-multimodal-data-660c12b477900b3c.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-multimodal-data)
- [创建与管理](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set)
- [添加轨迹评测数据](../../raw/_short/agenteval-evaluation-set-trajectory-data-7bbfb9904b121823.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-trajectory-data)
- [评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-grader)
- [应用优化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-optimization)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tags)
- [评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-task)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags/agenteval-tag-management.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tag-management)
- [Security](../../raw/application-user-guide/agent-governance/security-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/security-guide)
- [开始使用](../../raw/application-user-guide/agent-governance/security-guide/section-gs.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-gs)
- [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/security/cli)
- [概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/security/introduction)
- [资产盘点](../../raw/application-user-guide/agent-governance/security-guide/section-assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-assets)
- [防护总览](../../raw/application-user-guide/agent-governance/security-guide/section-assets/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security/overview)
- [Agent 资产](../../raw/application-user-guide/agent-governance/security-guide/section-assets/assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/assets)
- [高级防护](../../raw/application-user-guide/agent-governance/security-guide/section-adv.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-adv)
- [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md) · [官网](https://help.aliyun.com/zh/model-studio/security/policy)
- [风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md) · [官网](https://help.aliyun.com/zh/model-studio/security/audit)
- [参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-ref)
- [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md) · [官网](https://help.aliyun.com/zh/model-studio/security/api)


