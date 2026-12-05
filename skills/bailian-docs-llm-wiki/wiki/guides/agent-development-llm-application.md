# agent development llm application

Flow Agent 是阿里云百炼提供的可视化应用开发平台，支持构建、调试和发布**智能体应用**与**工作流应用**。它通过知识库检索增强（RAG）、外部工具调用（插件 / MCP / API）和记忆能力，弥补大模型在私有知识、实时信息和固定流程执行上的局限。本文面向开发者，汇总应用类型选型、模型与关键参数、调用方式以及使用限制。

## 应用类型与选型

| 应用类型 | 配置方式 | 适用场景 |
| --- | --- | --- |
| 智能体应用（Agent 2.0） | 自然语言配置，零代码；知识库、MCP 等统一为工具，由模型自主规划调用顺序 | 智能客服、知识问答、任务助理、复杂多步规划 |
| 工作流应用 | 可视化节点编排，低代码；步骤固定、可复现 | 报告生成、订单处理、多步骤审批 |

选型原则：开放式对话或基于私有资料回答问题选智能体；已知处理步骤、需要稳定链路选工作流。详见 [概述](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-introduction.md)。

### Agent 1.0 与 2.0 的差异

- **规划调度**：1.0 先检索知识库再决策是否调用其他工具；2.0 将知识库与 MCP 统一为工具，自主决定何时、以何顺序调用。
- **过程透明度**：1.0 只展示最终结果；2.0 完整展示每轮"规划-执行-反思"链路。
- **创建入口**：控制台点击**创建智能体**默认创建 2.0；1.0 需通过弹窗底部的**旧版 Agent 创建入口**跳转旧版控制台。

> **注意**：分享渠道存在版本差异。魔笔 UI 分享、钉钉机器人、微信、发布为组件、音视频实时互动均为 **Agent 1.0** 的能力，**Agent 2.0 仅支持 API 调用**（见 [分享智能体应用](../../raw/application-user-guide/agent-development/llm-application/application-publishing-and-sharing/share-an-application.md)）。若业务依赖这些渠道，需评估是否保留 1.0 应用。

## 模型选择与关键参数

### 智能模式与指定模型

模型选择器提供两类选项：**智能模式**（平台自动平衡成本与效果）和**指定模型**（直接选定具体模型）。多步规划场景推荐具备强工具调用能力的模型，如 `千问-Max` 系列。

智能模式含四个档位，均需手动选定：

| 档位 | 定位 | 上下文 |
| --- | --- | --- |
| AUTO | 按每轮请求复杂度动态路由到下面三档 | 自适应 |
| 性能 | 快速响应、工具调用 | 1M |
| 均衡 | 推理增强、稳定输出 | 256K |
| 经济 | 标准推理、高性价比 | 256K |

AUTO 路由规则：简单任务 → 经济，中等任务 → 均衡，复杂任务 → 性能；当上下文 Token 数超过 **200K** 时至少路由到性能档。计费上，AUTO 按统一刊例价计费（与实际路由模型无关），直选档位按对应档位计费。参见 [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/agent-development/llm-application/new-single-agent-application.md)。

### 工作流大模型节点参数

[大模型节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/llm-node.md) 的默认参数（意图分类、参数提取、智能体创建、智能体群组节点共用同一套默认值）：

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| 最长回复长度 | 1024 | 输出最大 token 数，不含提示词 |
| top_p | 0.80 | 值越大结果越多样 |
| temperature | 0.70 | 值越大结果越随机 |
| enable_thinking | 开启 | 深度思考模式；不支持思考的模型无法配置 |
| thinking_budget | 4000 | 思维链最大输出 token 数 |
| result_format | message | 结果返回格式 |
| enable_search | 关闭 | 联网搜索；参数不显示即模型不支持 |

提示词中通过输入 `/` 插入变量，引用格式为 `${节点名/变量名}`，例如 `${开始/query}`。

### 记忆配置

大模型、意图分类、应用组件等节点支持记忆，默认关闭：

- **本节点缓存**：仅记住本节点对话历史，记忆轮次 1–50，默认 3（一次输入+输出为一轮）。
- **自定义缓存**：引用全局上下文变量，如内置 `historyList`。

## 工作流节点体系

工作流由开始/结束节点（固有，不可增删）与节点库中的功能节点组成，分为基础、工具、逻辑、变量、数据、智能体、云资源等类别。完整清单见 [工作流应用](../../raw/application-user-guide/agent-development/llm-application/workflow-application.md)。

### 输入输出约定

[开始和结束节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/start-end-node.md) 定义工作流的输入输出：

- 预置变量：`query`（String，用户输入，不可编辑删除）、`historyList`（Array，对话历史）、`imageList`（Array，图片列表）。后两者不在面板显示，需在支持记忆的节点中通过自定义缓存引用。
- 自定义变量：名称只能含字母、数字、下划线且不能以数字开头；类型支持 String、Number、Boolean、Object、File、Array。
- 结束节点输出模式：文本输出、JSON 输出、流式输出。**流式开关仅对文本输出生效，JSON 输出不支持流式**。

### 循环与批处理

| 维度 | 循环节点 | 批处理节点 |
| --- | --- | --- |
| 执行方式 | 串行 | 并行 |
| 次数控制 | 数组长度或指定次数（1–1000） | 批处理次数上限，默认 30 |
| 并发 | — | 并行运行数量，默认 5 |
| 跨轮传递 | 中间变量 + 变量赋值节点 | 无 |
| 提前退出 | 支持终止条件（每轮开始前检查） | — |

两者体内均暴露 `item`（当前元素）和 `index`（从 0 开始）。批处理体内**不支持嵌套批处理或循环节点**，也不支持流程输出节点，节点不能跨子画布拖动。

> **注意**：大模型节点自带的"批量处理模式"与独立批处理节点的默认值不同——前者批处理次数上限范围 1–100、默认 **50**，并行运行数量范围 1–10、默认 5；后者次数上限默认 **30**。此外大模型节点批量模式**不支持记忆、失败重试和异常处理**，需要这些能力时应改用单次模式配合批处理节点。

### 分支与聚合

- [条件判断节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/conditional-node.md)：条件组之间为"或"关系，**每个满足条件的分支都会执行**（非互斥 if-else）；组内可选"所有/任一"。所有条件组都不满足时走默认 ELSE 分支。该节点不输出可引用的数据变量。
- 意图分类节点：由模型语义匹配意图，最多 60 个意图，支持单选/多选模式，另有快速/效果两种思考模式（与大模型节点的 `enable_thinking` 是不同配置）。
- 多分支汇聚时使用变量处理节点的**聚合分组**模式，取第一个/最后一个非空值，避免下游收到空值报错。

### 工具与集成节点

| 节点 | 用途 | 关键约束 |
| --- | --- | --- |
| API 节点 | HTTP 调用外部服务 | 支持 GET/POST/PUT/PATCH/DELETE；超时 1–120 秒，默认 5；重试默认开启（最多 5 次，间隔 300ms） |
| 脚本节点 | JavaScript（V8 / ES2022）或 Python | **沙箱隔离，无法访问公网**，外部请求须走 API / 插件 / MCP 节点 |
| MCP 节点 | 通过 MCP 协议调用官方或自定义服务 | 每节点仅一个工具；输出 `result.content`、`result.isError` |
| 插件节点 | 官方 / 第三方 / 自定义插件 | 每节点仅一个工具，切换插件会丢失原有配置 |
| 函数计算节点 | 调用阿里云 FC | 仅杭州、北京、上海、深圳；超时固定 60 秒不可改；账号须同主账号 |
| AppFlow 节点 | 调用 AppFlow 连接流 | 不支持流式输出；账号须同主账号 |
| 应用组件节点 | 复用已发布为组件的智能体/工作流 | 输入输出由组件定义，不可修改 |
| 数据连接器节点 | 调用连接器自动生成的工具 | 需先在数据连接页创建连接器并导入数据 |
| 记忆库节点 | 写入/检索长期记忆 | 参见记忆库概览与长期记忆 API |
| MA 同步/异步节点 | 调用托管智能体（Managed Agent） | 同步阻塞等待结果并可设超时（分钟）；异步立即返回，结果在任务中心查询 |

智能体创建节点在工作流内动态创建临时智能体（不会生成独立应用），最多关联 5 个知识库，检索片段数 1–20（默认 5）；智能体群组节点则调度**已发布**的智能体，由决策模型规划，输出 `result.agResult` 与 Markdown 格式的 `result.agProcess`。

### 知识库节点（RAG）

[知识库节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/knowledge-base-node.md) 支持文档、表格、图片三类知识库，可固定选择或通过 `CodeList` 动态引入。调用方式三种：

- **必定调用**：每轮都检索。
- **智能调用**：由模型依据知识库描述判断是否检索，描述必填。
- **旧版调用**：三类结果混合召回，`topK` 统一控制（1–50，默认 10），**不支持分类调试**。

调试召回效果仅在必定调用和智能调用模式下可用。可选开启"知识库过滤"，用大模型对文档/表格召回结果做二次过滤。

### 文件解析节点限制

| 节点 | 单文件上限 | 列表解析 | 主要格式 |
| --- | --- | --- | --- |
| 文档解析 | 150 MB / 1.5 万页 | 不支持 | pdf、doc(x)、ppt(x)、md、txt、xls(x)、xlsm |
| 图片解析 | 20 MB | 支持 | png、jpg、jpeg、bmp、gif |
| 音频解析 | 512 MB | 不支持 | mp3、wav、aac、flac、m4a、ogg 等 |
| 视频解析 | 512 MB | 不支持 | mp4、mkv、avi、mov、wmv |

文档解析选择"其他"类型输出 `layout` 数组（Markdown 内容），Excel 类型输出 `cells` 数组。图片解析的大模型文档解析器主要引用 `markdownContent` / `text`，Qwen VL 解析器主要引用 `llmResult`。视频解析同步输出 `audioFrames`（ASR 文本）与 `videoFrames`（关键帧描述及带签名有效期的截图 URL）。

## 扩展能力

### 文件问答

智能体应用中上传文件后可进行问答，API 语义层面有三种处理模式：**全文引用**（整体入上下文，受长度限制）、**切片检索**（RAG，适合长文档）、**自定义处理**（把 URL 或内容交给模型，由其调用插件/MCP 处理）。控制台中通过**预解析文件**开关与**知识库关联**配置对应，详见 [文件问答](../../raw/application-user-guide/agent-development/llm-application/file-q-a.md)。

适用范围限制：该文档仅适用于**中国大陆版（北京地域）**；文本文档问答无特殊模型要求，图片等视觉文件需选择千问 VL 系列多模态模型。

### Prompt 管理

- **Prompt 自动优化**：在提示词管理页输入原始 Prompt（最多 10000 字符），由大模型重写结构、强化指令、注入边界条件；**不计费**，提交数据不用于模型训练。可复制或保存为模板。
- **Prompt 样例库**：基于 Few-shot 思路检索高质量问答对作为参考。

> **注意**：Prompt 样例库**已不再维护，控制台入口已下线**，原地址跳转到提示词管理页。既有数据仍可在反馈优化中通过"从样例库选择"使用，但迁移文档中的"导出数据"步骤已无法在控制台完成，需联系阿里云获取数据后再导入 Knowledge（原 RAG）表格库。新项目请直接使用表格类知识库替代样例库。

### 插件

插件是工具（API）的集合，分官方、第三方和自定义三类。官方插件包括 Python 代码解释器（`code_interpreter`）、计算器（`calculator`）、图片生成（`text_to_image`）、夸克搜索（`quark_search`）、生成二维码（`generate_qrcode`）、GitHub 搜索等，部分免费、部分限时免费需申请开通。夸克搜索仅检索网页标题、关键词和摘要，**不支持访问网页详情**。

自定义插件流程：创建插件（填写名称、描述、插件 URL、可选鉴权）→ 添加工具（工具路径对应独立 API，同插件下工具共用域名）→ 调试发布 → 在应用中关联。插件描述直接影响模型的调用判断，应使用清晰的自然语言。

首次访问插件页面需授权服务关联角色 `AliyunServiceRoleForSFMAccessCloudAPI`；RAM 子账号需主账号先授予 `ram:CreateServiceLinkedRole` 权限（Condition 限定 `ram:ServiceName` 为 `cloundapi-access.sfm.aliyuncs.com`），否则报错 140052。参见 [官方和第三方插件](../../raw/application-user-guide/agent-development/llm-application/plug-in/plugins.md)。

## 调用与运维

### CLI 调用

```bash
bl app list                                              # 浏览已发布的应用
bl app call --app-id <应用ID> --prompt "生成本周运营周报大纲"
```

任意命令追加 `--help` 查看完整参数。CLI 安装与配置参见阿里云百炼 CLI 文档，更多命令见 [使用 CLI](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-cli.md)。

### 异步任务与任务中心

以异步模式调用智能体或工作流时，系统立即返回 Task ID，任务在后台执行。[任务中心](../../raw/application-user-guide/agent-development/llm-application/flow-agent-task-center.md) 展示 Task ID、状态、输入输出（JSON，含 token 用量）、来源（智能体/工作流/组件）、渠道、创建与更新时间，可按 Task ID 搜索。

任务状态：进行中（未调度、已调度、执行中、等待中统一显示）、成功、失败、已取消、已停止、已删除。**异步任务提交与同步调用共享单应用 QPS 配额**。

### 发布与分享

- **发布为组件**：供其他工作流通过应用组件节点复用。
- **UI 设计器**：集成魔笔低代码能力，拖放组件构建网页 UI，支持钉钉/企业微信一键登录及 OIDC、OAuth 2.0；开发环境免费发布，生产环境可绑定自定义域名。从已有应用创建 UI 后体验链接有效期 24 小时。
- **前提**：百炼应用、API Key 与 UI 设计必须归属**同一业务空间**。工作流应用若含 File 类型自定义参数，需在 UI 设计器中指定 `{{{file_name:files[0]}}}`（替换为实际变量名）才能读取上传文件。
- 通过分享链接产生的费用由应用创建者 UID 承担。

## 排查建议

1. 工作流无结果或变量不符预期：先在**测试应用**中逐节点检查输入输出。
2. 调用超时：核对 API 节点超时（默认 5 秒）、FC 节点固定 60 秒等限制，长耗时任务改用异步调用或 MA 异步任务节点。
3. MCP / 插件报"工具调用错误"：检查必填参数是否齐全、格式是否符合工具定义（如时区应为 `Asia/Shanghai`）。
4. FC / AppFlow 下拉框无服务：确认已创建服务、Region 一致、账号属同一主账号；必要时刷新页面重新添加节点。
5. 需要托管会话、独立沙箱和长时任务运行时，使用 Managed Agent 而非普通智能体应用。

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


