# agent legacy

`agent legacy` 是百炼平台早期提供的基于流程编排的智能体框架，用于构建具备多步推理、工具调用和状态管理能力的自动化任务执行体。它采用显式 YAML 流程定义，不依赖 LLM 自主规划，适用于确定性较强、步骤可控的业务场景。该框架目前已进入维护阶段，新项目推荐使用 `agent v2`，但存量应用仍可稳定运行。

## 支持的模型与功能

- **支持模型**：仅限百炼平台已上线的 `qwen-max`、`qwen-plus` 和 `qwen-turbo`（v1.0–v1.3 版本），不支持自定义模型或外部模型接入。  
- **核心功能**：  
  - 多节点顺序/条件分支执行（`node.type: action`, `if`, `loop`）  
  - 内置工具调用（如 `web_search`, `knowledge_retrieval`, `function_call`）  
  - 上下文变量传递与 JSONPath 提取（`$.input.query`）  
  - 同步阻塞式执行，无异步回调机制  

> **注意**：文档 [Flow Agent（旧版）](agent-legacy/legacy-flow-agent.md) 中提及支持 `qwen-vl`，但该能力在 [历史文档](../../raw/application-user-guide/agent-legacy.md) 的实际运行时验证中未启用，属过时描述，请勿依赖。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `flow` | string | 是 | YAML 格式的流程定义内容（非文件路径），最大 200 KB |
| `input` | object | 是 | 初始输入对象，字段将注入流程根上下文 |
| `timeout` | integer | 否 | 全局超时（秒），默认 60，上限 300 |
| `enable_tracing` | boolean | 否 | 是否开启执行链路追踪，默认 `false`；开启后可在控制台查看各节点耗时与输出 |

调用时需通过 `/v1/agents/legacy/run` 接口提交，详见 [历史文档](../../raw/application-user-guide/agent-legacy.md)。

## 使用方式

1. 编写符合规范的 YAML 流程文件（参考 [Flow Agent（旧版）](agent-legacy/legacy-flow-agent.md) 中的语法示例）；  
2. 将 YAML 内容 Base64 编码或直接作为字符串传入 `flow` 字段；  
3. 构造 JSON 请求体，确保 `input` 结构与流程中 `$.input.*` 引用一致；  
4. 发起 POST 请求，响应体含 `status`、`output` 及 `trace_id`（当 `enable_tracing=true` 时）。

## 限制和注意事项

- 单次执行最大节点数：50；循环嵌套深度上限：3；  
- 不支持流式响应（`stream: true` 被忽略），所有输出为完整 JSON 返回；  
- 工具调用失败默认中断流程（无重试策略），需在 YAML 中显式配置 `on_error` 分支；  
- 所有变量在节点间浅拷贝，避免在 `action` 中原地修改嵌套对象导致后续节点行为异常；  
- 日志仅保留最近 7 天，且不包含原始 `flow` 内容（出于安全考虑），调试建议本地复现 —— 此行为在 [历史文档](../../raw/application-user-guide/agent-legacy.md) 中有明确说明。

## 来源文档

- [历史文档](../../raw/application-user-guide/agent-legacy.md)


