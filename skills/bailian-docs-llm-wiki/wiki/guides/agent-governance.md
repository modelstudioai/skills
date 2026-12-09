# agent governance

百炼平台的 Agent 治理由 **Evolution**（全生命周期管理与智能分析）和 **Security**（内生安全防护）两大模块组成，覆盖 Agent 从开发、观测、评测、优化到线上运维与安全防护的完整链路。Evolution 基于 OpenTelemetry GenAI 开放标准接入调用链数据，Security 则随 Agent 使用对应模块自动生效默认防护。两者均以控制台为主要入口，Security 额外提供 CLI 与 API。

## 模块构成与支持范围

| 模块 | 子能力 | 支持对象 |
| --- | --- | --- |
| Evolution | 自进化、应用观测、应用评测、应用优化、标签管理 | Flow Agent（Agent 1.0 / Agent 2.0）、工作流应用、Managed Agent |
| Security | 防护总览、Agent 资产、安全策略、风险与审计 | Flow Agent、Managed Agent、RAG、Memory、Store |

各能力的详细定位见 [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md) 与 [概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md)。四项 Evolution 能力可独立使用，不要求按固定顺序完成。

> **注意**：应用观测的 Flow Agent 页签**不支持通过 Assistant API 创建的智能体应用**；Flow Agent 应用需已发布才会出现在观测列表中。应用观测目前**暂无 API**，而 Security 模块提供 7 个 REST 接口，两者的可编程程度不同。

## Evolution

### 应用观测

端到端查看调用链、会话与运行指标，分为两个页签：

- **Flow Agent**：Trace 列表、监控统计（请求数、Tokens、模型/工具调用）、限流统计（QPM、限流次数）。数据同步频率为分钟级，Trace 最长可选 30 天。
- **Managed Agent**：Agent 总量、创建会话数、Token 总量、工具调用次数、RunTime 时长；通过「查看会话 → 查看详情」进入 Trace 列表，**不提供监控统计和限流统计**。

首次使用需在页面右上角「应用观测配置」中完成三步：授权可观测链路 OpenTelemetry 服务角色 → 开通服务 → 初始化 LogStore。须使用主账号操作，子账号需主账号预先配置权限；开通后通常分钟级生效。

Trace 列表支持按 Request ID / Trace ID / Span ID 搜索及时间范围筛选，点击 Trace ID 可查看节点详情、原始数据与标注记录。线上 Trace 可回流为评测集数据（含多模态图片内容），映射字段后导入。详见 [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md)。

> **注意**：Managed Agent 开启观测后**仅统计新创建的会话**；关闭后历史数据保留，重新开启继续观测。

### 告警管理

包含告警规则、告警模板、告警历史三个页签，仅面向 Flow Agent 应用。关键参数约束：

| 参数 | 约束 |
| --- | --- |
| 告警名称 | ≤ 50 字符 |
| 应用选择 | 单条规则最多 50 个应用 |
| 告警检查周期 | 默认 60 秒，非负整数 |
| 告警内容 | ≤ 200 字符，支持变量占位符 |
| 告警等级 | 普通 / 警告 / 错误 / 紧急，默认普通 |
| 模板名称 | ≤ 20 字符 |
| 模板参数 | 最多 10 个，条件组合支持 AND / OR |
| 统计周期 | 1~10080 分钟 |
| 通知时段 | 支持跨天区间（如 23:00–次日 01:00） |

预置模板覆盖 QPM 限流、应用调用错误次数/错误率、MCP 调用错误、知识库检索错误、记忆查询错误等指标，**仅支持查看和复制，不可编辑删除**。联系人来源于云监控联系人/联系人组。重复策略中「不升级」表示未恢复状态下只发送一次。参见 [告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md)。

### 应用评测

由评测集、评估器、评测任务三部分组成。

**评测集**：支持空评测集或本地上传（.xls / .xlsx / .csv，单文件 ≤ 20 MB）。场景分为智能体、工作流、轨迹、自定义，前两者可按所选应用版本的出入参自动生成表结构。列数据类型包括 String、Number、Boolean、Object、Array、轨迹、多模态；列名只能包含字母、数字、下划线且以字母或下划线开头。版本 ID 从 V1 递增，**最多保存 10 个版本，超出自动覆盖**。已有数据后，列的数据类型与必填设置不可修改。

> **注意**：**草稿状态的评测集不能用于评测任务**，必须先发布。这一点在 [创建与管理](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md) 中被重复强调。

**轨迹数据**为 JSON，`schema_version` 示例值为 `ATIF-v1.8`，核心字段包括 `session_id`、`trajectory_id`、`agent`、`steps`、`extra`、`final_metrics`。轨迹场景默认表结构为 `input`（String，必填）、`reference_output`（String，选填）、`trajectory`（轨迹，必填），单条录入时 input / reference_output 上限均为 10000 字符。

**多模态数据**统一存储为 `Array<Object>`，元素通过 `type` 声明（`text` / `image_url` / `audio_url` / `video_url`），媒体载荷为 URL，数组顺序即内容顺序。校验限制：文本 ≤ 10000 字符；图片 JPG/JPEG/PNG ≤ 20 MB；音频 MP3 ≤ 100 MB；视频 MP4/MOV ≤ 100 MB。当前**仅支持上传本地文件**。

**评估器**分 LLM 与 Code 两类，评估对象覆盖文本、Agent、轨迹、多模态。预置轨迹评估器包括轨迹准确性、动作循环检测、回答忠实度、执行成功性与错误定位、最终回答有害性、观察信息增益、检索有效性、工具调用成功率、轨迹帮助性等。使用前建议先确认评估器的必选参数（如「问答相关性」需要 `query` 与 `response`），据此规划评测集字段。

**评测任务**：每个任务最多添加 **10 个评估器**，官方建议 3–5 个形成 LLM + Code 的组合。评估器变量必须全部完成映射，且**数据类型须与映射字段一致**（轨迹变量映射轨迹列，多模态变量映射多模态列），否则无法保存。映射数据源为评测集字段或应用输出。

> **注意**：评测任务**发起后无法修改配置**。评测调用大模型产生的 Token 费用正常计费。

### 应用优化

支持三种路径：多版本对比、调试与人工反馈优化、基于优质评测数据优化。

- **多版本对比**：一组基准组 + 最多两组对照组，初始配置与当前应用草稿态一致；确认最优版本后点击「采纳当前组的配置项」写入编辑区。
- **调试 & 反馈优化**：选择一条或多条调试结果，填写具体的人工反馈（说明「哪里有问题」「希望如何调整」），系统结合当前 Prompt、调试对话与反馈生成新 Prompt。多条结果应围绕同一优化目标，避免冲突反馈。

> **注意**：采纳**仅更新编辑中的 Prompt，不会自动发布应用**。

### 自进化

分析调用记录与业务反馈，定位反复出现的问题并生成 Prompt / Skill 改进方案。可从预设场景（通用 AI 助手、智能客服、风控审核、内容创造助手、BI 分析、路由决策）体验，也可自定义关联百炼智能体应用。

关键配置：

- 项目名称 ≤ 50 字符；**一个智能体只能关联一个进化项目**，且须为当前业务空间内已发布的应用。
- 优化策略至少开启一项：提示词优化 / Skill 优化；每项单独选择「自动生效」或「人工确认」。
- 触发周期为每天或每周（按周需选星期），分析前一自然日的调用案例；**案例上限**控制单次抽样量（如 200 表示随机抽取最多 200 条）。
- 关联应用时默认开启该应用的观测。

> **注意**：场景体验的应用与优化策略由模板指定，**不支持替换**；需要用自己的应用请走「自定义创建」。限时免费期间每客户每日可分析的进化案例数有上限，**全部项目和业务空间共享额度**，具体以控制台为准。验证与回归测试会按需创建数据集、评估器和评测任务，调用 Agent API 会产生额外模型费用。详见 [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md)。

### 标签管理

用于评测数据与观测数据的自定义标注，支持四种类型：分类（最多 20 个选项，多选）、布尔值（True/False）、数字（Double）、文本（String）。标签名称 1–50 字，描述 0–200 字。评测任务详情页支持「普通模式」逐条标注与「快速标注」即时保存两种方式。

## Security

### 默认防护与防护范围

默认防护为百炼原生能力，使用 Agent Studio 即自动获得，随 Agent 使用对应模块生效（如接入 RAG 后知识库内容安全自动启用），无需额外开通。

| 对象 | 防护内容 |
| --- | --- |
| Flow Agent | 输入输出内容安全检测 |
| Managed Agent | 沙箱隔离、工具调用拦截、凭证隔离 |
| RAG | 上传文件预扫描、知识库内容检测 |
| Memory | 记忆读写内容安全检测 |
| Store | MCP/Skill 供应链静态扫描 |

防护总览页面数据约每 2 分钟刷新一次；风险拦截卡片展示的是**累计值**（内容安全 I/O 拦截、Skill 静态扫描、上传文件预扫描拦截）。

**Agent 资产**盘点 Agent 数、身份数、模型数、工具数、技能数、知识库数、记忆数、渠道数。统计规则：Flow Agent 统计草稿态 + 发布态（同时存在时**仅统计发布态**）；Managed Agent 统计发布态 + 归档态。未接入百炼纳管的外部 Agent 不会被识别为资产。

### 高级防护策略

需完成服务授权并开通，当前处于**限时免费**阶段。共 7 项策略：提示词攻击、敏感数据外泄、工具调用安全、RAG 数据投毒、知识库与记忆窃取、身份与安全凭证、内容安全。开通时**默认启用前 6 项，内容安全需手动开启**。

> **注意**：高级防护当前**仅支持策略配置与风险监测，暂不支持自动阻断或拦截风险**；风险与审计页面同样**暂不支持自动处置**。这与默认防护的实时拦截能力不同，不要混淆。另外，若已完成自建内容安全审批，防护总览中的内容安全项会显示为「关闭」。

> **注意**：作用域不一致——安全策略配置对**账号下全部 Agent 全局生效，不区分业务空间**；风险与审计页面同样按账号聚合；而防护总览与 Agent 资产按**当前业务空间**统计。修改策略前务必评估跨业务空间影响。参见 [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md)。

### 风险与审计

只有开通安全策略防护后才有数据。风险累计数追溯一年，按高/中/低分级（依据置信度与危害程度联合研判）。支持按风险等级和风险节点类型（Agent、身份、模型、工具、技能、知识库、记忆、渠道）筛选，可对风险项标记处理或忽略。审计日志记录输入、输出、工具调用及其参数与结果，可用于合规审计与行为分析。

### CLI 与 API

CLI 需先完成安装与 API Key 鉴权，并通过 `BAILIAN_WORKSPACE_ID` 或工作空间配置指定目标，确保 API Key、工作空间与 Endpoint 指向同一目标：

```bash
bl agents security overview              # 防护统计与资产分布，固定最近 24 小时
bl agents security alerts --risk-level high   # 高风险告警
```

任意命令追加 `--help` 查看完整参数。查询类命令不会开通或配置防护，也不会发起新的代码扫描；**结果为空不代表资产已通过安全认证**。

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

响应结构统一为 `{"success": true, "data": {...}}` 或 `{"success": false, "errorCode": "...", "errorMsg": "..."}`。**单项数据不可用时接口不报错**，对应字段返回 `null`，部分场景返回该项 `available: false`，客户端需做空值兜底。完整参数与错误码见 [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md)。

## 通用限制速查

- 观测：无 API；Assistant API 创建的智能体不支持；Flow Agent 数据分钟级同步，Trace 保留查询窗口最长 30 天。
- 评测：评测集须发布；版本上限 10；单文件 20 MB；评估器上限 10；任务创建后不可改配置；Token 正常计费。
- 自进化：一应用一项目；每日案例额度全账号共享；回归测试产生额外模型费用。
- 优化：采纳不自动发布。
- 安全：高级防护不自动阻断；策略与审计按账号全局生效，资产与总览按业务空间统计；外部 Agent 不纳入资产盘点；资产页面当前不支持下钻查看节点详情。

## 来源文档

- [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-governance)
- [Evolution](../../raw/application-user-guide/agent-governance/agenteval.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval)
- [开始使用](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-start-using)
- [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-introduction)
- [快速开始](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-quick-start)
- [自进化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution)
- [场景体验](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-scenarios.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution-scenarios)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-observability)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-observation)
- [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution-projects)
- [告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-alert-management)
- [应用评测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation)
- [评测集](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-set-index.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-index)
- [创建与管理](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set)
- [添加轨迹评测数据](../../raw/_short/agenteval-evaluation-set-trajectory-data-7bbfb9904b121823.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-trajectory-data)
- [添加多模态评测数据](../../raw/_short/agenteval-evaluation-set-multimodal-data-660c12b477900b3c.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-multimodal-data)
- [评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-task)
- [评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-grader)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tags)
- [应用优化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-optimization)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags/agenteval-tag-management.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tag-management)
- [开始使用](../../raw/application-user-guide/agent-governance/security-guide/section-gs.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-gs)
- [Security](../../raw/application-user-guide/agent-governance/security-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/security-guide)
- [概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/security/introduction)
- [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/security/cli)
- [防护总览](../../raw/application-user-guide/agent-governance/security-guide/section-assets/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security/overview)
- [资产盘点](../../raw/application-user-guide/agent-governance/security-guide/section-assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-assets)
- [Agent 资产](../../raw/application-user-guide/agent-governance/security-guide/section-assets/assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/assets)
- [高级防护](../../raw/application-user-guide/agent-governance/security-guide/section-adv.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-adv)
- [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md) · [官网](https://help.aliyun.com/zh/model-studio/security/policy)
- [风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md) · [官网](https://help.aliyun.com/zh/model-studio/security/audit)
- [参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-ref)
- [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md) · [官网](https://help.aliyun.com/zh/model-studio/security/api)


