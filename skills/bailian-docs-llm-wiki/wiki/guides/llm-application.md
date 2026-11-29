# llm application

百炼平台的 LLM Application 是面向业务场景的 AI 应用构建范式，包含智能体（Agent）与工作流（Workflow）两类核心形态：智能体以提示词驱动、自主规划工具调用，适用于开放式对话与复杂任务求解；工作流以可视化节点编排实现确定性流程控制，适用于多步骤、可复现的结构化任务。二者均支持模型、知识库、插件、MCP 等能力扩展，并可通过 API、CLI 或 UI 统一发布与调用。

## 支持的模型/功能

百炼 LLM Application 支持两类主流应用形态及其对应能力：

- **智能体应用**：分为 Agent 1.0（旧版）与 Agent 2.0（新版）。Agent 1.0 采用分阶段调度（先检索知识库，再决策是否调用 MCP），过程透明度低；Agent 2.0 将知识库、MCP 等统一抽象为“工具”，由模型自主规划调用时序与逻辑，支持完整回溯“规划-执行-反思”链路 [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/llm-application/new-single-agent-application.md)。新版推荐用于大多数场景，旧版仅限需兼容历史分享渠道（如钉钉、微信）的部署需求 [分享智能体应用](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/share-an-application.md)。

- **工作流应用**：提供 30+ 类节点，覆盖基础（大模型、多模态生成、知识库）、工具（API、MCP、插件、函数计算）、逻辑（条件判断、循环、批处理）、变量（赋值、处理）、数据（文档/图片/音视频/视频解析）及智能体（创建、群组）等全栈能力 [工作流应用](../../raw/application-user-guide/llm-application/workflow-application.md)。其中，大模型节点、意图分类节点、参数提取节点等均支持 `temperature`、`top_p`、`enable_thinking` 等通用参数配置；多模态生成节点则按图像/视频/音频类型提供专用参数（如 `size`、`视频时长`、`随机种子`）[多模态生成节点](../../raw/application-user-guide/llm-application/workflow-application/multimodal-generation-node.md)。

> **注意**：文档 1 与文档 35 对 Agent 版本能力描述存在关键差异——文档 1（Agent 1.0）明确说明其“仅旧版控制台支持”，而文档 35（Agent 2.0）指出新版默认在当前控制台创建，且旧版入口需主动点击“旧版 Agent 创建入口”。二者非并列关系，而是演进替代关系，开发者应优先选用 Agent 2.0。

## 关键参数

LLM Application 的核心参数按作用域分为模型级与节点级：

- **模型级通用参数**（适用于大模型节点、意图分类节点、参数提取节点、智能体创建节点等）：
  - `temperature`：控制输出随机性，范围 `[0, 2)`，默认 `0.70`；
  - `top_p`：控制输出多样性，范围 `(0, 1]`，默认 `0.80`；
  - `max_tokens`（或“最长回复长度”）：模型生成内容的最大 token 数，不含提示词，不同模型上限不同，大模型节点默认 `1024`，智能体应用中该参数在模型设置面板中配置 [智能体应用（Agent 1.0）](../../raw/application-user-guide/llm-application/single-agent-application.md)；
  - `enable_thinking`：启用深度思考模式，输出推理过程，部分模型不支持此参数。

- **节点级特有参数**：
  - **知识库节点**：`topK`（召回片段数，默认 `10`）、`知识库描述`（智能调用模式必填）、`知识库过滤`（开启后对召回结果二次过滤）；
  - **条件判断节点**：支持 `所有`/`任一` 条件关系，比较运算符含 `包含`/`为空`/`长度大于` 等 11 种；
  - **循环节点**：支持 `使用数组循环`（遍历数组元素）与 `指定循环次数`（固定次数，1–1000）两种模式，并提供 `中间变量` 实现跨轮次状态传递；
  - **批处理节点**：`并行运行数量`（默认 `5`，控制并发度）与 `批处理次数上限`（默认 `30`，防资源耗尽）；
  - **API 节点**：`超时时间`（1–120 秒，默认 `5`）、`最大重试次数`（1–10，默认 `5`）。

## 使用方式

LLM Application 的构建与调用遵循标准化路径：

- **创建与配置**：
  - 智能体：通过控制台 [应用管理](https://bailian.console.aliyun.com/flow-agent/app-center) → “创建智能体”（默认 Agent 2.0）或点击“旧版 Agent 创建入口”（Agent 1.0）；配置模型、系统提示词、知识库与插件/MCP 工具 [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/llm-application/new-single-agent-application.md)。
  - 工作流：在控制台创建工作流画布，从节点库拖拽或通过 `+` 按钮添加节点（如开始→大模型→结束），按需配置各节点输入、参数与连接关系 [概述](../../raw/application-user-guide/llm-application/workflow-application/introduction.md)。

- **测试与调试**：
  - 所有应用均支持控制台内联对话测试（如输入 `你好`）；
  - 工作流提供“测试应用”功能，可逐节点查看输入/输出变量，快速定位问题 [概述](../../raw/application-user-guide/llm-application/workflow-application/introduction.md)；
  - 知识库、图片/视频解析等节点支持“调试”按钮，直接验证召回或解析效果 [知识库节点](../../raw/application-user-guide/llm-application/workflow-application/knowledge-base-node.md)。

- **调用与集成**：
  - **API 调用**：应用发布后获取 `app_id`，通过 HTTP POST `/v1/apps/{app_id}/call` 发起同步调用，或 `/v1/apps/{app_id}/async_call` 发起异步调用（返回 `task_id`，结果需至[任务中心](../../raw/application-user-guide/llm-application/flow-agent-task-center.md)查询）；
  - **CLI 调用**：安装百炼 CLI 后，执行 `bl app call --app-id <ID> --prompt "输入"` 即可调用 [使用 CLI](../../raw/application-user-guide/llm-application/llm-application-start-using/flow-agent-cli.md)；
  - **UI 集成**：通过 UI 设计器将智能体/工作流发布为网页应用，支持钉钉、微信一键登录与自定义域名绑定 [UI设计器](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/ui-designer.md)。

## 限制和注意事项

- **版本与渠道兼容性**：Agent 2.0 不支持魔笔分享、钉钉、微信等前端分享渠道，仅支持 API 调用；Agent 1.0 则完全兼容这些渠道，但已停止新功能迭代 [分享智能体应用](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/share-an-application.md)。

- **资源与配额**：
  - 异步任务（MA 异步任务节点、工作流异步调用）与同步调用共享单应用 QPS 配额，需注意限流 [任务中心](../../raw/application-user-guide/llm-application/flow-agent-task-center.md)；
  - 文件解析有严格大小限制：文档 ≤150 MB / 1.5 万页，图片 ≤20 MB，音频/视频 ≤512 MB [文档解析节点](../../raw/application-user-guide/llm-application/workflow-application/document-extraction-node.md)。

- **节点行为约束**：
  - 批处理体内部**不支持嵌套批处理或循环节点**，且**禁止添加流程输出节点** [批处理节点](../../raw/application-user-guide/llm-application/workflow-application/batch-node.md)；
  - 脚本节点运行于沙箱环境，**无法访问公网**（禁止 HTTP 请求、DNS 解析），需调用外部服务时必须使用 API/MCP/插件节点 [脚本节点](../../raw/application-user-guide/llm-application/workflow-application/script-node.md)；
  - AppFlow 节点**不支持[流式输出](../concepts/streaming-output.md)**，若需流式响应，须将其输出接入支持流式的大模型节点 [AppFlow节点](../../raw/application-user-guide/llm-application/workflow-application/appflow-node.md)。

- **模型能力边界**：并非所有模型均支持全部参数。例如，`enable_search` 参数仅对明确标注支持联网搜索的模型生效；`enable_thinking` 在部分轻量模型中不可配置。实际可用参数请以控制台界面显示为准。

## 来源文档

- [智能体应用（Agent 1.0）](../../raw/application-user-guide/llm-application/single-agent-application.md)
- [工作流应用](../../raw/application-user-guide/llm-application/workflow-application.md)
- [概述](../../raw/application-user-guide/llm-application/workflow-application/introduction.md)
- [条件判断节点](../../raw/application-user-guide/llm-application/workflow-application/conditional-node.md)
- [开始和结束节点](../../raw/application-user-guide/llm-application/workflow-application/start-end-node.md)
- [循环节点](../../raw/application-user-guide/llm-application/workflow-application/loop-node.md)
- [流程输出节点](../../raw/application-user-guide/llm-application/workflow-application/process-output-node.md)
- [批处理节点](../../raw/application-user-guide/llm-application/workflow-application/batch-node.md)
- [大模型节点](../../raw/application-user-guide/llm-application/workflow-application/llm-node.md)
- [意图分类节点](../../raw/application-user-guide/llm-application/workflow-application/intent-node.md)
- [知识库节点](../../raw/application-user-guide/llm-application/workflow-application/knowledge-base-node.md)
- [参数提取节点](../../raw/application-user-guide/llm-application/workflow-application/parameter-extraction-node.md)
- [多模态生成节点](../../raw/application-user-guide/llm-application/workflow-application/multimodal-generation-node.md)
- [智能体创建节点](../../raw/application-user-guide/llm-application/workflow-application/agent-create-node.md)
- [API节点](../../raw/application-user-guide/llm-application/workflow-application/api-node.md)
- [智能体群组节点](../../raw/application-user-guide/llm-application/workflow-application/agent-group-node.md)
- [函数计算节点](../../raw/application-user-guide/llm-application/workflow-application/fc-node.md)
- [脚本节点](../../raw/application-user-guide/llm-application/workflow-application/script-node.md)
- [插件节点](../../raw/application-user-guide/llm-application/workflow-application/plugin-node.md)
- [MCP节点](../../raw/application-user-guide/llm-application/workflow-application/mcp-node.md)
- [AppFlow节点](../../raw/application-user-guide/llm-application/workflow-application/appflow-node.md)
- [应用组件节点](../../raw/application-user-guide/llm-application/workflow-application/component-node.md)
- [变量处理节点](../../raw/application-user-guide/llm-application/workflow-application/variable-processing-node.md)
- [变量赋值节点](../../raw/application-user-guide/llm-application/workflow-application/variable-assignment-node.md)
- [文档解析节点](../../raw/application-user-guide/llm-application/workflow-application/document-extraction-node.md)
- [图片解析节点](../../raw/application-user-guide/llm-application/workflow-application/image-extraction-node.md)
- [音频解析节点](../../raw/application-user-guide/llm-application/workflow-application/audio-extraction-node.md)
- [视频解析节点](../../raw/application-user-guide/llm-application/workflow-application/video-extraction-node.md)
- [数据连接器节点](../../raw/application-user-guide/llm-application/workflow-application/data-connector-node.md)
- [MA 异步任务节点](../../raw/application-user-guide/llm-application/workflow-application/ma-async-node.md)
- [记忆库节点](../../raw/application-user-guide/llm-application/workflow-application/memory-node.md)
- [MA 同步执行节点](../../raw/application-user-guide/llm-application/workflow-application/ma-sync-node.md)
- [开始使用](../../raw/application-user-guide/llm-application/llm-application-start-using.md)
- [概述](../../raw/application-user-guide/llm-application/llm-application-start-using/flow-agent-introduction.md)
- [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/llm-application/new-single-agent-application.md)
- [使用 CLI](../../raw/application-user-guide/llm-application/llm-application-start-using/flow-agent-cli.md)
- [应用发布与分享](../../raw/application-user-guide/llm-application/application-publishing-and-sharing.md)
- [使用智能体或工作流作为组件](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/use-agent-or-workflow-as-component.md)
- [分享智能体应用](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/share-an-application.md)
- [UI设计器](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/ui-designer.md)
- [任务中心](../../raw/application-user-guide/llm-application/flow-agent-task-center.md)
- [文件问答](../../raw/application-user-guide/llm-application/file-q-a.md)


