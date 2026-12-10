# cli capabilities

阿里云百炼 CLI（`bl`）把百炼平台的模型调用、训练部署、Agent 基础设施和平台管理能力封装为终端命令，便于脚本化与自动化集成。本页汇总各命令组的能力范围、关键参数、鉴权与 Endpoint 约定，以及使用时需要注意的限制。完整参数以 `bl <命令路径> --help` 为准。

## 能力总览

能力参考按四大类组织，详见 [能力参考](../../raw/cli/capabilities.md)：

| 分类 | 命令组 | 说明 |
| --- | --- | --- |
| 模型调用 | `bl text` / `image` / `video` / `speech` / `vision` / `batch` / `decision` | 直接调用模型推理能力 |
| 模型训练与部署 | `bl dataset` / `finetune` / `deploy` / `cmodel` / `eval` | 数据集、微调、部署、模型导入与评测 |
| Agent 基础设施 | `bl managed-agent` / `flow-agent` / `knowledge` / `memory` / `search` / `mcp` / `connector` / `sandbox` / `agents security` / `parsex` | 构建与治理 Agent 应用 |
| 平台管理与工具 | `bl usage` / `monitor` / `log` / `alert` / `auth` / `config` | 用量、可观测、鉴权与通用工具 |

## 模型调用

入口见 [模型调用](../../raw/cli/capabilities/model-invocation.md)。

### 文本对话与全模态

`bl text chat` 走 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)（Chat Completions / Responses），参数细节见 [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md)。

```bash
bl text chat --message "通义千问是什么？"
bl text chat --batch --model qwen-plus --message "你好" --timeout 3600
```

关键参数：

- `--api <chat|responses>`：默认 `chat`；`--model` 默认 `qwen3.8-max`。
- `--message`（可重复，支持 `role:` 前缀）或 `--messages-file`（`-` 表示 stdin）；`--system` 设置系统提示词。
- 采样：`--max-tokens`（默认 4096）、`--temperature`（(0.0, 2.0]）、`--top-p`。
- 思考模式：`--enable-thinking [true|false]`、`--thinking-budget`（默认 4096）。
- 工具：`--tool <json-or-path>`；`--builtin-tool` 支持 `web_search`、`web_extractor`、`code_interpreter`、`web_search_image`、`image_search`（Responses 全量，Chat 仅映射 `web_search`/`code_interpreter`）。
- `--enable-search` 仅 Chat Completions 可用，`qwen3.8-max` 默认开启。
- `--stream` 在 TTY 中默认开启；`--prime` 使用工作空间专属 Endpoint，必须显式指定模型且仅支持 Chat Completions。

`--batch` 是**单次同步 Batch Chat 请求**（强制非流式），不能与 `--prime`、`--api responses`、`--stream` 同用；总超时默认 300 秒，`--timeout` 取值 60–3600 秒。文件级异步批量任务请使用 `bl batch`。

### 图像、视频、语音、视觉

| 命令 | 默认模型 | 常用参数 |
| --- | --- | --- |
| `bl image generate` / `edit` | `qwen-image-3.0` | `--prompt`、`--size`（比例或 `W*H`）、`--n`（≤6）、`--seed`、`--negative-prompt`、`--watermark`、`--async`、`--out-dir` |
| `bl video generate` | `happywan` | `--prompt`、`--image`/`--last-frame`（kf2v）、`--resolution`（默认 1080P）、`--duration`、`--ratio`、`--download`、`--async`、`--poll-interval` |
| `bl speech synthesize` | Profile TTS 模型，否则 `qwen-audio-3.1-tts-flash` | `--text`/`--text-file`、`--voice`、`--list-voices`、`--format`（默认 mp3，流式默认 pcm）、`--rate`/`--pitch`/`--volume`、`--stream` |
| `bl speech recognize` | FunAudio-ASR / Qwen-ASR Flash | `--url`（可重复，最多 100 个，支持本地路径） |
| `bl vision describe` | `qwen3-vl-plus`；OCR 任务默认 `qwen-vl-ocr` | `--image`、`--video`、`--prompt`、`--ocr-task` |

要点：

- 图像/视频/语音命令支持 `--model auto`，通过百炼自研 MCP 自动路由；**不兼容参数直接报用法错误，不会回退 REST**（如 `--seed`、`--watermark`、`--async`、`--format`、`--stream`）。
- 视频 `--duration` 不传时使用模型 API 默认值（HappyWan 为智能时长），HappyWan 取值必须为整数 `-1` 或 `2–45`；`--file` 仅 `wan3.0-video` 支持且与 `--image`/`--last-frame` 互斥。详见 [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md)。
- 视觉 OCR 通过 `--ocr-task` 切换到 DashScope 原生接口，支持 `advanced_recognition`、`key_information_extraction`、`table_parsing`、`document_parsing`、`formula_recognition`、`text_recognition`、`multi_lan`；图片最短边必须 >10px，视频仅支持 mp4/mov/avi/mkv/webm。
- TTS 使用 CosyVoice 音色时须显式指定 `cosyvoice-v3-flash`；流式输出叠加 JSON 格式时需用 `--out` 落盘，避免音频与 JSON 混流。

### 批量推理

`bl batch` 用于异步文件批量任务，流程见 [批量推理](../../raw/cli/capabilities/model-invocation/batch.md)：

```bash
bl batch convert --file input.csv --model qwen-plus --output-file input.jsonl
bl batch create --file input.jsonl
bl batch get --batch-id <batch-id> --follow
bl batch download --batch-id <batch-id> --csv
```

- `convert` 本地执行、无需鉴权；默认 ID 列 `custom_id`、输入列 `content`；`--endpoint` 支持 `/v1/chat/completions`、`/v1/embeddings`、`/v1/chat/ds-test`。
- `create` 支持 `--file` 或 `--input-file-id`（文件 ID、OSS HTTPS URL、`oss:region:bucket/path`），`--completion-window` 24–336 小时（默认 24h）。
- 仅支持文本与 Embedding 字段映射；多模态/多轮输入需自行编写 JSONL。ID 始终按字符串处理。

### 决策模型

`bl decision` 返回 `choice` / `noul` / `score` 及概率，适合工单分类、意图判断、风险分级：

```bash
bl decision --workspace-id ws_xxx \
  --state "用户要求退款，是否属于退款诉求？" \
  --questions '{"refund":{"type":"noul","instructions":"是否在要求退款？"}}' --output json
```

- 默认模型 `decision-model-preview`；必须提供 Workspace ID；地域支持 `cn-beijing`（默认）与 `ap-southeast-1`，API Key 需与地域匹配。
- `--state` 始终按字符串发送，传对象/数组用 `--state-file` 或 `--request-file`；`--request-file` 会自动移除 `label`、`target`，可直接复用训练样本。
- 单次请求建议不超过 16 个问题。

## 模型训练与部署

### 数据集

`bl dataset upload` / `validate`，支持 `.jsonl` 与含 `data.jsonl` 清单的 `.zip`。七种 Schema：`chatml`（SFT）、`dpo`、`cpt`、`decision`、`tts`、`image`、`video`，未指定时逐条自动识别。

- 容量上限：文本 / CPT / decision / TTS 300MB，图像与视频 ZIP 1GB。
- `--full-validate` 逐行 `JSON.parse`（较慢），`--no-validate` 跳过本地预检（不推荐）；`validate` 无需鉴权。
- 上传走 OpenAI 兼容 `/compatible-mode/v1/files` 以保留 `purpose` 标签；DashScope 原生 `/api/v1/files` 会丢弃该标签。

### 微调与部署

按模态选择创建命令：

| 模态 | 微调 | 部署 |
| --- | --- | --- |
| 文本 | `bl finetune text create`（sft / sft-lora / dpo / dpo-lora / cpt） | `bl deploy text create`（lora / ptu / mu） |
| 音频 | `bl finetune audio create` | `bl deploy audio create` |
| 图像 | `bl finetune image create` | `bl deploy image create` |
| 视频 | `bl finetune video create` | — |

微调关键参数：`--base-model`（基础模型，非输出模型名）、`--datasets` / `--validations`（file-id、本地 `.jsonl`、`oss://bucket/key`，逗号分隔）、`--oss-region`（默认 `cn-beijing`）、LoRA 超参（`--lora-rank`/`--lora-alpha`/`--lora-dropout`）、Checkpoint 策略（`--save-strategy`/`--save-steps`/`--save-total-limit`）、数据增强（`--data-augmentation`、`--augmentation-types` 与 `--augmentation-ratio` 必须成对）。本地路径会先校验再上传；OSS 挂载由服务端原地读取，不做本地校验。

部署关键参数：`--model-name` 必填；`--plan` 默认 `lora`（文本/图像按 Token 计费），音频默认 `mu`；`plan=ptu` 时 `--charge-type`、`--input-tpm`、`--output-tpm` 必填（单位 kTPM，1 kTPM = 1000 Tokens/分钟），可选 `--service-tier`（`ptu_fast` 默认 / `ptu_default` 仅预付费）、`--pricing-cycle`（`Day` 默认 / `Hour` 固定 8 小时）、`--auto-renewal*`；`plan=mu` 使用 `--deploy-spec`、`--capacity`、`--billing-method`（仅 `POST_PAY`）。创建部署会购买资源并产生费用，需 `--yes` 确认。

> **注意**：[模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md) 是已拆分的旧入口页，实际命令请分别参考 [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md) 与 [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md)。另外，[模型训练与部署](../../raw/cli/capabilities/training-deployment.md) 的目录未列出 `bl eval`，但 [模型评测](../../raw/cli/capabilities/training-deployment/eval.md) 已提供完整命令，以该页为准。

### 模型导入与评测

- `bl cmodel base-models / import / watch / get / list`：从 OSS 导入自定义模型。`--object-key` 必须以 `/` 结尾且不能是 Bucket 根目录；Bucket 需带 `bailian-datahub-access=read` 标签，不支持归档类存储与 SSE-KMS。导入 API **仅北京地域开放**，固定调用北京公共 DashScope Endpoint，不使用 Profile Base URL。删除为高危操作，缺 `--yes` 时退出码 7。
- `bl eval benchmark list/get`、`bl eval baseline create`、自定义任务、维度、报告、用例与排行榜：需 Console 鉴权；基线场景仅 `text-generation` 与 `vision-understanding`，`--sample-percent` 1–100，运行基准会产生推理 Token 费用。

> **注意**：`cmodel import` 的 API 契约保留 `lora` 与 `full` 两个 `--weight-type` 值，但当前产品版本仅支持 LoRA，提交 `full` 可能被服务端拒绝。

## Agent 基础设施

入口见 [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md)。

| 命令组 | 用途 | 鉴权/前置 |
| --- | --- | --- |
| `bl managed-agent` | `agents.yaml` 声明式部署（init/validate/apply）、本地项目、会话与状态，以及 AgentStudio 全量资源 | 部分命令无需鉴权；资源操作需 API Key |
| `bl flow-agent` | 智能体应用与工作流的调用与 CRUD、发布、画布管理 | `call` 用 API Key；`list`/`get` 用 Console |
| `bl knowledge` | 知识库检索/问答（`search`/`chat`）、知识库与文档分片管理 | API Key + `--agent-id` |
| `bl memory` | 长期记忆写入/检索、节点管理、画像模板、技能记忆导出 | API Key + Workspace ID |
| `bl search web` | 联网搜索，`--mode model`（默认）或 `mcp` | API Key |
| `bl mcp` | MCP 服务列表、详情、`tools`/`call`，技能注册表管理 | API Key |
| `bl connector` | `tools` → `schema` → `call` 三步调用已授权连接器 | API Key + Workspace + 控制台授权 |
| `bl sandbox` | 沙箱实例与模版生命周期 | API Key，仅 cn-beijing，需 SLR 授权 |
| `bl agents security` | 安全防护总览、资产分布、风险告警 | API Key + Workspace |
| `bl parsex` | 文档/音视频解析与按 JSON Schema 抽取字段 | API Key + Workspace |

典型用法：

```bash
bl flow-agent call --app-id abc123 --prompt "你好"
bl knowledge search --query "什么是 RAG？" --agent-id aid-xxx --workspace-id ws-xxx
bl mcp call --target market-cmapi00073529.SmartStockSelection --arg query=xxx
bl connector tools --query "查询明天的会议"
bl parsex parse submit --file-url "https://example.com/document.pdf" --file-name document.pdf
bl parsex parse result --biz-id <biz-id> --follow --output json
```

要点：

- `bl knowledge search/chat` 的检索策略由 `--agent-id` 对应的服务配置决定；`--agent-version beta` 调用未发布草稿，便于发布前调试。
- `bl search web --mode model` 返回单个 `content[].text` 块（不返回网页列表）；`--count`、`--list-tools` 仅 MCP 模式可用。
- `bl memory add` 提交异步抽取任务后本地轮询；`--messages` 最多 50 条，同时传 `--content` 时服务端以 `--content` 为准。
- `bl parsex` 提交类命令立即返回 `data.biz_id`，需用 `result --follow` 等待。
- `bl connector call --dry-run` 只预览请求，**不按 schema 校验入参**；去掉后才会校验并真正执行（会读写已授权系统数据）。
- `bl managed-agent skill-list` 与 `skill list`、`session events` 与 `session event list` 等价，别名仅为兼容旧脚本。

## 平台管理与工具

- **用量与配额**：`bl usage free / stats / summary / freetier / token-plan`。`--days` 默认 7；`freetier` 默认启用免费额度用尽自动停止，`--off` 停用；`token-plan` 的 JSON 含 `hasQuotaData` 用于区分无数据与正常结果。
- **监控、日志与告警**：`bl monitor` / `bl log` / `bl alert`。需先 `bl auth login --console`，并分别开通监控/日志投递服务。`monitor` 与 `alert history` 默认查最近 7 天，`log` 默认最近 1 小时；`--start-time`/`--end-time` 支持 ISO 日期或毫秒时间戳；分页用 `--max-results`/`--skip` 或原样回传 `next-token`。业务结果默认 JSON，即使 Profile 配为 text。
- **配置与工具**：`bl auth login`（API Key / Console 浏览器 / OpenAPI AK/SK / OAuth，多种凭证可共存）、Profile 管理、模型市场、文件上传。OAuth 需 CLI ≥ 2.16.0，使用授权码 + PKCE 换取 STS；`--no-browser` 默认回调 `http://127.0.0.1:12345/oauth/callback`，需把完整回调 URL 粘回同一会话。OAuth **不会创建模型 API Key**，模型调用仍需单独配置；凭据明文存于配置目录 `oauth/`，`bl auth logout --aliyun` 可撤销。

## 通用约定

- **帮助**：任意命令追加 `--help`，如 `bl text chat --help`。
- **全局参数**：`--output <text|json>`、`--timeout`、`--quiet`、`--verbose`、`--dry-run`、`--config <profile>`、`--api-key`、`--base-url`。全局参数可放在命令路径之前（`bl --config token-plan auth status`），命令专属参数与凭证参数须放在命令路径之后。
- **凭证优先级**：`--api-key` > `DASHSCOPE_API_KEY` > `bl auth login` 当前激活 Profile。
- **Base URL 优先级**：`--base-url` > `DASHSCOPE_BASE_URL` > Profile `base_url`；未配置时按 Workspace 推导 Endpoint。
- **Workspace ID 优先级**：`--workspace-id` > `BAILIAN_WORKSPACE_ID` > 配置项 `workspace_id`。
- **本地文件自动上传**：接受文件 URL 的参数同样接受本地路径，CLI 自动上传至临时存储，**有效期 48 小时**。
- **高危操作**：删除、创建计费资源等需 `--yes`，否则阻断执行并返回退出码 7；预览改用 `--dry-run`（不调用业务 API、不写业务文件）。

## 限制与注意事项

- **地域限制**：模型导入仅北京；Sandbox 仅 `cn-beijing` 且需 SLR 授权；Security 的 AgentStudio 地域固定 `cn-beijing`、统计窗口固定最近 24 小时；决策模型支持 `cn-beijing` / `ap-southeast-1`，API Key 必须与地域匹配。
- **HappyWan Endpoint**：旧版 DashScope 公共域名不支持 HappyWan，CLI 会在上传或提交前报用法错误。需通过 `--base-url` 指定业务空间域名，北京地域未配置时可设 `BAILIAN_WORKSPACE_ID`。使用 HappyWan 或 Prime 执行 `--async` 时，CLI 随任务 ID 返回 `base_url` 与 `config`，查询/下载需分别回传 `--base-url` 和 `--config`。
- **Token Plan 限制**：Token Plan 订阅 Key 无法授权 `bl search web --mode mcp`，请使用默认 model 模式；`text chat --batch` 拒绝显式指定的实时或 Token Plan Endpoint，且不发生自动回退或 POST 重放。
- **Memory 限流**：账号级 add 120 QPM、search 300 QPM，全部接口合计 3000 QPM；遇 HTTP 429 需退避重试，两次调用间隔至少 1 秒。
- **MCP 自动路由**：`--model auto` 只使用 MCP 工具支持的参数，不兼容参数直接报错而非降级。

> **注意**：各原始文档的核实版本不一致（Security/Sandbox 为 bl 2.2.1，decision/managed-agent 为 2.5.1，batch/image/video/speech 为 2.8.0，text-chat/web-search 为 2.8.4，flow-agent 为 2.10.0，mcp 为 2.14.0，connector/dataset 部分为 2.15.0，finetune/deploy/config 为 2.16.0，eval/dataset 为 2.17.0，vision 为 2.18.0，managed-agent 补充项为 2.20.0，video 默认模型与时长为 2.21.0）。默认模型、参数取值范围可能随版本变化，使用前请以本机 `bl --version` 与 `--help` 输出为准。

> **注意**：`bl memory` 在 2.5.0 存在不兼容变更，从更早版本升级前请先查阅更新日志；`bl knowledge` 同样标注了 2.5.0 的迁移变更。

## 来源文档

- [模型调用](../../raw/cli/capabilities/model-invocation.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/model-invocation)
- [能力参考](../../raw/cli/capabilities.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/capabilities)
- [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/text-chat)
- [决策模型](../../raw/cli/capabilities/model-invocation/decision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/decision)
- [批量推理](../../raw/cli/capabilities/model-invocation/batch.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/batch)
- [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/video)
- [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/speech)
- [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/image)
- [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/dataset)
- [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/vision)
- [模型训练与部署](../../raw/cli/capabilities/training-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/training-deployment)
- [模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune-deploy)
- [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/deploy)
- [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune)
- [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/cmodel)
- [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/agent-infrastructure)
- [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/managed-agent)
- [模型评测](../../raw/cli/capabilities/training-deployment/eval.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/eval)
- [Flow Agent](../../raw/cli/capabilities/agent-infrastructure/flow-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/flow-agent)
- [联网搜索](../../raw/cli/capabilities/agent-infrastructure/web-search.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/web-search)
- [Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/rag)
- [Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/memory)
- [MCP & Skill](../../raw/cli/capabilities/agent-infrastructure/mcp-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/mcp-skill)
- [Sandbox](../../raw/cli/capabilities/agent-infrastructure/sandbox.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/sandbox)
- [Connector](../../raw/cli/capabilities/agent-infrastructure/connector.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/connector)
- [Security](../../raw/cli/capabilities/agent-infrastructure/security.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/security)
- [ParseX 文档解析](../../raw/cli/capabilities/agent-infrastructure/parsex.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/parsex)
- [监控、日志与告警](../../raw/cli/capabilities/platform-management/monitor-log-alert.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/monitor-log-alert)
- [配置与工具](../../raw/cli/capabilities/platform-management/config.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/config)
- [平台管理与工具](../../raw/cli/capabilities/platform-management.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/platform-management)
- [用量与配额](../../raw/cli/capabilities/platform-management/usage-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/usage-quota)


