# agent governance

百炼平台的 Agent 治理由 **Evolution**（全生命周期管理与智能分析）和 **Security**（内生安全防护）两大模块组成，覆盖 Agent 从开发、观测、评测、优化到线上运维与安全审计的完整链路。两者均通过控制台操作，Security 另提供 API 与 CLI；Evolution 基于 OpenTelemetry GenAI 开放标准接入链路数据。总入口见 [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md)。

## 支持的对象与功能范围

### Evolution

| 能力 | 说明 |
| --- | --- |
| 自进化 | 分析调用记录与业务反馈，定位反复出现的问题，生成并验证 Prompt / Skill 改进方案 |
| 应用观测 | 全链路 Trace（Prompt 解析、模型调用、工具执行、记忆读写），耗时 / Token / 异常统计，监控与限流指标，告警 |
| 应用评测 | 评测集 + 评估器自动评分，支持文本、轨迹（Trajectory）、多模态评测，人工标签标注 |
| 应用优化 | 多版本 Prompt 对比调试，基于调试结果、人工反馈、评测数据生成优化 Prompt |

观测对象分两个页签（详见 [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md)）：

- **Flow Agent**：智能体应用（Agent 1.0 / Agent 2.0）和工作流应用，需已发布；提供 Trace 列表、监控统计、限流统计。
- **Managed Agent**：观测对象是 Agent 本身，展示 Agent 总量、会话数、Token 总量、工具调用次数、RunTime 时长；Trace 列表仅展示调用链，无监控 / 限流统计。

> **注意**：Flow Agent 页签暂不支持通过 Assistant API 创建的智能体应用；应用观测目前暂无 API。

### Security

按"量（资产盘点）→ 挡（拦截防护）→ 记（审计留痕）"组织，防护范围：

| 对象 | 防护内容 |
| --- | --- |
| Flow Agent | 输入输出内容安全检测 |
| Managed Agent | 沙箱隔离、工具调用拦截、凭证隔离 |
| RAG | 上传文件预扫描、知识库内容检测 |
| Memory | 记忆读写内容安全检测 |
| Store | MCP / Skill 供应链静态扫描 |

- **默认防护**：使用百炼 Agent Studio 即自动获得，随 Agent 使用对应模块自动生效，无需开通。
- **高级防护**：7 项策略（提示词攻击、敏感数据外泄、工具调用安全、RAG 数据投毒、知识库与记忆窃取、身份与安全凭证、内容安全），需服务授权后开通，当前限时免费。开通时默认启用前 6 项，**内容安全需手动开启**。

> **注意**：高级防护当前主要支持策略配置与风险监测，**暂不支持自动阻断或拦截风险**；风险与审计页面也仅提供查看、分析和证据导出，不支持自动处置。实时拦截由默认防护承担，勿混淆两者的能力边界。

## 关键参数与限制

### 观测与告警

- 首次使用需在**应用观测配置**中完成：授权 OpenTelemetry 服务角色 → 开通服务 → 初始化 LogStore。须主账号操作（子账号需主账号授权），分钟级生效。
- Flow Agent 数据同步频率为分钟级；Trace 最长可查 30 天，支持按 Request ID / Trace ID / Span ID 搜索。
- Managed Agent 开启观测后仅统计新创建的会话；关闭后历史数据保留。
- 告警规则（[告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md)）：单规则最多关联 50 个应用；检查周期默认 60 秒；告警模板最多 10 个参数，支持 AND / OR 组合，统计周期 1~10080 分钟；预置模板覆盖 QPM 限流、应用 / MCP / 知识库 / 记忆的错误次数与错误率。

### 评测

- 评测集：本地上传支持 .xls / .xlsx / .csv，单文件 ≤ 20 MB；最多保存 10 个版本，超出自动覆盖；**草稿状态不可用于评测任务，须先发布**。已有数据后列的数据类型与必填设置不可修改。
- 轨迹数据为 JSON（schema `ATIF-v1.8`），核心字段 `steps`、`extra`、`final_metrics`；input / reference_output 单条最多 10000 字符。
- 多模态数据统一存储为 `Array<Object>`，元素以 `type` 声明（text / image_url / audio_url / video_url）。校验限制：图片 JPG/JPEG/PNG ≤ 20 MB，音频 MP3 ≤ 100 MB，视频 MP4/MOV ≤ 100 MB，本期仅支持本地文件上传。
- 评估器分 LLM 与 Code 两类，覆盖文本、Agent、轨迹、多模态；每个评测任务最多 10 个评估器（建议 3-5 个多维度组合）。变量映射的数据类型必须与评测集列一致（轨迹对轨迹、多模态对多模态），否则无法保存。**评测任务发起后不可修改配置**。
- 标签支持分类（≤ 20 选项）、布尔、数字（Double）、文本四种类型，用于人工标注。

### 自进化

- 一个智能体只能关联一个进化项目；关联的应用须已发布，关联即授权分析其调用数据并默认开启观测。
- 优化策略至少开启一项（提示词优化 / Skill 优化），每项可选**自动生效**或**人工确认**。
- 定时进化按天或周触发，可设案例上限（如 200 条随机抽样）。场景体验的应用与策略由模板指定，不支持替换。

> **注意**：自进化在限时免费期间，每客户每日可分析的进化案例数有上限，全部项目和业务空间共享额度，具体以控制台为准。验证与回归测试会调用 Agent API，产生额外模型费用；评测任务调用大模型的 Token 费用正常计费。

### Security 作用域

- **安全策略配置对账号下全部 Agent 全局生效，不区分业务空间**；风险与审计页面同样展示账号级数据。而防护总览、Agent 资产按业务空间统计——修改策略前须评估跨空间影响。
- 资产统计规则：Flow Agent 统计草稿态 + 发布态（同时存在时仅计发布态）；Managed Agent 统计发布态 + 归档态。未纳管的外部 Agent 不会被识别为资产。
- 风险等级分高 / 中 / 低，风险累计数追溯一年；只有开通安全策略防护后，风险与审计模块才有数据。

## 使用方式

### 控制台

登录[百炼控制台 Evolution](https://bailian.console.aliyun.com/loop/quick-start)，各能力可独立使用，无固定顺序（参考 [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md)）：

1. **观测**：应用观测页找到目标应用 / Agent → 开启观测 → 发送测试请求 → 在 Trace 列表核对节点与事件。线上 Trace 可批量回流为评测集数据（含多模态字段映射）。
2. **评测**：创建并发布评测集 → 创建 / 选用评估器（先确认评估器必选参数再规划评测集字段）→ 创建评测任务并配置参数映射 → 查看数据明细与指标统计，可结合标签人工标注。
3. **优化**：选择应用 → 对比模式（1 基准组 + 最多 2 对照组）调试，或选择调试结果 + 人工反馈生成优化 Prompt → 采纳最优版本。采纳仅更新编辑区 Prompt，**不会自动发布应用**。
4. **自进化**：从场景体验（通用助手、客服、风控、内容创作、BI、路由决策）快速开始，或自定义创建进化项目关联自有应用，按周期查看进化报告并决定采纳。

Security 入口在控制台导航栏 **Security**：默认防护下查看防护总览与 Agent 资产；高级防护下配置安全策略、查看风险与审计。

### API 与 CLI（仅 Security）

API 路径前缀 `/api/v1/agentstudio/security`，共 7 个接口（[API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md)）：

| 接口 | 路径 | 方法 |
| --- | --- | --- |
| 防护总览 | `/overview` | GET |
| Agent 资产 | `/asset_summary` | GET |
| 安全策略 | `/policies` | GET |
| 告警列表（游标分页） | `/agent_logs` | GET |
| 告警详情 | `/agent_logs/{alert_id}` | GET |
| 导出告警 | `/export_agent_logs` | POST |
| 导出状态 | `/export_status` | GET |

响应统一为 `{"success": true, "data": {...}}`；单项数据不可用时对应字段返回 `null` 或 `available: false`，不影响整体响应。

CLI 需先安装并配置 API Key，通过 `BAILIAN_WORKSPACE_ID` 指定业务空间：

```bash
bl agents security overview              # 最近 24 小时防护统计与资产分布
bl agents security alerts --risk-level high   # 高风险告警
```

> **注意**：CLI 查询不会开通或配置防护，也不发起新的扫描；结果为空不代表资产已通过安全认证，应结合统计范围与告警日志判断。

## 注意事项汇总

- Evolution 观测依赖 OpenTelemetry 服务开通与 LogStore 初始化，务必用主账号完成首次配置。
- 评测集字段应在创建前按目标评估器的必选参数规划（如"问答相关性"需要 `query` 与 `response`），避免后期因数据类型锁定无法调整。
- 自进化的"快速体验"采纳仅更新体验版本，正式定时任务的统计以**进化记录**为准。
- Security 高级防护处于限时免费阶段，后续计费规则以官方计费说明为准；默认防护中的内容安全在完成自建审批后会显示为"关闭"。

## 来源文档

- [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-governance)
- [Evolution](../../raw/application-user-guide/agent-governance/agenteval.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval)
- [开始使用](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-start-using)
- [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-introduction)
- [快速开始](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-quick-start)
- [场景体验](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-scenarios.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution-scenarios)
- [自进化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution)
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
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tags)
- [应用优化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-optimization)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags/agenteval-tag-management.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tag-management)
- [Security](../../raw/application-user-guide/agent-governance/security-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/security-guide)
- [概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/security/introduction)
- [开始使用](../../raw/application-user-guide/agent-governance/security-guide/section-gs.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-gs)
- [防护总览](../../raw/application-user-guide/agent-governance/security-guide/section-assets/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security/overview)
- [资产盘点](../../raw/application-user-guide/agent-governance/security-guide/section-assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-assets)
- [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/security/cli)
- [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md) · [官网](https://help.aliyun.com/zh/model-studio/security/policy)
- [高级防护](../../raw/application-user-guide/agent-governance/security-guide/section-adv.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-adv)
- [Agent 资产](../../raw/application-user-guide/agent-governance/security-guide/section-assets/assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/assets)
- [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md) · [官网](https://help.aliyun.com/zh/model-studio/security/api)
- [参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-ref)
- [风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md) · [官网](https://help.aliyun.com/zh/model-studio/security/audit)


