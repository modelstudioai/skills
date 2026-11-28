# capabilities

百炼平台的 capabilities 指 CLI 工具所支持的全部模型调用、智能体基础设施、训练部署及平台管理能力集合。它覆盖文本、多模态、语音、视觉、决策等推理能力，以及 Agent 编排、知识库、记忆、沙箱等上下文增强能力，并提供用量监控、配额管理、安全治理等平台级功能。所有能力均通过标准化命令接口暴露，面向开发者提供一致、可脚本化的操作体验。

## 支持的模型与功能

百炼 CLI 支持全模态模型调用与专用能力服务，按使用场景可分为以下几类：

- **基础模型推理**：包括文本对话（`bl text chat`）、全模态交互（`bl omni`）、图像生成与编辑（`bl image generate/edit`）、视频生成与编辑（`bl video generate/ref/style/retalk`）、语音合成（`bl speech synthesize`）与识别（`bl speech recognize`）、视觉理解（`bl vision describe`）及决策模型（`bl decision`）。其中决策模型需显式指定 `--workspace-id` 并仅支持 `cn-beijing` 和 `ap-southeast-1` 地域 [决策模型](../../raw/cli/capabilities/model-invocation/decision.md)。
- **Agent 基础设施**：涵盖 Managed Agent（声明式部署）、Flow Agent（可视化工作流）、Knowledge（RAG 知识库）、Memory（[长期记忆](../concepts/long-term-memory.md)）、联网搜索（`bl search web`）、MCP & Skill（工具编排）、Sandbox（代码执行沙箱）、Security（安全告警）及 ParseX（文档/音视频结构化解析）[Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md)。
- **训练与部署**：支持文本、音频、图像、视频四类模态的微调（`bl finetune <modality> create`），自定义模型导入（`bl cmodel import`），以及对应模态的模型部署（`bl deploy <modality> create`）。
- **平台管理**：包括用量与配额查询（`bl usage *`）、监控日志告警（`bl monitor/log/alert`）、配置与鉴权（`bl auth/config`）等运维能力。

> **注意**：`bl image generate` 和 `bl video generate` 均支持 `--model auto` 路由模式，但该模式下不兼容 `--seed`、`--watermark`、`--async` 等参数，且不会回退到 REST 调用，而是直接报错 [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md)。

## 关键参数

不同能力模块共享部分通用参数，同时具备领域专属参数：

- **全局参数**：所有子命令均支持 `--output <json|text>`、`--timeout <s>`、`--dry-run`、`--verbose` 及凭证控制（`--api-key`、`--base-url`、`--workspace-id`）。`--workspace-id` 可通过环境变量 `BAILIAN_WORKSPACE_ID` 或配置项统一设置。
- **模型调用通用参数**：
  - `--model <id>`：指定模型 ID，多数命令有默认值（如 `qwen3.8-max`、`qwen-image-3.0`）；
  - `--stream`：启用流式响应（TTY 中默认开启），但与 `--batch`、`--prime` 等互斥；
  - `--enable-search <true|false>`：控制内置联网搜索（仅 Chat Completions API），白名单模型（如 `qwen3.8-max`）默认开启。
- **批量与异步任务参数**：
  - `--async`：立即返回任务 ID，不等待完成（适用于 `bl image/video generate`、`bl parsex parse submit`）；
  - `--concurrent <n>`：并行请求数量（默认为 1）；
  - `--poll-interval <s>`：轮询间隔（如 `bl image generate` 默认 3 秒，`bl video generate` 默认 5 秒）。
- **Agent 相关参数**：
  - `--app-id` / `--agent-id` / `--kb-id`：标识应用、检索服务或知识库；
  - `--session-id` / `--memory-id`：用于多轮对话与[长期记忆](../concepts/long-term-memory.md)上下文绑定；
  - `--pipeline-ids`：指定 RAG 检索时使用的知识库 Pipeline。

## 使用方式

所有能力均通过 `bl <category> <subcommand>` 分层命令调用，典型流程如下：

1. **认证准备**：运行 `bl auth login --api-key <key>` 完成鉴权；若涉及 Workspace（如 `bl decision`、`bl memory`），需设置 `BAILIAN_WORKSPACE_ID`。
2. **单次调用**：例如 `bl text chat --message "你好"` 发起同步对话；`bl image generate --prompt "猫在火星"` 生成图片。
3. **批量/异步任务**：
   - 先用 `bl batch convert` 将 CSV 转为 JSONL；
   - 再用 `bl batch create --file input.jsonl` 提交异步任务；
   - 最后用 `bl batch get --batch-id <id> --follow` 跟踪并 `bl batch download` 获取结果 [批量推理](../../raw/cli/capabilities/model-invocation/batch.md)。
4. **Agent 编排**：
   - 使用 `bl flow-agent call --app-id <id> --prompt <text>` 调用已发布应用；
   - 使用 `bl knowledge search --query <text> --agent-id <id>` 进行 RAG 检索；
   - 使用 `bl mcp call --target <server.tool>` 直接调用 MCP 工具。
5. **平台运维**：如 `bl usage stats --days 30` 查用量，`bl monitor overview --model qwen3-max` 查监控。

## 限制和注意事项

- **地域与 Endpoint 限制**：
  - 决策模型、Sandbox、模型导入（`bl cmodel`）当前仅支持 `cn-beijing` 地域；
  - `bl cmodel` 导入固定调用北京地域公共 Endpoint，不使用 Profile 的 `base_url`；
  - `bl search web --mode mcp` 要求 [Token](../concepts/token.md) Plan 订阅 Key 不可用，必须使用默认 model 模式。
- **文件处理限制**：
  - 所有接受本地路径的参数（如 `--image`、`--file`）会自动上传至临时存储（有效期 48 小时），但 `bl parsex parse submit` **仅接受 HTTP(S) URL**，不支持本地文件上传。
- **配额与限流**：
  - Memory API 有账号级限流：`add` 120 QPM、`search` 300 QPM，合计 3000 QPM；收到 429 时需退避重试（≥1 秒间隔）；
  - Batch 任务完成窗口为 24–336 小时（`--completion-window`），超时将失败。
- **模型兼容性**：
  - `--model auto` 模式严格限定参数集，传入不支持参数（如 `--seed`）将直接报错，**不会自动降级**；
  - Prime 模式（`--prime`）要求显式指定 `--model`，且仅支持 Chat Completions API；
  - `bl text chat --batch` 与 `bl batch create` 是两类独立机制：前者是单次同步 Batch 请求，后者是异步批量任务，不可混用。

## 来源文档

- [模型调用](../../raw/cli/capabilities/model-invocation.md)
- [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md)
- [批量推理](../../raw/cli/capabilities/model-invocation/batch.md)
- [决策模型](../../raw/cli/capabilities/model-invocation/decision.md)
- [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md)
- [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md)
- [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md)
- [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md)
- [模型训练与部署](../../raw/cli/capabilities/training-deployment.md)
- [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md)
- [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md)
- [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md)
- [模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md)
- [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md)
- [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md)
- [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md)
- [Flow Agent](../../raw/cli/capabilities/agent-infrastructure/flow-agent.md)
- [Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md)
- [Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md)
- [联网搜索](../../raw/cli/capabilities/agent-infrastructure/web-search.md)
- [Sandbox](../../raw/cli/capabilities/agent-infrastructure/sandbox.md)
- [MCP & Skill](../../raw/cli/capabilities/agent-infrastructure/mcp-skill.md)
- [Security](../../raw/cli/capabilities/agent-infrastructure/security.md)
- [用量与配额](../../raw/cli/capabilities/platform-management/usage-quota.md)
- [平台管理与工具](../../raw/cli/capabilities/platform-management.md)
- [配置与工具](../../raw/cli/capabilities/platform-management/config.md)
- [监控、日志与告警](../../raw/cli/capabilities/platform-management/monitor-log-alert.md)
- [ParseX 文档解析](../../raw/cli/capabilities/agent-infrastructure/parsex.md)


