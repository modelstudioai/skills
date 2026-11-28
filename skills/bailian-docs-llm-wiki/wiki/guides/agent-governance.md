# agent governance

agent governance 是百炼平台面向 AI Agent 全生命周期提供的治理能力集合，涵盖可观测性、可评测性与可优化性三大核心维度。它通过统一的 OpenTelemetry 标准接入，支持对 Agent 1.0/2.0、工作流应用的执行链路、输出质量与 Prompt 效果进行结构化分析与持续改进，不依赖特定框架或运行时。

## 支持的模型/功能

- **支持的应用类型**：Agent 1.0、Agent 2.0 和工作流应用；**不支持**通过 Assistant API 创建的智能体（见 [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md)）。
- **核心功能模块**：
  - **观测（Observability）**：全链路 Trace 可视化（Prompt 解析、模型调用、工具执行、记忆读写）、分钟级监控统计（QPM、[Token](../concepts/token.md)、延时）、限流指标与告警管理。
  - **评测（Evaluation）**：支持文本、轨迹、多模态三类评测对象；提供预置 LLM/Code 评估器（如轨迹准确性、图片美学质量、信息抽取准确性），并支持自定义评估器；评测集支持 `String`、`轨迹`、`多模态` 等 7 种数据类型（见 [评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md)）。
  - **优化（Optimization）**：基于调试结果、评测集或线上 Trace 数据驱动 Prompt 迭代，支持多版本对比、人工反馈注入与一键采纳。
- **安全治理（Security）**：提供默认防护（内容安全 I/O、RAG 文件预扫描、凭证隔离等）与高级防护（提示词攻击检测、敏感数据外泄检测等），覆盖 Flow Agent、Managed Agent、RAG、Memory、Store 全模块（见 [防护总览](../../raw/application-user-guide/agent-governance/security-guide/section-assets/overview.md)）。

> **注意**：文档中“应用观测目前暂无 API”（[应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md)）与 Security 模块明确提供 7 个 RESTful API（[API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md)）存在能力边界差异，前者指观测数据上报无开放 API，后者指安全状态查询有完整 API 支持，二者不矛盾。

## 关键参数

- **观测配置**：需授权 OpenTelemetry 服务角色、开通服务、初始化 LogStore；Trace 数据同步延迟为分钟级。
- **评测集字段映射**：评估器变量必须与评测集列或应用输出字段**类型严格一致**（如轨迹变量 → 轨迹类型列，多模态变量 → 多模态类型列），否则无法保存配置（见 [评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md)）。
- **告警规则**：持续时间（分钟）、检查周期（秒，默认 60）、阈值比较符号（`>`, `>=`, `<`, `<=`, `==`, `!=`）、统计周期（1–10080 分钟）。
- **安全策略**：高级防护策略全局生效（账号级），不区分业务空间；内容安全策略需手动开启，其余 6 项默认开通（见 [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md)）。

## 使用方式

1. **观测接入**：  
   - 主账号进入 [应用观测配置](https://bailian.console.aliyun.com/loop/app-observe) 完成权限授权与 LogStore 初始化；  
   - 在应用列表点击“开启观测”，输入测试问题生成 Trace，于 Trace 列表验证数据上报；  
   - 可将 Trace 直接导入评测集（支持追加/覆盖、字段映射），用于构建真实场景评测样本。

2. **评测执行**：  
   - 创建评测集（空集或文件上传），按场景选择表结构（如“轨迹”场景自动生成 `input`/`reference_output`/`trajectory` 列）；  
   - **必须发布评测集后才能使用**（草稿不可用于评测任务）；  
   - 创建评测任务时，选择已发布评测集版本、目标应用，并为每个评估器变量完成字段映射（支持映射至评测集列或应用输出）；  
   - 任务支持最多 10 个评估器组合，推荐 LLM + Code 混合评估（如相关性 + 格式校验）。

3. **Prompt 优化**：  
   - 支持三种路径：① 多版本对比调试（基准组 vs 对照组）；② 基于单条/多条调试结果 + 人工反馈生成优化版；③ 基于已发布评测集或评测任务结果直接优化；  
   - 优化结果仅更新当前编辑中的 Prompt，**不会自动发布应用**，需人工确认后另行发布。

4. **安全防护**：  
   - 默认防护自动生效（无需开通），覆盖所有已使用模块（如启用 RAG 即触发知识库内容安全）；  
   - 高级防护需完成服务授权，策略配置后全局生效；  
   - CLI 命令 `bl agents security overview` 和 `bl agents security alerts` 可快速查询防护统计与高风险告警。

## 限制和注意事项

- **观测限制**：不支持 Assistant API 创建的智能体；Trace 数据最长保留 30 天；导出格式仅支持 JSONL 或 EXCEL。
- **评测限制**：单条轨迹数据 ≤ 1 MB；多模态字段中，图片（JPG/JPEG/PNG，≤20 MB）、音频（MP3，≤100 MB）、视频（MP4/MOV，≤100 MB）；评测集最多保存 10 个版本，超出后自动覆盖旧版本（见 [创建与管理](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md)）。
- **优化限制**：采纳优化结果仅作用于当前编辑态 Prompt，不触发自动发布；调试对话中若未暴露典型问题（如回答遗漏、语气失当），优化效果可能受限。
- **安全限制**：高级防护当前**不支持自动阻断风险**，仅提供监测与告警；风险与审计页面展示全账号数据，**不区分业务空间**（见 [风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md)）；CLI 查询结果为空不表示资产绝对安全，需结合统计范围与日志综合判断（见 [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md)）。

## 来源文档

- [Evolution](../../raw/application-user-guide/agent-governance/agenteval.md)
- [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md)
- [开始使用](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using.md)
- [快速开始](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-quick-start.md)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability.md)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md)
- [应用评测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation.md)
- [告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md)
- [评测集](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-set-index.md)
- [创建与管理](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md)
- [添加多模态评测数据](../../raw/_short/agenteval-evaluation-set-multimodal-data-660c12b477900b3c.md)
- [评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md)
- [添加轨迹评测数据](../../raw/_short/agenteval-evaluation-set-trajectory-data-7bbfb9904b121823.md)
- [评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md)
- [应用优化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-optimization.md)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags.md)
- [Security](../../raw/application-user-guide/agent-governance/security-guide.md)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags/agenteval-tag-management.md)
- [开始使用](../../raw/application-user-guide/agent-governance/security-guide/section-gs.md)
- [概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md)
- [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md)
- [资产盘点](../../raw/application-user-guide/agent-governance/security-guide/section-assets.md)
- [防护总览](../../raw/application-user-guide/agent-governance/security-guide/section-assets/overview.md)
- [Agent 资产](../../raw/application-user-guide/agent-governance/security-guide/section-assets/assets.md)
- [高级防护](../../raw/application-user-guide/agent-governance/security-guide/section-adv.md)
- [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md)
- [风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md)
- [参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref.md)
- [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md)


