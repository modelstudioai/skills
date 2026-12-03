# agent development

百炼平台提供多种 Agent 开发范式，支持从低代码编排到高自由度沙箱执行的全栈能力。开发者可根据业务复杂度、可控性要求和运维成本，在 Managed Agent、Flow Agent 和 Harness Agent 三种模式中选择合适路径。所有模式均基于百炼统一的模型服务与工具调用基础设施。

## 支持的模型与功能

- **Managed Agent**：面向标准化任务（如客服问答、知识库检索），由平台托管推理与工具调度逻辑，支持自动 RAG、多轮对话状态管理及内置插件（如数据库查询、API 调用）。详见 [Agent 开发运行](../../raw/application-user-guide/agent-development.md)。
- **Flow Agent**：基于可视化流程图构建 LLM 应用，支持条件分支、循环、自定义函数节点及多模型协同（如 Qwen-Max + Qwen-VL），适用于需灵活编排但无需底层控制的场景。其能力边界在 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 中有明确分类说明。
- **Harness Agent**：提供隔离 Python 沙箱环境，允许直接编写任意逻辑、调用第三方库、加载本地模型或访问外部服务，适合算法实验、私有协议集成等高定制需求。该模式的资源约束与安全策略见 [Agent 开发运行](../../raw/application-user-guide/agent-development.md)。

## 关键参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `model` | string | 必填。指定基础大模型 ID（如 `qwen-max`, `qwen-plus`）；Harness Agent 中可额外传入 `custom_model_path` 加载本地模型。 |
| `tools` | array | 可选。声明启用的工具列表，格式为 `[{ "type": "function", "function": { "name": "...", ... } }]`；Managed Agent 仅支持平台预注册工具。 |
| `max_iterations` | integer | 默认 10。限制 Agent 自主规划的最大步骤数，防止无限循环；Flow Agent 中该值在画布属性面板中配置。 |

## 使用方式

1. **创建 Agent**：在控制台「Agent 开发」页选择模式（Managed / Flow / Harness），填写名称并选择模型；
2. **配置逻辑**：
   - Managed：配置知识库、提示词模板、工具白名单；
   - Flow：拖拽节点连接，双击编辑各节点参数与输出映射；
   - Harness：上传 `.py` 入口文件，声明 `main(input: dict) -> dict` 函数；
3. **调试与部署**：使用内置 Playground 测试输入输出，通过 API Key 或 SDK 调用已发布 endpoint。

## 限制和注意事项

- 所有 Agent 实例默认超时时间为 60 秒（Harness Agent 可在沙箱配置中延长至 180 秒）；
- Managed Agent 不支持自定义工具函数实现，仅能启用平台预置工具；若需扩展，必须切换至 Flow 或 Harness 模式；
- > **注意**：原始文档中 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 将 Harness Agent 描述为“支持 GPU 加速”，但当前生产环境沙箱仅提供 CPU 资源，GPU 支持处于灰度阶段，实际使用前请确认控制台版本号或联系技术支持。

## 来源文档

- [Agent 开发运行](../../raw/application-user-guide/agent-development.md)


