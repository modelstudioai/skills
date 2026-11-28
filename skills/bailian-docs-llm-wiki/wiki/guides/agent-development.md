# agent development

百炼平台提供多种 Agent 开发范式，支持从低代码编排到高自由度代码沙箱的全链路开发。开发者可根据业务复杂度、可控性需求和运维能力选择合适模式，所有路径均统一接入百炼的模型服务、工具调用与状态管理能力。核心能力围绕可组合性、可观测性和可部署性设计。

## 支持的模型与功能

- **Managed Agent**：平台托管的声明式 Agent，通过 YAML 配置定义工具链、记忆策略与执行流程，适合标准化任务（如客服问答、数据查询）；底层默认使用 Qwen-Max 或 Qwen-Plus，支持按需切换 [原文标题](../../raw/application-user-guide/agent-development.md)。  
- **Flow Agent**：基于可视化工作流的 LLM 应用，支持条件分支、循环、自定义函数节点及多模型协同；其能力边界由 [原文标题](../../raw/application-user-guide/agent-development.md) 中的 `llm-application.md` 定义。  
- **Sandbox Agent**：完全开放的 Python 沙箱环境，允许编写任意逻辑、集成第三方 SDK、持久化状态，适用于需要精细控制或私有协议对接的场景；详细约束见 [原文标题](../../raw/application-user-guide/agent-development.md) 的 `sandbox.md` 章节。

## 关键参数

- `model`: 指定基础大模型 ID（如 `qwen-max`, `qwen-plus`），仅 Managed/Flow Agent 支持显式设置；Sandbox 中需在代码内调用 `dashscope.Generation.call()` 显式传参。  
- `tools`: 工具列表（数组），格式为 `{"name": "tool_name", "description": "...", "parameters": {...}}`；Managed Agent 要求工具已预注册，Flow Agent 支持动态注册，Sandbox 需自行实现调用逻辑。  
- `memory`: 控制会话记忆范围（`none` / `short` / `long`），仅 Managed Agent 原生支持；Flow 和 Sandbox 需通过上下文拼接或外部存储实现。

## 使用方式

1. **Managed Agent**：在控制台「Agent 开发」页创建 → 选择模板或空白配置 → 编辑 YAML → 保存并发布；调试时可上传测试 query 文件。  
2. **Flow Agent**：进入「LLM 应用」→ 新建 Flow → 拖拽节点（LLM、Tool、Condition 等）→ 连线配置 → 部署为 API。  
3. **Sandbox Agent**：新建 Sandbox 项目 → 编写 `main.py` 入口（必须实现 `def run(input: dict) -> dict:`）→ 提交代码 → 触发构建 → 测试 endpoint。

## 限制和注意事项

- Sandbox 的 CPU/内存配额固定（2C4G），单次执行超时为 60 秒，不支持后台常驻进程；该限制在 [原文标题](../../raw/application-user-guide/agent-development.md) 的 `sandbox.md` 中明确说明。  
- Managed Agent 不支持自定义 Python 逻辑，所有行为必须通过工具组合与 YAML 规则表达；若需突破此限制，应切换至 Flow 或 Sandbox 模式。  
- > **注意**：原始文档中 `agent-development/managed-agents.md` 提到“支持异步回调”，但当前平台版本（v2.3.1）尚未开放该能力，实际使用将被忽略——请以控制台最新提示为准。  
- 所有 Agent 类型均不支持跨账号共享运行时状态；会话级 memory 仅限单次请求链路内有效，[长期记忆](../concepts/long-term-memory.md)需对接自有数据库。

## 来源文档

- [Agent 开发运行](../../raw/application-user-guide/agent-development.md)


