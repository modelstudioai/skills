# agent development llm application

Flow Agent 是阿里云百炼的可视化应用开发平台，提供**智能体应用**（零代码，自然语言配置）与**工作流应用**（低代码，节点编排）两种形态，并通过知识库检索、插件/MCP 工具调用、记忆等能力补齐大模型在私有知识、实时信息与固定流程上的短板。本文面向开发者，汇总应用类型、模型与节点关键参数、调用方式以及各类限制，便于快速选型和落地。整体能力地图见 [概述](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-introduction.md)。

## 应用类型与扩展能力

| 应用类型 | 配置方式 | 适用场景 |
| --- | --- | --- |
| 智能体应用（Agent 2.0） | 自然语言配置，知识库/MCP 统一为工具，由模型自主规划调用顺序 | 智能客服、知识问答、任务助理、复杂多步规划 |
| 工作流应用 | 可视化节点编排，执行链路稳定可复现 | 报告生成、订单处理、多步骤审批 |

Agent 2.0 相比 Agent 1.0 的核心差异是「统一工具 + 自主规划」，并完整展示每轮「规划-执行-反思」链路；无旧版依赖时优先选新版，详见 [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/agent-development/llm-application/new-single-agent-application.md)。

扩展能力：

- **文件问答**：全文引用、切片检索（RAG）、自定义处理三种模式，控制台侧对应「预解析文件」开关与知识库关联配置。
- **Prompt**：提示词模板管理、自动优化（免费，单次输入上限 10000 字符）、反馈优化。
- **插件**：官方插件（`code_interpreter`、`calculator`、`quark_search`、`text_to_image`、`generate_qrcode` 等）、三方插件与自定义插件。
- **任务中心**：查看异步调用产生的后台任务状态、输入输出与 token 用量。

## 模型选择与关键参数

### 智能模式与指定模型

智能模式含 AUTO / 性能 / 均衡 / 经济四档，均需手动选定档位；AUTO 会按每轮请求的任务复杂度与上下文长度动态路由：简单任务→经济，中等任务→均衡，复杂任务→性能；上下文超过 200K token 时至少路由到性能档。计费上，AUTO 按统一刊例价计费（与实际路由模型无关），固定档位按该档位计费。指定模型时建议选工具调用能力强的模型（如 `千问-Max` 系列）。

> **注意**：[0代码构建私有知识问答应用](../../raw/_short/build-knowledge-base-qa-assistant-without-coding-117468a8b3869dc4.md) 将「智能模式」描述为平台自动选模型，且创建入口写作「引用智能体」；Agent 2.0 文档明确四档由用户手动选定、入口为「创建智能体」。以 Agent 2.0 文档与控制台实际界面为准。

### 通用模型参数（大模型/意图分类/参数提取/智能体创建/群组节点）

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| 最长回复长度 | 1024 | 输出最大 token 数，不含提示词 |
| top_p | 0.80 | 多样性 |
| temperature | 0.70 | 随机性 |
| enable_thinking | 开启 | 深度思考；不支持思考的模型不可配置 |
| thinking_budget | 4000 | 思维链最大输出 token |
| result_format | message | 返回格式 |
| enable_search | 关闭 | 联网搜索，模型不支持时不显示该项 |

参数细节见 [大模型节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/llm-node.md)。智能体应用侧还可配置最长回复长度、温度系数与 `enable_thinking`。

## 工作流节点与关键阈值

节点按基础、工具、逻辑、变量、数据、智能体、云资源分类。常用节点的关键取值：

| 节点 | 关键参数与限制 |
| --- | --- |
| 大模型节点 | 单次模式支持记忆/重试/异常处理；批量模式不支持。批处理次数上限 1–100（默认 50），并行 1–10（默认 5） |
| 循环节点 | 串行；数组循环次数取最短数组长度；指定次数 1–1000；中间变量跨轮传递，终止条件在每轮开始前检查 |
| 批处理节点 | 并行；次数上限默认 30，并行数默认 5；**不支持嵌套循环/批处理**，体内不支持流程输出节点 |
| 知识库节点 | 调用方式：必定调用 / 智能调用（需知识库描述）/ 旧版调用（topK 1–50，默认 10）；支持文档、表格、图片三类与二次过滤 |
| 意图分类节点 | 最多 60 个意图，含兜底「其他」分支；单选/多选；快速/效果两种思考模式 |
| 智能体创建节点 | 运行期临时智能体，不生成独立应用；知识库最多 5 个，检索片段数 1–20（默认 5） |
| 智能体群组节点 | 仅可调度**已发布**智能体；群组名 ≤20 字符，子智能体描述 ≤200 字符；输出 `result.agResult` / `result.agProcess` |
| API 节点 | GET/POST/PUT/PATCH/DELETE；超时 1–120 秒（默认 5）；重试默认开启，次数 1–10（默认 5），间隔 300–10000 ms（默认 300） |
| 脚本节点 | JavaScript（V8 / ES2022）或 Python；重试默认关闭，次数默认 3、间隔默认 500 ms |
| 插件节点 | 一个节点仅一个工具；重试默认关闭，次数默认 3、间隔默认 1000 ms |
| MCP 节点 | 一个节点仅一个工具；输出 `result.content`、`result.isError` |
| 函数计算节点 | 仅杭州/北京/上海/深圳；超时固定 60 秒不可改；账号需同主账号 |
| AppFlow 节点 | 需先创建连接流；不支持流式输出 |
| 流程输出节点 | 中间输出，可多个；内容仅供对话展示，**不可被下游引用** |

> **注意**：批处理次数上限与并行数在「批处理节点」（默认 30 / 5）与「大模型节点批量模式」（默认 50 / 5，范围 1–100 与 1–10）中默认值不同，配置时以所在节点面板为准。另见 [批处理节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/batch-node.md)。

## 输入输出与变量

- 开始节点预置变量：`query`（String，用户输入）、`historyList`（Array，对话历史）、`imageList`（Array，图片列表）。后两者不在面板显示，需在支持记忆的节点中选择「自定义缓存」引用。
- 自定义变量类型：String、Number、Boolean、Object、File、Array；变量名仅字母/数字/下划线且不能以数字开头。
- 变量引用格式 `${节点名.变量名}`，在输入框键入 `/` 唤出变量选择器。
- 记忆：本节点缓存（记忆轮次 1–50，默认 3）或自定义缓存（如 `historyList`）。
- 结束节点：文本输出或 JSON 输出，每个工作流仅一个；**流式输出仅对文本输出生效，JSON 输出不支持流式**。
- 多分支汇聚时用变量处理节点的「聚合分组」取非空值，避免下游空值报错；写回会话变量/内置变量/循环中间变量用变量赋值节点。

> **注意**：[变量处理节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/variable-processing-node.md) 中「返回最后一个非空的值」示例（var1="值1"、var2 空、var3="值3"）标注输出为"值2"，与策略描述不符，实际应返回 var3；此外该节点的「结果返回」开关标注即将下线，新应用请勿依赖。

## 文件解析限制

| 节点 | 单文件上限 | 列表解析 | 格式 |
| --- | --- | --- | --- |
| 文档解析 | 150 MB，≤1.5 万页 | 不支持 | pdf/doc/docx/ppt/pptx/md/txt；Excel 走 xlsx/xls/xlsm |
| 图片解析 | 20 MB | 支持 | png/jpg/jpeg/bmp/gif |
| 音频解析 | 512 MB | 不支持 | aac/amr/flac/flv/m4a/mp3/mpeg/ogg/opus/wav/webm/wma |
| 视频解析 | 512 MB | 不支持 | mp4/mkv/avi/mov/wmv |

文档、音频、视频解析及图片的「大模型文档解析」暂不计费；图片选择「Qwen VL 解析」会产生 Qwen-VL 模型调用费用。视频关键帧 `fileUrl` 为带签名的临时链接，有有效期，需及时转存。

## 使用方式

1. **控制台**：在「我的应用」创建智能体或工作流 → 配置模型/提示词/知识库/工具 → 右侧对话框测试 → 发布。工作流调试优先看节点输入输出。
2. **CLI**：`bl app list` 浏览已发布应用，`bl app call --app-id <应用ID> --prompt "..."` 调用，任意命令加 `--help`。见 [使用 CLI](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-cli.md)。
3. **API**：发布后通过应用调用 API 集成；异步调用立即返回 Task ID，在任务中心按 Task ID 查询状态（进行中/成功/失败/已取消/已停止/已删除）。异步提交与同步调用**共享单应用 QPS 配额**。
4. **组件复用**：智能体或工作流可发布为组件，供其他应用通过「应用组件节点」接入；输入输出由组件定义，必填参数未配置无法保存或运行。
5. **托管 Agent**：需要托管会话、独立沙箱与长时任务时，用 MA 同步执行节点（阻塞等待，超时按分钟配置）或 MA 异步任务节点（提交后不阻塞，结果在任务中心查询）。

## 限制与注意事项

- **脚本节点无公网**：沙箱内禁止 HTTP/HTTPS 请求与 DNS 解析，外部调用请改用 API / 插件 / MCP 节点。
- **地域**：文件问答相关文档仅适用于中国大陆版（北京地域）。
- **插件授权**：首次访问插件页面需授权服务关联角色 `AliyunServiceRoleForSFMAccessCloudAPI`；RAM 用户需主账号先授予 `ram:CreateServiceLinkedRole`（Condition 限定 `cloundapi-access.sfm.aliyuncs.com`），否则报错 140052。
- **云资源账号一致性**：FC / AppFlow 的服务或连接流必须与百炼登录账号同主账号，且 Region 匹配，否则下拉列表为空。
- **分享渠道版本限制**：魔笔 UI、钉钉、微信、组件、音视频实时互动等分享渠道仅 **Agent 1.0** 支持；**Agent 2.0 仅支持 API 调用**。分享链接产生的费用由应用创建者 UID 承担。参见 [分享智能体应用](../../raw/application-user-guide/agent-development/llm-application/application-publishing-and-sharing/share-an-application.md)。

> **注意**：Prompt 样例库已停止维护、控制台入口下线，推荐迁移到 Knowledge（原 RAG）表格库。但 [Prompt 样例库迁移到 Knowledge（原RAG） 表格库](../../raw/_short/migrate-sample-library-prompt-to-rag-table-libra-df8b12048e91db96.md) 的「步骤 1 导出数据」已无法在控制台完成，需先联系阿里云获取数据；既有样例仍可在提示词管理的反馈优化中「从样例库选择」使用。迁移到表格库时建议关闭 `answer` 字段的「参与检索」，以贴近旧版仅按问题列匹配的效果。

- **计费提示**：模型调用按所选模型/档位计费；Prompt 自动优化免费；部分官方插件与 MCP 服务为「限时免费，需申请开通」，上线前请核对最新计费口径。

## 来源文档

- [Flow Agent](../../raw/application-user-guide/agent-development/llm-application.md) · [官网](https://help.aliyun.com/zh/model-studio/llm-application)
- [开始使用](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/llm-application-start-using)
- [概述](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-introduction)
- [0代码构建私有知识问答应用](../../raw/_short/build-knowledge-base-qa-assistant-without-coding-117468a8b3869dc4.md) · [官网](https://help.aliyun.com/zh/model-studio/build-knowledge-base-qa-assistant-without-coding)
- [使用 CLI](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-cli)
- [工作流应用](../../raw/application-user-guide/agent-development/llm-application/workflow-application.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow-application)
- [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/agent-development/llm-application/new-single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/new-single-agent-application)
- [概述](../../raw/application-user-guide/agent-development/llm-application/workflow-application/introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/introduction)
- [循环节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/loop-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/loop-node)
- [批处理节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/batch-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/batch-node)
- [流程输出节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/process-output-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/process-output-node)
- [大模型节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/llm-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/llm-node)
- [知识库节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/knowledge-base-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/knowledge-base-node)
- [意图分类节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/intent-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/intent-node)
- [参数提取节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/parameter-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/parameter-extraction-node)
- [开始和结束节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/start-end-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/start-end-node)
- [多模态生成节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/multimodal-generation-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/multimodal-generation-node)
- [智能体创建节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/agent-create-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/agent-create-node)
- [条件判断节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/conditional-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/conditional-node)
- [智能体群组节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/agent-group-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/agent-group-node)
- [API节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/api-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/api-node)
- [函数计算节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/fc-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/fc-node)
- [MCP节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/mcp-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/mcp-node)
- [脚本节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/script-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/script-node)
- [插件节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/plugin-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/plugin-node)
- [变量处理节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/variable-processing-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/variable-processing-node)
- [AppFlow节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/appflow-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/appflow-node)
- [文档解析节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/document-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/document-extraction-node)
- [变量赋值节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/variable-assignment-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/variable-assignment-node)
- [图片解析节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/image-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/image-extraction-node)
- [音频解析节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/audio-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/audio-extraction-node)
- [视频解析节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/video-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/video-extraction-node)
- [数据连接器节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/data-connector-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/data-connector-node)
- [记忆库节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/memory-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/memory-node)
- [MA 同步执行节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/ma-sync-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/ma-sync-node)
- [任务中心](../../raw/application-user-guide/agent-development/llm-application/flow-agent-task-center.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-task-center)
- [MA 异步任务节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/ma-async-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/ma-async-node)
- [文件问答](../../raw/application-user-guide/agent-development/llm-application/file-q-a.md) · [官网](https://help.aliyun.com/zh/model-studio/file-q-a)
- [Prompt](../../raw/application-user-guide/agent-development/llm-application/prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt)
- [使用Prompt样例库优化模型输出](../../raw/application-user-guide/agent-development/llm-application/prompt/prompt-sample-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-sample-optimization)
- [Prompt 样例库迁移到 Knowledge（原RAG） 表格库](../../raw/_short/migrate-sample-library-prompt-to-rag-table-libra-df8b12048e91db96.md) · [官网](https://help.aliyun.com/zh/model-studio/migrate-sample-library-prompt-to-rag-table-library)
- [Prompt自动优化](../../raw/application-user-guide/agent-development/llm-application/prompt/optimize-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/optimize-prompt)
- [插件](../../raw/application-user-guide/agent-development/llm-application/plug-in.md) · [官网](https://help.aliyun.com/zh/model-studio/plug-in)
- [插件概述](../../raw/application-user-guide/agent-development/llm-application/plug-in/plug-in-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/plug-in-overview)
- [官方和第三方插件](../../raw/application-user-guide/agent-development/llm-application/plug-in/plugins.md) · [官网](https://help.aliyun.com/zh/model-studio/plugins)
- [自定义插件](../../raw/application-user-guide/agent-development/llm-application/plug-in/custom-plug-ins.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-plug-ins)
- [分享智能体应用](../../raw/application-user-guide/agent-development/llm-application/application-publishing-and-sharing/share-an-application.md) · [官网](https://help.aliyun.com/zh/model-studio/share-an-application)
- [使用智能体或工作流作为组件](../../raw/_short/use-agent-or-workflow-as-component-a59370bbdacc9838.md) · [官网](https://help.aliyun.com/zh/model-studio/use-agent-or-workflow-as-component)
- [应用组件节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/component-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/component-node)
- [应用调用](../../raw/application-user-guide/agent-development/llm-application/bailian-application-calling.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-application-calling)
- [调用智能体应用](../../raw/_short/call-single-agent-application-7bb88312c0915edf.md) · [官网](https://help.aliyun.com/zh/model-studio/call-single-agent-application)
- [UI设计器](../../raw/application-user-guide/agent-development/llm-application/application-publishing-and-sharing/ui-designer.md) · [官网](https://help.aliyun.com/zh/model-studio/ui-designer)
- [调用工作流应用](../../raw/application-user-guide/agent-development/llm-application/bailian-application-calling/invoke-workflow-application.md) · [官网](https://help.aliyun.com/zh/model-studio/invoke-workflow-application)
- [应用限流](../../raw/application-user-guide/agent-development/llm-application/bailian-application-calling/flow-agent-rate-limiting.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-rate-limiting)
- [应用的自定义参数传递](../../raw/_short/pass-through-of-application-parameters-1967bbe8cc08ce9f.md) · [官网](https://help.aliyun.com/zh/model-studio/pass-through-of-application-parameters)
- [权限管理](../../raw/_short/application-permission-management-overview-120c7de0a1f705a5.md) · [官网](https://help.aliyun.com/zh/model-studio/application-permission-management-overview)
- [权限管理](../../raw/application-user-guide/agent-development/llm-application/application-permission-management.md) · [官网](https://help.aliyun.com/zh/model-studio/application-permission-management)
- [应用发布与分享](../../raw/application-user-guide/agent-development/llm-application/application-publishing-and-sharing.md) · [官网](https://help.aliyun.com/zh/model-studio/application-publishing-and-sharing)


