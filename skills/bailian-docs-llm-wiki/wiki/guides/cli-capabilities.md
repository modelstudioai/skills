# cli capabilities

阿里云百炼 CLI（`bl`）把模型调用、训练部署、Agent 基础设施和平台运维能力收敛为一套终端命令，覆盖文本/图像/视频/语音/视觉/批量推理等全部模态。本文按能力域整理命令入口、关键参数与使用约束，便于开发者快速定位所需子命令；任意命令追加 `--help` 可查看完整参数说明。

## 能力总览

CLI 能力分为四大域，详见 [能力参考](../../raw/cli/capabilities.md)：

| 能力域 | 主要命令前缀 | 说明 |
| --- | --- | --- |
| 模型调用 | `bl text` / `bl omni` / `bl image` / `bl video` / `bl speech` / `bl vision` / `bl batch` / `bl decision` | 直接调用模型 API |
| 模型训练与部署 | `bl dataset` / `bl finetune` / `bl deploy` / `bl cmodel` | 数据集、微调、部署、自定义模型导入 |
| Agent 基础设施 | `bl managed-agent` / `bl flow-agent` / `bl knowledge` / `bl memory` / `bl search` / `bl mcp` / `bl connector` / `bl sandbox` / `bl agents security` / `bl parsex` | Agent 全生命周期与上下文服务 |
| 平台管理与工具 | `bl usage` / `bl monitor` / `bl log` / `bl alert` / `bl auth` / `bl config` | 用量、可观测、鉴权与通用工具 |

## 模型调用

### 文本对话与全模态

`bl text chat` 走 OpenAI 兼容的 Chat Completions / Responses API，是最高频入口。完整参数见 [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md)。

```bash
bl text chat --message "通义千问是什么？"
bl text chat --batch --model qwen-plus --message "你好" --timeout 3600
```

关键参数：

- `--api <chat|responses>`：默认 `chat`。
- `--model`：默认 `qwen3.8-max`。
- `--message` / `--messages-file`：消息文本或 JSON 文件（`-` 读 stdin），支持 `role:` 前缀。
- `--max-tokens`（默认 4096）、`--temperature`（(0.0, 2.0]）、`--top-p`。
- `--enable-thinking [true|false]` + `--thinking-budget`（默认 4096）：思考模式。
- `--enable-search`：仅 Chat Completions 生效；Responses API 改用 `--tool '{"type":"web_search"}'`。
- `--stream`：TTY 中默认开启。
- `--prime` + `--workspace-id`：工作空间专属 Endpoint，必须显式指定模型且仅支持 Chat Completions。

> **注意**：`--batch` 是**单次同步 Batch Chat 请求**（强制非流式，超时 60–3600 秒，默认 300），不能与 `--prime`、`--api responses`、`--stream` 同用；它与 `bl batch create/get/download` 的**异步文件批量推理**是两套机制，不要混用。

### 图像生成与编辑

`bl image generate` / `bl image edit`，默认模型 `qwen-image-3.0`，也支持 wan2.x / Wan 2.7。参数明细见 [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md)。

```bash
bl image generate --prompt "一只穿着宇航服的猫站在火星上" --size 16:9 --n 2 --out-dir ./out
bl image edit --image photo.jpg --prompt "改成夜景"
```

- `--size` 接受比例（`3:4`、`16:9`、`1:1`）或像素（`2048*2048`）。
- `--n` 最多 6；`--seed` 复现结果；`--negative-prompt` 排除内容。
- `--async` 立即返回任务 ID；`--concurrent` 并行请求数；`--poll-interval` 默认 3 秒。
- `--watermark` 不传时取 Profile 配置或 CLI 默认值 `true`。
- `bl image edit --function` 用于 `wanx*-imageedit`（如 `stylization_all`、`description_edit`）。

### 视频生成与编辑

`bl video generate`（文生/图生/首尾帧/文件生视频）、`bl video ref`（参考生视频，多主体多镜头），另有 `bl video retalk`、`bl video style`。见 [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md)。

```bash
bl video generate --prompt "一个人正在读书，固定镜头" --resolution 1080P --duration 5
```

- 默认模型 `wan3.0-video`；`--resolution` 为 `720P`/`1080P`（默认 1080P），`--duration` 默认 5 秒。
- `--image` + `--last-frame` 启用 kf2v 首尾帧模式；`--file` 仅 `wan3.0-video` 支持，且与 `--image`/`--last-frame` 互斥。
- `--poll-interval` 默认 5 秒（图像为 3 秒）。

### 语音合成与识别

`bl speech synthesize`（TTS）、`bl speech recognize`（ASR）及热词词汇表管理，见 [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md)。

```bash
bl speech synthesize --list-voices --model qwen-audio-3.0-tts-plus
bl speech synthesize --text "你好" --voice <voice> --format mp3 --out hello.mp3
bl speech recognize --url audio.wav
```

- TTS 默认模型取 Profile 配置，否则 `qwen-audio-3.1-tts-flash`；使用 CosyVoice 音色须显式指定 `cosyvoice-v3-flash`，v3.5-flash 需提供复刻/设计音色 ID。
- `--format`：mp3/pcm/wav/opus（默认 mp3，流式默认 pcm）；`--volume` 0–100（默认 50）、`--rate`/`--pitch` 0.5–2.0（默认 1.0）、`--seed` 0–65535。
- `--stream` 输出裸 PCM 到 stdout，可管道给播放器；若同时要求 JSON 输出，必须用 `--out` 落盘，避免音频与 JSON 混流。
- ASR 默认 `fun-asr`，`--url` 可重复，最多 100 个文件。

> **注意**：语音页原有命令以 bl 2.8.0 核实，但默认 TTS 模型与音色约束已按 bl 2.12.0 更新；旧版脚本中硬编码的默认 TTS 模型可能失效，建议显式传 `--model`。

### 视觉理解

`bl vision describe` 使用 Qwen-VL 解析图片、文档与长视频，默认模型 `qwen3-vl-plus`，`--video` 支持 mp4/mov/avi/mkv/webm。见 [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md)。

```bash
bl vision describe --image photo.jpg --prompt "图里有什么？"
```

### 批量推理

`bl batch` 负责 CSV→JSONL 转换与异步任务全生命周期，见 [批量推理](../../raw/cli/capabilities/model-invocation/batch.md)。

```bash
bl batch convert --file input.csv --model qwen-plus --output-file input.jsonl
bl batch create --file input.jsonl
bl batch get --batch-id <batch-id> --follow
bl batch download --batch-id <batch-id> --csv
```

- `convert` 本地执行、无需鉴权；`create/get/cancel/download` 需要 API Key。
- `--id-column`（默认 `custom_id`）、`--input-column`（默认 `content`）、`--body-file` 共用请求体参数。
- `--endpoint` 支持 `/v1/chat/completions`、`/v1/embeddings`、`/v1/chat/ds-test`。
- `--completion-window` 24–336 小时（默认 24h）；`--input-file-id` 支持文件 ID、OSS HTTPS URL 或 `oss:region:bucket/path`。
- 仅支持文本与 Embedding 字段映射，多模态/多轮请直接写 JSONL；ID 一律按字符串处理，电子表格导入时把 ID 列设为文本以免丢前导零。

### 决策模型

`bl decision` 返回类型化判定（`choice` / `noul` / `score`）及概率，适合工单分类、意图判断、风险分级。见 [决策模型](../../raw/cli/capabilities/model-invocation/decision.md)。

```bash
bl decision --workspace-id ws_xxx \
  --state "用户要求退款，是否属于退款诉求？" \
  --questions '{"refund":{"type":"noul","instructions":"是否在要求退款？"}}' --output json
```

- 默认模型 `decision-model-preview`；使用 Workspace 专用 Endpoint，`--workspace-id` 必需。
- 地域仅 `cn-beijing`（默认）与 `ap-southeast-1`，API Key 须与地域匹配。
- `--state` 始终按字符串发送，对象/数组用 `--state-file` 或 `--request-file`；后者会自动移除 `label`、`target`，可直接复用训练样本。
- 单次请求建议不超过 16 个问题。

## 模型训练与部署

### 数据集管理

`bl dataset upload` / `validate`，支持七种 Schema：`chatml`(SFT)、`dpo`、`cpt`、`decision`、`tts`、`image`、`video`，未指定时逐条自动识别。见 [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md)。

```bash
bl dataset validate --file train.jsonl --full-validate
bl dataset upload --file train.jsonl --purpose fine-tune
```

- 容量上限：文本/CPT/decision/TTS 300MB，图像/视频 ZIP 1GB（ZIP 内需含 `data.jsonl` 清单）。
- `--no-validate` 跳过预检（不推荐），`--full-validate` 逐行 `JSON.parse`。
- 上传走 OpenAI 兼容 `/compatible-mode/v1/files`，以保留 `purpose` 标签；DashScope 原生 `/api/v1/files` 会丢弃该标签。

### 模型微调

按模态选择创建命令：`bl finetune text|audio|image|video create`。文本支持 `sft`、`sft-lora`、`dpo`、`dpo-lora`、`cpt`。见 [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md)。

- `--base-model` 传基础模型（如 `qwen3-8b`），不是输出模型名。
- `--datasets` / `--validations` 接受 file-id、本地 `.jsonl`（先校验再上传）或 `oss://<bucket>/<key>`（服务端原地读取，不校验不上传），逗号分隔；`--oss-region` 默认 `cn-beijing`。
- LoRA 超参：`--lora-rank`、`--lora-alpha`、`--lora-dropout`；Checkpoint：`--save-strategy`、`--save-steps`、`--save-total-limit`。
- 数据增强：`--augmentation-types` 需配合 `--augmentation-ratio`（0.0–2.0，按位置对应），仅 `sft`/`sft-lora` 生效，编码来自 `bl finetune preset-datasets` 并按小写下发。

### 模型部署

`bl deploy text|audio|image create`，以及部署管理、限流、扩缩容、吞吐预留与模型路由。见 [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md)。

```bash
bl deploy text create --model-name my-qwen-sft --display-name my-sft-test
```

- `--plan`：`lora`（按 Token，文本/图像默认）、`ptu`（吞吐预留）、`mu`（按模型单元，音频默认）。
- `plan=ptu` 必填 `--charge-type`（`pre_paid`/`post_paid`）、`--input-tpm`、`--output-tpm`（单位 kTPM = 1000 Token/分钟）；预付费还需 `--duration` 与显式自动续费设置。
- `--service-tier`：`ptu_fast`（默认）或 `ptu_default`（标速，仅预付费）；`--pricing-cycle` 区分大小写（`Day`/`Hour`，Hour 固定 8 小时闲时窗口）。
- `plan=mu` 使用 `--deploy-spec`、`--capacity`、`--billing-method`（仅 `POST_PAY`）。
- `--wait` / `--interval`（1–3600，默认 2 秒）/ `--poll-timeout`（默认 600 秒）控制等待。

> **注意**：创建部署会购买或开通资源并产生费用，属高风险操作，需 `--yes` 确认。

### 模型导入

`bl cmodel base-models / import / watch / get / list`，从 OSS 导入自定义模型。见 [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md)。

```bash
bl cmodel import --base-model qwen3-32b --weight-type lora \
  --bucket my-model-bucket --object-key models/qwen3-32b-lora/
```

- 仅在**北京地域**开放，固定调用北京公共 DashScope Endpoint，不使用 Profile 的 Base URL。
- Bucket 需带 `bailian-datahub-access=read` 标签，不支持归档/冷归档/深度冷归档与 SSE-KMS；`--object-key` 必须以 `/` 结尾且非根目录。
- API 契约保留 `lora` 与 `full`，但当前产品版本仅支持 LoRA，提交 `full` 可能被服务端拒绝。
- 删除已导入模型为高危操作，缺 `--yes` 时阻断执行（退出码 7）。

## Agent 基础设施

完整子域列表见 [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md)。

### Managed Agent 与 Flow Agent

- `bl managed-agent`：以基础设施即代码方式管理 Agent。`init` 生成 `agents.yaml` → `validate` 离线校验 → `plan` 预览变更 → `apply` 应用；另可直接操作 AgentStudio 的 Agents、Environments、Skills、Vaults、Deployments、Sessions、Files、Memory Stores、Webhooks。见 [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md)。
- `bl flow-agent`：智能体应用与工作流的调用与 CRUD。`call` 需 API Key，`list`/`get` 等管理命令需 Console 鉴权。见 [Flow Agent](../../raw/cli/capabilities/agent-infrastructure/flow-agent.md)。

```bash
bl managed-agent init --agent-name assistant && bl managed-agent validate
bl flow-agent call --app-id abc123 --prompt "你好" --session-id s1 --has-thoughts
```

`flow-agent call` 常用参数：`--pipeline-ids`（知识库）、`--memory-id`（长期记忆）、`--biz-params`（工作流变量 JSON）、`--file-id`、`--image`。`get` 支持 `--scope draft|publish` 与 `--agent-version`。

> **注意**：`bl managed-agent skill-list` 与 `skill list`、`session events` 与 `session event list` 等价，别名仅为兼容旧脚本，新代码请用规范形式。

### Knowledge（原 RAG）

`bl knowledge search` / `chat` 通过 `--agent-id` 调用已发布的检索/问答服务，检索策略由服务端配置决定；另含知识库、文档、分片、分类与数据合集管理。见 [Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md)。

```bash
bl knowledge search --query "什么是 RAG？" --agent-id aid-xxx --workspace-id ws-xxx
```

- `--query` 与 `--image` 至少提供一个，支持纯图片检索。
- `--agent-version beta` 调用未发布草稿，便于上线前调试。
- `--kb-search-configs-file` 传入按知识库指定的在线 `search_filters`。
- 删除类操作缺 `--yes` 时阻断（退出码 7），预览用 `--dry-run`。

### Memory

`bl memory add / search / list / update / delete`、`node show`、`profile *`、`skill export`。所有命令必须提供 Workspace ID，且 API Key 属于同一业务空间。见 [Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md)。

```bash
export DASHSCOPE_API_KEY='<your-api-key>'
export BAILIAN_WORKSPACE_ID='<your-workspace-id>'
bl memory add --user-id u1 --messages '[{"role":"user","content":"..."}]'
```

- `--messages` 最多 50 条，role 支持 user/assistant/tool；同时传 `--content` 时服务端以 `--content` 为准。
- `add

## 来源文档

- [能力参考](../../raw/cli/capabilities.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/capabilities)
- [模型调用](../../raw/cli/capabilities/model-invocation.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/model-invocation)
- [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/text-chat)
- [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/image)
- [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/speech)
- [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/video)
- [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/vision)
- [批量推理](../../raw/cli/capabilities/model-invocation/batch.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/batch)
- [模型训练与部署](../../raw/cli/capabilities/training-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/training-deployment)
- [决策模型](../../raw/cli/capabilities/model-invocation/decision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/decision)
- [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/dataset)
- [模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune-deploy)
- [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/deploy)
- [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune)
- [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/cmodel)
- [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/agent-infrastructure)
- [Flow Agent](../../raw/cli/capabilities/agent-infrastructure/flow-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/flow-agent)
- [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/managed-agent)
- [Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/rag)
- [联网搜索](../../raw/cli/capabilities/agent-infrastructure/web-search.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/web-search)
- [Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/memory)
- [MCP & Skill](../../raw/cli/capabilities/agent-infrastructure/mcp-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/mcp-skill)
- [Connector](../../raw/cli/capabilities/agent-infrastructure/connector.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/connector)
- [Security](../../raw/cli/capabilities/agent-infrastructure/security.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/security)
- [Sandbox](../../raw/cli/capabilities/agent-infrastructure/sandbox.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/sandbox)
- [平台管理与工具](../../raw/cli/capabilities/platform-management.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/platform-management)
- [用量与配额](../../raw/cli/capabilities/platform-management/usage-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/usage-quota)
- [ParseX 文档解析](../../raw/cli/capabilities/agent-infrastructure/parsex.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/parsex)
- [监控、日志与告警](../../raw/cli/capabilities/platform-management/monitor-log-alert.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/monitor-log-alert)
- [配置与工具](../../raw/cli/capabilities/platform-management/config.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/config)



