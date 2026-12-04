# agent governance

百炼平台的 Agent 治理（agent governance）由两条主线组成：**Evolution** 负责 Agent 全生命周期的观测、评测、优化与自进化；**Security** 负责资产盘点、风险防护与审计留痕。两者共用同一套 Agent 对象模型（Flow Agent / Managed Agent），前者解决"效果可量化、可持续改进"，后者解决"攻击面可见、风险可追溯"。本页汇总各模块的支持范围、关键参数、接入方式与当前限制。

## 模块总览

| 模块 | 子能力 | 入口 |
| --- | --- | --- |
| Evolution | 自进化、应用观测、应用评测、应用优化、标签管理 | [Evolution](https://bailian.console.aliyun.com/loop/quick-start) |
| Security | 防护总览、Agent 资产、安全策略、风险与审计 | 控制台导航栏 **Security** |

Evolution 的四项能力可独立使用，不要求按固定顺序完成，详见 [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md)。Security 遵循"量 → 挡 → 记"闭环，默认防护随 Agent 使用对应模块自动生效，无需额外接入改造，见 [概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md)。

## 支持的对象与范围

### Evolution 侧

- **应用观测 Flow Agent 页签**：智能体应用（Agent 1.0、Agent 2.0）与工作流应用，提供 Trace 列表、监控统计、限流统计。应用需已发布且属于当前业务空间。
- **应用观测 Managed Agent 页签**：观测对象是 Agent 而非应用，展示 Agent 总量、创建会话数、Token 总量、工具调用次数、RunTime 时长；进入会话后仅有 Trace 列表，无监控/限流统计。
- **应用评测**：智能体应用、工作流应用，以及"不关联应用"的纯人工标注场景；评估对象覆盖文本、Agent、轨迹、多模态。
- **自进化**：仅支持关联当前业务空间中**已发布的百炼智能体应用**，一个智能体只能关联一个进化项目。

> **注意**：Flow Agent 页签暂不支持通过 Assistant API 创建的智能体应用；[应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md) 明确说明该模块目前暂无 API，只能通过控制台操作。需要程序化查询的场景请走 Security API 或 CLI。

### Security 侧

防护范围按模块划分：

| Agent 类型 / 模块 | 防护内容 |
| --- | --- |
| Flow Agent | 输入输出内容安全检测 |
| Managed Agent | 沙箱隔离、工具调用拦截、凭证隔离 |
| RAG | 上传文件预扫描、知识库内容检测 |
| Memory | 记忆读写内容安全检测 |
| Store | MCP/Skill 供应链静态扫描、组件安全检测 |

资产统计口径（见 [Agent 资产](../../raw/application-user-guide/agent-governance/security-guide/section-assets/assets.md)）：

- Flow Agent：草稿态 + 发布态；同一 Agent 同时存在两态时**仅统计发布态**。
- Managed Agent：发布态 + 归档态。
- 未接入百炼纳管的外部 Agent 不会被识别为资产；当前版本不支持点击下钻查看 Agent 列表与节点详情。

## 关键参数与配额

### 评测集与评测任务

| 项 | 约束 |
| --- | --- |
| 评测集名称 / 描述 | ≤ 50 / ≤ 200 字符 |
| 本地上传文件 | .xls / .xlsx / .csv，单文件 ≤ 20 MB |
| 列数据类型 | String、Number、Boolean、Object、Array、轨迹、多模态 |
| 列名规则 | 仅字母、数字、下划线，且以字母或下划线开头 |
| 版本管理 | 版本 ID 从 V1 递增，最多保留 10 个版本，超出自动覆盖 |
| 单任务评估器数量 | 最多 10 个，建议 3–5 个组合使用 |
| 轨迹数据 | 合法 JSON 对象，`schema_version` 形如 `ATIF-v1.8` |
| 多模态存储 | 统一为 `Array<Object>`，元素含 `type` + 对应载荷字段 |

多模态校验：文本非空且 ≤ 10000 字符；图片 JPG/JPEG/PNG ≤ 20 MB；音频 MP3 ≤ 100 MB；视频 MP4/MOV ≤ 100 MB。数据结构与录入方式见 [添加多模态评测数据](../../raw/_short/agenteval-evaluation-set-multimodal-data-660c12b477900b3c.md)。

评估器分 LLM 与 Code 两类，轨迹类预置评估器包括动作循环检测、执行成功性与错误定位、检索有效性、工具调用成功率（Code），以及轨迹准确性、回答忠实度、观察信息增益、轨迹帮助性（LLM）。**变量与映射字段的数据类型必须一致**，轨迹变量须映射到轨迹列，多模态变量须映射到多模态列，否则无法保存配置。完整清单见 [评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md)。

### 告警配置

| 字段 | 约束 |
| --- | --- |
| 告警名称 | ≤ 50 字符 |
| 应用选择 | 最多 50 个应用 |
| 告警检查周期 | 默认 60 秒，非负整数 |
| 告警内容 | ≤ 200 字符，支持变量占位符 |
| 告警等级 | 普通 / 警告 / 错误 / 紧急，默认普通 |
| 模板名称 | ≤ 20 字符 |
| 模板参数 | 最多 10 个，条件关系 AND / OR |
| 统计周期 | 1 ~ 10080 分钟 |
| 通知时段 | 支持跨天区间（如 23:00–次日 01:00） |

预置模板覆盖 QPM 限流、应用调用错误次数/错误率、MCP 调用错误、知识库检索错误、记忆查询错误等指标，仅支持查看与复制，不可编辑删除。详见 [告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md)。

### 自进化触发设置

- 定时进化：每天或每周（按周需选星期）+ 运行时间。例如每天 08:00 分析前一天 00:00–24:00 的调用案例。
- 案例上限：控制单次任务分析量，如填 200 则从该时段随机抽取最多 200 条。
- 优化策略：提示词优化 / Skill 优化，至少开启一项；每项独立选择**自动生效**或**人工确认**。

配置流程见 [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md)。

## 使用方式

### 1. 开通与授权

**应用观测**首次使用需在页面右上角 **应用观测配置** 中依次完成：授权可观测链路 OpenTelemetry 服务角色 → 开通服务 → 初始化 LogStore。请使用主账号操作，子账号需主账号预先配置权限；开通通常分钟级生效。

**Security 默认防护**无需开通；**高级防护**需完成服务授权后开通，开通时默认启用前 6 项策略，**内容安全**需手动开启。

### 2. 观测与回流

在 Flow Agent 列表点击 **开启观测**，发起一次调用后进入详情页 Trace 列表，可按 Request ID / Trace ID / Span ID 搜索并按时间范围筛选（最长可选 30 天）。Managed Agent 走 **查看会话 → 查看详情** 路径。Trace 可批量回流为评测集数据（含多模态图片内容），也可通过 TraceID 直接导入轨迹字段，形成回归用例。

### 3. 评测流水线

创建评测集（空表或本地上传）→ 配置表结构 → **发布** → 创建评测任务并映射评估器变量 → 查看数据明细与指标统计。标签支持分类、布尔值、数字、文本四种类型，用于人工标注，可在任务创建后随时追加。

### 4. Prompt 优化

[应用优化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-optimization.md) 提供两条路径：

- **多版本对比**：一组基准组 + 最多两组对照组，输入同一问题对比回复差异，点击"采纳当前组的配置项"写回编辑区。
- **调试 & 反馈优化**：选择一条或多条代表性调试结果，填写具体的人工反馈（说明"哪里有问题""希望如何调整"），生成新 Prompt 后审查采纳。

### 5. CLI 与 API

Security 提供命令行查询能力（需先安装 CLI 并配置 API Key，确保 API Key、`BAILIAN_WORKSPACE_ID` 与 Endpoint 指向同一目标）：

```bash
bl agents security overview              # 最近 24 小时防护统计与资产分布
bl agents security alerts --risk-level high   # 高风险告警与日志详情
```

命令语义与注意事项见 [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md)。查询类命令不会开通防护，也不会触发新的代码扫描；结果为空不代表资产已通过安全认证。

API 路径前缀 `/api/v1/agentstudio/security`，共 7 个接口：

| 接口 | 路径 | 方法 | 分页 |
| --- | --- | --- | --- |
| 防护总览 | /overview | GET | 否 |
| Agent 资产 | /asset_summary | GET | 否 |
| 安全策略 | /policies | GET | 否 |
| 告警列表 | /agent_logs | GET | 游标 |
| 告警详情 | /agent_logs/{alert_id} | GET | 否 |
| 导出告警 | /export_agent_logs | POST | 否 |
| 导出状态 | /export_status | GET | 否 |

统一响应结构为 `{"success": true, "data": {...}}`；失败返回 `errorCode` / `errorMsg`。单项数据不可用时不报错，对应字段返回 `null` 或 `available: false`。详见 [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md)。

## 限制与注意事项

**作用域差异（易踩坑）**

> **注意**：Security 的安全策略配置对**账号下全部 Agent 全局生效，不区分业务空间**，风险与审计页面同样不区分业务空间；而防护总览、Agent 资产、Evolution 各项能力均按**业务空间**统计。修改高级防护策略前务必评估跨业务空间影响。

**能力边界**

> **注意**：高级防护当前**仅支持策略配置与风险监测，暂不支持自动阻断或拦截风险**；风险与审计页面也仅提供查看、分析与证据导出，不支持自动处置。真正的实时拦截来自默认防护（内容安全 I/O 拦截、Skill 静态扫描、上传文件预扫描），不要将两者混为一谈。参见 [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md) 与 [风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md)。

**不可逆或受限操作**

- 草稿状态的评测集不能用于评测，必须先发布；已有数据后列的数据类型与必填设置不可修改。
- 评测任务创建后配置（应用、评测集）不可修改，只能追加人工标签；换配置需新建任务。
- 场景体验的应用与优化策略由模板指定，不支持替换；需用自有应用请走"自定义创建"。
- 应用优化中的"采纳"仅更新编辑区 Prompt，**不会自动发布应用**；自进化快速体验中的采纳仅更新体验版本，正式统计以"进化记录"为准。
- 关闭观测后停止同步，重新开启仅同步新增数据（Managed Agent 历史数据保留）。

**计费与额度**

- 评测任务调用大模型产生的 Token 费用正常计费；自进化在验证问题案例与执行回归测试时会按需创建数据集、评估器和评测任务，调用 Agent API 会产生额外模型费用。
- 自进化限时免费期间，每客户每日可分析的进化案例数有上限，**全部项目与业务空间共享额度**，达上限后新的分析受限，具体额度以控制台显示为准。
- Security 高级防护处于限时免费阶段，后续计费规则以官方计费说明为准。

> **注意**：文档中"限时免费"表述同时出现在自进化与 Security 高级防护两处，且均未给出截止时间与确切额度。上线前请以控制台实时显示和最新计费文档为准，不要按免费假设做容量规划。

**其他**

- 若已完成自建内容安全审批，防护总览中的内容安全项会显示为"关闭"。
- 风险与审计仅在开通安全策略防护后才有数据；风险累计数统计范围为当前日期往前一年。
- 防护总览页面数据约每 2 分钟刷新一次；Flow Agent 观测数据同步为分钟级，不适合做秒级实时排障。

## 来源文档

- [Evolution](../../raw/application-user-guide/agent-governance/agenteval.md)
- [开始使用](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using.md)
- [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md)
- [快速开始](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-quick-start.md)
- [自进化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution.md)
- [场景体验](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-scenarios.md)
- [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability.md)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md)
- [应用评测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation.md)
- [告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md)
- [创建与管理](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md)
- [评测集](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-set-index.md)
- [添加轨迹评测数据](../../raw/_short/agenteval-evaluation-set-trajectory-data-7bbfb9904b121823.md)
- [添加多模态评测数据](../../raw/_short/agenteval-evaluation-set-multimodal-data-660c12b477900b3c.md)
- [评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md)
- [应用优化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-optimization.md)
- [评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags/agenteval-tag-management.md)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags.md)
- [Security](../../raw/application-user-guide/agent-governance/security-guide.md)
- [开始使用](../../raw/application-user-guide/agent-governance/security-guide/section-gs.md)
- [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md)
- [概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md)
- [资产盘点](../../raw/application-user-guide/agent-governance/security-guide/section-assets.md)
- [防护总览](../../raw/application-user-guide/agent-governance/security-guide/section-assets/overview.md)
- [Agent 资产](../../raw/application-user-guide/agent-governance/security-guide/section-assets/assets.md)
- [高级防护](../../raw/application-user-guide/agent-governance/security-guide/section-adv.md)
- [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md)
- [风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md)
- [参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref.md)
- [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md)


