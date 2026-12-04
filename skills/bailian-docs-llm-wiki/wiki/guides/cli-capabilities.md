# cli capabilities

阿里云百炼 CLI（`bl`）把模型调用、训练部署、Agent 基础设施和平台管理四类能力收敛到终端命令，覆盖从文本对话、多模态生成到知识库、记忆库、MCP 编排的完整链路。本页汇总各能力域的命令入口、通用参数约定与使用限制，便于快速定位对应子命令；具体参数以 `bl <command> --help` 输出为准。

## 能力总览

[能力参考](../../raw/cli/capabilities.md) 将 CLI 能力划分为四个域：

| 能力域 | 主要命令前缀 | 说明 |
| --- | --- | --- |
| 模型调用 | `bl text` / `bl omni` / `bl image` / `bl video` / `bl speech` / `bl vision` / `bl batch` / `bl decision` | 推理与生成，见 [模型调用](../../raw/cli/capabilities/model-invocation.md) |
| 模型训练与部署 | `bl dataset` / `bl finetune` / `bl deploy` / `bl cmodel` | 数据集、微调、部署、自定义模型导入 |
| Agent 基础设施 | `bl managed-agent` / `bl flow-agent` / `bl knowledge` / `bl memory` / `bl search` / `bl mcp` / `bl connector` / `bl sandbox` / `bl agents security` / `bl parsex` | Agent 全生命周期与上下文服务 |
| 平台管理与工具 | `bl usage` / `bl monitor` / `bl log` / `bl alert` / `bl auth` / `bl config` | 用量配额、可观测性、鉴权与配置 |

## 模型调用

### 支持的模型与默认值

| 命令 | 用途 | 默认模型 |
| --- | --- | --- |
| `bl text chat` | OpenAI 兼容 / DashScope 文本对话 | `qwen3.8-max` |
| `bl image generate` / `edit` | 文生图、指令编辑、多图融合 | `qwen-image-3.0`（另支持 wan2.x / Wan 2.7） |
| `bl video generate` / `ref` | 文生视频、图生视频、首尾帧、参考生视频 | `wan3.0-video`（另支持 wan2.6-t2v、happyhorse-1.1-i2v/r2v） |
| `bl speech synthesize` | TTS | Profile 配置，否则 `qwen-audio-3.1-tts-flash` |
| `bl speech recognize` | ASR | Profile 配置，否则 `fun-asr` |
| `bl vision describe` | 图像 / 视频理解 | `qwen3-vl-plus` |
| `bl decision` | 类型化判定（choice / noul / score） | `decision-model-preview` |

细节分别见 [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md)、[图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md)、[视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md)、[语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md)、[视觉理解](../../raw/cli/capabilities/model-invocation/vision.md) 和 [决策模型](../../raw/cli/capabilities/model-invocation/decision.md)。

### 关键参数

- **输入**：`--message`（可重复，支持 `role:` 前缀）、`--messages-file`（`-` 读 stdin）、`--prompt`、`--text` / `--text-file`、`--image` / `--video` / `--url`。
- **采样与推理控制**：`--max-tokens`（默认 4096）、`--temperature`、`--top-p`、`--enable-thinking [true|false]`、`--thinking-budget`（默认 4096）、`--seed`。
- **联网搜索**：Chat Completions 用 `--enable-search`（`qwen3.8-max` 默认开启，可传 `false` 关闭）；Responses API 改用 `--tool '{"type":"web_search"}'`。
- **生成控制**：`--size`（比例或像素）、`--n`（最多 6）、`--negative-prompt`、`--prompt-extend`、`--watermark`（默认 true）、`--resolution` / `--ratio` / `--duration`（视频）。
- **执行方式**：`--stream`（TTY 默认开启）、`--async`（返回任务 ID）、`--concurrent N`、`--poll-interval`、`--out-dir` / `--out-prefix` / `--download`。
- **Endpoint**：`--prime` + `--workspace-id` 使用工作空间专属 Endpoint；Prime 模式必须显式指定模型，且文本侧当前仅支持 Chat Completions API。

```bash
bl text chat --message "通义千问是什么？"
bl image generate --prompt "一只穿着宇航服的猫站在火星上" --size 16:9 --out-dir ./out
bl video generate --prompt "一个人正在读书，固定镜头" --async
bl speech synthesize --list-voices --model qwen-audio-3.0-tts-plus
```

### 批量推理

[批量推理](../../raw/cli/capabilities/model-invocation/batch.md) 提供文件级异步任务，与同步单请求 `bl text chat --batch` 是两条独立路径：

```bash
bl batch convert --file input.csv --model qwen-plus --output-file input.jsonl
bl batch create --file input.jsonl
bl batch get --batch-id <batch-id> --follow
bl batch download --batch-id <batch-id> --csv
```

- `batch convert` 本地执行，无需鉴权；仅支持文本与 Embedding 字段映射，多模态或多轮输入需自行编写 JSONL。ID 始终按字符串处理。
- `--completion-window` 取值 24h–7d（24–336 小时），默认 24h。
- `bl text chat --batch` 强制非流式，不能与 `--prime`、`--api responses`、`--stream` 同用；总超时默认 300 秒，`--timeout` 需在 60–3600 秒之间。

> **注意**：`--model auto` 走百炼自研 MCP 自动路由，只接受 MCP 工具支持的参数。`--seed`、`--watermark`、`--async`、`--prime`、TTS 的 `--format` / `--sample-rate` / `--stream` 等会直接报用法错误，**不会回退到 REST 调用**。

## 模型训练与部署

- **数据集**：`bl dataset upload` / `validate`，支持 `.jsonl` 与含 `data.jsonl` 清单的 `.zip`，七种 Schema（chatml、dpo、cpt、decision、tts、image、video）默认逐条自动识别。上传上限：文本/CPT/decision/TTS 300MB，图像与视频 ZIP 1GB。上传走 OpenAI 兼容 `/compatible-mode/v1/files`，DashScope 原生 `/api/v1/files` 会丢弃 `purpose` 标签。参见 [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md)。
- **微调**：按模态选择 `bl finetune text|audio|image|video create`。文本支持 sft、sft-lora、dpo、dpo-lora、cpt；`--datasets` / `--validations` 接受 file-id、本地路径（先校验再上传）或 `oss://bucket/key`（服务端原地读取，不校验不上传）。LoRA 超参 `--lora-rank/alpha/dropout`，预置数据混入需同时提供 `--augmentation-types` 与 `--augmentation-ratio`（0.0–2.0）。参见 [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md)。
- **部署**：`bl deploy text|audio|image create`。文本/图像默认 `lora`（按 Token 计费），音频默认 `mu`；`--plan ptu` 时 `--charge-type`、`--input-tpm`、`--output-tpm` 必填，容量单位 kTPM（1 kTPM = 1000 Token/分钟）。预付费须提供 `--duration` 与显式自动续费设置。**创建部署会购买资源并产生费用**，高危操作需 `--yes`。参见 [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md)。
- **模型导入**：`bl cmodel base-models / import / watch / list`，从 OSS 导入 LoRA 权重。Bucket 需带 `bailian-datahub-access=read` 标签，不支持归档类存储与 SSE-KMS；`--object-key` 必须以 `/` 结尾且非根目录。参见 [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md)。

> **注意**：模型导入 API 目前仅在北京地域开放，且固定调用北京公共 DashScope Endpoint，**不使用 Profile 的 Base URL**。API 契约保留 `lora` 与 `full`，但当前产品版本提交 `full` 可能被服务端拒绝。

> **注意**：[模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md) 已拆分为微调、部署两页，旧链接仅作入口保留，请以拆分后的页面为准。

## Agent 基础设施

| 能力 | 入口命令 | 要点 |
| --- | --- | --- |
| Managed Agent | `bl managed-agent init/validate/plan/apply` | 以 `agents.yaml` 声明式管理 Agents、Environments、Skills、Vaults、Deployments、Sessions、Memory Stores、Webhooks |
| Flow Agent | `bl flow-agent call/list/get/create` | 调用智能体或工作流应用；`--session-id` 多轮、`--pipeline-ids` 挂知识库、`--biz-params` 传工作流变量 |
| Knowledge | `bl knowledge search/chat` | 通过 `--agent-id` 调用已发布的检索/问答服务，`--agent-version beta` 调试草稿 |
| Memory | `bl memory add/search/profile ...` | 长期记忆写入检索、画像模板；`add` 为异步抽取后本地轮询 |
| 联网搜索 | `bl search web` | `--mode model`（默认，模型作答）或 `--mode mcp`（返回 pages 列表） |
| MCP & Skill | `bl mcp list/get/tools/call` | `--target server.tool`，`--arg k=v` 与 `--json` 合并（`--arg` 优先） |
| Connector | `bl connector tools/schema/call` | 三步流程：发现工具 → 查入参 → 执行；需控制台完成 App 授权 |
| Sandbox | `bl sandbox list/get/create` | 实例与模版生命周期，凭据默认脱敏，`--show-credentials` 取原值 |
| Security | `bl agents security overview/alerts` | 固定统计最近 24 小时，地域固定 cn-beijing |
| ParseX | `bl parsex parse/extract submit/result` | 提交立即返回 `data.biz_id`，用 `result --follow` 等待 |

详见 [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md)、[Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md)、[Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md)、[MCP & Skill](../../raw/cli/capabilities/agent-infrastructure/mcp-skill.md)、[Connector](../../raw/cli/capabilities/agent-infrastructure/connector.md) 与 [ParseX 文档解析](../../raw/cli/capabilities/agent-infrastructure/parsex.md)。

## 平台管理与工具

- **用量与配额**：`bl usage free/stats/summary/freetier/token-plan/coding-plan`，查询免费额度、用量趋势、限流与订阅配额。参见 [用量与配额](../../raw/cli/capabilities/platform-management/usage-quota.md)。
- **可观测性**：`bl monitor` / `bl log` / `bl alert`，需先 `bl auth login --console` 并开通对应投递服务。monitor 与 alert history 默认查最近 7 天，log 默认最近 1 小时；业务结果默认 JSON 输出，即使 Profile 配为 text。参见 [监控、日志与告警](../../raw/cli/capabilities/platform-management/monitor-log-alert.md)。
- **鉴权与配置**：`bl auth login --api-key | --console | --open-api | --oauth`，多种凭证可共存；OAuth 登录需 CLI ≥ 2.16.0，且**不会创建模型 API Key**，模型调用仍需单独配置。参见 [配置与工具](../../raw/cli/capabilities/platform-management/config.md)。

## 通用约定

**凭证解析优先级**：`--api-key` > `DASHSCOPE_API_KEY` > `bl auth login` 保存的当前激活 Profile。

**Workspace 解析优先级**：`--workspace-id` > `BAILIAN_WORKSPACE_ID` > 配置项 `workspace_id`。Memory、Connector、ParseX、Knowledge、Security、Sandbox、决策模型均依赖工作空间专属 Endpoint，且 API Key 须属于同一工作空间。

**Base URL 优先级**：`--base-url` > `DASHSCOPE_BASE_URL` > Profile `base_url`；未配置时才由 workspace/region 推导 Endpoint。

**常用全局参数**：`--output text|json`、`--timeout`、`--quiet`、`--verbose`、`--dry-run`、`--config <profile>`、`--help`。全局参数可放在命令路径之前（如 `bl --config token-plan auth status`），命令专属参数与凭证参数须放在命令路径之后。

**本地文件自动上传**：所有接受文件 URL 的参数同样接受本地路径，CLI 自动上传至临时存储，**有效期 48 小时**，无需自建托管。

**高危操作保护**：删除类命令未显式追加 `--yes` 时阻断执行，退出码 7；需要预览请改用 `--dry-run`（仅预览请求，不做 schema 校验、不写业务文件）。

## 限制与注意事项

- **地域限制**：Sandbox 仅支持 cn-beijing 且需完成 SLR 授权；Security 统计地域固定 cn-beijing；模型导入仅北京；决策模型支持 `cn-beijing`（默认）与 `ap-southeast-1`，API Key 需与地域匹配。
- **限流**：记忆库为账号级限流，`add` 120 QPM、`search` 300 QPM、全部接口合计 3000 QPM；收到 HTTP 429 应退避重试，两次调用间隔至少 1 秒。
- **请求规模**：决策模型单次建议不超过 16 个问题；ASR `--url` 最多 100 个；Memory `--messages` 最多 50 条；图像 `--n` 最多 6。
- **订阅 Key 限制**：Token Plan 订阅 Key 无法授权 `bl search web --mode mcp`，请使用默认 model 模式；订阅计划必须用 `--api-key` 登录，不能用 `--console`。
- **[流式输出](../concepts/streaming-output.md)冲突**：TTS [流式输出](../concepts/streaming-output.md)指定 JSON 格式时须用 `--out` 落盘，避免音频数据与 JSON 混在同一输出流。

> **注意**：各能力页的核实基准版本不一致——vision / dataset / security / sandbox 为 bl 2.2.1，decision / managed-agent 为 2.5.1，image / video / batch / knowledge / usage / monitor 为 2.8.0，text-chat / web-search 为 2.8.4，flow-agent 为 2.10.0，speech 与 video 的新增命令为 2.12.0，mcp 为 2.14.0，connector 为 2.15.0，finetune / deploy / config 为 2.16.0。低版本文档中的默认模型与参数可能已变更，实际行为以本机 `bl <command> --help` 为准。

> **注意**：Memory 命令在 2.5.0 存在不兼容变更，从更早版本升级前请先查阅更新日志；`bl managed-agent skill-list` 与 `skill list`、`session events` 与 `session event list` 为等价别名，仅用于兼容旧脚本。

## 来源文档

- [模型调用](../../raw/cli/capabilities/model-invocation.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/model-invocation)
- [能力参考](../../raw/cli/capabilities.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/capabilities)
- [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/image)
- [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/text-chat)
- [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/speech)
- [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/video)
- [批量推理](../../raw/cli/capabilities/model-invocation/batch.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/batch)
- [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/vision)
- [决策模型](../../raw/cli/capabilities/model-invocation/decision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/decision)
- [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/dataset)
- [模型训练与部署](../../raw/cli/capabilities/training-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/training-deployment)
- [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune)
- [模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune-deploy)
- [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/deploy)
- [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/cmodel)
- [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/agent-infrastructure)
- [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/managed-agent)
- [Flow Agent](../../raw/cli/capabilities/agent-infrastructure/flow-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/flow-agent)
- [Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/rag)
- [Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/memory)
- [联网搜索](../../raw/cli/capabilities/agent-infrastructure/web-search.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/web-search)
- [MCP & Skill](../../raw/cli/capabilities/agent-infrastructure/mcp-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/mcp-skill)
- [Connector](../../raw/cli/capabilities/agent-infrastructure/connector.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/connector)
- [Security](../../raw/cli/capabilities/agent-infrastructure/security.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/security)
- [ParseX 文档解析](../../raw/cli/capabilities/agent-infrastructure/parsex.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/parsex)
- [Sandbox](../../raw/cli/capabilities/agent-infrastructure/sandbox.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/sandbox)
- [平台管理与工具](../../raw/cli/capabilities/platform-management.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/platform-management)
- [监控、日志与告警](../../raw/cli/capabilities/platform-management/monitor-log-alert.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/monitor-log-alert)
- [用量与配额](../../raw/cli/capabilities/platform-management/usage-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/usage-quota)
- [配置与工具](../../raw/cli/capabilities/platform-management/config.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/config)



