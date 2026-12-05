# agent development llm application

Flow Agent 是阿里云百炼提供的可视化应用开发平台，支持构建、调试和发布智能体应用与工作流应用。开发者可通过零代码配置或低代码节点编排，结合知识库检索增强（RAG）、外部工具调用和记忆等核心能力，快速构建解决真实业务问题的 AI 应用。本文档汇总了应用类型选型、模型配置、工作流节点体系及关键限制，面向需要集成或扩展百炼应用的开发者。

## 应用类型与选型

| 应用类型 | 开发方式 | 适用场景 |
| --- | --- | --- |
| **智能体应用（Agent 2.0）** | 自然语言配置（零代码），自主规划调用知识库、MCP 等工具 | 智能客服、知识问答、任务助理、复杂多步规划 |
| **工作流应用** | 可视化节点编排（低代码），将多步骤任务串联为可复现的执行链路 | 报告生成、订单处理、多步骤审批、批量数据处理 |

选型建议：需要开放式对话或基于私有资料回答问题，选择智能体应用；已知处理步骤、需按固定流程执行，选择工作流应用。详见 [概述](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-introduction.md)。

### Agent 2.0 与 Agent 1.0 对比

Agent 2.0 将知识库、MCP 统一为工具，由智能体自主规划调用顺序，并完整展示"规划-执行-反思"链路。Agent 1.0 仅适用于意图单一、流程固定的简单任务。**无旧版依赖需求时推荐使用 Agent 2.0**。详见 [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/agent-development/llm-application/new-single-agent-application.md)。

> **注意**：分享渠道（魔笔、钉钉、微信、组件、音视频实时互动）均为 Agent 1.0 功能。Agent 2.0 仅支持通过 API 调用，不支持上述分享渠道。参见 [分享智能体应用](../../raw/application-user-guide/agent-development/llm-application/application-publishing-and-sharing/share-an-application.md)。

## 模型选择与关键参数

### 智能模式

平台提供 AUTO、性能、均衡、经济四个档位：

| 档位 | 定位 | 上下文长度 |
| --- | --- | --- |
| **AUTO** | 自动路由，根据任务复杂度动态匹配档位 | 自适应 |
| **性能** | 高质量，速度质量兼顾 | 1M |
| **均衡** | 高级推理，稳定输出 | 256K |
| **经济** | 标准推理，高性价比 | 256K |

AUTO 模式下，当上下文 Token 数超过 200K 时，至少路由到性能档。选用 AUTO 按统一刊例价计费，与实际路由模型无关。

### 指定模型

推荐选用具备强工具调用能力的模型（如 `千问-Max` 系列）。可配置参数：

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| 最长回复长度 | 1024 | 模型输出最大 token 数 |
| temperature | 0.70 | 控制随机性，值越大越随机 |
| top_p | 0.80 | 控制多样性 |
| enable_thinking | 开启 | 深度思考模式，提升反思效果 |
| thinking_budget | 4000 | 思维链最大输出 tokens |
| enable_search | 关闭 | 联网搜索（部分模型不支持） |

## 工作流节点体系

工作流由开始节点和结束节点（固有）加上中间功能节点组成。节点分为以下类别：

- **基础节点**：大模型节点、多模态生成节点、知识库节点
- **工具节点**：API 节点、MCP 节点、插件节点、函数计算节点、AppFlow 节点、数据连接器节点、应用组件节点、流程输出节点、记忆库节点
- **逻辑节点**：脚本节点、条件判断节点、意图分类节点、循环节点、批处理节点
- **变量节点**：变量处理节点、变量赋值节点、参数提取节点
- **数据节点**：文档解析、图片解析、音频解析、视频解析节点
- **智能体节点**：智能体创建节点、智能体群组节点、MA 同步/异步执行节点

完整节点列表参见 [工作流应用](../../raw/application-user-guide/agent-development/llm-application/workflow-application.md)。

### 关键节点参数速查

**批处理节点**：批处理次数上限默认 30，并行运行数量默认 5。批处理体内不支持嵌套批处理或循环。

**循环节点**：支持数组循环和指定次数循环（1-1000 次）。通过中间变量实现跨轮次数据传递。

**API 节点**：超时时间 1-120 秒（默认 5），失败重试最大 10 次（默认 5），重试间隔 300-10000ms。

**脚本节点**：支持 JavaScript（V8/ES2022）和 Python。**在隔离沙箱中执行，无法访问公网**，需调用外部服务请使用 API/MCP/插件节点。

**知识库节点**：支持必定调用、智能调用、旧版调用三种模式。topK 范围 1-50，默认 10。支持文档、表格、图片三类知识库。

## 使用方式

### 控制台创建

1. 访问[我的应用](https://bailian.console.aliyun.com/flow-agent/app-center)，点击**创建智能体**（默认 Agent 2.0）或创建工作流。
2. 配置模型、提示词、知识库和工具。
3. 右侧对话框测试，确认效果后发布。

零代码构建私有知识问答的完整教程参见 [0代码构建私有知识问答应用](../../raw/_short/build-knowledge-base-qa-assistant-without-coding-117468a8b3869dc4.md)。

### CLI 调用

```bash
bl app list                                    # 列出已发布应用
bl app call --app-id <应用ID> --prompt "你的问题"  # 调用应用
```

详见 [使用 CLI](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-cli.md)。

### API 调用与异步任务

应用发布后可通过 API 同步或异步调用。异步调用立即返回 Task ID，任务在后台执行，可在[任务中心](../../raw/application-user-guide/agent-development/llm-application/flow-agent-task-center.md)查看状态与结果。异步任务提交与同步调用共享单应用 QPS 配额。

## 扩展能力

| 能力 | 说明 |
| --- | --- |
| **文件问答** | 全文引用、切片检索（RAG）、自定义处理三种模式，支持文档/图片/音视频 |
| **Prompt 管理** | 自动优化（免费）、模板保存与复用 |
| **插件** | 官方插件（代码解释器、计算器、夸克搜索等）+ 自定义插件（HTTP API 封装） |
| **MCP 服务** | 通过 MCP 协议接入官方或自定义外部工具 |
| **记忆库** | 长期记忆的写入与检索，支持跨会话上下文 |

> **注意**：Prompt 样例库功能已不再维护，控制台入口已下线。推荐将样例库数据迁移到 RAG 表格库。既有数据仍可在提示词管理的反馈优化中通过"从样例库选择"使用。详见 [Prompt 样例库迁移到 Knowledge 表格库](../../raw/_short/migrate-sample-library-prompt-to-rag-table-libra-df8b12048e91db96.md)。

## 限制与注意事项

- **文件解析限制**：文档单文件 ≤150MB / ≤1.5 万页；图片 ≤20MB；音视频 ≤512MB。
- **脚本节点网络隔离**：沙箱环境无法直接访问公网，外部调用需走 API/MCP/插件节点。
- **函数计算节点**：超时固定 60 秒不可修改；FC 服务需与百炼账号同主账号，支持杭州/北京/上海/深圳四个地域。
- **批处理嵌套禁止**：批处理体内不能再添加批处理或循环节点。
- **流式输出**：仅文本输出模式支持，JSON 输出模式不支持。AppFlow 节点不支持流式输出。
- **地域限制**：文件问答功能仅适用于中国大陆版（北京地域）。
- **首次使用插件**需授权服务关联角色 `AliyunServiceRoleForSFMAccessCloudAPI`，RAM 子账号需额外授予 `ram:CreateServiceLinkedRole` 权限。

## 来源文档

- [Flow Agent](../../raw/application-user-guide/agent-development/llm-application.md) · [官网](https://help.aliyun.com/zh/model-studio/llm-application)
- [概述](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-introduction)
- [开始使用](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/llm-application-start-using)
- [0代码构建私有知识问答应用](../../raw/_short/build-knowledge-base-qa-assistant-without-coding-117468a8b3869dc4.md) · [官网](https://help.aliyun.com/zh/model-studio/build-knowledge-base-qa-assistant-without-coding)
- [使用 CLI](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-cli)
- [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/agent-development/llm-application/new-single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/new-single-agent-application)
- [工作流应用](../../raw/application-user-guide/agent-development/llm-application/workflow-application.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow-application)
- [概述](../../raw/application-user-guide/agent-development/llm-application/workflow-application/introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/introduction)
- [开始和结束节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/start-end-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/start-end-node)
- [批处理节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/batch-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/batch-node)
- [循环节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/loop-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/loop-node)
- [条件判断节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/conditional-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/conditional-node)
- [大模型节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/llm-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/llm-node)
- [知识库节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/knowledge-base-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/knowledge-base-node)
- [流程输出节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/process-output-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/process-output-node)
- [意图分类节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/intent-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/intent-node)
- [参数提取节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/parameter-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/parameter-extraction-node)
- [多模态生成节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/multimodal-generation-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/multimodal-generation-node)
- [智能体创建节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/agent-create-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/agent-create-node)
- [智能体群组节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/agent-group-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/agent-group-node)
- [API节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/api-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/api-node)
- [脚本节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/script-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/script-node)
- [插件节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/plugin-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/plugin-node)
- [函数计算节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/fc-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/fc-node)
- [MCP节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/mcp-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/mcp-node)
- [应用组件节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/component-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/component-node)
- [AppFlow节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/appflow-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/appflow-node)
- [变量处理节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/variable-processing-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/variable-processing-node)
- [变量赋值节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/variable-assignment-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/variable-assignment-node)
- [文档解析节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/document-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/document-extraction-node)
- [图片解析节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/image-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/image-extraction-node)
- [音频解析节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/audio-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/audio-extraction-node)
- [数据连接器节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/data-connector-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/data-connector-node)
- [视频解析节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/video-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/video-extraction-node)
- [记忆库节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/memory-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/memory-node)
- [MA 异步任务节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/ma-async-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/ma-async-node)
- [MA 同步执行节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/ma-sync-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/ma-sync-node)
- [任务中心](../../raw/application-user-guide/agent-development/llm-application/flow-agent-task-center.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-task-center)
- [文件问答](../../raw/application-user-guide/agent-development/llm-application/file-q-a.md) · [官网](https://help.aliyun.com/zh/model-studio/file-q-a)
- [Prompt](../../raw/application-user-guide/agent-development/llm-application/prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt)
- [使用Prompt样例库优化模型输出](../../raw/application-user-guide/agent-development/llm-application/prompt/prompt-sample-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-sample-optimization)
- [Prompt 样例库迁移到 Knowledge（原RAG） 表格库](../../raw/_short/migrate-sample-library-prompt-to-rag-table-libra-df8b12048e91db96.md) · [官网](https://help.aliyun.com/zh/model-studio/migrate-sample-library-prompt-to-rag-table-library)
- [Prompt自动优化](../../raw/application-user-guide/agent-development/llm-application/prompt/optimize-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/optimize-prompt)
- [插件](../../raw/application-user-guide/agent-development/llm-application/plug-in.md) · [官网](https://help.aliyun.com/zh/model-studio/plug-in)
- [插件概述](../../raw/application-user-guide/agent-development/llm-application/plug-in/plug-in-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/plug-in-overview)
- [自定义插件](../../raw/application-user-guide/agent-development/llm-application/plug-in/custom-plug-ins.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-plug-ins)
- [官方和第三方插件](../../raw/application-user-guide/agent-development/llm-application/plug-in/plugins.md) · [官网](https://help.aliyun.com/zh/model-studio/plugins)
- [应用发布与分享](../../raw/application-user-guide/agent-development/llm-application/application-publishing-and-sharing.md) · [官网](https://help.aliyun.com/zh/model-studio/application-publishing-and-sharing)
- [分享智能体应用](../../raw/application-user-guide/agent-development/llm-application/application-publishing-and-sharing/share-an-application.md) · [官网](https://help.aliyun.com/zh/model-studio/share-an-application)
- [UI设计器](../../raw/application-user-guide/agent-development/llm-application/application-publishing-and-sharing/ui-designer.md) · [官网](https://help.aliyun.com/zh/model-studio/ui-designer)
- [使用智能体或工作流作为组件](../../raw/_short/use-agent-or-workflow-as-component-a59370bbdacc9838.md) · [官网](https://help.aliyun.com/zh/model-studio/use-agent-or-workflow-as-component)
- [应用调用](../../raw/application-user-guide/agent-development/llm-application/bailian-application-calling.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-application-calling)
- [调用智能体应用](../../raw/_short/call-single-agent-application-7bb88312c0915edf.md) · [官网](https://help.aliyun.com/zh/model-studio/call-single-agent-application)
- [调用工作流应用](../../raw/application-user-guide/agent-development/llm-application/bailian-application-calling/invoke-workflow-application.md) · [官网](https://help.aliyun.com/zh/model-studio/invoke-workflow-application)
- [应用的自定义参数传递](../../raw/_short/pass-through-of-application-parameters-1967bbe8cc08ce9f.md) · [官网](https://help.aliyun.com/zh/model-studio/pass-through-of-application-parameters)
- [应用限流](../../raw/application-user-guide/agent-development/llm-application/bailian-application-calling/flow-agent-rate-limiting.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-rate-limiting)
- [权限管理](../../raw/application-user-guide/agent-development/llm-application/application-permission-management.md) · [官网](https://help.aliyun.com/zh/model-studio/application-permission-management)
- [权限管理](../../raw/_short/application-permission-management-overview-120c7de0a1f705a5.md) · [官网](https://help.aliyun.com/zh/model-studio/application-permission-management-overview)


