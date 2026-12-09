# cli capabilities

阿里云百炼 CLI（`bl`）将模型调用、训练部署、Agent 基础设施与平台运维能力封装为终端命令，覆盖从文本对话到视频生成、从数据集上传到 Agent 编排的完整链路。本页汇总各能力域的命令入口、关键参数与使用约束，便于开发者快速定位所需功能。

## 能力总览

CLI 能力分为四大域：

| 能力域 | 核心命令前缀 | 说明 |
|---|---|---|
| 模型调用 | `bl text` / `bl image` / `bl video` / `bl speech` / `bl vision` / `bl batch` / `bl decision` | 文本、图像、视频、语音、视觉理解、批量推理、决策判定 |
| 训练与部署 | `bl dataset` / `bl finetune` / `bl deploy` / `bl cmodel` / `bl eval` | 数据集管理、微调、部署、自定义模型导入、评测 |
| Agent 基础设施 | `bl managed-agent` / `bl flow-agent` / `bl knowledge` / `bl memory` / `bl mcp` / `bl connector` / `bl sandbox` / `bl parsex` / `bl search` / `bl agents security` | Agent 生命周期、知识库、记忆、MCP、连接器、沙箱、文档解析、联网搜索、安全 |
| 平台管理 | `bl usage` / `bl monitor` / `bl log` / `bl alert` / `bl auth` / `bl config` | 用量配额、监控日志告警、鉴权配置 |

完整目录见 [能力参考](../../raw/cli/capabilities.md)。任意命令追加 `--help` 可查看完整参数说明。

## 模型调用

### 文本对话与全模态

`bl text chat` 发送 OpenAI 兼容的文本请求，默认模型 `qwen3.8-max`。关键参数：

- `--message <text>`：消息文本，可重复，支持 `role:` 前缀；也可用 `--messages-file` 传 JSON。
- `--api <chat|responses>`：选择 API，默认 `chat`。
- `--enable-thinking` / `--thinking-budget <n>`：开启思考模式并限制思考 Token（默认 4096）。
- `--builtin-tool`：启用 Responses 内置工具（`web_search`、`code_interpreter` 等）。
- `--batch`：同步 Batch Chat，强制非流式，超时 60–3600 秒；不能与 `--prime`、`--api responses`、`--stream` 同用。
- `--prime` + `--workspace-id`：工作空间专属 Endpoint，必须显式指定模型，仅支持 Chat Completions。

详见 [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md)。

> **注意**：`--batch`（同步单请求）与 `bl batch create`（异步文件批量任务）是两套独立机制，不要混用。文件批量推理创建后返回任务 ID，不等待完成。

### 图像、视频、语音、视觉

- **图像**：`bl image generate --prompt <text>`（默认 `qwen-image-3.0`）、`bl image edit --image <url> --prompt <text>`。`--n` 最多 6 张，`--size` 支持比例或像素。
- **视频**：`bl video generate`（默认 `wan3.0-video`）、`bl video ref`（参考生视频）。`--resolution` 720P/1080P，`--duration` 默认 5 秒。
- **语音**：`bl speech synthesize --text <text>`（TTS）、`bl speech recognize --url <audio>`（ASR，最多 100 个文件）。`--list-voices` 查看音色。
- **视觉**：`bl vision describe --image <path>`（默认 `qwen3-vl-plus`）；`--ocr-task` 切换到原生 OCR 接口（七种内置任务，默认模型 `qwen-vl-ocr`）。

> **注意**：`--model auto` 通过 MCP 自动路由 AIGC 模型，但只接受 MCP 支持的参数；传入 `--seed`、`--watermark`、`--async` 等不兼容参数会直接报用法错误，不会回退到 REST 调用。

所有接受文件 URL 的参数也接受本地路径，CLI 自动上传到临时存储（有效期 48 小时）。图片最短边须 >10px，视频仅支持 mp4/mov/avi/mkv/webm。

### 批量推理与决策

`bl batch` 把 CSV 转为 JSONL 并创建异步任务：`convert`（本地，无需鉴权）→ `create` → `get --follow` → `download`。`--completion-window` 24h–7d。仅支持文本与 Embedding 字段映射，多模态需手写 JSONL。

`bl decision` 做类型化判定（`choice`/`noul`/`score`），需 `--workspace-id`，支持 `cn-beijing`（默认）和 `ap-southeast-1`。单次建议不超过 16 个问题。详见 [决策模型](../../raw/cli/capabilities/model-invocation/decision.md)。

## 训练与部署

- **数据集**：`bl dataset upload --file <path>`，支持 `.jsonl`/`.zip`，七种 Schema（chatml/dpo/cpt/decision/tts/image/video）自动识别。上限：文本类 300MB，图像/视频 ZIP 1GB。`bl dataset validate` 本地校验无需鉴权。
- **微调**：按模态选命令——`bl finetune text/audio/image/video create`。文本支持 sft、sft-lora、dpo、dpo-lora、cpt；`--datasets` 接受文件 ID、本地路径或 `oss://` 挂载。
- **部署**：`bl deploy text/audio/image create`。计费方案 `--plan lora|ptu|mu`；PTU 需 `--charge-type`、`--input-tpm`、`--output-tpm`（单位 kTPM）。创建部署会产生费用，高危操作需 `--yes`。
- **模型导入**：`bl cmodel import` 从 OSS 导入，仅北京地域开放，Bucket 需带 `bailian-datahub-access=read` 标签。当前主要支持 LoRA，`full` 可能被服务端拒绝。
- **评测**：`bl eval baseline create` / `bl eval task create`，需 Console 鉴权，运行基准会产生推理 Token 费用。

详见 [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md) 与 [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md)。

## Agent 基础设施

- **Managed Agent**：`bl managed-agent init/validate/apply` 以 IaC 方式部署，管理 Agents、Environments、Skills、Vaults、Sessions 等 AgentStudio 资源。
- **Flow Agent**：`bl flow-agent call --app-id <id> --prompt <text>` 调用智能体/工作流；`list/get/create` 等需 Console 鉴权。
- **Knowledge（原 RAG）**：`bl knowledge search/chat --agent-id <id>`，检索策略由服务端配置决定；`--agent-version beta` 调试草稿。
- **Memory**：`bl memory add/search`，所有命令必须提供 Workspace ID 且 API Key 属同一空间。限流：add 120 QPM、search 300 QPM、合计 3000 QPM，429 时退避重试（间隔 ≥1 秒）。
- **MCP & Skill**：`bl mcp list/get/tools/call`，`--target <server.tool>` 调用工具。
- **Connector**：`tools`（发现）→ `schema`（入参）→ `call`（执行）三步流程，授权在控制台完成。
- **Sandbox / Security**：仅 `cn-beijing`，Sandbox 首次使用需 SLR 授权；凭据默认脱敏，`--show-credentials` 获取原值。
- **ParseX**：`bl parsex parse submit` 提交后立即返回 `biz_id`，用 `result --follow` 等待。
- **联网搜索**：`bl search web --query <text>`，默认 `--mode model`（模型作答），`--mode mcp` 返回网页列表。Token Plan Key 无法授权 MCP 模式。

详见 [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md)。

## 平台管理与鉴权

- **用量**：`bl usage free/stats/summary/token-plan`，`bl usage freetier` 管理免费额度自动停止。
- **监控日志告警**：`bl monitor/log/alert` 需先 `bl auth login --console` 并开通投递服务。monitor 与 alert history 默认查最近 7 天，log 默认最近 1 小时。
- **鉴权**：`bl auth login` 支持 API Key、Console 浏览器登录、OpenAPI AK/SK、OAuth（≥2.16.0）多种凭证共存。凭证解析优先级：`--api-key` > `DASHSCOPE_API_KEY` > 当前 Profile。

> **注意**：OAuth 登录不会创建模型 API Key，模型调用仍需单独配置 API Key；OAuth 凭据明文存于配置目录 `oauth/`，勿共享。

详见 [配置与工具](../../raw/cli/capabilities/platform-management/config.md)。

## 通用约定与限制

- **Workspace ID**：多数 Agent/记忆/决策命令依赖业务空间专属 Endpoint，按 `--workspace-id` > `BAILIAN_WORKSPACE_ID` > 配置项 `workspace_id` 解析。
- **Base URL 优先级**：`--base-url` > `DASHSCOPE_BASE_URL` > Profile `base_url`；未配置时按 Workspace 推导地域 Endpoint。
- **高危操作**：删除类命令未加 `--yes` 时阻断执行（退出码 7），预览改用 `--dry-run`。
- **输出格式**：`--output text|json`；遥测类命令默认 JSON。
- **版本差异**：各能力页核实基准版本不一（如 text-chat 2.8.4、vision 2.18.0、managed-agent 补充至 2.20.0），升级时请对照对应页面的版本说明与更新日志。

## 来源文档

- [能力参考](../../raw/cli/capabilities.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/capabilities)
- [模型调用](../../raw/cli/capabilities/model-invocation.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/model-invocation)
- [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/text-chat)
- [决策模型](../../raw/cli/capabilities/model-invocation/decision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/decision)
- [批量推理](../../raw/cli/capabilities/model-invocation/batch.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/batch)
- [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/image)
- [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/video)
- [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/speech)
- [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/vision)
- [模型训练与部署](../../raw/cli/capabilities/training-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/training-deployment)
- [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/dataset)
- [模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune-deploy)
- [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune)
- [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/deploy)
- [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/cmodel)
- [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/agent-infrastructure)
- [模型评测](../../raw/cli/capabilities/training-deployment/eval.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/eval)
- [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/managed-agent)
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
- [用量与配额](../../raw/cli/capabilities/platform-management/usage-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/usage-quota)
- [配置与工具](../../raw/cli/capabilities/platform-management/config.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/config)
- [监控、日志与告警](../../raw/cli/capabilities/platform-management/monitor-log-alert.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/monitor-log-alert)


