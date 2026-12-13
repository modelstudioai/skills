# cli capabilities

阿里云百炼 CLI（命令名 `bl`）把百炼平台的模型调用、训练部署、Agent 基础设施与平台管理能力封装为终端命令，一条命令即可完成鉴权、请求提交、异步轮询与结果下载。本页按能力域汇总命令入口、关键参数与使用约束，供开发者快速定位所需命令；任意命令追加 `--help` 可查看该版本的完整参数说明。

## 能力总览

[能力参考](../../raw/cli/capabilities.md) 将 CLI 能力划分为四大类：

| 能力域 | 命令前缀 | 说明 |
| --- | --- | --- |
| 模型调用 | `bl text` / `image` / `video` / `speech` / `vision` / `batch` / `decision` | 文本与全模态对话、图像/视频生成编辑、TTS/ASR、视觉理解、批量推理、决策判定 |
| 模型训练与部署 | `bl dataset` / `finetune` / `deploy` / `cmodel` / `eval` | 数据集管理、微调、部署与吞吐预留、自定义模型导入、模型评测 |
| Agent 基础设施 | `bl managed-agent` / `flow-agent` / `knowledge` / `memory` / `search` / `mcp` / `connector` / `sandbox` / `agents security` / `parsex` | Agent 生命周期、应用与工作流、知识库、记忆、联网搜索、MCP/技能、连接器、沙箱、安全、文档解析 |
| 平台管理与工具 | `bl usage` / `monitor` / `log` / `alert` / `auth` / `config` | 用量配额、可观测性、鉴权与 Profile、模型市场与文件工具 |

## 模型调用

入口见 [模型调用](../../raw/cli/capabilities/model-invocation.md)。所有模型调用命令均需 API Key 鉴权。

### 文本对话与全模态

```bash
bl text chat --message "通义千问是什么？"
bl text chat --batch --model qwen-plus --message "你好" --timeout 3600
```

关键参数（详见 [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md)）：

- `--api <chat|responses>`：默认 `chat`；`--model` 默认 `qwen3.8-max`。
- `--message`（可重复，支持 `role:` 前缀）或 `--messages-file`（`-` 表示 stdin）、`--system`。
- 采样与长度：`--max-tokens`（默认 4096）、`--temperature`（0.0–2.0]、`--top-p`。
- 推理控制：`--enable-thinking [true|false]`（裸 flag 即 true）、`--thinking-budget`（默认 4096）。
- 工具：`--tool <json-or-path>` 自定义工具；`--builtin-tool` 支持 `web_search`、`web_extractor`、`code_interpreter`、`web_search_image`、`image_search`（Responses API；Chat 仅映射 `web_search`/`code_interpreter`）。
- `--enable-search`：仅 Chat Completions 生效，`qwen3.8-max` 默认开启。
- `--stream`：TTY 中默认开启；`--batch` 强制非流式。
- `--prime` / `--workspace-id`：使用工作空间专属 Endpoint。

约束：`--batch` 不能与 `--prime`、`--api responses`、`--stream` 同用，总超时默认 300 秒，`--timeout` 取值 60–3600 秒；Prime 模式必须显式指定模型且仅支持 Chat Completions。

### 图像与视频

| 命令 | 默认模型 | 常用参数 |
| --- | --- | --- |
| `bl image generate` | `qwen-image-3.0` | `--prompt`（必填）、`--size`（比例或 `W*H`）、`--n`（≤6）、`--seed`、`--negative-prompt`、`--watermark`、`--async`、`--concurrent`、`--out-dir` |
| `bl image edit` | `qwen-image-3.0` | `--image`（可重复，多图融合）、`--prompt`、`--function`（wanx*-imageedit，默认 `description_edit`） |
| `bl video generate` | `happywan` | `--prompt`（必填）、`--image` / `--last-frame`（首尾帧 kf2v）、`--file`（仅 `wan3.0-video`）、`--resolution`（默认 1080P）、`--ratio`、`--duration`、`--download`、`--async` |

`--model auto` 会通过百炼自研 MCP 自动路由 AIGC 模型，仅接受 MCP 工具支持的参数；`--seed`、`--watermark`、`--prime`、`--async` 等不兼容参数直接返回用法错误，不会回退 REST。视频侧 HappyWan 的 `--duration` 必须为 `-1` 或 2–45 的整数，且需要与 API Key 同地域的工作空间 Endpoint，旧版 DashScope 公共域名不支持。详见 [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md) 与 [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md)。

### 语音与视觉

- `bl speech synthesize`：`--text` / `--text-file`、`--model`（默认 `qwen-audio-3.1-tts-flash`）、`--voice`（`--list-voices` 列出内置音色）、`--format`（mp3/pcm/wav/opus，流式默认 pcm）、`--sample-rate`、`--volume`（0–100）、`--rate` / `--pitch`（0.5–2.0）、`--instruction`、`--enable-ssml`、`--stream`。使用 CosyVoice 音色须显式指定 `cosyvoice-v3-flash`。
- `bl speech recognize`：`--url` 可重复，最多 100 个音频文件；支持热词词汇表管理。
- `bl vision describe`：`--image` / `--video`、`--prompt`、`--model`（默认 `qwen3-vl-plus`）；`--ocr-task` 切换到 DashScope 原生 OCR（默认模型 `qwen-vl-ocr`），支持 `advanced_recognition`、`key_information_extraction`、`table_parsing`、`document_parsing`、`formula_recognition`、`text_recognition`、`multi_lan` 七种任务。图片最短边须 >10px，视频仅支持 mp4/mov/avi/mkv/webm。

### 批量推理与决策模型

`bl batch` 用于异步文件批量任务，与同步单请求 `bl text chat --batch` 是两条独立路径：

```bash
bl batch convert --file input.csv --model qwen-plus --output-file input.jsonl
bl batch create --file input.jsonl
bl batch get --batch-id <batch-id> --follow
bl batch download --batch-id <batch-id> --csv
```

`convert` 本地执行、无需鉴权，仅支持文本与 Embedding 字段映射（多模态/多轮需自行编写 JSONL）；`create` 支持 `--file` 或 `--input-file-id`（文件 ID / OSS URL / `oss:region:bucket/path`），`--completion-window` 为 24–336 小时。

`bl decision` 返回 `choice` / `noul` / `score` 类型化判定与概率，适合工单分类、意图判断、风险分级。必须提供 Workspace ID，支持 `cn-beijing`（默认）与 `ap-southeast-1`；`--state` 始终按字符串发送，传对象/数组用 `--state-file` 或 `--request-file`（会自动移除 `label`、`target`，可直接复用训练样本）。单次请求建议不超过 16 个问题。参见 [决策模型](../../raw/cli/capabilities/model-invocation/decision.md)。

## 模型训练与部署

- **数据集**：`bl dataset upload` / `validate`，支持 `.jsonl` 与含 `data.jsonl` 清单的 `.zip`；七种 Schema（`chatml`、`dpo`、`cpt`、`decision`、`tts`、`image`、`video`）默认逐条自动识别。上限：文本/CPT/decision/TTS 300MB，图像/视频 ZIP 1GB。上传走 OpenAI 兼容 `/compatible-mode/v1/files` 以保留 `purpose` 标签。
- **微调**：按模态选择 `bl finetune text|audio|image|video create`。文本支持 `sft`、`sft-lora`、`dpo`、`dpo-lora`、`cpt`；`--base-model` 与 `--datasets` 必填，数据集可传 file-id、本地 `.jsonl`（先校验再上传）或 `oss://` 挂载（服务端原地读取，不做本地校验）。LoRA 超参 `--lora-rank/alpha/dropout`，Checkpoint 策略 `--save-strategy/steps/total-limit`，预置数据混入需同时提供 `--augmentation-types` 与 `--augmentation-ratio`。详见 [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md)。
- **部署**：`bl deploy text|audio|image create`。文本/图像默认 `lora`（按 Token 计费），音频默认 `mu`；`--plan ptu` 时 `--charge-type`、`--input-tpm`、`--output-tpm` 必填，容量单位 kTPM（1 kTPM = 1000 Tokens/分钟），预付费周期 `Day` 或 `Hour`（固定 8 小时闲时窗口）。创建部署会购买资源并产生费用，属高危操作。
- **模型导入**：`bl cmodel base-models / import / watch / list`，从 OSS 导入，`--object-key` 必须以 `/` 结尾且非 Bucket 根目录；Bucket 需带 `bailian-datahub-access=read` 标签，不支持归档类存储与 SSE-KMS。导入 API 仅北京地域开放，固定使用公共 DashScope Endpoint，忽略 Profile 的 Base URL。当前产品版本主要支持 LoRA，`full` 可能被服务端拒绝。
- **评测**：`bl eval benchmark list/get`、`bl eval baseline create`、自定义任务、维度、报告与排行榜，需 Console 鉴权；基线评测会产生推理 Token 费用。

> **注意**：[模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md) 是已废弃的合并入口，内容已拆分为 `finetune` 与 `deploy` 两页；同时 [模型训练与部署](../../raw/cli/capabilities/training-deployment.md) 的目录未列出 `eval`，但 [模型评测](../../raw/cli/capabilities/training-deployment/eval.md) 页面已存在，按实际命令为准。

## Agent 基础设施

入口见 [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md)。

| 能力 | 代表命令 | 要点 |
| --- | --- | --- |
| Managed Agent | `bl managed-agent init / validate / apply`，及 agents、environments、skills、vaults、deployments、sessions、files、memory-stores、webhooks 子命令 | 以 `agents.yaml` 做基础设施即代码；创建类命令需 `--yes` 确认 |
| Flow Agent | `bl flow-agent call / list / get / create / update / publish` | `call` 需 `--app-id` + `--prompt`，支持 `--session-id`、`--pipeline-ids`、`--memory-id`、`--biz-params`；管理类命令需 Console 鉴权 |
| Knowledge（原 RAG） | `bl knowledge search / chat` | 通过 `--agent-id` 调用已发布的检索/问答服务，检索策略由服务端配置决定；`--agent-version beta` 调试草稿 |
| Memory | `bl memory add / search / list / update / delete`、`profile *`、`skill export` | 必须提供 Workspace ID 且 API Key 同属该空间；账号级限流 add 120 QPM、search 300 QPM、合计 3000 QPM |
| 联网搜索 | `bl search web` | `--mode model`（默认，模型 `enable_search` 作答，不返回网页列表）/ `--mode mcp`（返回 pages，支持 `--count`、`--list-tools`） |
| MCP & Skill | `bl mcp list / get / tools / call` | `call --target <server.tool>`，`--arg k=v` 与 `--json` 合并（`--arg` 优先）；`--url` 可指向非百炼 MCP |
| Connector | `bl connector tools → schema → call` | 三步流程：发现工具与已授权实例 → 查看入参 → 按 schema 传 `--json` 执行；授权在控制台完成 |
| Sandbox | `bl sandbox list / get / create` 及模版管理 | 仅 `cn-beijing`，首次使用需完成 SLR 授权；凭据默认脱敏，`--show-credentials` 获取原值 |
| Security | `bl agents security overview / alerts` | 固定统计最近 24 小时，地域固定 `cn-beijing` |
| ParseX | `bl parsex parse submit / result`、`extract submit / result` | 提交立即返回 `data.biz_id`，用 `result --follow` 等待；抽取按 JSON Schema 进行 |

## 平台管理与工具

- **用量与配额**：`bl usage free / stats / summary / freetier / token-plan`，可查免费额度、到期时间、按模型类型的用量，以及免费额度耗尽自动停止开关（默认启用，`--off` 停用）。
- **监控、日志与告警**：`bl monitor` / `bl log` / `bl alert`，需先 `bl auth login --console` 并开通对应投递服务。`monitor` 与 `alert history` 默认最近 7 天，`log` 默认最近 1 小时；业务结果默认 JSON（即使 Profile 为 text），需文本输出时显式 `--output text`。
- **配置与工具**：`bl auth login`（API Key / 控制台浏览器 / OpenAPI AK/SK / OAuth，多种凭证可共存）、Profile 管理、模型市场、文件上传。OAuth 登录需 CLI ≥ 2.16.0，使用授权码 + PKCE 换取 STS，**不会创建模型 API Key**，模型调用仍需单独配置。详见 [配置与工具](../../raw/cli/capabilities/platform-management/config.md)。

## 通用约定与关键参数

- **凭证解析顺序**：`--api-key` > `DASHSCOPE_API_KEY` > `bl auth login` 当前激活 Profile。
- **Base URL 优先级**：`--base-url` > `DASHSCOPE_BASE_URL` > Profile `base_url`；未配置时按 Workspace 推导专属 Endpoint。
- **Workspace ID 优先级**：`--workspace-id` > `BAILIAN_WORKSPACE_ID` > 配置项 `workspace_id`。Memory、Connector、ParseX、Decision、Sandbox、Security 等强依赖该值。
- **全局参数**：`--output <text|json>`、`--timeout`、`--quiet`、`--verbose`、`--dry-run`、`--config <profile>`、`--help`。全局参数可置于命令路径之前（如 `bl --config token-plan auth status`），命令专属参数与凭证参数须放在命令路径之后。
- **本地文件自动上传**：接受 URL 的参数同样接受本地路径，CLI 自动上传至临时存储，有效期 48 小时。
- **异步与并发**：生成类命令支持 `--async`（直接返回任务 ID）、`--concurrent`、`--poll-interval`；HappyWan/Prime 的 `--async` 会随任务 ID 返回 `base_url` 与 `config`，查询/下载时需回传。
- **高危操作**：删除、创建计费资源等命令未加 `--yes` 时阻断执行（退出码 7），预览改用 `--dry-run`。

## 限制与注意事项

- 各能力页的核实基准版本不同（如 text-chat 为 2.8.4、vision 为 2.18.0、video 默认模型与时长行为为 2.21.0），参数与默认值以本机 `bl <command> --help` 为准。
- 地域限制：模型导入、Sandbox、AgentStudio Security 仅 `cn-beijing`；Decision 支持 `cn-beijing` 与 `ap-southeast-1`，API Key 必须与目标地域匹配。
- Token Plan 订阅 Key 无法授权 `bl search web --mode mcp`；`--batch` 也会拒绝显式指定的实时或 Token Plan Endpoint。
- `--model auto` 的 MCP 路由不做参数降级，遇到不支持的参数直接报用法错误。

> **注意**：默认模型在不同页面记载不一致——文本与联网搜索页记为 `qwen3.8-max`，图像页记为 `qwen-image-3.0`，视频页记为 `happywan`，且视频页说明默认值已按 2.21.0 更新。这些默认值随版本变化，脚本中建议显式指定 `--model`。

> **注意**：[Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md) 中残留 `kscli config set workspace_id <id>` 的旧命令名写法，当前 CLI 命令名为 `bl`，应使用 `bl config set workspace_id <id>`。

> **注意**：Memory 命令在 2.5.0 存在不兼容变更，从更早版本升级前请先查阅更新日志；Managed Agent 中 `skill-list`、`session events` 等旧写法仅作兼容别名保留，新脚本请使用 `skill list`、`session event list`。

## 来源文档

- [模型调用](../../raw/cli/capabilities/model-invocation.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/model-invocation)
- [能力参考](../../raw/cli/capabilities.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/capabilities)
- [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/text-chat)
- [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/video)
- [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/image)
- [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/speech)
- [决策模型](../../raw/cli/capabilities/model-invocation/decision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/decision)
- [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/vision)
- [批量推理](../../raw/cli/capabilities/model-invocation/batch.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/batch)
- [模型训练与部署](../../raw/cli/capabilities/training-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/training-deployment)
- [模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune-deploy)
- [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/dataset)
- [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/deploy)
- [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune)
- [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/cmodel)
- [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/managed-agent)
- [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/agent-infrastructure)
- [模型评测](../../raw/cli/capabilities/training-deployment/eval.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/eval)
- [Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/rag)
- [Flow Agent](../../raw/cli/capabilities/agent-infrastructure/flow-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/flow-agent)
- [Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/memory)
- [联网搜索](../../raw/cli/capabilities/agent-infrastructure/web-search.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/web-search)
- [MCP & Skill](../../raw/cli/capabilities/agent-infrastructure/mcp-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/mcp-skill)
- [Connector](../../raw/cli/capabilities/agent-infrastructure/connector.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/connector)
- [Sandbox](../../raw/cli/capabilities/agent-infrastructure/sandbox.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/sandbox)
- [Security](../../raw/cli/capabilities/agent-infrastructure/security.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/security)
- [ParseX 文档解析](../../raw/cli/capabilities/agent-infrastructure/parsex.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/parsex)
- [用量与配额](../../raw/cli/capabilities/platform-management/usage-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/usage-quota)
- [平台管理与工具](../../raw/cli/capabilities/platform-management.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/platform-management)
- [监控、日志与告警](../../raw/cli/capabilities/platform-management/monitor-log-alert.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/monitor-log-alert)
- [配置与工具](../../raw/cli/capabilities/platform-management/config.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/config)


