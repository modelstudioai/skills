# capabilities

百炼 CLI（`bl`）将阿里云百炼平台的模型调用、训练部署、Agent 基础设施和平台管理能力统一封装为终端命令。本页按能力域汇总各命令组的用途、关键参数与使用约束，便于开发者快速定位所需命令；完整参数以 `bl <command> --help` 输出为准。

## 能力总览

| 能力域 | 命令组 | 说明 |
| --- | --- | --- |
| 模型调用 | `bl text` / `bl omni` / `bl image` / `bl video` / `bl speech` / `bl vision` / `bl batch` / `bl decision` | 文本对话、全模态交互、图像/视频生成编辑、语音合成识别、视觉理解、批量推理、决策判定 |
| 训练与部署 | `bl dataset` / `bl finetune` / `bl deploy` / `bl cmodel` | 数据集管理、多模态微调、模型部署与吞吐预留、自定义模型导入 |
| Agent 基础设施 | `bl managed-agent` / `bl flow-agent` / `bl knowledge` / `bl memory` / `bl search` / `bl mcp` / `bl connector` / `bl sandbox` / `bl agents security` / `bl parsex` | Agent 生命周期、应用与工作流、知识库、长期记忆、联网搜索、MCP/技能、连接器、沙箱、安全防护、文档解析 |
| 平台管理 | `bl usage` / `bl monitor` / `bl log` / `bl alert` / `bl auth` / `bl config` | 用量配额、监控日志告警、鉴权与配置 |

入口索引见 [模型调用](../../raw/cli/capabilities/model-invocation.md)、[模型训练与部署](../../raw/cli/capabilities/training-deployment.md)、[Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md) 和 [平台管理与工具](../../raw/cli/capabilities/platform-management.md)。

## 模型调用

### 文本对话与全模态

`bl text chat` 发送 OpenAI 兼容的文本请求，默认模型 `qwen3.8-max`，支持系统提示词、采样参数、工具定义和思考模式：

```bash
bl text chat --message "通义千问是什么？" --enable-thinking --thinking-budget 4096
```

关键参数：`--api chat|responses`、`--max-tokens`（默认 4096）、`--temperature`、`--stream`（TTY 中默认开启）、`--batch`（同步 Batch Chat，非流式）、`--prime`（工作空间专属 Endpoint）。`bl omni` 提供 Qwen-Omni 文本输入 + 音频输出的多模态对话。详见 [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md)。

约束：
- `--batch` 不能与 `--prime`、`--api responses`、`--stream` 同用；超时默认 300 秒，`--timeout` 取值 60–3600 秒。文件级批量任务请用 `bl batch`。
- Prime 模式必须显式指定模型，且仅支持 Chat Completions API。
- `--enable-search` 仅对 Chat Completions 生效（白名单模型默认开启）；Responses API 需改用 `--tool '{"type":"web_search"}'`。

### 图像与视频生成

`bl image generate/edit`（默认 `qwen-image-3.0`）支持文生图、指令编辑与多图融合，常用参数：`--size`（比例或像素）、`--n`（最多 6）、`--seed`、`--negative-prompt`、`--watermark`、`--async`、`--out-dir`。`bl video generate/ref`（默认 `wan3.0-video`）支持文生视频、图生视频、首尾帧（`--last-frame`）、参考生视频与文件生视频（`--file`，仅 wan3.0-video），可设 `--resolution 720P|1080P`、`--duration`。详见 [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md) 与 [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md)。

> **注意**：`--model auto` 通过百炼自研 MCP 自动路由 AIGC 模型，只接受 MCP 工具支持的参数；不兼容参数（如 `--seed`、`--watermark`、`--async`）直接返回用法错误，**不会回退到 REST 调用**。图像/视频/语音命令均适用此规则。

### 语音合成与识别

`bl speech synthesize` 默认 TTS 模型为 `qwen-audio-3.1-tts-flash`，支持 `--voice`、`--format mp3|pcm|wav|opus`、`--rate`、`--instruction`（自然语言风格控制）、`--stream`（PCM 输出到 stdout）。使用 CosyVoice 音色时需显式指定 `cosyvoice-v3-flash`；`--list-voices` 可查看所选模型的内置音色。`bl speech recognize` 支持异步（fun-asr、paraformer 系列）与同步（qwen3-asr-flash 等）模型，单次最多 100 个音频文件。详见 [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md)。

### 视觉理解与决策模型

`bl vision describe`（默认 `qwen3-vl-plus`）解析图片、视频内容，见 [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md)。`bl decision` 对业务状态做类型化判定（`choice`/`noul`/`score`），适合工单分类、意图判断等结构化场景，需要 `--workspace-id`，支持 `cn-beijing`（默认）和 `ap-southeast-1`；单次请求建议不超过 16 个问题。详见 [决策模型](../../raw/cli/capabilities/model-invocation/decision.md)。

### 批量推理

`bl batch` 管理异步文件批量任务，典型流程：

```bash
bl batch convert --file input.csv --model qwen-plus --output-file input.jsonl
bl batch create --file input.jsonl
bl batch get --batch-id <id> --follow
bl batch download --batch-id <id> --csv
```

`convert` 在本地执行、无需鉴权，仅支持文本与 Embedding 字段映射；多模态或多轮输入需直接编写 JSONL。完成窗口 `--completion-window` 支持 24h–7d。详见 [批量推理](../../raw/cli/capabilities/model-invocation/batch.md)。

## 训练与部署

- **数据集**：`bl dataset upload/validate` 支持七种 Schema（chatml、dpo、cpt、decision、tts、image、video），未指定时逐条自动识别。上传上限：文本/CPT/decision/TTS 为 300MB，图像/视频 ZIP 为 1GB。见 [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md)。
- **微调**：按模态选择 `bl finetune text|audio|image|video create`。文本微调支持 sft、sft-lora（默认）、dpo、dpo-lora、cpt，可配置 LoRA 超参、Checkpoint 策略和预置数据混合（`--augmentation-types` + `--augmentation-ratio`）。数据集支持 file-id、本地路径（先校验再上传）和 `oss://` 挂载（服务端原地读取）。见 [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md)。
- **部署**：`bl deploy text|audio|image create`。文本/图像默认 `lora`（按 Token 计费），音频默认 `mu`（按模型单元计费）；`ptu` 为吞吐预留，必填 `--charge-type`、`--input-tpm`、`--output-tpm`（单位 kTPM）。创建部署会购买资源、可能产生费用。见 [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md)。
- **模型导入**：`bl cmodel import` 从 OSS 导入自定义权重，Bucket 需带 `bailian-datahub-access=read` 标签，不支持归档存储和 SSE-KMS。见 [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md)。

> **注意**：模型导入目前仅在北京地域开放，固定调用北京公共 DashScope Endpoint，不使用 Profile 的 Base URL。API 契约保留 `lora` 和 `full` 两种权重类型，但当前产品版本仅支持 LoRA，提交 `full` 可能被服务端拒绝。

> **注意**：[模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md) 是已拆分的旧入口页，实际内容以独立的微调、部署两页为准。

## Agent 基础设施

- **Managed Agent**：`bl managed-agent init/validate/plan/apply` 以基础设施即代码方式管理 `agents.yaml`，并可直接操作 AgentStudio 的 Agents、Environments、Skills、Vaults、Deployments、Sessions 等资源。见 [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md)。
- **Flow Agent**：`bl flow-agent call` 调用智能体/工作流应用（API Key 鉴权），支持 `--session-id` 多轮对话、`--pipeline-ids` 知识库、`--memory-id` 长期记忆；`list/get/create` 等管理命令需 Console 鉴权。见 [Flow Agent](../../raw/cli/capabilities/agent-infrastructure/flow-agent.md)。
- **Knowledge（原 RAG）**：`bl knowledge search/chat` 通过 `--agent-id` 调用已发布的检索/问答服务，检索策略由服务端配置决定；`--agent-version beta` 可调试草稿配置。见 [Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md)。
- **Memory**：`bl memory add/search` 写入与检索长期记忆，另有节点管理、画像模板和技能记忆导出。所有命令必须提供 Workspace ID，且 API Key 属于同一业务空间。账号级限流：add 120 QPM、search 300 QPM、合计 3000 QPM，收到 429 时退避至少 1 秒。见 [Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md)。
- **联网搜索**：`bl search web` 默认 `--mode model`（模型内置联网作答，不返回网页列表）；`--mode mcp` 调用 WebSearch MCP 服务返回 pages 列表，`--count`、`--list-tools` 仅 MCP 模式可用。Token Plan 订阅 Key 无法授权 MCP 模式。见 [联网搜索](../../raw/cli/capabilities/agent-infrastructure/web-search.md)。
- **MCP & Skill**：`bl mcp list/get/tools/call` 编排 MCP 服务，`--target server.tool` 调用工具；另支持技能搜索、安装、更新与移除。见 [MCP & Skill](../../raw/cli/capabilities/agent-infrastructure/mcp-skill.md)。
- **Connector**：三步流程 `tools`（按意图发现工具与已授权实例）→ `schema`（查看入参）→ `call`（执行）。App 连接与账号授权须先在控制台完成。见 [Connector](../../raw/cli/capabilities/agent-infrastructure/connector.md)。
- **Sandbox**：`bl sandbox` 管理沙箱实例与模版，仅支持 cn-beijing，首次使用需完成 SLR 授权；连接凭据默认脱敏，`--show-credentials` 获取原值。见 [Sandbox](../../raw/cli/capabilities/agent-infrastructure/sandbox.md)。
- **Security**：`bl agents security overview/alerts` 查询安全防护统计与风险告警，固定统计最近 24 小时，地域固定 cn-beijing。见 [Security](../../raw/cli/capabilities/agent-infrastructure/security.md)。
- **ParseX**：`bl parsex parse/extract submit` 提交文档、音视频解析与 JSON Schema 字段抽取，立即返回 `biz_id`，用 `result --follow` 等待结果。见 [ParseX 文档解析](../../raw/cli/capabilities/agent-infrastructure/parsex.md)。

## 平台管理与工具

- **用量与配额**：`bl usage free/stats/summary` 查询免费额度与用量；`bl usage freetier` 控制免费额度耗尽后自动停止（默认启用）；`bl usage token-plan/coding-plan` 查看订阅配额。见 [用量与配额](../../raw/cli/capabilities/platform-management/usage-quota.md)。
- **监控、日志与告警**：`bl monitor/log/alert` 需先 `bl auth login --console` 并开通对应投递服务。monitor 与 alert history 默认查最近 7 天，log 默认最近 1 小时；业务结果默认 JSON 输出。见 [监控、日志与告警](../../raw/cli/capabilities/platform-management/monitor-log-alert.md)。
- **鉴权与配置**：`bl auth login` 支持 API Key、控制台浏览器登录、OpenAPI AK/SK 和 OAuth（2.16.0+）四种方式，凭证可共存。OAuth 不会创建模型 API Key，模型调用仍需单独配置。见 [配置与工具](../../raw/cli/capabilities/platform-management/config.md)。

## 通用约定与限制

1. **鉴权分层**：模型调用类命令用 API Key（`--api-key` > `DASHSCOPE_API_KEY` > 登录 Profile）；应用管理、监控日志等用 Console 鉴权；部分能力（Decision、Memory、Connector、ParseX、Sandbox）走 Workspace 专属 Endpoint，需提供 `--workspace-id` / `BAILIAN_WORKSPACE_ID` / 配置项 `workspace_id`。
2. **本地文件自动上传**：所有接受文件 URL 的参数也接受本地路径，CLI 自动上传到临时存储，有效期 48 小时。
3. **高危操作保护**：删除类操作未追加 `--yes` 时阻断执行（退出码 7），可用 `--dry-run` 预览。
4. **地域限制**：Sandbox、Security、模型导入仅限 cn-beijing；Decision 支持 cn-beijing 与 ap-southeast-1。
5. **帮助入口**：任意命令追加 `--help` 查看完整参数说明。

> **注意**：各原始文档的核实基准版本不一致（从 bl 2.2.1 到 2.16.0 不等），例如视觉理解基于 2.2.1、微调与部署基于 2.16.0。默认模型、参数取值可能随版本变化，使用时请以本机 `bl <command> --help` 输出和服务端实际行为为准。

## 来源文档

- [模型调用](../../raw/cli/capabilities/model-invocation.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/model-invocation)
- [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/text-chat)
- [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/image)
- [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/speech)
- [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/video)
- [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/vision)
- [模型训练与部署](../../raw/cli/capabilities/training-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/training-deployment)
- [决策模型](../../raw/cli/capabilities/model-invocation/decision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/decision)
- [批量推理](../../raw/cli/capabilities/model-invocation/batch.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/batch)
- [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune)
- [模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune-deploy)
- [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/dataset)
- [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/deploy)
- [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/agent-infrastructure)
- [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/cmodel)
- [Flow Agent](../../raw/cli/capabilities/agent-infrastructure/flow-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/flow-agent)
- [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/managed-agent)
- [Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/rag)
- [Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/memory)
- [Connector](../../raw/cli/capabilities/agent-infrastructure/connector.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/connector)
- [Sandbox](../../raw/cli/capabilities/agent-infrastructure/sandbox.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/sandbox)
- [Security](../../raw/cli/capabilities/agent-infrastructure/security.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/security)
- [ParseX 文档解析](../../raw/cli/capabilities/agent-infrastructure/parsex.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/parsex)
- [平台管理与工具](../../raw/cli/capabilities/platform-management.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/platform-management)
- [MCP & Skill](../../raw/cli/capabilities/agent-infrastructure/mcp-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/mcp-skill)
- [监控、日志与告警](../../raw/cli/capabilities/platform-management/monitor-log-alert.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/monitor-log-alert)
- [配置与工具](../../raw/cli/capabilities/platform-management/config.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/config)
- [用量与配额](../../raw/cli/capabilities/platform-management/usage-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/usage-quota)
- [联网搜索](../../raw/cli/capabilities/agent-infrastructure/web-search.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/web-search)


