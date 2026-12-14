# cli capabilities

阿里云百炼 CLI (`bl`) 提供了一套完整的命令行工具，支持在终端直接调用模型推理、管理 Agent 基础设施、执行模型微调与部署以及监控平台用量。通过统一的 `bl` 命令入口，开发者可以高效地完成从文本对话、多模态生成到知识库检索和沙箱环境管理的全链路操作。

## 核心功能模块

CLI 的能力主要划分为四大类：模型调用、Agent 基础设施、模型训练与部署、以及平台管理与工具。

### 1. 模型调用 (Model Invocation)
支持多种模态的实时推理与异步任务处理，涵盖文本、图像、视频、语音及视觉理解。

*   **文本与全模态**：通过 `bl text chat` 调用 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)或 DashScope 原生接口，支持[流式输出](../concepts/streaming-output.md)、联网搜索及思考模式（Thinking Mode）。详见 [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md)。
*   **多模态生成**：
    *   **图像**：使用 `bl image generate` 进行文生图或 `bl image edit` 进行指令编辑，默认模型为 `qwen-image-3.0`。
    *   **视频**：通过 `bl video generate` 支持 HappyWan、Wan2.x 等模型的文生视频或图生视频，需注意地域 Endpoint 配置。
    *   **语音**：`bl speech synthesize` 用于 TTS，`bl speech recognize` 用于 ASR，支持热词管理以提升识别准确率。
*   **视觉理解**：`bl vision describe` 结合 Qwen-VL 模型实现图像/视频描述及 OCR 结构化提取（如表格解析、文档解析）。
*   **批量推理**：对于大规模离线任务，使用 `bl batch create` 提交 JSONL 文件，区别于同步的单次请求。

### 2. Agent 基础设施 (Agent Infrastructure)
提供构建智能体应用所需的核心组件管理能力。

*   **Managed Agent**：以“基础设施即代码”方式管理 Agent 生命周期，包括初始化项目 (`bl managed-agent init`)、验证配置及部署资源。详见 [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md)。
*   **Flow Agent**：管理百炼控制台上的智能体应用与工作流，支持创建、发布及调用 (`bl flow-agent call`)。
*   **Knowledge (RAG)**：通过 `bl knowledge search` 和 `bl knowledge chat` 调用已发布的检索问答服务，支持多路召回与重排序策略。
*   **Memory**：管理[长期记忆](../concepts/long-term-memory.md)库，支持写入 (`bl memory add`)、检索 (`bl memory search`) 及用户画像模板配置。需确保 API Key 与 Workspace ID 匹配。
*   **MCP & Skill**：编排 Model Context Protocol 服务，列出并调用 MCP 工具 (`bl mcp call`)，同时管理技能注册表。
*   **Sandbox**：管理代码执行沙箱实例，支持创建、连接及暂停恢复操作，目前仅支持 `cn-beijing` 地域。

### 3. 模型训练与部署 (Training & Deployment)
覆盖模型全生命周期的定制化管理。

*   **数据集管理**：上传 `.jsonl` 或 `.zip` 格式数据，自动校验 Schema（ChatML, DPO, CPT 等），文本类上限 300MB，图像/视频 ZIP 上限 1GB。
*   **模型微调**：支持文本、音频、图像、视频模态的微调任务创建，涵盖 SFT、LoRA、DPO 等多种算法。详见 [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md)。
*   **模型部署**：将微调后的模型部署为在线服务，支持按 Token 计费 (lora)、吞吐预留容量 (ptu) 或模型单元 (mu) 方案。
*   **模型导入**：从 OSS 导入自定义 LoRA 或 Full 权重模型，目前仅限北京地域开放。

### 4. 平台管理与工具 (Platform Management)
提供鉴权、监控及配额查询能力。

*   **鉴权配置**：支持 API Key、OAuth 登录及 AK/SK 多种方式认证，可通过 Profile 切换不同工作空间。
*   **用量与配额**：查询免费额度剩余量 (`bl usage free`)、Token Plan 使用情况 (`bl usage token-plan`) 及历史用量统计。
*   **监控与日志**：查看模型调用成功率、延迟分布及错误日志，需先开通对应的投递服务。

## 关键参数与通用约定

在使用 CLI 时，以下全局参数和约定适用于大多数命令：

| 参数 | 说明 |
| :--- | :--- |
| `--help` | 追加在任何命令后查看完整参数说明，例如 `bl text chat --help`。 |
| `--api-key <key>` | 指定 API Key，优先级高于环境变量 `DASHSCOPE_API_KEY`。 |
| `--workspace-id <id>` | 指定业务空间 ID，部分功能（如 Memory, Sandbox, Decision）强制要求。也可通过环境变量 `BAILIAN_WORKSPACE_ID` 设置。 |
| `--base-url <url>` | 覆盖默认的 API Endpoint，用于特定地域或私有化部署场景。 |
| `--output <format>` | 控制输出格式，支持 `text`（默认）和 `json`。脚本集成时建议显式指定 `json`。 |
| `--yes` | 确认执行高危操作（如删除资源），未添加此参数时命令会被阻断。 |
| `--dry-run` | 预览操作效果而不实际执行，常用于调试复杂配置。 |

> **注意**：所有接受文件 URL 的参数（如 `--image`, `--file`）均支持传入本地路径。CLI 会自动将本地文件上传至临时存储（有效期 48 小时），无需手动托管为公网 URL。

## 限制与注意事项

1.  **地域一致性**：
    *   **HappyWan 视频生成**：必须使用与 API Key 地域一致的工作空间 Endpoint。若在北京地域未配置 Base URL，需设置 `BAILIAN_WORKSPACE_ID`。旧版公共域名不支持该模型。
    *   **Sandbox 与模型导入**：目前仅支持 `cn-beijing` 地域。
    *   **Decision 模型**：支持 `cn-beijing` 和 `ap-southeast-1`，API Key 需与目标地域匹配。

2.  **版本兼容性**：
    *   不同功能的基准版本不同。例如，文本对话基于 bl 2.8.4，而 Managed Agent 的部分新特性基于 bl 2.20.0。升级 CLI 前请查阅更新日志，特别是 Memory 命令在 2.5.0 版本有不兼容变更。

3.  **并发与限流**：
    *   **Batch Chat**：`bl text chat --batch` 是同步单次请求，总超时默认 300 秒；而异步文件批量推理使用 `bl batch create`，不等待完成。
    *   **Memory API**：存在账号级限流，add 接口 120 QPM，search 接口 300 QPM。遇到 HTTP 429 时应退避重试。
    *   **Auto Routing**：当使用 `--model auto` 时，CLI 通过 MCP 自动路由 AIGC 模型，此时不支持 `--seed`、`--watermark` 等 REST 特有参数，否则会报错。

4.  **安全与隐私**：
    *   OAuth 凭据以明文保存在本地配置目录，请勿共享或备份到不受保护的位置。
    *   删除类操作（如删除模型、知识库）均为高危操作，必须显式添加 `--yes` 才能执行。

## 来源文档

- [能力参考](../../raw/cli/capabilities.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/capabilities)
- [模型调用](../../raw/cli/capabilities/model-invocation.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/model-invocation)
- [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/text-chat)
- [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/video)
- [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/image)
- [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/speech)
- [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/vision)
- [批量推理](../../raw/cli/capabilities/model-invocation/batch.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/batch)
- [模型训练与部署](../../raw/cli/capabilities/training-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/training-deployment)
- [决策模型](../../raw/cli/capabilities/model-invocation/decision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/decision)
- [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune)
- [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/dataset)
- [模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune-deploy)
- [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/cmodel)
- [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/deploy)
- [模型评测](../../raw/cli/capabilities/training-deployment/eval.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/eval)
- [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/agent-infrastructure)
- [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/managed-agent)
- [Flow Agent](../../raw/cli/capabilities/agent-infrastructure/flow-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/flow-agent)
- [Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/rag)
- [Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/memory)
- [联网搜索](../../raw/cli/capabilities/agent-infrastructure/web-search.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/web-search)
- [MCP & Skill](../../raw/cli/capabilities/agent-infrastructure/mcp-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/mcp-skill)
- [Connector](../../raw/cli/capabilities/agent-infrastructure/connector.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/connector)
- [Sandbox](../../raw/cli/capabilities/agent-infrastructure/sandbox.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/sandbox)
- [Security](../../raw/cli/capabilities/agent-infrastructure/security.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/security)
- [ParseX 文档解析](../../raw/cli/capabilities/agent-infrastructure/parsex.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/parsex)
- [平台管理与工具](../../raw/cli/capabilities/platform-management.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/platform-management)
- [用量与配额](../../raw/cli/capabilities/platform-management/usage-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/usage-quota)
- [监控、日志与告警](../../raw/cli/capabilities/platform-management/monitor-log-alert.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/monitor-log-alert)
- [配置与工具](../../raw/cli/capabilities/platform-management/config.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/config)


