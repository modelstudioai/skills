# agent legacy

`agent legacy` 指百炼平台早期推出的 Flow Agent（旧版）智能体能力体系，基于固定 Prompt 工程范式构建，不依赖运行时规划（reasoning loop）或工具调用编排，适用于轻量、确定性高的单步任务。其核心能力围绕 Prompt 的静态优化与管理展开，目前已逐步被新一代 Agent 2.0 架构替代，但仍支持存量应用维护与迁移过渡。该能力在 [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md) 中定义为“智能体应用（Agent 1.0）”的实现载体。

## 支持的模型与功能

- **支持模型**：仅限百炼平台已接入的 LLM 推理模型，其中 Prompt 反馈优化环节**明确推荐使用千问-Max**（见[基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md)），其他模型未经过充分验证，效果不可控。
- **核心功能**：
  - 单步 Prompt 执行（无工具调用、无多跳推理）
  - Prompt 模板管理（含自定义、版本控制、复用）
  - Prompt 反馈优化（基于样例数据 + 评测数据的自动化 Prompt 迭代）

> **注意**：文档 1 中将 Flow Agent（旧版）归类为“智能体应用（Agent 1.0）”，但未说明其与当前主流 Agent 能力（如 function calling、plan-and-execute）的差异；而文档 2 明确指出该机制**不涉及运行时决策或工具调度**，仅通过静态 Prompt 注入和批量评测实现效果提升。二者逻辑一致，但文档 1 缺乏关键限制说明，应以文档 2 的技术描述为准。

## 关键参数

在 Prompt 反馈优化任务中，以下参数直接影响优化质量与可用性：

| 参数 | 必填 | 说明 |
|------|------|------|
| `推理模型` | 是 | 用于生成候选 Prompt 的评测结果，**必须选择千问-Max**（[基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md) 明确推荐）；其他模型可能导致评估失真。 |
| `初始 Prompt` | 是 | 最多 6000 字符，仅需描述任务目标（如分类意图、输出格式约束），**不应包含样例数据**（由系统自动注入）。 |
| `样例数据` | 否（但强烈建议） | 上传 `.xlsx/.xls`（≤20 MB，≤100 条），用于构造 in-context learning 示例；**建议 5–10 条，覆盖全部类别**。 |
| `评测数据` | 是 | 同格式，用于自动筛选最优 Prompt；**建议 ≥20 条，越多越准**（见[基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md)说明）。 |

## 使用方式

1. 进入控制台 → **工具 > 提示词管理**（[提示词管理](https://bailian.console.aliyun.com/flow-agent/prompt-manage)）；
2. 切换至 **反馈优化** 分类，点击 **新增优化包**；
3. 填写表单（按上述关键参数要求配置）；
4. 点击 **开始优化**，等待异步任务完成（耗时取决于评测数据量与模型负载）；
5. 优化完成后，可：
   - 将生成 Prompt **保存为 Prompt 模板**（供后续手动调用）；
   - 或直接 **创建智能体应用**（即部署为可调用 API 的 Flow Agent 应用）。

该流程完整记录于 [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md) 的“操作步骤”章节。

## 限制和注意事项

- **无动态能力**：不支持工具调用、多步规划、记忆管理或状态跟踪；所有逻辑必须编码在 Prompt 中。
- **数据强依赖**：优化效果高度依赖样例与评测数据的质量和覆盖度；若评测数据分布偏斜，优化后的 Prompt 在真实流量中可能泛化失败。
- **模型锁定风险**：推理模型一旦选定（如千问-Max），优化产出的 Prompt 通常无法直接迁移到其他模型（如 Qwen-Plus 或第三方模型），因上下文长度、tokenization 和行为模式存在差异。
- **容量限制**：单次上传样例/评测数据上限为 100 条，文件大小 ≤20 MB；超出需分批处理。
- **弃用提示**：该能力属于 `agent legacy` 范畴，新项目应优先选用 Agent 2.0（支持 function calling、reAct 等标准协议），详见 [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md) 中关联的升级指引。

## 来源文档

- [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md)
- [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md)


