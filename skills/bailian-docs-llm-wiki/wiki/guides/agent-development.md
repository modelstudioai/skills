# agent development

百炼平台提供多种 Agent 开发范式，支持从低代码编排到高自由度沙箱执行的全栈能力。开发者可根据业务复杂度、可控性要求和运维成本选择合适模式。所有 Agent 类型均统一接入百炼 SDK 和 API 接口，便于集成与管理。

## 支持的模型/功能

- **Managed Agent**：基于预置模板和配置化界面快速构建任务型 Agent（如客服问答、知识库检索），无需编写逻辑代码；详见 [Agent 开发运行](../../raw/application-user-guide/agent-development.md)。  
- **Flow Agent**：通过可视化流程图编排 LLM 调用、条件分支、工具调用等节点，支持自定义 Prompt 和上下文管理；其能力边界在 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 中有概览说明。  
- **Harness Agent**：提供隔离 Python 沙箱环境，允许直接编写任意逻辑（含第三方库、本地文件 I/O、HTTP 请求等），适用于需要强控制力或复杂状态管理的场景；该模式详细约束见 [Agent 开发运行](../../raw/application-user-guide/agent-development.md)。

## 关键参数

- `agent_type`：必填，取值为 `"managed"` / `"flow"` / `"harness"`，决定运行时行为和资源调度策略。  
- `timeout_ms`：默认 30000（30 秒），仅 Flow 和 Harness Agent 支持显式设置；Managed Agent 固定为 15 秒且不可覆盖。  
- `enable_tracing`：布尔值，启用后返回完整执行链路日志（含各节点输入/输出、耗时、错误堆栈），对调试 Flow Agent 尤为关键。

## 使用方式

1. 创建 Agent：通过控制台或 OpenAPI `POST /v1/agents` 提交配置（JSON Schema 见 [Agent 开发运行](../../raw/application-user-guide/agent-development.md)）；  
2. 调用 Agent：使用 `POST /v1/agents/{agent_id}/invoke`，请求体需包含 `input` 字段（字符串或结构化对象，依 Agent 类型而定）；  
3. 监控与调试：通过 `GET /v1/agents/{agent_id}/executions` 查询历史调用记录，结合 `enable_tracing=true` 获取细粒度 trace。

## 限制和注意事项

- Managed Agent 不支持自定义工具函数或外部 HTTP 调用；若需此类能力，必须切换至 Flow 或 Harness 模式。  
- Harness Agent 的沙箱默认禁用 `os.system`、`subprocess.Popen` 及网络访问（除白名单域名外），具体限制请参考 [Agent 开发运行](../../raw/application-user-guide/agent-development.md)。  
- > **注意**：文档中提及的“应用广场”（Application Gallery）当前仅提供托管模板示例，不支持直接 Fork 或导出为可编辑 Flow Agent —— 此行为与早期文档描述存在偏差，实际以控制台最新 UI 为准。  
- 所有 Agent 的输入 `input` 字段最大长度为 1MB，超限将返回 `400 Bad Request`；Harness Agent 的沙箱内存上限为 2GB，超出触发 OOM kill。

## 来源文档

- [Agent 开发运行](../../raw/application-user-guide/agent-development.md)


