# capabilities

百炼平台的 capabilities 指 CLI 工具所支持的全部模型调用、基础设施管理与平台治理能力集合。它覆盖从基础模型推理（文本、多模态、语音、图像、视频）到高级 Agent 基础设施（Memory、Knowledge、MCP、Sandbox）、训练部署流水线，以及用量监控、安全治理等全栈功能。所有能力均通过统一 `bl` 命令前缀提供，遵循 [OpenAI 兼容接口](../concepts/openai-compatibility.md)设计原则，并深度集成百炼专属工作空间（Workspace）与 Prime Endpoint 机制。

## 支持的模型/功能

百炼 CLI 提供开箱即用的全模态模型调用能力，按任务类型组织为以下核心类别：

- **文本与全模态对话**：支持 `bl text chat`（标准文本对话）、`bl omni`（文本输入+音频输出的 Qwen-Omni 多模态交互），并内置联网搜索（`--enable-search`）与工具调用（`--tool`）能力 [原文标题](../../raw/cli/capabilities/model-invocation/text-chat.md)  
- **视觉理解**：通过 `bl vision describe` 对图像或视频进行内容描述与问答，支持自定义 prompt，底层调用 `qwen3-vl-plus` 等视觉大模型  
- **图像生成与编辑**：`bl image generate`（文生图）、`bl image edit`（图生图/指令编辑），支持尺寸、负向提示词、水印、异步模式等完整控制参数  
- **视频生成与编辑**：`bl video generate`（文/图生视频）、`bl video ref`（参考生视频）、`bl video retalk`（口型驱动），支持首尾帧控制（`--last-frame`）与多主体引用  
- **语音合成与识别**：`bl speech synthesize`（TTS，支持 SSML、音色、语速/音高调节）、`bl speech recognize`（ASR，支持说话人分离 `--diarization`）  
- **决策模型**：`bl decision` 面向结构化判定场景（如工单分类、风险分级），返回 `choice`/`noul`/`score` 及置信度，**必须指定 `--workspace-id`** 并使用 Workspace 专属 Endpoint [原文标题](../../raw/cli/capabilities/model-invocation/decision.md)  
- **批量推理**：`bl batch` 系列命令（`convert`/`create`/`get`/`download`）用于 CSV → JSONL 转换、异步批量任务提交与结果下载，与同步 `bl text chat --batch` 严格区分  
- **Agent 基础设施**：涵盖 Managed Agent（IaC 式部署）、Flow Agent（应用/工作流调用）、Knowledge（RAG 检索/问答）、Memory（长期记忆写入与检索）、MCP & Skill（外部服务编排）、Sandbox（安全执行环境）、ParseX（文档/音视频结构化解析）等完整 Agent 开发栈  
- **模型训练与部署**：`bl finetune`（文本/音频/图像/视频微调）、`bl deploy`（模型服务化部署，支持 lora/ptu/mu 计费方案）、`bl cmodel`（OSS 自定义模型导入）  
- **平台治理**：`bl usage`（用量与配额查询）、`bl monitor`/`bl log`（可观测性）、`bl agents security`（安全告警）、`bl config`（鉴权与 Profile 管理）

> **注意**：`bl video generate --model auto` 与 `bl image generate --model auto` 均通过 MCP 自动路由，但二者**不兼容参数不同**：`video generate --model auto` 明确拒绝 `--seed`、`--watermark`、`--prime`、`--async`；而 `image generate --model auto` 拒绝 `--seed`、`--watermark`、`--async` —— `--prime` 在图像命令中未被列为不兼容项，存在潜在矛盾，建议显式指定模型 ID 以确保行为一致 [原文标题](../../raw/cli/capabilities/model-invocation/video.md)

## 关键参数

CLI 命令广泛采用标准化、可组合的关键参数，开发者应重点关注以下通用与高频参数：

- **身份与路由**：`--workspace-id`（必需于 Decision、Memory、Knowledge、Sandbox 等 Workspace 专属服务）、`--api-key`（可覆盖环境变量 `DASHSCOPE_API_KEY`）、`--base-url`（优先级最高，覆盖 Profile 配置）、`--region`（仅 Decision 和部分旧命令使用，新命令倾向由 `--base-url` 或 Workspace 推导）  
- **输入处理**：所有接受 `<url-or-path>` 的参数（如 `--image`, `--file-url`, `--messages-file`）**均支持本地路径**，CLI 自动上传至临时存储（有效期 48 小时），无需手动托管 [原文标题](../../raw/cli/capabilities/model-invocation/image.md)  
- **异步控制**：`--async`（立即返回任务 ID）、`--poll-interval`（轮询间隔，默认 3–5 秒）、`--concurrent <n>`（并行请求数）、`--follow`（阻塞等待完成）  
- **模型与配置**：`--model <id>`（显式指定模型，Prime 模式强制要求）、`--prompt`/`--system`（对话上下文）、`--negative-prompt`（AIGC 负向提示）、`--seed`（复现性）、`--watermark`（水印开关）  
- **输出控制**：`--output <format>`（全局，text/json）、`--stream`（流式响应，TTY 默认开启）、`--out <path>`（文件保存）、`--download <path>`（视频/图片专用）  
- **安全与调试**：`--dry-run`（预览不执行）、`--verbose`（打印 HTTP 详情）、`--quiet`（静默模式）、`--yes`（高危操作确认）

## 使用方式

典型工作流遵循“准备 → 调用 → 管理”三阶段：

1. **准备环境**：  
   - 执行 `bl auth login --api-key <your-key>` 完成鉴权  
   - （可选）设置 `BAILIAN_WORKSPACE_ID` 环境变量或通过 `bl config set workspace_id <id>` 配置默认 Workspace  

2. **调用能力**：  
   - 单次请求：`bl text chat --message "你好" --model qwen-plus`  
   - 异步批量：  
     ```bash
     bl batch convert --file input.csv --model qwen-plus --output-file input.jsonl  
     bl batch create --file input.jsonl  
     bl batch get --batch-id <id> --follow  
     bl batch download --batch-id <id> --csv  
     ```  
   - Agent 调用：`bl flow-agent call --app-id abc123 --prompt "查订单状态"`  
   - 知识库检索：`bl knowledge search --query "RAG原理" --agent-id aid-xxx`  

3. **管理与观测**：  
   - 查询用量：`bl usage summary --days 30`  
   - 查看监控：`bl monitor overview --days 7 --model qwen-plus`  
   - 检查安全：`bl agents security alerts --risk-level high`  

## 限制和注意事项

- **地域与 Endpoint 约束**：Decision、Sandbox、ParseX、cmodel（模型导入）等能力**仅在北京地域（cn-beijing）可用**；`--region` 参数在多数新命令中已弃用，应依赖 `--base-url` 或 Workspace 自动推导  
- **认证隔离**：Console 鉴权（`bl auth login --console`）与 API Key 鉴权（`bl auth login --api-key`）凭证独立；`bl flow-agent list` 等控制台命令需 Console 凭证，而 `bl text chat` 等模型调用需 API Key  
- **配额与限流**：Memory API 有账号级硬限流（add 120 QPM, search 300 QPM, 总计 3000 QPM），HTTP 429 响应需退避重试（≥1 秒间隔）；Token Plan 订阅 Key **无法授权 MCP 模式**，必须使用 `--mode model` [原文标题](../../raw/cli/capabilities/agent-infrastructure/web-search.md)  
- **文件大小限制**：数据集上传有严格上限（SFT/DPO 文本 ≤200MB，CPT ≤300MB，媒体 ZIP ≤2GB）；视频生成 `--duration` 最长 10 秒（文档未明示，但实测超限报错）  
- **高危操作防护**：`bl memory delete`、`bl knowledge delete`、`bl cmodel delete` 等删除命令**未加 `--yes` 会阻断执行（退出码 7）**，务必先 `--dry-run` 验证  
- **版本兼容性**：Memory 命令在 CLI 2.5.0 版本有不兼容变更；`bl dataset upload` 使用 OpenAI 兼容 `/compatible-mode/v1/files` Endpoint 以保留 `purpose` 标签，避免使用 DashScope 原生 `/api/v1/files`

## 来源文档

- [模型调用](../../raw/cli/capabilities/model-invocation.md)
- [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md)
- [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md)
- [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md)
- [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md)
- [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md)
- [批量推理](../../raw/cli/capabilities/model-invocation/batch.md)
- [决策模型](../../raw/cli/capabilities/model-invocation/decision.md)
- [模型训练与部署](../../raw/cli/capabilities/training-deployment.md)
- [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md)
- [模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md)
- [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md)
- [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md)
- [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md)
- [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md)
- [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md)
- [Flow Agent](../../raw/cli/capabilities/agent-infrastructure/flow-agent.md)
- [Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md)
- [Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md)
- [联网搜索](../../raw/cli/capabilities/agent-infrastructure/web-search.md)
- [MCP & Skill](../../raw/cli/capabilities/agent-infrastructure/mcp-skill.md)
- [Sandbox](../../raw/cli/capabilities/agent-infrastructure/sandbox.md)
- [Security](../../raw/cli/capabilities/agent-infrastructure/security.md)
- [平台管理与工具](../../raw/cli/capabilities/platform-management.md)
- [ParseX 文档解析](../../raw/cli/capabilities/agent-infrastructure/parsex.md)
- [用量与配额](../../raw/cli/capabilities/platform-management/usage-quota.md)
- [配置与工具](../../raw/cli/capabilities/platform-management/config.md)
- [监控、日志与告警](../../raw/cli/capabilities/platform-management/monitor-log-alert.md)


