# cli capabilities

阿里云百炼 CLI（命令名 `bl`）把百炼平台的模型调用、训练部署、Agent 基础设施与平台管理能力封装为终端命令，可用于脚本化调用与自动化运维。能力按四大类组织：模型调用、模型训练与部署、Agent 基础设施、平台管理与工具，索引见 [能力参考](../../raw/cli/capabilities.md)。本文汇总各命令组的用途、关键参数、鉴权要求与常见限制，具体参数以 `bl <command> --help` 为准。

## 能力总览

| 能力域 | 命令前缀 | 典型用途 |
| --- | --- | --- |
| 模型调用 | `bl text` / `image` / `video` / `speech` / `vision` / `batch` / `decision` | 文本与全模态对话、AIGC 生成、语音、视觉理解、批量推理、类型化判定 |
| 训练与部署 | `bl dataset` / `finetune` / `deploy` / `cmodel` / `eval` | 数据集校验上传、微调、部署与容量、自定义模型导入、评测 |
| Agent 基础设施 | `bl managed-agent` / `flow-agent` / `knowledge` / `memory` / `search` / `mcp` / `connector` / `sandbox` / `agents security` / `parsex` | Agent 生命周期、知识库、记忆、MCP/技能、连接器、沙箱、安全、文档解析 |
| 平台管理与工具 | `bl usage` / `monitor` / `log` / `alert` / `auth` / `config` | 用量配额、可观测、鉴权与 Profile、文件上传等 |

## 模型调用

入口见 [模型调用](../../raw/cli/capabilities/model-invocation.md)。

### 文本对话与全模态

```bash
bl text chat --message "通义千问是什么？"
bl text chat --batch --model qwen-plus --message "你好" --timeout 3600
```

关键参数（详见 [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md)）：

- `--api <chat|responses>`：默认 `chat`；`--model` 默认 `qwen3.8-max`。
- `--message`（可重复，支持 `role:` 前缀）或 `--messages-file`（`-` 读 stdin）、`--system`。
- 采样与长度：`--max-tokens`（默认 4096）、`--temperature`（0.0–2.0]、`--top-p`。
- 推理控制：`--enable-thinking [true|false]`、`--thinking-budget`（默认 4096）。
- 工具：`--tool <json-or-path>`；`--builtin-tool` 支持 `web_search`、`web_extractor`、`code_interpreter`、`web_search_image`、`image_search`（Chat API 仅映射 `web_search`/`code_interpreter`）。
- `--enable-search`：仅 Chat Completions 生效，`qwen3.8-max` 默认开启。
- `--stream`（TTY 默认开启）、`--batch`（同步 Batch Chat，强制非流式）、`--prime` + `--workspace-id`。

限制：`--batch` 不能与 `--prime`、`--api responses`、`--stream` 同用；总超时默认 300 秒，`--timeout` 取值 60–3600 秒；Prime 模式必须显式指定模型且仅支持 Chat Completions。

### 图像与视频生成

```bash
bl image generate --prompt "一只穿着宇航服的猫站在火星上"
bl image edit --image photo.jpg --prompt "换成夜景"
bl video generate --prompt "一个人正在读书，固定镜头"
```

- 图像默认模型 `qwen-image-3.0`，`--size` 支持比例（`16:9`）或像素（`2048*2048`），`--n` 最多 6，支持 `--seed`、`--negative-prompt`、`--prompt-extend`、`--watermark`、`--async`、`--concurrent`、`--out-dir`/`--out-prefix`、`--poll-interval`（默认 3 秒）。`bl image edit` 额外支持多图融合与 `--function`（`wanx*-imageedit`，默认 `description_edit`）。参见 [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md)。
- 视频默认模型 `happywan`，`--resolution` 默认 1080P，`--duration` 不传时用模型默认（HappyWan 为智能时长，取值须为 `-1` 或 2–45 的整数）；`--last-frame` 配合 `--image` 启用首尾帧 kf2v；`--file` 仅 `wan3.0-video` 且与 `--image/--last-frame` 互斥；轮询间隔默认 5 秒。参见 [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md)。

> **注意**：`--model auto` 走百炼自研 MCP 自动路由，仅接受 MCP 工具支持的参数；`--seed`、`--watermark`、`--async`、`--prime` 等不兼容参数会直接返回用法错误，**不会回退到 REST 调用**。

> **注意**：HappyWan 不支持旧版 DashScope 公共域名，必须使用与 API Key 同地域的工作空间 Endpoint（`--base-url`，北京地域可用 `BAILIAN_WORKSPACE_ID`），否则在上传或提交前报错。使用 HappyWan/Prime 的 `--async` 会随任务 ID 返回 `base_url` 与 `config`，后续查询/下载需分别回传 `--base-url`、`--config`。

### 语音合成与识别

```bash
bl speech synthesize --list-voices --model qwen-audio-3.0-tts-plus
bl speech recognize --url audio.wav
```

TTS 默认模型取 Profile 配置，否则为 `qwen-audio-3.1-tts-flash`；音色随模型而异，使用 CosyVoice 音色须显式指定 `cosyvoice-v3-flash`，`v3.5-flash` 需传复刻/设计音色 ID。音频参数：`--format`（mp3/pcm/wav/opus，流式默认 pcm）、`--sample-rate`、`--volume`（0–100，默认 50）、`--rate`/`--pitch`（0.5–2.0）、`--seed`（0–65535）、`--instruction`、`--enable-ssml`、`--out`、`--stream`。ASR 支持 FunAudio-ASR / Qwen-ASR Flash，`--url` 可重复，最多 100 个。详见 [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md)。

> **注意**：流式输出同时要求 JSON 格式时，必须用 `--out` 指定保存文件，否则音频数据会与 JSON 结果混在同一输出流。

### 视觉理解与 OCR

```bash
bl vision describe --image photo.jpg
bl vision describe --image invoice.png --ocr-task document_parsing --output json
```

默认模型 `qwen3-vl-plus`；传入 `--ocr-task` 后切换到 DashScope 原生 OCR 接口，默认模型改为 `qwen-vl-ocr`，支持 `advanced_recognition`、`key_information_extraction`、`table_parsing`、`document_parsing`、`formula_recognition`、`text_recognition`、`multi_lan` 七种任务。图片最短边须 >10px；视频仅支持 mp4/mov/avi/mkv/webm。JSON 形状随任务不同（结构化字段或 `content` 文本），均保留 `request_id` 与 `usage`。见 [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md)。

### 批量推理

```bash
bl batch convert --file input.csv --model qwen-plus --output-file input.jsonl
bl batch create --file input.jsonl
bl batch get --batch-id <batch-id> --follow
bl batch download --batch-id <batch-id> --csv
```

`convert` 在本地执行、无需鉴权，仅支持文本与 Embedding 字段映射（多模态/多轮请直接写 JSONL）；`--id-column` 默认 `custom_id`，`--input-column` 默认 `content`，ID 一律按字符串处理。`create` 支持 `--file` 或 `--input-file-id`（文件 ID / OSS HTTPS URL / `oss:region:bucket/path`），`--completion-window` 默认 `24h`（24–336 小时）。见 [批量推理](../../raw/cli/capabilities/model-invocation/batch.md)。

> **注意**：文件批量任务（`bl batch create/get/download`，异步返回任务 ID）与单请求同步 Batch Chat（`bl text chat --batch`）是两条独立路径，不要混用；后者的 `--message`/`--messages-file` 表示同一请求的上下文，而非多个独立请求。

### 决策模型

```bash
bl decision --workspace-id ws_xxx \
  --state "用户要求退款，是否属于退款诉求？" \
  --questions '{"refund":{"type":"noul","instructions":"是否在要求退款？"}}' --output json
```

默认模型 `decision-model-preview`，返回 `choice`/`noul`/`score` 及概率。`--state` 始终按字符串发送，对象/数组用 `--state-file` 或 `--request-file`（后者自动移除 `label`、`target`，可直接复用训练样本）。单次建议不超过 16 个问题。地域支持 `cn-beijing`（默认）与 `ap-southeast-1`，API Key 须匹配。见 [决策模型](../../raw/cli/capabilities/model-invocation/decision.md)。

## 模型训练与部署

入口见 [模型训练与部署](../../raw/cli/capabilities/training-deployment.md)。

- **数据集**：`bl dataset upload/validate`，支持 `.jsonl` 与含 `data.jsonl` 清单的 `.zip`；`--schema` 支持 `chatml`、`dpo`、`cpt`、`decision`、`tts`、`image`、`video`，默认逐条自动识别；`--full-validate` 逐行 `JSON.parse`，`--no-validate` 跳过预检（不推荐）。上限：文本/CPT/decision/TTS 300MB，图像/视频 ZIP 1GB。上传走 OpenAI 兼容 `/compatible-mode/v1/files` 以保留 `purpose` 标签。见 [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md)。
- **微调**：按模态选择 `bl finetune text|audio|image|video create`；文本支持 `sft`、`sft-lora`、`dpo`、`dpo-lora`、`cpt`。`--base-model`、`--datasets` 必填，数据集可为 file-id、本地 `.jsonl`（先校验再上传）或 `oss://<bucket>/<key>`（服务端原地读取，不校验不上传，配合 `--oss-region`，默认 `cn-beijing`）。支持 LoRA 超参、Checkpoint 保存策略、验证集切分与预置数据混入（`--augmentation-types` 必须同时给 `--augmentation-ratio`）。见 [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md)。
- **部署**：`bl deploy text|audio|image create`。文本/图像默认 `--plan lora`（按 Token 计费），音频（CosyVoice TTS）默认 `mu`；`plan=ptu` 时 `--charge-type`、`--input-tpm`、`--output-tpm` 必填，容量单位 kTPM（1 kTPM = 1000 Tokens/分钟），`--service-tier` 默认 `ptu_fast`，`--pricing-cycle` 区分大小写（`Day`/`Hour`，Hour 固定 8 小时闲时窗口）。见 [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md)。
- **模型导入**：`bl cmodel base-models/import/watch/get/list`，从 OSS 导入，`--object-key` 必须以 `/` 结尾且非 Bucket 根目录；Bucket 需带 `bailian-datahub-access=read` 标签，不支持归档类存储与 SSE-KMS。见 [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md)。
- **评测**：`bl eval benchmark list/get`、`bl eval baseline create`、自定义任务、维度、报告与排行榜；基线场景仅 `text-generation` 与 `vision-understanding`，`--sample-percent` 1–100。见 [模型评测](../../raw/cli/capabilities/training-deployment/eval.md)。

> **注意**：[模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md) 已拆分为「模型微调」「模型部署」两页，该合并页仅为历史入口；同时 [模型训练与部署](../../raw/cli/capabilities/training-deployment.md) 的目录未列出模型评测，实际能力以 `bl eval --help` 为准。

> **注意**：`bl deploy * create` 会购买或开通资源并产生费用，`bl eval baseline create` 会产生推理 Token 费用；此类高风险操作需显式 `--yes` 确认。模型导入 API 目前仅在北京地域开放，且固定调用北京公共 DashScope Endpoint，不使用 Profile 的 Base URL；当前仅支持 LoRA 权重，提交 `full` 可能被服务端拒绝。

## Agent 基础设施

入口见 [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md)。

| 命令组 | 说明 | 鉴权 |
| --- | --- | --- |
| `bl managed-agent` | `init`/`validate`/`apply` 以 IaC 方式部署 Agent，管理项目、会话、状态及 AgentStudio 资源 | `init`/`validate` 无需鉴权，其余 API Key |
| `bl flow-agent` | `call` 调用智能体/工作流；`list`/`get`/`create`/`publish` 等管理应用与画布 | `call` 用 API Key，管理类用 Console |
| `bl knowledge` | `search`/`chat` 调用已发布检索/问答服务，知识库、文档、分片管理 | API Key |
| `bl memory` | 记忆写入检索、节点管理、画像模板与用户画像、技能记忆导出 | API Key + Workspace |
| `bl search web` | 联网搜索，`--mode model`（默认）或 `mcp` | API Key |
| `bl mcp` / skill | `list`/`get`/`tools`/`call`，技能搜索安装更新移除 | API Key |
| `bl connector` | `tools` → `schema` → `call` 三步调用已授权连接器工具 | API Key + Workspace |
| `bl sandbox` | 实例创建/连接/暂停/恢复/释放与模版管理 | API Key + Workspace |
| `bl agents security` | 安全防护总览（固定最近 24 小时）、资产分布、风险告警 | API Key |
| `bl parsex` | 文档/音视频解析与按 JSON Schema 抽取字段 | API Key + Workspace |

要点：

- `bl flow-agent call --app-id <id> --prompt <text>`，可带 `--session-id`、`--pipeline-ids`、`--memory-id`、`--biz-params`、`--has-thoughts`；`get` 支持 `--scope draft|publish`。见 [Flow Agent](../../raw/cli/capabilities/agent-infrastructure/flow-agent.md)。
- `bl knowledge search --agent-id <id> (--query|--image)`，检索策略由服务端服务配置决定；`--agent-version beta` 调用未发布草稿便于调试；在线过滤用 `--kb-search-configs-file`。见 [Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md)。
- `bl memory add/search` 必须提供 Workspace ID，且 API Key 属于同一业务空间；账号级限流 add 120 QPM、search 300 QPM、合计 3000 QPM，遇 429 退避重试且间隔 ≥1 秒。见 [Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md)。
- `bl search web` 默认 model 模式仅返回模型作答文本（不返回网页列表），`--count`、`--list-tools` 仅 MCP 模式可用。见 [联网搜索](../../raw/cli/capabilities/agent-infrastructure/web-search.md)。
- `bl connector call --dry-run` 只预览请求、**不按 schema 校验入参**；去掉后才校验并执行，会真实读写已授权系统数据。见 [Connector](../../raw/cli/capabilities/agent-infrastructure/connector.md)。
- `bl parsex parse submit` 立即返回 `data.biz_id`，需用 `result --follow` 等待。见 [ParseX 文档解析](../../raw/cli/capabilities/agent-infrastructure/parsex.md)。

> **注意**：Knowledge 为原 RAG 更名；Memory 在 CLI 2.5.0 有不兼容变更，从更早版本升级前请先看更新日志。`bl managed-agent skill-list` 与 `skill list`、`session events` 与 `session event list` 等价，别名仅为兼容旧脚本。

> **注意**：Sandbox 仅支持 `cn-beijing` 且首次使用需完成 SLR 授权；Security 的 AgentStudio 地域固定 `cn-beijing` 不可配置。Token Plan 订阅 Key 无法授权 `bl search web --mode mcp`，请使用默认 model 模式。

## 平台管理与工具

入口见 [平台管理与工具](../../raw/cli/capabilities/platform-management.md)。

- **用量与配额**：`bl usage free/stats/summary/freetier/token-plan`。`usage stats --days` 默认 7，`--type` 支持 Text/Vision/Multimodal/Audio/Embedding；`usage freetier` 默认启用免费额度用尽自动停止，`--off` 停用；`token-plan` 的 JSON 含 `hasQuotaData` 用于区分「无配额数据」与正常结果。见 [用量与配额](../../raw/cli/capabilities/platform-management/usage-quota.md)。
- **监控、日志与告警**：`bl monitor` / `bl log` / `bl alert`，需先 `bl auth login --console` 并开通对应投递服务。`monitor` 与 `alert history` 默认最近 7 天，`log` 默认最近 1 小时；`--start-time`/`--end-time` 支持 ISO 日期或毫秒时间戳；分页用 `--max-results`/`--skip`，返回 `next-token` 时原样回传。业务结果默认 JSON（即使 Profile 为 text），需文本时显式 `--output text` 或 `DASHSCOPE_OUTPUT=text`。见 [监控、日志与告警](../../raw/cli/capabilities/platform-management/monitor-log-alert.md)。
- **鉴权与配置**：`bl auth login --api-key <key>`（模型调用）、`--console`（控制台）、`--open-api`（AK/SK）、`--oauth`（阿里云 OAuth，需 ≥2.16.0），多种凭证可共存；Profile 与模型市场、文件上传等工具见 [配置与工具](../../raw/cli/capabilities/platform-management/config.md)。

```bash
bl auth login --api-key <key>
bl auth login --oauth --no-browser   # 无浏览器环境，粘回完整回调 URL
bl --config token-plan auth status   # 全局参数可前置
```

> **注意**：OAuth 登录不会创建模型 API Key，模型调用仍需单独配置；凭据以明文保存在配置目录 `oauth/` 下，可用 `bl auth logout --aliyun` 撤销。`--no-browser` 是交互式人工授权，不适用于无人值守 CI。

## 通用约定与限制

- **全局参数**：`--output text|json`、`--timeout`、`--quiet`、`--verbose`、`--dry-run`、`--config <profile>`、`--help`；需要 API Key 的命令另支持 `--api-key`、`--base-url`。全局参数可放在命令路径之前，命令专属参数与凭证参数须放在命令路径之后。
- **凭证优先级**：`--api-key` > `DASHSCOPE_API_KEY` > `bl auth login` 当前激活 Profile。Base URL 优先级：`--base-url` > `DASHSCOPE_BASE_URL` > Profile `base_url`。
- **Workspace 优先级**：`--workspace-id` > `BAILIAN_WORKSPACE_ID` > 配置项 `workspace_id`。Memory、Connector、ParseX、Decision、Knowledge、Security、Sandbox 等走工作空间专属 Endpoint，必须提供 Workspace 且 API Key 同属该空间。
- **本地文件自动上传**：所有接受文件 URL 的参数也接受本地路径，CLI 自动上传到临时存储，**有效期 48 小时**，过期链接不可复用。
- **高危操作**：删除类命令未显式追加 `--yes` 时阻断执行并返回**退出码 7**；预览请改用 `--dry-run`（不调用业务 API、不写业务文件）。
- **地域限制**：模型导入、Sandbox、AgentStudio Security 仅 `cn-beijing`；决策模型支持 `cn-beijing` 与 `ap-southeast-1`。API Key 必须与目标地域匹配。

> **注意**：各能力页的核实基线版本不一致（Security/Sandbox 为 bl 2.2.1，Decision/Managed Agent 为 2.5.1，多数模型调用页为 2.8.x，MCP 为 2.14.0，Connector 为 2.15.0，微调/部署/配置为 2.16.0，数据集/评测为 2.17.0，视觉为 2.18.0，Managed Agent 补充项为 2.20.0，视频默认模型与时长为 2.21.0）。文档中的默认模型（如文本 `qwen3.8-max`、图像 `qwen-image-3.0`、视频 `happywan`、TTS `qwen-audio-3.1-tts-flash`）会随版本变化，脚本中建议显式指定 `--model`，并以本机 `bl <command> --help` 输出为准。

## 来源文档

- [能力参考](../../raw/cli/capabilities.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/capabilities)
- [模型调用](../../raw/cli/capabilities/model-invocation.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/model-invocation)
- [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/text-chat)
- [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/image)
- [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/video)
- [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/speech)
- [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/vision)
- [批量推理](../../raw/cli/capabilities/model-invocation/batch.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/batch)
- [模型训练与部署](../../raw/cli/capabilities/training-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/training-deployment)
- [决策模型](../../raw/cli/capabilities/model-invocation/decision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/decision)
- [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/dataset)
- [模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune-deploy)
- [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune)
- [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/deploy)
- [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/agent-infrastructure)
- [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/cmodel)
- [模型评测](../../raw/cli/capabilities/training-deployment/eval.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/eval)
- [Flow Agent](../../raw/cli/capabilities/agent-infrastructure/flow-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/flow-agent)
- [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/managed-agent)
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


