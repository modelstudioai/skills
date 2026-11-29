# agent development

百炼平台提供多种 Agent 开发与运行模式，支持从低代码编排到高自由度沙箱开发的全链路能力。开发者可根据业务复杂度、可控性要求和运维成本选择合适路径。所有 Agent 均基于百炼统一的执行引擎调度，共享模型调用、工具集成与可观测性基础设施。

## 支持的模型与功能

- **Managed Agent**：面向业务逻辑清晰、流程标准化的场景，提供可视化编排界面与预置工具链（如知识库检索、多跳问答），底层默认使用 Qwen-Max 或 Qwen-Plus（可配置），详见 [Agent 开发运行](../../raw/application-user-guide/agent-development.md)。
- **Flow Agent**：基于 LLM 应用工作流构建，支持节点化编排（LLM 调用、条件分支、[函数调用](../concepts/function-calling.md)等），兼容所有百炼托管模型（Qwen 系列、GLM 系列及第三方 API 模型），其能力边界由 [llm-application.md](../../raw/llm-application.md) 定义。
- **Sandbox Agent**：允许上传自定义 Python 代码，直接调用 SDK 或外部服务，适用于需要精细控制推理逻辑或集成私有协议的场景；需注意沙箱环境无持久存储且网络访问受白名单限制，具体约束见 [Sandbox](../../raw/agent-development/sandbox.md)。

## 关键参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model` | string | 是 | 指定基础模型 ID（如 `qwen-max`），仅 Flow Agent 和 Sandbox Agent 支持显式指定；Managed Agent 的模型由模板自动绑定，不可覆盖。 |
| `tools` | array | 否 | 工具列表，格式为 `[{ "type": "knowledge", "id": "xxx" }]`；Managed Agent 中通过 UI 配置后自动生成，无需手动传入。 |
| `timeout` | integer | 否 | 全局超时（秒），默认 120，最大 300；Sandbox Agent 实际生效值受沙箱资源配额限制，详见 [Sandbox](../../raw/agent-development/sandbox.md)。 |

## 使用方式

1. **API 调用**：所有 Agent 均提供统一 `/v1/agents/{agent_id}/chat` 接口，请求体结构一致（含 `messages`, `parameters` 等字段）；
2. **调试入口**：在控制台「Agent 开发」页中，各类型 Agent 均提供实时调试面板，支持模拟用户输入并查看完整 trace；
3. **版本管理**：Flow Agent 与 Sandbox Agent 支持发布多版本，Managed Agent 当前仅支持单版本部署（该限制已在 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 中明确说明）。

## 限制和注意事项

- 单次请求最大上下文长度受限于所选模型原生能力（如 Qwen-Max 为 32768 token），超出部分将被截断；
- Managed Agent 不支持自定义系统提示词（system [prompt](prompt.md)），若需调整角色设定，应改用 Flow Agent；
- > **注意**：原始文档中 [应用广场](../../raw/agent-development/application-gallery.md) 提到“可一键克隆任意公开 Agent 并修改”，但实际当前仅对 Flow Agent 和 Sandbox Agent 生效，Managed Agent 克隆后无法编辑节点逻辑——该描述已过时，请以控制台实际功能为准；
- Sandbox Agent 的 Python 运行环境为 CPython 3.10，不支持 `os.system`、`subprocess` 及任何本地文件写入操作，所有 I/O 必须通过 SDK 提供的 `log()`、`return_result()` 等安全接口完成。

## 来源文档

- [Agent 开发运行](../../raw/application-user-guide/agent-development.md)


