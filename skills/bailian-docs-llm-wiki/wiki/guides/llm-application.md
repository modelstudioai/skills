# llm application

百炼平台的 LLM Application（Flow Agent）提供可视化应用开发能力，支持构建智能体应用和工作流应用两种类型。开发者可通过零代码或低代码方式，将大模型与知识库、外部工具、MCP 服务等能力组合，快速搭建面向真实业务场景的 AI 应用，并通过 API、CLI 或 UI 界面进行调用和发布。

## 应用类型与选型

平台提供两种核心应用类型，按任务特征选择：

| 应用类型 | 开发方式 | 适用场景 |
|---------|---------|---------|
| **智能体应用** | 自然语言配置（零代码），模型自主规划工具调用 | 智能客服、知识问答、开放式对话 |
| **工作流应用** | 可视化节点编排（低代码），固定流程串联多步骤 | 报告生成、订单处理、多步骤审批 |

智能体应用分为 Agent 1.0 和 Agent 2.0 两个版本。[新版智能体应用（Agent 2.0）](../../raw/application-user-guide/llm-application/new-single-agent-application.md) 将知识库、MCP 等统一为工具，由模型自主规划调用顺序，支持完整的"规划-执行-反思"链路展示。**无旧版依赖时推荐使用 Agent 2.0**。

> **注意**：Agent 1.0 仅在旧版控制台创建；Agent 2.0 仅支持 API 调用，不支持钉钉、微信、魔笔等分享渠道。如需通过第三方平台分享应用，需使用 Agent 1.0。

## 支持的模型

### 智能体应用模型

- **指定模型**：千问系列（如 `千问-Plus-Latest`、`千问-Max`）、DeepSeek 等第三方模型、自定义部署模型。推荐选用具备强工具调用能力的模型。
- **智能模式**（Agent 2.0）：平台自动路由，包含 AUTO / 性能 / 均衡 / 经济四档。AUTO 根据任务复杂度动态选档，上下文超过 200K Token 时至少路由到性能档。

### 工作流节点模型

工作流中的大模型节点、意图分类节点、参数提取节点等均支持千问系列及第三方模型。多模态生成节点额外支持图像生成、视频生成、音频生成类模型。参数提取节点选择 VL 系列模型时可从图片/视频中提取结构化参数。

## 关键参数

### 模型通用参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| 最长回复长度 | 1024 | 模型输出最大 token 数 |
| temperature | 0.70 | 控制随机性，取值 [0, 2) |
| top_p | 0.80 | 控制多样性 |
| enable_thinking | 开启 | 深度思考模式，输出推理过程 |
| thinking_budget | 4000 | 思维链最大输出 tokens |
| enable_search | 关闭 | 联网搜索（部分模型不支持） |

### 工作流核心节点参数

**批处理节点**：批处理次数上限默认 30，并行运行数量默认 5。批处理体内不支持嵌套批处理/循环节点，不支持流程输出节点。

**循环节点**：支持数组循环和指定次数循环（1-1000 次）。通过中间变量实现跨轮次数据传递。

**API 节点**：超时时间 1-120 秒（默认 5），失败重试最多 10 次，重试间隔 300-10000ms。

**函数计算节点**：超时固定 60 秒不可修改，支持杭州/北京/上海/深圳四个地域。

**脚本节点**：支持 JavaScript（V8/ES2022）和 Python，在沙箱中执行，**无法访问公网**。需调用外部服务时使用 API 节点或 MCP 节点。

## 工作流节点体系

[工作流应用](../../raw/application-user-guide/llm-application/workflow-application.md) 提供丰富的节点类型：

- **基础节点**：大模型、多模态生成、知识库
- **工具节点**：API、MCP、插件、函数计算、AppFlow、应用组件、数据连接器、记忆库、流程输出
- **逻辑节点**：条件判断、意图分类、循环、批处理、脚本
- **变量节点**：变量处理、变量赋值、参数提取
- **数据解析节点**：文档解析、图片解析、音频解析、视频解析
- **智能体节点**：智能体创建、智能体群组、MA 同步执行、MA 异步任务

每个工作流自动包含开始节点和结束节点。开始节点预置 `query`（用户输入）、`historyList`（对话历史）、`imageList`（图片列表）三个系统变量，支持添加自定义变量（String/Number/Boolean/Object/File/Array）。结束节点支持文本输出、JSON 输出和流式输出三种模式。

## 使用方式

### API 调用

应用发布后通过 API 调用，支持同步和异步两种模式。异步调用立即返回 Task ID，可在[任务中心](../../raw/application-user-guide/llm-application/flow-agent-task-center.md)查看执行状态与结果。

### CLI 调用

```bash
bl app list                                    # 列出已发布应用
bl app call --app-id <应用ID> --prompt "你的问题"  # 调用应用
```

### 发布与分享

- **API 调用**：Agent 1.0 和 2.0 均支持
- **UI 设计器**：可视化拖放构建网页界面，支持免费发布至开发环境
- **组件复用**：智能体或工作流可发布为组件，供其他应用通过应用组件节点接入
- **第三方渠道**（仅 Agent 1.0）：钉钉机器人、微信、魔笔分享

### 文件问答

智能体应用支持上传文件后进行问答，提供三种处理模式：

| 模式 | 原理 | 适用场景 |
|------|------|---------|
| 全文引用 | 文件内容整体传入模型上下文 | 文档总结、全文翻译 |
| 切片检索（RAG） | 文件切片后按相关性检索 | 长文档问答、精确定位 |
| 自定义处理 | 模型自主调用工具处理文件 | 图片转换、视频分析 |

## 限制与注意事项

1. **文件大小限制**：文档解析单文件 ≤150MB / ≤1.5 万页；图片解析 ≤20MB；音视频解析 ≤512MB。
2. **脚本沙箱隔离**：脚本节点无法发起 HTTP 请求或 DNS 解析，外部调用必须通过 API/MCP/插件节点。
3. **函数计算账号要求**：FC 服务需与百炼平台登录账号属于同一阿里云主账号。
4. **流式输出限制**：JSON 输出模式不支持流式输出；AppFlow 节点不支持流式输出。
5. **异步任务限流**：异步任务提交与同步调用共享单应用 QPS 配额。
6. **地域限制**：文件问答功能仅适用于中国大陆版（北京地域）。
7. **变量处理节点的"结果返回"功能即将下线**，仅在 API 调用时生效，建议迁移到其他输出方式。

> **注意**：Agent 2.0 的智能模式按统一刊例价计费（与实际路由模型无关），直接选择性能/均衡/经济档则按对应档位计费。选型时需结合成本考量。

## 来源文档

- [Flow Agent](../../raw/application-user-guide/llm-application.md) · [官网](https://help.aliyun.com/zh/model-studio/llm-application)
- [工作流应用](../../raw/application-user-guide/llm-application/workflow-application.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow-application)
- [智能体应用（Agent 1.0）](../../raw/application-user-guide/llm-application/single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/single-agent-application)
- [开始和结束节点](../../raw/application-user-guide/llm-application/workflow-application/start-end-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/start-end-node)
- [概述](../../raw/application-user-guide/llm-application/workflow-application/introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/introduction)
- [循环节点](../../raw/application-user-guide/llm-application/workflow-application/loop-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/loop-node)
- [条件判断节点](../../raw/application-user-guide/llm-application/workflow-application/conditional-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/conditional-node)
- [流程输出节点](../../raw/application-user-guide/llm-application/workflow-application/process-output-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/process-output-node)
- [批处理节点](../../raw/application-user-guide/llm-application/workflow-application/batch-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/batch-node)
- [大模型节点](../../raw/application-user-guide/llm-application/workflow-application/llm-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/llm-node)
- [意图分类节点](../../raw/application-user-guide/llm-application/workflow-application/intent-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/intent-node)
- [知识库节点](../../raw/application-user-guide/llm-application/workflow-application/knowledge-base-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/knowledge-base-node)
- [参数提取节点](../../raw/application-user-guide/llm-application/workflow-application/parameter-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/parameter-extraction-node)
- [多模态生成节点](../../raw/application-user-guide/llm-application/workflow-application/multimodal-generation-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/multimodal-generation-node)
- [智能体创建节点](../../raw/application-user-guide/llm-application/workflow-application/agent-create-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/agent-create-node)
- [智能体群组节点](../../raw/application-user-guide/llm-application/workflow-application/agent-group-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/agent-group-node)
- [API节点](../../raw/application-user-guide/llm-application/workflow-application/api-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/api-node)
- [函数计算节点](../../raw/application-user-guide/llm-application/workflow-application/fc-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/fc-node)
- [插件节点](../../raw/application-user-guide/llm-application/workflow-application/plugin-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/plugin-node)
- [脚本节点](../../raw/application-user-guide/llm-application/workflow-application/script-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/script-node)
- [应用组件节点](../../raw/application-user-guide/llm-application/workflow-application/component-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/component-node)
- [MCP节点](../../raw/application-user-guide/llm-application/workflow-application/mcp-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/mcp-node)
- [AppFlow节点](../../raw/application-user-guide/llm-application/workflow-application/appflow-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/appflow-node)
- [变量处理节点](../../raw/application-user-guide/llm-application/workflow-application/variable-processing-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/variable-processing-node)
- [变量赋值节点](../../raw/application-user-guide/llm-application/workflow-application/variable-assignment-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/variable-assignment-node)
- [文档解析节点](../../raw/application-user-guide/llm-application/workflow-application/document-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/document-extraction-node)
- [图片解析节点](../../raw/application-user-guide/llm-application/workflow-application/image-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/image-extraction-node)
- [音频解析节点](../../raw/application-user-guide/llm-application/workflow-application/audio-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/audio-extraction-node)
- [数据连接器节点](../../raw/application-user-guide/llm-application/workflow-application/data-connector-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/data-connector-node)
- [视频解析节点](../../raw/application-user-guide/llm-application/workflow-application/video-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/video-extraction-node)
- [记忆库节点](../../raw/application-user-guide/llm-application/workflow-application/memory-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/memory-node)
- [MA 同步执行节点](../../raw/application-user-guide/llm-application/workflow-application/ma-sync-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/ma-sync-node)
- [MA 异步任务节点](../../raw/application-user-guide/llm-application/workflow-application/ma-async-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/ma-async-node)
- [开始使用](../../raw/application-user-guide/llm-application/llm-application-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/llm-application-start-using)
- [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/llm-application/new-single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/new-single-agent-application)
- [概述](../../raw/application-user-guide/llm-application/llm-application-start-using/flow-agent-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-introduction)
- [应用发布与分享](../../raw/application-user-guide/llm-application/application-publishing-and-sharing.md) · [官网](https://help.aliyun.com/zh/model-studio/application-publishing-and-sharing)
- [使用 CLI](../../raw/application-user-guide/llm-application/llm-application-start-using/flow-agent-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-cli)
- [UI设计器](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/ui-designer.md) · [官网](https://help.aliyun.com/zh/model-studio/ui-designer)
- [分享智能体应用](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/share-an-application.md) · [官网](https://help.aliyun.com/zh/model-studio/share-an-application)
- [使用智能体或工作流作为组件](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/use-agent-or-workflow-as-component.md) · [官网](https://help.aliyun.com/zh/model-studio/use-agent-or-workflow-as-component)
- [任务中心](../../raw/application-user-guide/llm-application/flow-agent-task-center.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-task-center)
- [文件问答](../../raw/application-user-guide/llm-application/file-q-a.md) · [官网](https://help.aliyun.com/zh/model-studio/file-q-a)


