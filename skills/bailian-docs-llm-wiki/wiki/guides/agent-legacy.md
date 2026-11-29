# agent legacy

`agent legacy` 是百炼平台早期提供的基于流程图（Flow）的 Agent 构建能力，用于编排预定义节点（如 LLM、工具调用、条件分支等）实现任务自动化。该能力已逐步被 `Agent Studio` 和 `Function Calling Agent` 取代，但部分存量应用仍在使用。当前仅维持基础运行与有限维护，**不推荐新项目接入**。

## 支持的模型与功能

- 仅支持 `qwen-max`、`qwen-plus` 和 `qwen-turbo` 三款 Qwen 系列模型（[历史文档](../../raw/application-user-guide/agent-legacy.md) 明确列出此限制）；
- 支持节点类型包括：LLM 调用、HTTP 请求、Python 脚本、条件判断、变量赋值、结束节点；
- **不支持**[函数调用](../concepts/function-calling.md)（Function Calling）、多轮对话状态持久化、异步长任务、自定义插件注册等现代 Agent 特性。

## 关键参数

- `flow_id`: 必填，对应控制台中创建的 Flow Agent 的唯一标识（见 [Flow Agent（旧版）](../../raw/agent-legacy/legacy-flow-agent.md)）；
- `inputs`: 字典结构，键需与 Flow 中定义的输入变量名严格一致；
- `stream`: 布尔值，仅对 LLM 类型节点生效，启用后返回 SSE 流式响应（[历史文档](../../raw/application-user-guide/agent-legacy.md) 注明其行为与新版流式不兼容）；
- `timeout`: 最大执行时长（秒），默认 30s，超时将中断整个 Flow 执行。

## 使用方式

通过 `/v1/agents/legacy/run` 接口发起同步调用（POST）：

```bash
curl -X POST https://dashscope.aliyuncs.com/api/v1/agents/legacy/run \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
        "flow_id": "fl-xxx",
        "inputs": {"query": "今天天气如何？"},
        "stream": false
      }'
```

> **注意**：该接口**不支持**在 `X-DashScope-Oss-Resource` 头中传入 OSS 文件引用，与当前主流 Agent 接口行为不一致；若需文件处理，请先通过 `/v1/files` 上传并手动注入 URL 到 `inputs`（参见 [Flow Agent（旧版）](../../raw/agent-legacy/legacy-flow-agent.md) 中的输入约束说明）。

## 限制和注意事项

- 单次执行最大耗时 60 秒（硬限制），无法延长；
- Flow 内部最多嵌套 5 层子 Flow，超出将报错 `FLOW_NESTING_DEPTH_EXCEEDED`；
- 不支持跨账号共享 Flow，`flow_id` 仅在创建者所属项目内有效；
- 日志仅保留最近 7 天，且不提供节点级耗时分析；
- > **注意**：原始文档中提及“支持 `qwen-14b-chat`”，但该模型已在 v2024.06 版本后从 `agent legacy` 运行时环境移除，实际调用将返回 `MODEL_NOT_FOUND` 错误——请以控制台实际可选模型列表为准（[历史文档](../../raw/application-user-guide/agent-legacy.md) 中该描述已过时）。

## 来源文档

- [历史文档](../../raw/application-user-guide/agent-legacy.md)


