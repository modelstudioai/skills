# agent development llm application

Flow Agent 是阿里云百炼提供的可视化应用开发平台，用于构建、调试和发布**智能体应用**与**工作流应用**。它通过知识库检索增强（RAG）、外部工具调用（插件 / MCP / API）和记忆能力，弥补大模型在私有知识、实时信息和固定流程执行上的局限。本文面向开发者，梳理应用类型选型、模型与节点关键参数、调用方式及主要限制。

## 应用类型与选型

| 应用类型 | 开发方式 | 适用场景 |
| --- | --- | --- |
| 智能体应用（Agent 2.0） | 自然语言配置，零代码；知识库、MCP 统一为工具，由模型自主规划调用顺序 | 智能客服、知识问答、任务助理 |
| 工作流应用 | 可视化节点编排，低代码；多步骤串联为可复现的执行链路 | 报告生成、订单处理、多步骤审批 |

选型原则：开放式对话或基于私有资料问答选智能体；处理步骤已知、需要稳定流程选工作流。详见 [概述](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-introduction.md)。

Agent 2.0 与 1.0 的核心差异在于调度与可观测性：1.0 先检索知识库再决策是否调用其他工具，且只展示最终结果；2.0 将知识库与 MCP 统一为工具自主规划，并完整展示每轮「规划-执行-反思」链路。控制台点击**创建智能体**默认创建 2.0，旧版需通过弹窗底部的**旧版 Agent 创建入口**跳转。参见 [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/agent-development/llm-application/new-single-agent-application.md)。

> **注意**：分享渠道（魔笔 UI、钉钉、微信、音视频实时互动）仅适用于 **Agent 1.0**；Agent 2.0 目前仅支持 API 调用。若业务依赖这些渠道，需评估版本选择，参见 [分享智能体应用](../../raw/application-user-guide/agent-development/llm-application/application-publishing-and-sharing/share-an-application.md)。

## 模型选择与关键参数

### 智能模式档位

智能体应用的模型选择器提供「智能模式」与「指定模型」两类。智能模式含四档，均需手动选定：

| 档位 | 特点 |
| --- | --- |
| AUTO | 按每轮请求的任务复杂度动态路由到下面三档 |
| 性能 | 快速响应、1M 上下文、工具调用 |
| 均衡 | 推理增强、256K 上下文 |
| 经济 | 标准推理、256K 上下文、高性价比 |

AUTO 路由规则：简单任务 → 经济，中等任务 → 均衡，复杂任务 → 性能；当上下文 Token 超过 **200K** 时至少路由到性能档。计费上，AUTO 按统一刊例价计费（与实际路由模型无关），直选三档则按对应档位计费。多步规划场景推荐具备强工具调用能力的模型（如千问-Max 系列）。

### 大模型节点参数默认值

工作流中的大模型、意图分类、参数提取、智能体创建、智能体群组等节点共用同一套模型参数：

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| 最长回复长度 | 1024 | 输出最大 token 数，不含提示词 |
| top_p | 0.80 | 多样性 |
| temperature | 0.70 | 随机性 |
| enable_thinking | 开启 | 深度思考模式；不支持思考的模型无法配置 |
| thinking_budget | 4000 | 思维链最大输出 token |
| result_format | message | 返回格式 |
| enable_search | 关闭 | 联网搜索；参数不显示即模型不支持 |

详见 [大模型节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/llm-node.md)。

> **注意**：意图分类节点的「思考模式」（快速 / 效果）是节点级配置，控制是否输出 `thought` 推理过程，与模型参数中的 `enable_thinking` 不是同一开关，不要混淆。

## 工作流节点体系

开始 / 结束节点为画布固有节点，自动存在且不可增删。其余节点按分类添加：

- **基础**：大模型、多模态生成、知识库
- **工具**：API、MCP、数据连接器、插件、应用组件、流程输出、记忆库
- **逻辑**：脚本、条件判断、意图分类、循环、批处理
- **变量**：变量处理、变量赋值、参数提取
- **数据**：文档 / 图片 / 音频 / 视频解析
- **智能体**：智能体创建、智能体群组
- **云资源**：函数计算、AppFlow；**托管 Agent**：MA 同步执行、MA 异步任务

完整清单见 [工作流应用](../../raw/application-user-guide/agent-development/llm-application/workflow-application.md)。

### 输入输出契约

开始节点预置变量：`query`（String，用户输入，不可编辑删除）、`historyList`（Array，对话历史）、`imageList`（Array，图片列表）。后两者不在面板显示，需在支持记忆的节点中通过「自定义缓存」引用。自定义变量名只能含字母、数字、下划线且不以数字开头，类型支持 String / Number / Boolean / Object / File / Array。

结束节点支持文本输出、JSON 输出与流式输出；**流式开关仅对文本输出生效，JSON 输出不支持流式**。变量引用统一使用 `/` 触发选择器，格式为 `${节点名.变量名}`（如 `${sys.query}`）。参见 [开始和结束节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/start-end-node.md)。

流程输出节点用于执行途中输出中间信息（可多个、任意位置），其内容**仅在对话中展示，不作为变量供下游引用**；结束节点每个工作流仅一个。

### 分支与批量

- **条件判断**：条件组之间为「或」，每个满足的条件组分支都会执行；组内可选「所有 / 任一」。节点不输出数据变量，仅控制走向，保留一个默认 ELSE 兜底分支。多分支后建议接变量处理节点的「聚合分组」模式取非空值，避免下游空值报错。
- **意图分类**：最多 60 个意图，默认含「其他」分支；支持单选 / 多选模式。
- **循环**：数组循环（多数组时以最短长度为准，暴露 `item` / `index`）或指定次数（1–1000）。跨轮次传值需使用**中间变量** + 变量赋值节点；终止条件在每次循环开始前检查。
- **批处理**：并行遍历数组，批处理次数上限默认 30、并行数默认 5。批处理体内**不能嵌套批处理或循环节点**，不支持流程输出节点，节点不能跨子画布拖动。

> **注意**：大模型节点自带的「批量处理模式」与独立的批处理节点默认值不同（前者批处理次数上限默认 50、范围 1–100，并行 1–10），且批量模式下**不支持记忆、失败重试和异常处理**。两者不要混用理解，参见 [批处理节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/batch-node.md)。

### 记忆配置

大模型、意图分类、应用组件等节点的记忆默认关闭：
- **本节点缓存**：仅记住本节点历史，记忆轮次 1–50，默认 3（一次输入+输出为一轮）。
- **自定义缓存**：引用全局上下文变量（如 `historyList`）。

长期记忆需使用记忆库节点或长期记忆 API。

## 外部能力接入

| 方式 | 要点 |
| --- | --- |
| API 节点 | 支持 GET/POST/PUT/PATCH/DELETE；Body 支持 none/form-data/raw/JSON；超时 1–120 秒（默认 5）；失败重试默认开启（最多 10 次，间隔 300–10000 ms） |
| 脚本节点 | JavaScript（V8 / ES2022）或 Python；**沙箱隔离，无法访问公网**，外部请求改用 API / 插件 / MCP 节点；输出变量名必须与 return 对象键名完全一致 |
| 函数计算节点 | 需同主账号下的 FC 服务；地域限杭州、北京、上海、深圳；**超时固定 60 秒不可修改** |
| 插件节点 | 每个节点只能接入一个工具，同一插件多工具需多个节点；切换插件会丢失原有配置 |
| MCP 节点 | 需先在 MCP 广场开通或创建自定义服务；每节点一个工具；输出 `result.content`、`result.isError` |
| 应用组件节点 | 引用已发布为组件的智能体 / 工作流，输入输出由组件定义不可改 |
| AppFlow 节点 | 需同主账号下已创建连接流；**不支持流式输出** |

官方插件包括 Python 代码解释器（`code_interpreter`）、计算器（`calculator`）、图片生成（`text_to_image`）、夸克搜索（`quark_search`）、生成二维码、GitHub 搜索等，部分免费、部分限时免费需申请开通。首次访问插件页面需授权服务关联角色 `AliyunServiceRoleForSFMAccessCloudAPI`；RAM 子账号需主账号先授予 `ram:CreateServiceLinkedRole` 权限（否则报错 140052）。参见 [插件概述](../../raw/application-user-guide/agent-development/llm-application/plug-in/plug-in-overview.md) 与 [官方和第三方插件](../../raw/application-user-guide/agent-development/llm-application/plug-in/plugins.md)。

自定义插件流程：创建插件（名称、描述、插件 URL、鉴权）→ 添加工具（工具路径 + 请求/返回参数）→ 调试发布 → 关联到应用。同一插件下所有工具共用域名，不同路径对应不同工具。插件描述直接影响模型是否调用该插件，需用自然语言写清能力边界。

## 知识库与文件处理

### 知识库节点（RAG）

- 输入：`content`（文本）、`imageList`（公网可访问图片链接）。
- 知识库选择：固定知识库 或 动态引入（CodeList 变量）。
- 调用方式：必定调用 / 智能调用（需填知识库描述）/ 旧版调用（三类混合召回，`topK` 1–50 默认 10，**不支持分别调试**）。
- 知识库类型：文档、表格、图片；仅必定调用与智能调用支持召回调试。
- 知识库过滤：默认关闭，开启后用大模型对文档/表格召回结果二次过滤。

零代码搭建私有知识问答的完整链路（创建智能体 → 建知识库 → 关联 → 测试）见 [0代码构建私有知识问答应用](../../raw/_short/build-knowledge-base-qa-assistant-without-coding-117468a8b3869dc4.md)。

### 文件问答三种模式

| 模式 | 机制 | 适用 |
| --- | --- | --- |
| 全文引用 | 解析后整体入上下文 | 总结、翻译、润色；受上下文长度限制 |
| 切片检索（RAG） | 切片后检索相关片段 | 长文档问答、需定位来源 |
| 自定义处理 | 把文件 URL/内容交给模型，由其调用工具处理 | 图片风格转换、视频分析等 |

> **注意**：上述三种模式是 **API 语义层面**的划分；当前控制台通过规划区的**预解析文件**开关与**知识库关联**配置来实现，二者并非一一对应的界面选项。开启预解析文件时超长内容会被自动截断。该功能文档仅适用于中国大陆版（北京地域），图片类文件需选择千问 VL 等多模态模型。参见 [文件问答](../../raw/application-user-guide/agent-development/llm-application/file-q-a.md)。

### 解析节点限制

| 节点 | 单文件上限 | 列表解析 | 格式 |
| --- | --- | --- | --- |
| 文档解析 | 150 MB / 1.5 万页 | 不支持 | pdf、doc(x)、ppt(x)、md、txt；Excel 单独类型 |
| 图片解析 | 20 MB | 支持 | png、jpg、jpeg、bmp、gif |
| 音频解析 | 512 MB | 不支持 | aac、mp3、wav、flac、m4a 等 |
| 视频解析 | 512 MB | 不支持 | mp4、mkv、avi、mov、wmv |

文档解析输出 `layout`（其他类型）或 `cells`（Excel）；图片解析可选「大模型文档解析」（暂不计费，引用 `markdownContent`/`text`）或「Qwen VL 解析」（产生 Qwen-VL 调用费用，引用 `llmResult`）；音视频解析输出按时间线对齐的 `segments`（`audioFrames.ASRInfo` / `videoFrames.textInfo`）。视频关键帧 `fileUrl` 带签名参数，**有有效期**，不要长期缓存。

## Prompt 与优化

- **Prompt 自动优化**：控制台「工具 > 提示词管理 > 自动优化」，原始 Prompt 最多 10000 字符，功能不计费，提交数据不用于模型训练；可复制或保存为模板。
- **变量嵌入**：系统提示词支持新建变量，输入 `/` 引用。

> **注意**：**Prompt 样例库已不再维护，控制台入口已下线**（原地址跳转提示词管理页）。[使用Prompt样例库优化模型输出](../../raw/application-user-guide/agent-development/llm-application/prompt/prompt-sample-optimization.md) 中的创建步骤为历史操作；[迁移文档](../../raw/_short/migrate-sample-library-prompt-to-rag-table-libra-df8b12048e91db96.md) 的「步骤 1 导出数据」也已无法在控制台完成，需联系阿里云获取数据后再导入 Knowledge（原 RAG）表格库。既有样例数据仍可在提示词管理的反馈优化中通过「从样例库选择」使用。

> **注意**：变量处理节点的「结果返回」开关（仅 API 调用时生效）**即将下线**，新应用不应依赖该配置。

## 调用与发布

### CLI

```bash
bl app list                                              # 浏览已发布的应用
bl app call --app-id <应用ID> --prompt "生成本周运营周报大纲"
```

任意命令追加 `--help` 查看完整参数，详见 [使用 CLI](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-cli.md)。

### 异步任务与任务中心

以异步模式调用智能体或工作流时，系统立即返回 **Task ID**，任务在后台执行。任务中心（控制台左侧导航）展示 Task ID、状态、输入输出、来源（智能体/工作流/组件）、渠道、创建与更新时间，支持按 Task ID 搜索。状态包括：进行中（未调度/已调度/执行中/等待中统一显示）、成功、失败、已取消、已停止、已删除。

**异步任务提交与同步调用共享单应用 QPS 配额**，设计批量提交时需考虑限流。参见 [任务中心](../../raw/application-user-guide/agent-development/llm-application/flow-agent-task-center.md)。

### 发布为组件

智能体或工作流可发布为组件，供其他应用通过应用组件节点复用，实现模块化。组件的输入参数与输出变量由原应用定义：智能体组件输出 `result`（String）；工作流组件额外输出 `completed`（已执行节点列表，含 `nodeId`/`nodeName`/`nodeExecTime`）与 `executing`。参见 [使用智能体或工作流作为组件](../../raw/_short/use-agent-or-workflow-as-component-a59370bbdacc9838.md)。

### 托管 Agent 集成

需要托管会话、独立沙箱或长时任务运行时，使用 MA 节点：
- **MA 同步执行**：阻塞等待结果，可配置超时时间（分钟）。
- **MA 异步任务**：提交后不阻塞，后续按需查询，执行记录在任务中心查看。

两者均可配置 Agent、环境、密钥库、资源（文件/记忆挂载）、环境变量与 User Message。

## 调试与排错建议

1. 工作流无结果或变量不符：先在「测试应用」中逐节点检查输入输出。
2. 调用超时：核对 API 节点超时（默认 5 秒）、FC 节点固定 60 秒等约束，长任务改走异步或 MA 异步节点。
3. MCP / 插件工具调用报错：多为必填参数缺失或格式不符（如时区需 `Asia/Shanghai`），到 MCP 管理页查看工具参数说明。
4. 函数计算 / AppFlow 下拉框为空：确认服务已创建、Region 一致、账号同属一个主账号；必要时刷新页面重新添加节点。
5. 多分支汇聚出现空值：在分支后接变量处理节点的聚合分组模式。

## 来源文档

- [Flow Agent](../../raw/application-user-guide/agent-development/llm-application.md) · [官网](https://help.aliyun.com/zh/model-studio/llm-application)
- [开始使用](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/llm-application-start-using)
- [概述](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-introduction)
- [0代码构建私有知识问答应用](../../raw/_short/build-knowledge-base-qa-assistant-without-coding-117468a8b3869dc4.md) · [官网](https://help.aliyun.com/zh/model-studio/build-knowledge-base-qa-assistant-without-coding)
- [使用 CLI](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-cli)
- [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/agent-development/llm-application/new-single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/new-single-agent-application)
- [工作流应用](../../raw/application-user-guide/agent-development/llm-application/workflow-application.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow-application)
- [概述](../../raw/application-user-guide/agent-development/llm-application/workflow-application/introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/introduction)
- [开始和结束节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/start-end-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/start-end-node)
- [条件判断节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/conditional-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/conditional-node)
- [流程输出节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/process-output-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/process-output-node)
- [大模型节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/llm-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/llm-node)
- [知识库节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/knowledge-base-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/knowledge-base-node)
- [意图分类节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/intent-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/intent-node)
- [循环节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/loop-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/loop-node)
- [多模态生成节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/multimodal-generation-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/multimodal-generation-node)
- [智能体创建节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/agent-create-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/agent-create-node)
- [参数提取节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/parameter-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/parameter-extraction-node)
- [智能体群组节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/agent-group-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/agent-group-node)
- [API节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/api-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/api-node)
- [脚本节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/script-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/script-node)
- [函数计算节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/fc-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/fc-node)
- [插件节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/plugin-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/plugin-node)
- [MCP节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/mcp-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/mcp-node)
- [应用组件节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/component-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/component-node)
- [AppFlow节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/appflow-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/appflow-node)
- [变量处理节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/variable-processing-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/variable-processing-node)
- [变量赋值节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/variable-assignment-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/variable-assignment-node)
- [图片解析节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/image-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/image-extraction-node)
- [文档解析节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/document-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/document-extraction-node)
- [音频解析节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/audio-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/audio-extraction-node)
- [视频解析节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/video-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/video-extraction-node)
- [数据连接器节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/data-connector-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/data-connector-node)
- [记忆库节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/memory-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/memory-node)
- [MA 同步执行节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/ma-sync-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/ma-sync-node)
- [MA 异步任务节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/ma-async-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/ma-async-node)
- [文件问答](../../raw/application-user-guide/agent-development/llm-application/file-q-a.md) · [官网](https://help.aliyun.com/zh/model-studio/file-q-a)
- [任务中心](../../raw/application-user-guide/agent-development/llm-application/flow-agent-task-center.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-task-center)
- [批处理节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/batch-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/batch-node)
- [Prompt](../../raw/application-user-guide/agent-development/llm-application/prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt)
- [Prompt 样例库迁移到 Knowledge（原RAG） 表格库](../../raw/_short/migrate-sample-library-prompt-to-rag-table-libra-df8b12048e91db96.md) · [官网](https://help.aliyun.com/zh/model-studio/migrate-sample-library-prompt-to-rag-table-library)
- [使用Prompt样例库优化模型输出](../../raw/application-user-guide/agent-development/llm-application/prompt/prompt-sample-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-sample-optimization)
- [Prompt自动优化](../../raw/application-user-guide/agent-development/llm-application/prompt/optimize-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/optimize-prompt)
- [插件](../../raw/application-user-guide/agent-development/llm-application/plug-in.md) · [官网](https://help.aliyun.com/zh/model-studio/plug-in)
- [插件概述](../../raw/application-user-guide/agent-development/llm-application/plug-in/plug-in-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/plug-in-overview)
- [官方和第三方插件](../../raw/application-user-guide/agent-development/llm-application/plug-in/plugins.md) · [官网](https://help.aliyun.com/zh/model-studio/plugins)
- [应用发布与分享](../../raw/application-user-guide/agent-development/llm-application/application-publishing-and-sharing.md) · [官网](https://help.aliyun.com/zh/model-studio/application-publishing-and-sharing)
- [自定义插件](../../raw/application-user-guide/agent-development/llm-application/plug-in/custom-plug-ins.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-plug-ins)
- [分享智能体应用](../../raw/application-user-guide/agent-development/llm-application/application-publishing-and-sharing/share-an-application.md) · [官网](https://help.aliyun.com/zh/model-studio/share-an-application)
- [使用智能体或工作流作为组件](../../raw/_short/use-agent-or-workflow-as-component-a59370bbdacc9838.md) · [官网](https://help.aliyun.com/zh/model-studio/use-agent-or-workflow-as-component)
- [UI设计器](../../raw/application-user-guide/agent-development/llm-application/application-publishing-and-sharing/ui-designer.md) · [官网](https://help.aliyun.com/zh/model-studio/ui-designer)
- [应用调用](../../raw/application-user-guide/agent-development/llm-application/bailian-application-calling.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-application-calling)
- [调用工作流应用](../../raw/application-user-guide/agent-development/llm-application/bailian-application-calling/invoke-workflow-application.md) · [官网](https://help.aliyun.com/zh/model-studio/invoke-workflow-application)
- [调用智能体应用](../../raw/_short/call-single-agent-application-7bb88312c0915edf.md) · [官网](https://help.aliyun.com/zh/model-studio/call-single-agent-application)
- [应用的自定义参数传递](../../raw/_short/pass-through-of-application-parameters-1967bbe8cc08ce9f.md) · [官网](https://help.aliyun.com/zh/model-studio/pass-through-of-application-parameters)
- [权限管理](../../raw/application-user-guide/agent-development/llm-application/application-permission-management.md) · [官网](https://help.aliyun.com/zh/model-studio/application-permission-management)
- [应用限流](../../raw/application-user-guide/agent-development/llm-application/bailian-application-calling/flow-agent-rate-limiting.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-rate-limiting)
- [权限管理](../../raw/_short/application-permission-management-overview-120c7de0a1f705a5.md) · [官网](https://help.aliyun.com/zh/model-studio/application-permission-management-overview)


