# cli capabilities

阿里云百炼 CLI（`bl`）将模型调用、训练部署、Agent 基础设施与平台管理四类能力封装为终端命令，覆盖从文本对话到多模态生成、从数据集上传到模型部署的完整链路。本页汇总各能力域的命令入口、关键参数与使用约束，便于开发者快速定位所需子命令；任意命令追加 `--help` 可查看完整参数说明。

## 能力总览

CLI 能力按四个域组织，详见 [能力参考](../../raw/cli/capabilities.md)：

| 能力域 | 主要命令前缀 | 覆盖范围 |
| --- | --- | --- |
| 模型调用 | `bl text` / `image` / `video` / `speech` / `vision` / `batch` / `decision` | 文本与全模态、图像、视频、语音、视觉理解、批量推理、决策判定 |
| 模型训练与部署 | `bl dataset` / `finetune` / `deploy` / `cmodel` / `eval` | 数据集、微调、部署、自定义模型导入、评测 |
| Agent 基础设施 | `bl managed-agent` / `flow-agent` / `knowledge` / `memory` / `search` / `mcp` / `connector` / `sandbox` / `agents security` / `parsex` | Agent 生命周期、应用与工作流、知识库、记忆、搜索、MCP、连接器、沙箱、安全、文档解析 |
| 平台管理与工具 | `bl usage` / `monitor` / `log` / `alert` / `auth` / `config` | 用量配额、可观测性、鉴权与配置 |

## 模型调用

### 文本对话与全模态

```bash
bl text chat --message "通义千问是什么？"
bl text chat --batch --model qwen-plus --message "你好" --timeout 3600
```

关键参数（见 [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md)）：

- `--api <chat|responses>`：默认 `chat`；`--model` 默认 `qwen3.8-max`。
- `--message`（可重复，支持 `role:` 前缀）或 `--messages-file`（`-` 表示 stdin）。
- `--max-tokens`（默认 4096）、`--temperature`（(0.0, 2.0]）、`--top-p`。
- `--enable-thinking [true|false]` 与 `--thinking-budget`（默认 4096）控制推理模式。
- `--tool`（JSON 或文件路径）与 `--builtin-tool`（`web_search`、`web_extractor`、`code_interpreter`、`web_search_image`、`image_search`）。
- `--stream` 在 TTY 中默认开启；`--prime` + `--workspace-id` 使用工作空间专属 Endpoint。

约束：`--batch` 强制非流式，不能与 `--prime`、`--api responses`、`--stream` 同用；总超时默认 300 秒，`--timeout` 取值 60–3600 秒。Prime 模式必须显式指定模型且仅支持 Chat Completions API。`--builtin-tool` 在 Chat API 下仅映射 `web_search`/`code_interpreter`。

### 图像、视频与语音

| 命令 | 用途 | 默认模型 |
| --- | --- | --- |
| `bl image generate` / `edit` | 文生图、指令编辑、多图融合 | `qwen-image-3.0` |
| `bl video generate` / `ref` / `retalk` / `style` | 文/图生视频、参考生视频、口型与风格 | `wan3.0-video` |
| `bl speech synthesize` / `recognize` | TTS、ASR、热词表 | `qwen-audio-3.1-tts-flash` |

常用参数：`--prompt`、`--negative-prompt`、`--size`（比例或像素）、`--n`（最多 6）、`--seed`、`--watermark`（默认 true）、`--async`（直接返回任务 ID）、`--concurrent`、`--out-dir` / `--download`、`--poll-interval`（图像默认 3 秒，视频默认 5 秒）。视频侧另有 `--resolution`（720P/1080P，默认 1080P）、`--duration`（默认 5 秒）、`--last-frame`（首尾帧模式）、`--file`（仅 `wan3.0-video`，与 `--image`/`--last-frame` 互斥）。语音侧可用 `--list-voices` 列出音色，`--format`（mp3/pcm/wav/opus）、`--rate`、`--pitch`、`--instruction`、`--enable-ssml`、`--stream`（原始 PCM 输出到 stdout）。

> **注意**：`--model auto` 通过 MCP 自动路由 AIGC 模型，只接受 MCP 工具支持的参数；传入 `--seed`、`--watermark`、`--async`、`--prime` 等不兼容参数会直接返回用法错误，**不会回退到 REST 调用**。TTS 使用 CosyVoice 音色时必须显式指定 `cosyvoice-v3-flash`；流式输出 JSON 时需用 `--out` 保存音频，避免数据混流。

### 视觉理解与 OCR

```bash
bl vision describe --image photo.jpg
bl vision describe --image invoice.png --ocr-task document_parsing --output json
```

不带 `--ocr-task` 时走 Qwen-VL（默认 `qwen3-vl-plus`）返回自然语言描述；传入后切换到 DashScope 原生 OCR 接口（默认 `qwen-vl-ocr`），支持 `advanced_recognition`、`key_information_extraction`、`table_parsing`、`document_parsing`、`formula_recognition`、`text_recognition`、`multi_lan` 七种任务。图片最短边须 >10px，视频仅支持 mp4/mov/avi/mkv/webm。详见 [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md)。

### 批量推理与决策模型

异步文件批量任务的典型流程（[批量推理](../../raw/cli/capabilities/model-invocation/batch.md)）：

```bash
bl batch convert --file input.csv --model qwen-plus --output-file input.jsonl
bl batch create --file input.jsonl
bl batch get --batch-id <batch-id> --follow
bl batch download --batch-id <batch-id> --csv
```

`convert` 本地执行无需鉴权，仅支持文本与 Embedding 字段映射，多模态/多轮输入需自行编写 JSONL；ID 始终按字符串处理。`--completion-window` 支持 24h–7d（24–336 小时，默认 24h）。

> **注意**：同步单请求 `bl text chat --batch` 与异步文件批量 `bl batch create/get/download` 是两条独立路径，不要混用。CSV 中的 ID 列在电子表格软件里应设为文本格式，否则前导零会丢失。

决策模型 `bl decision` 返回 `choice`/`noul`/`score` 及概率，适合工单分类、意图判断、风险分级。必须提供 Workspace ID，支持 `cn-beijing`（默认）与 `ap-southeast-1`，API Key 需与地域匹配；单次请求建议不超过 16 个问题。`--state` 始终按字符串发送，对象/数组请用 `--state-file` 或 `--request-file`（后者会自动移除 `label`、`target`，可直接复用训练样本）。

## 模型训练与部署

- **数据集**：`bl dataset upload` / `validate`，支持 `.jsonl` 与含 `data.jsonl` 清单的 `.zip`，自动识别 `chatml`、`dpo`、`cpt`、`decision`、`tts`、`image`、`video` 七种 Schema。上限：文本/CPT/decision/TTS 300MB，图像/视频 ZIP 1GB。`--full-validate` 逐行 `JSON.parse`，`--no-validate` 跳过预检（不推荐）。上传走 OpenAI 兼容 `/compatible-mode/v1/files` 以保留 `purpose` 标签。
- **微调**：按模态选择 `bl finetune text|audio|image|video create`。文本支持 `sft`、`sft-lora`、`dpo`、`dpo-lora`、`cpt`；`--datasets` 接受 file-id、本地路径（先校验再上传）或 `oss://` 挂载（服务端原地读取，不做本地校验）。LoRA 超参 `--lora-rank`/`--lora-alpha`/`--lora-dropout`，Checkpoint 策略 `--save-strategy`/`--save-steps`/`--save-total-limit`。
- **部署**：`bl deploy text|audio|image create`，计费方案 `--plan lora|ptu|mu`。文本与图像默认 `lora`（按 Token），音频默认 `mu`。`plan=ptu` 时 `--charge-type`、`--input-tpm`、`--output-tpm` 必填，容量单位 kTPM（1 kTPM = 1000 Tokens/分钟）。
- **模型导入**：`bl cmodel base-models` / `import` / `watch` / `list`。OSS Bucket 需带 `bailian-datahub-access=read` 标签，不支持归档类存储与 SSE-KMS；`--object-key` 必须以 `/` 结尾且非根目录。
- **评测**：`bl eval benchmark list|get`、`bl eval baseline create`、自定义任务、维度、报告与排行榜，需 Console 鉴权。

> **注意**：创建部署会购买或开通资源并产生费用，基线评测同样会产生推理 Token 费用。删除类高危操作未加 `--yes` 会被阻断（退出码 7）。模型导入目前仅在北京地域开放，且固定调用北京公共 DashScope Endpoint，不使用 Profile 的 Base URL；当前产品版本实际只支持 LoRA 权重，提交 `full` 可能被服务端拒绝。

## Agent 基础设施

| 能力 | 入口命令 | 要点 |
| --- | --- | --- |
| Managed Agent | `bl managed-agent init/validate/apply` | 以 `agents.yaml` 声明式部署，管理 Agents、Environments、Skills、Vaults、Deployments、Sessions、Memory Stores、Webhooks |
| Flow Agent | `bl flow-agent call/list/get/create` | `call` 需 API Key，管理类命令需 Console 鉴权；`--session-id` 多轮、`--pipeline-ids` 知识库、`--biz-params` 工作流变量 |
| Knowledge | `bl knowledge search/chat` | 通过 `--agent-id` 调用已发布检索/问答服务，`--agent-version beta` 调试草稿 |
| Memory | `bl memory add/search/profile ...` | 必须提供 Workspace ID，API Key 须属同一业务空间 |
| 联网搜索 | `bl search web` | `--mode model`（默认，模型联网作答）或 `mcp`（返回 pages 列表） |
| MCP & Skill | `bl mcp list/get/tools/call` | `--target server.tool`，`--arg k=v` 与 `--json` 合并（`--arg` 优先） |
| Connector | `bl connector tools/schema/call` | 三步流程：发现工具 → 查入参 → 执行；授权在控制台完成 |
| Sandbox | `bl sandbox list/get/create` | 仅 `cn-beijing`，首次使用需完成 SLR 授权；凭据默认脱敏 |
| Security | `bl agents security overview/alerts` | 固定统计最近 24 小时，地域固定 `cn-beijing` |
| ParseX | `bl parsex parse/extract submit/result` | 提交立即返回 `data.biz_id`，用 `result --follow` 等待 |

限流示例：记忆库 API 为账号级限流，`add` 120 QPM、`search` 300 QPM、全部接口合计 3000 QPM；收到 HTTP 429 应退避重试，两次调用间隔至少 1 秒。

> **注意**：Token Plan 订阅 Key 无法授权 `bl search web --mode mcp`，请使用默认的 model 模式。`--count` 与 `--list-tools` 也仅在 MCP 模式下有效。

## 平台管理与工具

- **用量与配额**：`bl usage free`（免费额度，`--expiring`、`--sort`）、`stats`、`summary`、`freetier`（免费额度耗尽自动停止，默认启用，`--off` 关闭）、`token-plan`（月度配额比例与重置时间）。
- **监控与日志**：`bl monitor overview/models`、`bl log`、`bl alert`。需先 `bl auth login --console` 并分别开通监控/日志投递服务。`monitor` 与 `alert history` 默认查最近 7 天，`log` 默认最近 1 小时；`--start-time`/`--end-time` 支持 ISO 日期或毫秒时间戳。业务结果默认 JSON，即使 Profile 配为 text。
- **鉴权与配置**：`bl auth login --api-key <key>` 用于模型调用；`--console`、`--open-api`、`--oauth` 用于控制台/OpenAPI，多种凭证可共存。OAuth 需 CLI ≥ 2.16.0，无浏览器环境用 `--no-browser` 并把完整回调 URL 粘回同一会话。全局参数可前置（如 `bl --config token-plan auth status`），命令专属参数须放在命令路径之后。

凭证解析优先级：`--api-key` > `DASHSCOPE_API_KEY` > `bl auth login` 当前激活 Profile。Workspace 解析优先级：`--workspace-id` > `BAILIAN_WORKSPACE_ID` > 配置项 `workspace_id`。Base URL 优先级：`--base-url` > `DASHSCOPE_BASE_URL` > Profile `base_url`。

> **注意**：OAuth 登录不会创建模型 API Key，模型调用仍需单独配置；OAuth 凭据以明文保存在配置目录 `oauth/` 下，请勿共享或备份到不受保护的位置，可用 `bl auth logout --aliyun` 撤销。该方式是交互式人工授权，不适用于无人值守 CI。

## 通用约定与注意事项

1. **本地文件自动上传**：所有接受文件 URL 的参数同样接受本地路径，CLI 自动上传至临时存储，有效期 48 小时，无需手动托管。
2. **帮助与预览**：任意命令追加 `--help`；`--dry-run` 仅预览不执行（Connector 的 `--dry-run` 不按 schema 校验入参）。
3. **输出控制**：`--output text|json`、`--quiet`、`--verbose`（打印 HTTP 详情）、`--timeout`。
4. **高危操作确认**：删除、部署等需 `--yes`，否则退出码 7。
5. **地域限制**：模型导入、Sandbox、AgentStudio Security 目前均限定 `cn-beijing`；决策模型支持 `cn-beijing` 与 `ap-southeast-1`。

> **注意**：各能力页的核实基准版本并不一致——文本对话与联网搜索为 bl 2.8.4，图像/视频/语音/批量为 bl 2.8.0（`video retalk`/`style`、TTS 默认模型为 2.12.0），视觉理解为 2.18.0，微调与部署为 2.16.0，数据集与评测为 2.17.0，Managed Agent 部分能力补充至 2.20.0，而决策模型、Security、Sandbox 仍停留在 2.5.1 / 2.2.1。使用较新 CLI 时，低基准页面的参数可能已扩展或变更，请以 `--help` 的实际输出为准。

## 来源文档

- [能力参考](../../raw/cli/capabilities.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/capabilities)
- [模型调用](../../raw/cli/capabilities/model-invocation.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/model-invocation)
- [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/image)
- [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/text-chat)
- [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/video)
- [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/speech)
- [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/vision)
- [批量推理](../../raw/cli/capabilities/model-invocation/batch.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/batch)
- [决策模型](../../raw/cli/capabilities/model-invocation/decision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/decision)
- [模型训练与部署](../../raw/cli/capabilities/training-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/training-deployment)
- [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/dataset)
- [模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune-deploy)
- [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune)
- [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/deploy)
- [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/cmodel)
- [模型评测](../../raw/cli/capabilities/training-deployment/eval.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/eval)
- [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/managed-agent)
- [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/agent-infrastructure)
- [Flow Agent](../../raw/cli/capabilities/agent-infrastructure/flow-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/flow-agent)
- [Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/rag)
- [Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/memory)
- [联网搜索](../../raw/cli/capabilities/agent-infrastructure/web-search.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/web-search)
- [MCP & Skill](../../raw/cli/capabilities/agent-infrastructure/mcp-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/mcp-skill)
- [Connector](../../raw/cli/capabilities/agent-infrastructure/connector.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/connector)
- [Security](../../raw/cli/capabilities/agent-infrastructure/security.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/security)
- [Sandbox](../../raw/cli/capabilities/agent-infrastructure/sandbox.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/sandbox)
- [ParseX 文档解析](../../raw/cli/capabilities/agent-infrastructure/parsex.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/parsex)
- [平台管理与工具](../../raw/cli/capabilities/platform-management.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/platform-management)
- [监控、日志与告警](../../raw/cli/capabilities/platform-management/monitor-log-alert.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/monitor-log-alert)
- [用量与配额](../../raw/cli/capabilities/platform-management/usage-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/usage-quota)
- [配置与工具](../../raw/cli/capabilities/platform-management/config.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/config)


