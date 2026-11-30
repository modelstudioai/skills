# agent development

百炼平台提供多种 Agent 开发范式，支持从低代码编排到高自由度沙箱运行的全链路开发需求。开发者可根据业务复杂度、可控性要求和运维能力，选择 Managed Agent、Flow Agent 或 Sandbox 模式。所有模式均基于百炼统一的模型服务与工具调用基础设施。

## 支持的模型/功能

- **Managed Agent**：面向生产级部署，内置标准化工具链（如搜索、数据库、API 调用）、自动错误恢复与可观测性埋点，适合需长期稳定运行的业务 Agent；详情见 [Agent 开发运行](../../raw/application-user-guide/agent-development.md)。  
- **Flow Agent**：基于可视化流程图的 LLM 应用编排，支持条件分支、循环、多模型路由及自定义函数节点，适用于快速验证逻辑与中等复杂度场景；其能力边界与节点规范详见 [Agent 开发运行](../../raw/application-user-guide/agent-development.md)。  
- **Sandbox**：提供 Python 运行时沙箱，允许直接编写 `main()` 函数并调用百炼 SDK（如 `bailian.invoke()`、`bailian.tool_call()`），适合算法密集型或需深度集成第三方库的场景；参考 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 中的沙箱说明。

## 关键参数

- `model_id`：必需，指定底层推理模型（如 `qwen-max`, `qwen-plus`）；注意 Flow Agent 的每个节点可独立配置 model_id，而 Managed Agent 仅在初始化时全局指定。  
- `tools`：仅 Flow Agent 和 Sandbox 支持显式声明工具列表（JSON Schema 格式）；Managed Agent 的工具由平台预置且不可增删。  
- `timeout_ms`：默认 30000（30 秒），Sandbox 模式下最大支持 120000（2 分钟），Flow Agent 和 Managed Agent 均不支持运行时超时覆盖。  
- `enable_tracing`：布尔值，启用后返回完整执行轨迹（含 token 统计、工具调用日志），各模式均支持，但 Managed Agent 的 trace 结构与 Flow Agent 存在字段差异。

## 使用方式

1. **创建入口**：通过控制台「应用开发」→「新建 Agent」选择模式（Managed / Flow / Sandbox）；  
2. **配置与调试**：  
   - Managed Agent：填写描述、上传知识库、勾选启用工具，点击「调试」实时查看多轮对话效果；  
   - Flow Agent：拖拽节点构建流程图，双击节点编辑 prompt 或参数，使用「模拟输入」测试分支逻辑；  
   - Sandbox：在代码编辑区编写 Python 逻辑，依赖需通过 `requirements.txt` 声明（仅支持 PyPI 公共包）；  
3. **发布与调用**：生成 API Key 后，通过 HTTP POST `/v1/agents/{agent_id}/invoke` 调用，请求体需包含 `input` 字段（字符串或对象）。

## 限制和注意事项

- Sandbox 模式禁止访问外网（包括 `requests.get("https://...")`）、禁止 fork 进程或执行系统命令，违反将触发沙箱终止；  
- Flow Agent 的循环节点最多嵌套 5 层，单次执行总节点数上限为 100；  
- > **注意**：原始文档中提及的「应用广场」为只读模板库，**不可直接修改或部署为自有 Agent**，实际开发必须基于上述三种模式新建实例——该点在 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 中未明确强调，易引发误操作。  
- Managed Agent 当前不支持动态加载外部知识库更新（需重新发布版本），而 Flow Agent 可通过「知识检索」节点实时接入最新向量库。

## 来源文档

- [Agent 开发运行](../../raw/application-user-guide/agent-development.md)


