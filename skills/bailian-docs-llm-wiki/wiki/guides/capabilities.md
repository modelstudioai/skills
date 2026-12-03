# capabilities

百炼平台提供覆盖文本、多模态、语音、决策、Agent 基础设施及平台管理的全栈 AI 能力，通过 CLI 统一命令接口调用。所有能力均基于 API Key 鉴权，支持同步/异步、流式/批量、本地/云端多种交互模式，并深度集成工作空间（Workspace）隔离与 Prime Endpoint 专属路由机制。核心能力按模态与场景组织，模型调用是基础，Agent 基础设施与平台治理构成上层支撑。

## 支持的模型/功能

百炼 CLI 支持以下六大类模型调用能力：

- **文本与全模态对话**：`bl text chat` 支持 OpenAI 兼容的 Chat Completions API，可启用联网搜索（`--enable-search`）、思考模式（`--enable-thinking`）及工具调用；`bl omni` 提供文本输入+音频输出的 Qwen-Omni 全模态交互 [原文标题](../../raw/cli/capabilities/model-invocation/text-chat.md)。
- **多模态生成与理解**：`bl image generate/edit` 支持文生图与图编辑（Qwen-Image / Wan 2.x）；`bl video generate/ref` 支持文/图/视频生视频（wan3.0-video 等）；`bl vision describe` 支持图像/视频内容描述（Qwen-VL）[原文标题](../../raw/cli/capabilities/model-invocation/image.md)。
- **语音处理**：`bl speech synthesize`（TTS）支持多音色、SSML 及流式 PCM 输出；`bl speech recognize`（ASR）支持多语言同步/异步识别 [原文标题](../../raw/cli/capabilities/model-invocation/speech.md)。
- **结构化决策**：`bl decision` 调用 Workspace 专属决策模型，返回 `choice`/`noul`/`score` 等类型化结果，适用于工单分类、意图判断等确定性场景 [原文标题](../../raw/cli/capabilities/model-invocation/decision.md)。
- **Agent 基础设施**：涵盖 Managed Agent（IaC 方式部署）、Flow Agent（应用/工作流调用）、Knowledge（RAG 检索/问答）、Memory（长期记忆）、MCP & Skill（工具编排）、Connector（企业系统连接）、Sandbox（安全沙箱）等完整链路 [原文标题](../../raw/cli/capabilities/agent-infrastructure.md)。
- **平台级能力**：包括模型微调（`bl finetune text/audio/image/video create`）、模型部署（`bl deploy text/audio/image create`）、模型导入（`bl cmodel import`）、用量监控（`bl usage`/`bl monitor`）及安全治理（`bl agents security`）。

> **注意**：文档中 `bl video ref` 的参数说明在文档 5 中被截断（末尾为 `--ref-video <url>`），实际可用参数需以 `bl video ref --help` 输出为准；该不完整信息不影响 CLI 运行时行为，但开发者应以运行时帮助为准。

## 关键参数

通用关键参数贯穿多数命令，体现平台统一设计原则：

- **身份与路由**：`--workspace-id`（或 `BAILIAN_WORKSPACE_ID`）用于 Workspace 专属 Endpoint 解析；`--prime` 启用 Prime 模式，仅限 Chat Completions API；`--base-url` / `DASHSCOPE_BASE_URL` 优先级最高。
- **模型控制**：`--model <id>` 显式指定模型（如 `qwen3.8-max`, `qwen-image-3.0`, `fun-asr`）；`--model auto` 启用 MCP 自动路由，但会拒绝不兼容参数（如 `--seed`、`--async`）并直接报错，**不会回退到 REST 调用**（见 [原文标题](../../raw/cli/capabilities/model-invocation/image.md)、[原文标题](../../raw/cli/capabilities/model-invocation/video.md)）。
- **输入处理**：所有接受 URL 的参数（如 `--image`, `--file-url`）均支持本地路径，CLI 自动上传至临时存储（有效期 48 小时）。
- **异步与批量**：`--async` 返回任务 ID；`bl batch` 系列命令专用于 CSV→JSONL 转换与异步批量任务管理；`--batch`（在 `bl text chat` 中）表示单次同步 Batch Chat 请求，与流式、Prime 模式互斥。
- **输出控制**：`--stream` 启用流式响应（TTY 默认开启）；`--output json` 强制 JSON 输出；`--out <path>` 指定文件保存路径。

## 使用方式

1. **初始化鉴权**：使用 `bl auth login --api-key <key>` 或 `--console` 完成认证，配置 `BAILIAN_WORKSPACE_ID` 环境变量或 `bl config set workspace_id <id>`。
2. **单次调用**：选择对应子命令，例如：
   ```bash
   bl text chat --message "解释量子计算" --model qwen3-plus
   bl image generate --prompt "赛博朋克风格的城市夜景" --size 1024x1024
   bl knowledge chat --message "产品售后政策有哪些？" --agent-id aid-xxx
   ```
3. **批量/异步任务**：
   - 文件批量：`bl batch convert --file input.csv --model qwen-plus && bl batch create --file input.jsonl`
   - 视频异步：`bl video generate --prompt "日落海滩" --async`
4. **Agent 工作流**：先通过 `bl flow-agent list` 获取 `app-id`，再调用 `bl flow-agent call --app-id <id> --prompt <text>`。
5. **调试与验证**：所有命令支持 `--help`；`bl managed-agent validate` 可离线校验配置；`bl dataset validate` 可本地验证数据集格式。

## 限制和注意事项

- **地域与 Endpoint**：决策模型、Sandbox、模型导入（`bl cmodel`）当前**仅支持 `cn-beijing` 地域**；Memory、ParseX 等依赖 Workspace 专属 API，必须显式提供 `--workspace-id`。
- **配额与限流**：Memory API 有账号级限流（add 120 QPM, search 300 QPM, 总计 3000 QPM），HTTP 429 时需退避重试（间隔 ≥1 秒）；Token Plan 订阅 Key **无法授权 MCP 模式**，联网搜索需用 `--mode model` [原文标题](../../raw/cli/capabilities/agent-infrastructure/web-search.md)。
- **参数兼容性**：`--model auto` 模式下，不兼容参数（如 `--seed`, `--watermark`, `--prime`）将直接报错，**不会自动降级**；`--batch` 在 `bl text chat` 中禁止与 `--stream`, `--prime`, `--api responses` 共存。
- **文件与存储**：CLI 自动上传的本地文件有效期为 48 小时；上传数据集（`.jsonl`/`.zip`）有容量上限（文本类 ≤300MB，图像/视频 ZIP ≤1GB）；OSS 导入模型要求 Bucket 带 `bailian-datahub-access=read` 标签且不使用归档存储。
- **安全与高危操作**：删除类命令（`bl dataset delete`, `bl cmodel delete`, `bl memory delete`）默认阻断执行，必须显式添加 `--yes`；`bl auth logout --console` 仅清除控制台凭证，不触碰 API Key。

## 来源文档

- [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md)
- [模型调用](../../raw/cli/capabilities/model-invocation.md)
- [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md)
- [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md)
- [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md)
- [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md)
- [批量推理](../../raw/cli/capabilities/model-invocation/batch.md)
- [决策模型](../../raw/cli/capabilities/model-invocation/decision.md)
- [模型训练与部署](../../raw/cli/capabilities/training-deployment.md)
- [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md)
- [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md)
- [模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md)
- [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md)
- [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md)
- [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md)
- [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md)
- [Flow Agent](../../raw/cli/capabilities/agent-infrastructure/flow-agent.md)
- [Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md)
- [联网搜索](../../raw/cli/capabilities/agent-infrastructure/web-search.md)
- [MCP & Skill](../../raw/cli/capabilities/agent-infrastructure/mcp-skill.md)
- [Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md)
- [Connector](../../raw/cli/capabilities/agent-infrastructure/connector.md)
- [Sandbox](../../raw/cli/capabilities/agent-infrastructure/sandbox.md)
- [Security](../../raw/cli/capabilities/agent-infrastructure/security.md)
- [平台管理与工具](../../raw/cli/capabilities/platform-management.md)
- [ParseX 文档解析](../../raw/cli/capabilities/agent-infrastructure/parsex.md)
- [监控、日志与告警](../../raw/cli/capabilities/platform-management/monitor-log-alert.md)
- [配置与工具](../../raw/cli/capabilities/platform-management/config.md)
- [用量与配额](../../raw/cli/capabilities/platform-management/usage-quota.md)


