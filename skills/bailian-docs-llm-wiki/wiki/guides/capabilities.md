# capabilities

百炼 CLI（`bl`）的能力总览，覆盖模型调用、训练与部署、Agent 基础设施、平台管理四大类命令组。本页汇总各能力对应的命令入口、默认模型、关键参数与使用限制，便于快速定位到具体子文档。所有命令追加 `--help` 可查看完整参数说明；接受文件 URL 的参数同样接受本地路径，CLI 会自动上传到临时存储（有效期 48 小时）。

## 能力地图

| 类别 | 命令组 | 主要用途 |
| --- | --- | --- |
| 模型调用 | `bl text` / `bl omni` / `bl image` / `bl video` / `bl speech` / `bl vision` / `bl batch` / `bl decision` | 文本对话、全模态交互、图像/视频生成编辑、语音合成识别、视觉理解、批量推理、决策判定 |
| 训练与部署 | `bl dataset` / `bl finetune` / `bl deploy` / `bl cmodel` | 数据集校验上传、多模态微调、部署与吞吐预留、自定义模型导入 |
| Agent 基础设施 | `bl managed-agent` / `bl flow-agent` / `bl knowledge` / `bl memory` / `bl search` / `bl mcp` / `bl connector` / `bl sandbox` / `bl agents security` / `bl parsex` | Agent 生命周期、应用与工作流、知识库、长期记忆、联网搜索、MCP 与技能、连接器、沙箱、安全防护、文档解析 |
| 平台管理 | `bl usage` / `bl monitor` / `bl log` / `bl alert` / `bl auth` / `bl config` | 用量配额、监控日志告警、鉴权与 Profile、通用工具 |

分类入口见 [模型调用](../../raw/cli/capabilities/model-invocation.md)、[模型训练与部署](../../raw/cli/capabilities/training-deployment.md)、[Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md) 和 [平台管理与工具](../../raw/cli/capabilities/platform-management.md)。

## 模型调用

### 支持的模型与默认值

| 命令 | 默认模型 | 说明 |
| --- | --- | --- |
| `bl text chat` | `qwen3.8-max` | OpenAI 兼容 Chat Completions / Responses API |
| `bl omni` | Qwen-Omni | 文本输入 + 音频输出 |
| `bl image generate` / `edit` | `qwen-image-3.0` | 亦支持 wan2.x、Wan 2.7、wanx*-imageedit |
| `bl video generate` / `ref` | `wan3.0-video` | 亦支持 wan2.6-t2v/r2v、happyhorse-1.1-i2v/r2v |
| `bl speech synthesize` | Profile TTS 模型，否则 `qwen-audio-3.1-tts-flash` | CosyVoice 音色需显式指定 `cosyvoice-v3-flash` |
| `bl speech recognize` | Profile ASR 模型，否则 `fun-asr` | 同步：`qwen3-asr-flash*`、`fun-asr-flash*`；异步：`fun-asr`、`paraformer-*` |
| `bl vision describe` | `qwen3-vl-plus` | 图片、视频、文档解析 |
| `bl decision` | `decision-model-preview` | 返回 choice / noul / score 及概率 |
| `bl search web` | `qwen3.8-max` | model 模式经 `enable_search` 联网作答 |

AIGC 类命令（image / video / speech）支持 `--model auto`，通过百炼自研 MCP 自动路由模型，但只接受 MCP 工具支持的参数；传入 `--seed`、`--watermark`、`--async`、`--format` 等不兼容参数会直接返回用法错误，**不会回退到 REST 调用**。

### 关键参数

- **文本对话**：`--message`（可重复，支持 `role:` 前缀）或 `--messages-file`、`--system`、`--max-tokens`（默认 4096）、`--temperature`、`--top-p`、`--tool`、`--enable-thinking` / `--thinking-budget`（默认 4096）、`--stream`（TTY 默认开启）。详见 [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md)。
- **生成类**：`--prompt` / `--negative-prompt`、`--size`（比例或像素）、`--resolution`（720P/1080P，默认 1080P）、`--duration`（默认 5 秒）、`--n`（最多 6）、`--seed`、`--watermark`（默认 true）、`--async`、`--concurrent`、`--poll-interval`。
- **语音**：`--voice` / `--list-voices`、`--format`（mp3/pcm/wav/opus）、`--sample-rate`、`--volume`（0–100）、`--rate` / `--pitch`（0.5–2.0）、`--instruction`、`--enable-ssml`、`--stream`。
- **决策模型**：`--state` / `--state-file`、`--questions` / `--questions-file`、`--request-file`，问题类型 `choice` / `noul` / `score`。单次请求建议不超过 16 个问题。

### 两种"批量"的区别

```bash
# 同步单请求 Batch Chat（强制非流式）
bl text chat --batch --model qwen-plus --message "你好" --timeout 3600

# 异步文件批量任务
bl batch convert --file input.csv --model qwen-plus --output-file input.jsonl
bl batch create --file input.jsonl
bl batch get --batch-id <id> --follow
bl batch download --batch-id <id> --csv
```

`--batch` 的超时默认 300 秒，`--timeout` 取值 60–3600 秒，不能与 `--prime`、`--api responses`、`--stream` 同用。异步任务的完成窗口为 24h–7d（`--completion-window`），`batch convert` 在本地执行无需鉴权。完整流程见 [批量推理](../../raw/cli/capabilities/model-invocation/batch.md)。

> **注意**：`batch convert` 仅支持文本与 Embedding 的字段映射，多模态或多轮输入需直接编写 JSONL；CSV 的 ID 列始终按字符串处理，用电子表格导入时须设为文本格式以免丢失前导零。

## 训练与部署

### 数据集

`bl dataset upload` / `validate` 支持七种 Schema：`chatml`（SFT）、`dpo`、`cpt`、`decision`、`tts`、`image`、`video`，未指定 `--schema` 时逐条自动识别。容量上限：文本/CPT/decision/TTS 为 300MB，图像与视频 ZIP 为 1GB。默认抽样校验约 160 行，`--full-validate` 逐行 `JSON.parse`。上传走 OpenAI 兼容 `/compatible-mode/v1/files`，以保留 `purpose` 标签。参见 [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md)。

### 微调

按模态选择创建命令：`bl finetune text|audio|image|video create`。文本训练类型 `sft | sft-lora | dpo | dpo-lora | cpt`（默认 `sft-lora`），在接口边界转换为服务端值（如 `sft-lora -> efficient_sft`）。`--datasets` / `--validations` 接受 file-id、本地 `.jsonl` 或 `oss://<bucket>/<key>`；OSS 挂载由服务端原地读取，不做本地校验。LoRA 超参 `--lora-rank` / `--lora-alpha` / `--lora-dropout`，预置数据混合需同时提供 `--augmentation-types` 与 `--augmentation-ratio`（0.0–2.0）。详见 [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md)。

### 部署

`bl deploy text|audio|image create`。计费方案 `--plan lora|ptu|mu`：文本与图像默认 `lora`（按 Token），音频默认 `mu`（按模型单元）。`plan=ptu` 时 `--charge-type`、`--input-tpm`、`--output-tpm` 必填，单位为 kTPM（1 kTPM = 1000 Token/分钟）。8 小时闲时窗口仅适用于预付费 `ptu_default`，需同时指定 `--pricing-cycle Hour --duration 8 --auto-renewal false --service-tier ptu_default`。

> **注意**：创建部署会购买或开通资源并可能产生费用，属高风险操作，需 `--yes` 确认。

### 模型导入

`bl cmodel import --base-model <model> --weight-type lora|full --bucket <bucket> --object-key <dir/>`。Bucket 需带 `bailian-datahub-access=read` 标签，不能使用归档类存储或 SSE-KMS，目录须包含 `adapter_model.safetensors`、`adapter_config.json`、`config.json` 等文件。

> **注意**：API 契约保留 `lora` 和 `full` 两个值，但当前产品版本仅支持导入 LoRA，提交 `full` 可能被服务端拒绝。导入 API 目前仅在北京地域开放，固定调用北京公共 DashScope Endpoint，不使用 Profile 的 Base URL。详见 [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md)。

## Agent 基础设施

- **Managed Agent**：以基础设施即代码方式管理 Agent，`init` → `validate` → `plan` → `apply`，配置文件默认 `agents.yaml`；同时可直接操作 AgentStudio 的 Agents、Environments、Skills、Vaults、Deployments、Sessions、Files、Memory Stores、Webhooks。见 [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md)。
- **Flow Agent**：`bl flow-agent call --app-id <id> --prompt <text>` 调用智能体或工作流，支持 `--session-id`、`--pipeline-ids`、`--memory-id`、`--biz-params`。管理类命令（list/get/create/update/publish/delete）需要 Console 鉴权，调用类需要 API Key。
- **Knowledge（原 RAG）**：`bl knowledge search` / `chat` 通过 `--agent-id` 调用已发布的检索/问答服务，检索策略由服务端配置决定；`--agent-version beta` 可调试草稿配置。见 [Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md)。
- **Memory**：`add` / `search` / `list` / `update` / `delete`，以及画像模板与技能记忆导出。所有命令必须提供 Workspace ID，且 API Key 属于同一业务空间。账号级限流：add 120 QPM、search 300 QPM、全部接口合计 3000 QPM，收到 429 应退避重试且间隔至少 1 秒。
- **联网搜索**：`bl search web --mode model|mcp`。model 模式返回模型作答文本，mcp 模式返回 pages 列表；`--count` 与 `--list-tools` 仅 MCP 模式可用。Token Plan 订阅 Key 无法授权 MCP 模式。
- **MCP & Skill**：`bl mcp list/get/tools/call`，`--target <server.tool>` 调用工具，`--url` 可覆盖非百炼 Endpoint（先 Streamable HTTP 再回退 SSE）；`bl mcp connect` 注册到 Agent 原生配置。
- **Connector**：三步流程 `tools`（按意图发现工具与已授权实例）→ `schema`（查看入参）→ `call`（执行）。App 连接与账号授权须在控制台完成。见 [Connector](../../raw/cli/capabilities/agent-infrastructure/connector.md)。
- **Sandbox**：实例与模版的创建、连接、暂停、恢复、释放。仅支持 `cn-beijing`，首次使用需完成 SLR 授权；连接凭据默认脱敏，需 `--show-credentials`。
- **Security**：`bl agents security overview|alerts`，固定统计最近 24 小时，地域固定 `cn-beijing`。
- **ParseX**：`parse submit` → `parse result --follow` → `extract submit` → `extract result --follow`。提交类命令立即返回 `data.biz_id`，不等待完成；输入必须是可访问的 HTTP(S) URL。

## 平台管理与工具

- **用量与配额**：`bl usage free|stats|summary|freetier|token-plan|coding-plan`。`freetier` 控制免费额度耗尽后自动停止（默认启用，`--off` 停用）。
- **监控与日志**：`bl monitor` / `bl log` / `bl alert` 需先完成控制台登录并开通对应投递服务。monitor 与 alert history 默认查最近 7 天，log 默认最近 1 小时；业务结果默认 JSON 输出，即使 Profile 配置为 text。见 [监控、日志与告警](../../raw/cli/capabilities/platform-management/monitor-log-alert.md)。
- **鉴权与配置**：`bl auth login` 支持 API Key、控制台浏览器登录、OpenAPI AK/SK 与阿里云 OAuth（2.16.0+），多种凭证可共存。OAuth 不会创建模型 API Key，模型调用仍需单独配置。全局参数可置于命令路径之前（如 `bl --config token-plan auth status`），命令专属参数须放在路径之后。详见 [配置与工具](../../raw/cli/capabilities/platform-management/config.md)。

## 通用约定与限制

**鉴权解析顺序**：`--api-key` > `DASHSCOPE_API_KEY` > `bl auth login` 当前激活 Profile。

**Workspace 解析顺序**：`--workspace-id` > `BAILIAN_WORKSPACE_ID` > 配置项 `workspace_id`。Memory、Connector、ParseX、Decision、Sandbox、Security 等依赖业务空间专属 Endpoint 的命令必须提供。

**Base URL 优先级**：`--base-url` > `DASHSCOPE_BASE_URL` > Profile `base_url`；未配置时才按 Workspace 与地域拼接 Endpoint。

**Prime 模式**：`--prime` 使用工作空间专属 Endpoint，必须显式指定模型，且当前仅支持 Chat Completions API。

**高危操作**：删除类命令（knowledge、memory、cmodel、deploy 等）未显式追加 `--yes` 时阻断执行，退出码 7；预览请改用 `--dry-run`。

**地域限制**：Sandbox、Security、模型导入仅 `cn-beijing`；决策模型支持 `cn-beijing`（默认）与 `ap-southeast-1`，API Key 需与目标地域匹配。

> **注意**：各子文档的核实基准版本不一致——vision、dataset、sandbox、security 为 bl 2.2.1，decision、managed-agent 为 2.5.1，batch、image、cmodel、usage、monitor、parsex 为 2.8.0，text-chat、web-search 为 2.8.4，flow-agent 为 2.10.0，video retalk/style 与 TTS 默认音色为 2.12.0，mcp-skill 为 2.14.0，connector 与 dataset Schema 为 2.15.0，finetune、deploy、config 为 2.16.0。使用较旧版本 CLI 时，部分参数可能不存在或行为不同，请以 `--help` 输出为准。

> **注意**：[模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md) 已拆分为「模型微调」和「模型部署」两个独立页面，旧链接仅作跳转入口，不应再作为参数参考来源。

## 来源文档

- [模型调用](../../raw/cli/capabilities/model-invocation.md)
- [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md)
- [批量推理](../../raw/cli/capabilities/model-invocation/batch.md)
- [决策模型](../../raw/cli/capabilities/model-invocation/decision.md)
- [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md)
- [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md)
- [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md)
- [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md)
- [模型训练与部署](../../raw/cli/capabilities/training-deployment.md)
- [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md)
- [模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md)
- [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md)
- [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md)
- [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md)
- [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md)
- [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md)
- [Flow Agent](../../raw/cli/capabilities/agent-infrastructure/flow-agent.md)
- [Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md)
- [联网搜索](../../raw/cli/capabilities/agent-infrastructure/web-search.md)
- [Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md)
- [Connector](../../raw/cli/capabilities/agent-infrastructure/connector.md)
- [MCP & Skill](../../raw/cli/capabilities/agent-infrastructure/mcp-skill.md)
- [Sandbox](../../raw/cli/capabilities/agent-infrastructure/sandbox.md)
- [Security](../../raw/cli/capabilities/agent-infrastructure/security.md)
- [ParseX 文档解析](../../raw/cli/capabilities/agent-infrastructure/parsex.md)
- [平台管理与工具](../../raw/cli/capabilities/platform-management.md)
- [配置与工具](../../raw/cli/capabilities/platform-management/config.md)
- [监控、日志与告警](../../raw/cli/capabilities/platform-management/monitor-log-alert.md)
- [用量与配额](../../raw/cli/capabilities/platform-management/usage-quota.md)


