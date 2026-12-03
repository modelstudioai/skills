# capabilities

百炼平台的 capabilities 指 CLI 工具所支持的全部模型调用、基础设施管理与平台治理能力集合。它覆盖从基础模型推理（文本、多模态、语音、视频）到高级 Agent 基础设施（RAG、Memory、MCP、Connector）、模型生命周期（训练、部署、导入）及可观测性（监控、用量、安全）的完整技术栈。所有能力均通过统一 `bl` 命令前缀提供，遵循 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)设计，并深度集成百炼自研 MCP 路由与 Workspace 专属 Endpoint。

## 支持的模型/功能

百炼 CLI 提供开箱即用的全模态模型调用能力，按任务类型组织为以下核心功能域：

- **文本与全模态对话**：支持 `bl text chat`（标准文本对话）和 `bl omni`（文本输入 + 音频输出的 Qwen-Omni 多模态交互），兼容 OpenAI Chat Completions API，支持 `--enable-search` 内置联网搜索与 `--tool` 工具调用 [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md)。
- **AIGC 生成与编辑**：覆盖图像（`bl image generate/edit`）、视频（`bl video generate/ref/style/retalk`）、语音（`bl speech synthesize/recognize`）三大模态，所有命令均支持本地文件路径（CLI 自动上传至临时存储）与异步模式（`--async`）[图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md)。
- **视觉理解与解析**：`bl vision describe` 支持单图/多图/长视频内容描述与问答；`bl parsex` 提供 PDF/Office/音视频的结构化解析与 Schema 驱动字段抽取 [ParseX 文档解析](../../raw/cli/capabilities/agent-infrastructure/parsex.md)。
- **Agent 基础设施**：包括 Managed Agent（IaC 方式管理 AgentStudio 全资源）、Flow Agent（智能体应用与工作流调用）、Knowledge（RAG 检索/问答）、Memory（长期记忆写入与检索）、MCP & Skill（模型上下文协议服务编排）、Connector（企业系统连接器工具调用）等 [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md)。
- **模型生命周期管理**：涵盖数据集管理（`bl dataset upload/validate`）、模型微调（`bl finetune text/audio/image/video create`）、模型部署（`bl deploy text/audio/image create`）及自定义模型导入（`bl cmodel import`）[模型训练与部署](../../raw/cli/capabilities/training-deployment.md)。
- **平台治理与可观测性**：提供用量统计（`bl usage stats/free/token-plan`）、监控（`bl monitor overview/models`）、日志（`bl log inference/list`）、安全告警（`bl agents security alerts`）及沙箱环境（`bl sandbox create/list`）等运维能力 [平台管理与工具](../../raw/cli/capabilities/platform-management.md)。

> **注意**：`bl decision`（决策模型）明确要求使用 Workspace 专用 Endpoint 并指定 `--workspace-id`，而 `bl knowledge search/chat` 和 `bl flow-agent call` 等 Agent 相关命令也强制依赖 `--workspace-id` 或 `BAILIAN_WORKSPACE_ID`。但部分文档（如 [决策模型](../../raw/cli/capabilities/model-invocation/decision.md)）未强调该参数对 `bl vision describe` 的必要性，实际调用中若未配置 workspace，`bl vision describe` 可能因鉴权失败返回 401；建议所有涉及业务空间隔离的能力均显式传入 `--workspace-id`。

## 关键参数

CLI 命令广泛复用一组标准化、高内聚的关键参数，确保跨能力域的一致体验：

- **身份与路由**：`--api-key`（模型 API Key）、`--workspace-id`（业务空间 ID，影响 Endpoint 解析与权限边界）、`--base-url`（覆盖默认 API 地址）、`--region`（地域，如 `cn-beijing`）。
- **输入处理**：`--message` / `--messages-file`（文本对话消息）、`--prompt`（AIGC 提示词）、`--image` / `--video` / `--url`（多模态输入，均支持本地路径自动上传）、`--file` / `--input-file-id`（批量任务输入）。
- **模型控制**：`--model`（模型 ID，如 `qwen3.8-max`、`qwen-image-3.0`）、`--voice`（TTS 音色）、`--function`（图像编辑功能类型）、`--agent-id`（RAG/Flow Agent 服务 ID）。
- **输出与性能**：`--stream`（流式响应）、`--async`（异步任务提交）、`--out-dir` / `--out`（结果保存路径）、`--max-tokens` / `--temperature` / `--top-p`（LLM 采样参数）、`--n`（生成数量）、`--seed`（随机种子）。
- **工程化支持**：`--dry-run`（预览不执行）、`--output json/text`（格式化输出）、`--config <name>`（Profile 切换）、`--timeout`（请求超时）。

## 使用方式

所有能力均通过 `bl <category> <subcommand>` 分层调用，典型流程如下：

1. **初始化与鉴权**：运行 `bl auth login --api-key <your-key>` 完成模型 API 认证；如需访问 Workspace 隔离资源（如 Knowledge、Decision、Sandbox），必须设置 `--workspace-id` 或 `BAILIAN_WORKSPACE_ID` 环境变量。
2. **单次调用**：直接执行命令，例如 `bl text chat --message "你好"` 或 `bl image generate --prompt "山水画"`。
3. **批量处理**：对 CSV 数据，先用 `bl batch convert` 转为 JSONL，再用 `bl batch create` 提交异步任务；对大规模 AIGC 生成，使用 `--concurrent <n>` 并行发送请求。
4. **Agent 编排**：通过 `bl mcp list/tools/call` 发现并调用 MCP 服务；用 `bl connector tools/schema/call` 链式调用企业连接器；以 `bl knowledge search --agent-id <aid>` 或 `bl flow-agent call --app-id <appid>` 触发 RAG 或智能体应用。
5. **模型生命周期**：`bl dataset upload` → `bl finetune text create` → `bl deploy text create` 形成端到端微调部署流水线；`bl cmodel import` 用于引入外部 LoRA 模型。

> **注意**：`--model auto` 参数在 `bl image generate`、`bl video generate` 和 `bl speech synthesize` 中均被支持，但其行为存在关键差异：当启用 `--model auto` 时，CLI 会通过 MCP 自动路由模型，**且严格拒绝所有非 MCP 标准参数**（如 `--seed`、`--watermark`、`--prime`）。而 `bl text chat` 的 `--model auto` 未在原始文档中明确定义，实际行为可能回退或报错；开发者应避免在 `auto` 模式下混用参数，详见 [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md) 和 [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md)。

## 限制和注意事项

- **地域与 Endpoint 约束**：决策模型、Sandbox、模型导入（`bl cmodel`）等能力**仅在北京地域（`cn-beijing`）可用**；`bl cmodel` 命令固定调用北京公共 DashScope Endpoint，不使用 Profile 的 `base_url` [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md)。
- **配额与限流**：Memory API 有账号级硬限流（add 120 QPM、search 300 QPM，合计 3000 QPM），HTTP 429 时需退避重试（间隔 ≥1 秒）；批量任务（`bl batch`）的完成窗口为 24–336 小时，且受模型与服务配额限制 [Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md)。
- **文件与数据约束**：`bl dataset upload` 对文本/CPT/decision/TTS 数据集上限为 300MB，图像/视频 ZIP 上限为 1GB；`bl batch convert` 仅支持文本与 Embedding 的 CSV→JSONL 映射，多模态或多轮输入需手写 JSONL [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md)。
- **安全与高危操作**：`bl cmodel delete`、`bl memory delete`、`bl knowledge delete` 等删除命令**默认阻断执行**，必须显式追加 `--yes` 才生效（退出码 7）；`bl deploy text create` 创建部署会触发计费，需谨慎确认 [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md)。
- **版本兼容性**：`bl decision` 命令以 bl 2.5.1 为基准，而 `bl finetune text create` 以 bl 2.16.0 为基准，不同能力模块的 CLI 版本要求差异较大；升级 CLI 后，应重新验证关键命令（如 `--batch`、`--prime`）的行为是否符合预期。

## 来源文档

- [模型调用](../../raw/cli/capabilities/model-invocation.md)
- [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md)
- [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md)
- [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md)
- [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md)
- [批量推理](../../raw/cli/capabilities/model-invocation/batch.md)
- [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md)
- [决策模型](../../raw/cli/capabilities/model-invocation/decision.md)
- [模型训练与部署](../../raw/cli/capabilities/training-deployment.md)
- [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md)
- [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md)
- [模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md)
- [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md)
- [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md)
- [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md)
- [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md)
- [Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md)
- [Flow Agent](../../raw/cli/capabilities/agent-infrastructure/flow-agent.md)
- [MCP & Skill](../../raw/cli/capabilities/agent-infrastructure/mcp-skill.md)
- [Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md)
- [联网搜索](../../raw/cli/capabilities/agent-infrastructure/web-search.md)
- [Connector](../../raw/cli/capabilities/agent-infrastructure/connector.md)
- [Security](../../raw/cli/capabilities/agent-infrastructure/security.md)
- [Sandbox](../../raw/cli/capabilities/agent-infrastructure/sandbox.md)
- [ParseX 文档解析](../../raw/cli/capabilities/agent-infrastructure/parsex.md)
- [平台管理与工具](../../raw/cli/capabilities/platform-management.md)
- [监控、日志与告警](../../raw/cli/capabilities/platform-management/monitor-log-alert.md)
- [用量与配额](../../raw/cli/capabilities/platform-management/usage-quota.md)
- [配置与工具](../../raw/cli/capabilities/platform-management/config.md)


