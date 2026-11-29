# capabilities

阿里云百炼平台提供覆盖文本、多模态、语音、视频、决策、知识增强与基础设施的全栈 AI 能力，通过 CLI 统一接口调用。所有能力均基于模型 API 封装，支持同步/异步、流式/批量、鉴权与工作空间隔离。开发者可按需组合使用，无需关注底层服务编排细节。

## 支持的模型与功能

百炼 CLI 支持以下核心能力类别，每类对应独立命令空间：

- **文本与全模态对话**：`bl text chat`（OpenAI 兼容 Chat Completions）、`bl omni`（Qwen-Omni 多模态输入+语音输出）  
- **多模态生成与理解**：`bl image generate/edit`（Qwen-Image）、`bl video generate/ref`（wan3.0-video）、`bl vision describe`（Qwen-VL 图像/视频理解）、`bl speech synthesize/recognize`（TTS/ASR）  
- **结构化决策**：`bl decision`（Workspace 专属 Endpoint，返回 `choice`/`noul`/`score` 及置信度）  
- **异步批量推理**：`bl batch convert/create/get/download`（CSV → JSONL → 异步任务，独立于同步 `--batch` 模式）  
- **Agent 基础设施**：`bl knowledge search/chat`（RAG）、`bl memory add/search`（[长期记忆](../concepts/long-term-memory.md)）、`bl mcp call`（MCP 工具调用）、`bl flow-agent call`（智能体应用调用）  
- **模型生命周期管理**：`bl finetune text create`（文本微调）、`bl deploy text create`（部署）、`bl cmodel import`（自定义模型导入）  
- **文档与安全治理**：`bl parsex parse/extract`（ParseX 文档解析）、`bl agents security alerts`（安全告警）、`bl sandbox create`（沙箱实例）  

> **注意**：文档中 `bl text chat --batch` 与 `bl batch create` 功能存在概念混淆——前者是**单次同步 Batch Chat 请求**（仍为实时 API 调用），后者是**异步文件批量任务**（后台队列处理）。二者不兼容，详见 [批量推理](../../raw/cli/capabilities/model-invocation/batch.md) 和 [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md)。

## 关键参数

通用参数（如 `--api-key`, `--workspace-id`, `--output json`）适用于绝大多数命令。以下为高频关键参数：

| 参数 | 说明 | 示例值 | 适用命令 |
|------|------|--------|----------|
| `--model <id>` | 显式指定模型 ID；未指定时取默认值（如 `qwen3.8-max`） | `qwen3-vl-plus`, `wan3.0-video` | 所有模型调用命令 |
| `--workspace-id <id>` | Workspace 专属 Endpoint 必填（决策、知识库、记忆等） | `ws_xxx` | `bl decision`, `bl knowledge search`, `bl memory add` |
| `--enable-search <bool>` | 启用模型内置联网搜索（仅限白名单模型如 `qwen3.8-max`） | `true`, `false` | `bl text chat`, `bl search web --mode model` |
| `--async` / `--stream` | `--async` 返回任务 ID（异步），`--stream` [流式输出](../concepts/streaming-output.md) Token/音频 | `--async`, `--stream` | `bl image generate`, `bl speech synthesize`, `bl text chat` |
| `--tool <json>` | 注入工具定义（JSON 或文件路径），用于[函数调用](../concepts/function-calling.md)或 MCP 集成 | `'{"type":"web_search"}'` | `bl text chat`, `bl mcp call` |

> **注意**：`--model auto` 在图像/视频/语音命令中启用 MCP 自动路由，但会**拒绝不兼容参数**（如 `--seed`, `--watermark`, `--prime`），直接报错而非回退，详见 [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md) 和 [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md)。

## 使用方式

1. **认证配置**：先执行 `bl auth login --api-key <key>` 完成鉴权；Workspace 相关命令需额外设置 `BAILIAN_WORKSPACE_ID` 或传 `--workspace-id`  
2. **单次调用**：直接运行命令（如 `bl text chat --message "你好"`）  
3. **异步任务**：对支持 `--async` 的命令（如 `bl image generate --async`），后续用 `bl <subcmd> get --id <task-id>` 查询状态  
4. **批量处理**：  
   - 文件批量：`bl batch convert --file input.csv --model qwen-plus && bl batch create --file input.jsonl`  
   - 多请求并发：`bl image generate --concurrent 4 --prompt "cat"`  
5. **Agent 集成**：  
   - RAG 检索：`bl knowledge search --query "RAG原理" --agent-id aid-xxx`  
   - 记忆写入：`bl memory add --user-id u123 --messages '[{"role":"user","content":"喜欢科幻"}]' --profile-schema p789`  
   - MCP 调用：`bl mcp call --target market-cmapi00073529.SmartStockSelection --query "ROE>15%"`  

## 限制和注意事项

- **地域限制**：决策模型、模型导入（`bl cmodel`）、沙箱（`bl sandbox`）、ParseX 仅支持 `cn-beijing`；部分能力（如 `bl decision`）也支持 `ap-southeast-1`，需显式传 `--region`  
- **配额与限流**：  
  - 记忆库 API 有账号级限流（add 120 QPM, search 300 QPM, 总计 3000 QPM），HTTP 429 需退避重试（间隔 ≥1s）[Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md)  
  - Token Plan Key **无法授权 MCP 模式**，`bl search web --mode mcp` 必须使用普通 API Key  
- **文件处理**：CLI 接受本地路径（自动上传至临时存储，有效期 48 小时），但 `bl parsex parse submit` **仅接受 HTTP(S) URL**，不支持本地文件直传  
- **高危操作防护**：删除类命令（如 `bl dataset delete`, `bl memory delete`, `bl cmodel delete`）默认阻断执行，必须显式追加 `--yes`  
- **版本兼容性**：各命令基准版本不同（如 `bl decision` 以 2.5.1 为基准，`bl text chat` 以 2.8.4 为基准），参数行为以实际 CLI 版本为准；建议定期更新 CLI 并查阅 `--help` 输出

## 来源文档

- [模型调用](../../raw/cli/capabilities/model-invocation.md)
- [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md)
- [决策模型](../../raw/cli/capabilities/model-invocation/decision.md)
- [批量推理](../../raw/cli/capabilities/model-invocation/batch.md)
- [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md)
- [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md)
- [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md)
- [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md)
- [模型训练与部署](../../raw/cli/capabilities/training-deployment.md)
- [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md)
- [模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md)
- [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md)
- [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md)
- [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md)
- [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md)
- [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md)
- [Flow Agent](../../raw/cli/capabilities/agent-infrastructure/flow-agent.md)
- [Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md)
- [联网搜索](../../raw/cli/capabilities/agent-infrastructure/web-search.md)
- [Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md)
- [MCP & Skill](../../raw/cli/capabilities/agent-infrastructure/mcp-skill.md)
- [Security](../../raw/cli/capabilities/agent-infrastructure/security.md)
- [Sandbox](../../raw/cli/capabilities/agent-infrastructure/sandbox.md)
- [ParseX 文档解析](../../raw/cli/capabilities/agent-infrastructure/parsex.md)
- [监控、日志与告警](../../raw/cli/capabilities/platform-management/monitor-log-alert.md)
- [配置与工具](../../raw/cli/capabilities/platform-management/config.md)
- [用量与配额](../../raw/cli/capabilities/platform-management/usage-quota.md)
- [平台管理与工具](../../raw/cli/capabilities/platform-management.md)


