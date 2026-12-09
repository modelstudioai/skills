# cli capabilities

阿里云百炼 CLI（`bl`）将模型调用、训练部署、Agent 基础设施与平台管理四大类能力收敛为终端命令，覆盖从文本对话到视频生成、从数据集上传到 Agent 编排的完整链路。本页汇总各能力的命令入口、关键参数与使用约束，便于开发者快速定位所需命令；任意命令追加 `--help` 可查看完整参数说明。

## 能力总览

CLI 能力按四个域组织，详见 [能力参考](../../raw/cli/capabilities.md)：

| 能力域 | 子能力 | 命令前缀 |
| --- | --- | --- |
| 模型调用 | 文本/全模态、图像、视频、语音、视觉理解、批量推理、决策模型 | `bl text` / `bl image` / `bl video` / `bl speech` / `bl vision` / `bl batch` / `bl decision` |
| 模型训练与部署 | 数据集、微调、部署、模型导入、评测 | `bl dataset` / `bl finetune` / `bl deploy` / `bl cmodel` / `bl eval` |
| Agent 基础设施 | Managed Agent、Flow Agent、Knowledge、Memory、联网搜索、MCP & Skill、Connector、Sandbox、Security、ParseX | `bl managed-agent` / `bl flow-agent` / `bl knowledge` / `bl memory` / `bl search` / `bl mcp` / `bl connector` / `bl sandbox` / `bl agents security` / `bl parsex` |
| 平台管理与工具 | 用量配额、监控日志告警、鉴权配置 | `bl usage` / `bl monitor` / `bl log` / `bl alert` / `bl auth` / `bl config` |

## 模型调用

### 支持的模型与默认值

| 能力 | 命令 | 默认模型 | 说明 |
| --- | --- | --- | --- |
| 文本对话 | `bl text chat` | qwen3.8-max | OpenAI 兼容 Chat / Responses API |
| 图像生成 | `bl image generate` | qwen-image-3.0 | 支持 Qwen-Image / wan2.x |
| 图像编辑 | `bl image edit` | qwen-image-3.0 | 支持多图融合、wanx*-imageedit 功能 |
| 视频生成 | `bl video generate` | wan3.0-video | 文生视频、图生视频、首尾帧、文件生视频 |
| 参考生视频 | `bl video ref` | — | 多主体、多镜头、语音 |
| 语音合成 | `bl speech synthesize` | qwen-audio-3.1-tts-flash | CosyVoice 音色需显式指定 cosyvoice-v3-flash |
| 语音识别 | `bl speech recognize` | — | FunAudio-ASR / Qwen-ASR Flash，单次最多 100 个音频 |
| 视觉理解 | `bl vision describe` | qwen3-vl-plus（OCR 任务 qwen-vl-ocr） | 图像、文档、长视频解析 |
| 决策模型 | `bl decision` | decision-model-preview | 返回 choice / noul / score 及概率 |

> **注意**：各能力页核实的 CLI 版本不一致——[文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md) 以 bl 2.8.4 为基准，[视觉理解](../../raw/cli/capabilities/model-invocation/vision.md) 以 bl 2.18.0 为基准，而 [批量推理](../../raw/cli/capabilities/model-invocation/batch.md)、[图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md) 仍以 bl 2.8.0 为基准。低版本文档中的参数可能已被后续版本扩展，请以本机 `bl <command> --help` 输出为准。

### 关键参数

**文本对话**（`bl text chat --message <text>`）：

- `--api <chat|responses>`：选择 API，默认 chat。
- `--system` / `--messages-file`：系统提示词与 JSON 消息数组（`-` 表示 stdin）。
- `--max-tokens`（默认 4096）、`--temperature`（(0.0, 2.0]）、`--top-p`。
- `--enable-thinking` / `--thinking-budget`：思考模式与思考 Token 上限（默认 4096）。
- `--enable-search`：仅 Chat Completions API 生效；qwen3.8-max 默认开启。
- `--builtin-tool`：Responses 内置工具（web_search、code_interpreter 等）；Chat 仅映射 web_search / code_interpreter。
- `--batch`：同步 Batch Chat，强制非流式，超时 60–3600 秒（默认 300），不能与 `--prime`、`--api responses`、`--stream` 同用。
- `--prime` / `--workspace-id`：工作空间专属 Endpoint，必须显式指定模型，当前仅支持 Chat Completions。

**AIGC 通用参数**（图像/视频/语音）：`--seed`（复现）、`--negative-prompt`、`--watermark`（默认 true）、`--async`（直接返回任务 ID）、`--concurrent`（并行请求数）、`--poll-interval`（轮询间隔）。

**自动路由**：`--model auto` 通过百炼自研 MCP 路由 AIGC 模型，只接受 MCP 工具支持的参数；不兼容参数（如 `--seed`、`--watermark`、`--async`）直接报用法错误，不回退 REST。

### 批量推理

异步文件批量任务与同步 `bl text chat --batch` 是两条独立路径，典型流程：

```bash
bl batch convert --file input.csv --model qwen-plus --output-file input.jsonl
bl batch create --file input.jsonl
bl batch get --batch-id <batch-id> --follow
bl batch download --batch-id <batch-id> --csv
```

- `convert` 本地执行、无需鉴权，仅支持文本与 Embedding 字段映射；多模态或多轮输入需手写 JSONL。
- `create` 支持本地 JSONL 或 `--input-file-id`（文件 ID / OSS URL），完成窗口 24h–7d。
- CSV 的 ID 列始终按字符串处理，电子表格导入时设为文本格式避免丢失前导零。

### 视觉理解与 OCR

`bl vision describe` 不带 `--ocr-task` 时调用 Qwen-VL 返回自然语言描述；传入后切换到 DashScope 原生 OCR 接口，支持七种任务：advanced_recognition、key_information_extraction、table_parsing、document_parsing、formula_recognition、text_recognition、multi_lan。图片最短边必须 >10px；视频仅支持 mp4/mov/avi/mkv/webm。

### 决策模型

需要 Workspace 专用 Endpoint（`--workspace-id` 或 `BAILIAN_WORKSPACE_ID`），支持 cn-beijing（默认）与 ap-southeast-1，API Key 须与地域匹配。问题类型含 choice / noul / score；单次请求建议不超过 16 个问题。`--request-file` 会自动移除 `label` 和 `target`，可直接复用训练样本。

## 模型训练与部署

### 数据集

`bl dataset upload` / `validate` 支持七种 Schema：chatml（SFT）、dpo、cpt、decision、tts、image、video，未指定 `--schema` 时逐条自动识别。容量上限：文本/CPT/decision/TTS 为 300MB，图像/视频 ZIP 为 1GB。上传走 OpenAI 兼容 `/compatible-mode/v1/files` Endpoint 以保留 purpose 标签。`validate` 纯本地执行，无需鉴权。

### 微调

按模态选择创建命令（详见 [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md)）：

| 模态 | 命令 | 训练方式 |
| --- | --- | --- |
| 文本 | `bl finetune text create` | sft、sft-lora、dpo、dpo-lora、cpt |
| 音频 | `bl finetune audio create` | 音频模型微调 |
| 图像 | `bl finetune image create` | 图像生成微调 |
| 视频 | `bl finetune video create` | 视频生成微调 |

关键参数：`--base-model`（基础模型，非输出名）、`--datasets`（file-id / 本地路径 / `oss://` 挂载，逗号分隔）、LoRA 超参（`--lora-rank` / `--lora-alpha` / `--lora-dropout`）、Checkpoint 策略（`--save-strategy` / `--save-steps` / `--save-total-limit`）。本地路径先校验再上传；OSS 挂载由服务端原地读取，不做本地校验。

> **注意**：[模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md) 是已拆分的旧入口页，实际内容分别位于「模型微调」与「模型部署」两页，引用时请使用新页面。

### 部署

`bl deploy text/audio/image create` 按模态创建部署。计费方案 `--plan`：

- **lora**（文本/图像默认）：按 Token 计费。
- **ptu**：吞吐预留，`--charge-type`、`--input-tpm`、`--output-tpm` 必填，容量单位 kTPM（1 kTPM = 1000 Tokens/分钟）；预付费支持 Day / Hour（8 小时闲时窗口）周期与自动续费。
- **mu**（音频默认）：按模型单元计费，仅支持 POST_PAY。

创建部署会购买资源、产生费用；高危操作需 `--yes` 确认。

### 模型导入

`bl cmodel import` 从 OSS 导入自定义模型（LoRA / full 权重）。约束：

- 仅北京地域开放，固定调用公共 DashScope Endpoint，不使用 Profile Base URL。
- Bucket 需带 `bailian-datahub-access=read` 标签，不支持归档类存储与 SSE-KMS；`--object-key` 必须以 `/` 结尾且非根目录。
- 当前产品版本支持 LoRA；提交 `full` 可能被服务端拒绝（CLI 不隐藏该值）。
- 删除已导入模型未加 `--yes` 时阻断执行（退出码 7）。

### 评测

`bl eval` 覆盖基准目录（benchmark list/get）、基线评测（baseline create）、自定义任务、维度、报告与排行榜，需要 Console 鉴权。基线场景仅支持 text-generation 与 vision-understanding；运行基准会产生推理 Token 费用，可用 `--sample-percent` 采样降本。

## Agent 基础设施

### Managed Agent 与 Flow Agent

- **Managed Agent**（[Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md)）：以基础设施即代码方式管理 Agent。`init` 生成 agents.yaml → `validate` 离线校验 → `apply` 部署；另提供项目构建、会话/状态管理及 AgentStudio 全部资源（Agents、Environments、Skills、Vaults、Deployments、Sessions、Files、Memory Stores、Webhooks）的直接操作。
- **Flow Agent**：`bl flow-agent call --app-id <id> --prompt <text>` 调用智能体或工作流应用（API Key 鉴权），支持 `--session-id` 多轮、`--pipeline-ids` 知识库、`--memory-id` 长期记忆、`--biz-params` 工作流变量；list/get/create 等管理命令需 Console 鉴权。

### Knowledge 与 Memory

- `bl knowledge search/chat` 通过 `--agent-id` 调用已发布的检索/问答服务，检索策略由服务端配置决定；`--agent-version beta` 可调试草稿配置。
- `bl memory add/search` 写入与检索长期记忆，另有节点管理、画像模板与技能记忆导出。所有命令必须提供 Workspace ID 且 API Key 属于同一业务空间。账号级限流：add 120 QPM、search 300 QPM、合计 3000 QPM；收到 429 时退避重试，间隔至少 1 秒。

> **注意**：Memory 命令在 CLI 2.5.0 有不兼容变更，从早期版本升级前请先查阅更新日志。

### 联网搜索、MCP 与 Connector

- `bl search web` 默认 model 模式（模型 enable_search 作答，返回单文本块）；`--mode mcp` 调用 WebSearch MCP 服务返回 pages 列表，`--count` / `--list-tools` 仅 MCP 模式可用。Token Plan 订阅 Key 无法授权 MCP 模式。
- `bl mcp list/get/tools/call` 编排 MCP 服务；`call --target <server.tool>` 以点号连接 Server Code 与工具名，`--arg` 值优先按 JSON 解析。`--url` 可覆盖非百炼 Endpoint，先尝试 Streamable HTTP 再回退 SSE。
- `bl connector tools → schema → call` 三步调用已授权连接器：先按意图发现工具与实例，再查入参定义，最后传 JSON 执行。App 连接与账号授权须在控制台完成。

### Sandbox、Security 与 ParseX

- **Sandbox**：实例与模版生命周期管理，仅支持 cn-beijing，首次使用需完成 SLR 授权；连接凭据默认脱敏，`--show-credentials` 获取原值。
- **Security**：`bl agents security overview/alerts` 查询防护统计与告警，固定统计最近 24 小时，地域固定 cn-beijing。
- **ParseX**：`bl parsex parse submit` 提交文档/音视频解析，`extract submit` 按 JSON Schema 抽取字段。提交立即返回 `data.biz_id`，用 `result --follow` 等待结果。

## 平台管理与工具

### 鉴权与配置

凭证解析优先级：`--api-key` > `DASHSCOPE_API_KEY` 环境变量 > `bl auth login` 保存的当前 Profile。登录方式（详见 [配置与工具](../../raw/cli/capabilities/platform-management/config.md)）：

```bash
bl auth login --api-key <key>     # 模型 API Key
bl auth login --console           # 控制台浏览器登录
bl auth login --oauth             # 阿里云 OAuth（需 CLI ≥ 2.16.0）
```

OAuth 使用授权码 + PKCE 换取 STS，同时用于控制台与 OpenAPI；无浏览器环境用 `--no-browser` 粘回回调 URL。OAuth 不会创建模型 API Key，模型调用仍需单独配置；凭据明文保存在配置目录 `oauth/` 下，注意保管。

Workspace ID 解析优先级（多数 Agent 类命令通用）：`--workspace-id` > `BAILIAN_WORKSPACE_ID` > 配置项 `workspace_id`。Base URL 优先级：`--base-url` > `DASHSCOPE_BASE_URL` > Profile base_url。

### 用量、监控与告警

- `bl usage free/stats/summary/token-plan`：免费额度、用量统计与 Token Plan 配额；`usage freetier` 管理免费额度耗尽自动停止（默认启用）。
- `bl monitor/log/alert`：调用监控、日志与告警规则，需先 `bl auth login --console` 并开通对应投递服务。monitor 与 alert history 默认查最近 7 天，log 默认最近 1 小时；业务结果默认 JSON 输出，即使 Profile 配置为 text。

## 通用约定与限制

1. **本地文件自动上传**：所有接受文件 URL 的参数也接受本地路径，CLI 自动上传到临时存储，有效期 48 小时，无需手动托管。
2. **高危操作保护**：删除类操作未显式追加 `--yes` 时阻断执行（退出码 7）；预览请求用 `--dry-run`。
3. **全局参数位置**：全局参数可放在命令路径之前（如 `bl --config token-plan auth status`），命令专属参数须放在命令路径之后。
4. **地域限制**：模型导入、Sandbox、Security 仅 cn-beijing；决策模型支持 cn-beijing 与 ap-southeast-1。
5. **Prime 模式**：必须显式指定模型；文本 Prime 当前仅支持 Chat Completions API。
6. **费用提示**：创建部署、运行评测基准均会产生资源或推理费用，执行前请确认。

## 来源文档

- [能力参考](../../raw/cli/capabilities.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/capabilities)
- [模型调用](../../raw/cli/capabilities/model-invocation.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/model-invocation)
- [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/text-chat)
- [批量推理](../../raw/cli/capabilities/model-invocation/batch.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/batch)
- [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/video)
- [决策模型](../../raw/cli/capabilities/model-invocation/decision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/decision)
- [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/image)
- [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/speech)
- [模型训练与部署](../../raw/cli/capabilities/training-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/training-deployment)
- [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/vision)
- [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/dataset)
- [模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune-deploy)
- [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune)
- [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/deploy)
- [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/cmodel)
- [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/agent-infrastructure)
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
- [用量与配额](../../raw/cli/capabilities/platform-management/usage-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/usage-quota)
- [监控、日志与告警](../../raw/cli/capabilities/platform-management/monitor-log-alert.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/monitor-log-alert)
- [配置与工具](../../raw/cli/capabilities/platform-management/config.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/config)


