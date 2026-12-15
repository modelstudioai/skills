# cli capabilities

阿里云百炼 CLI (`bl`) 提供了一套完整的命令行工具，支持从模型调用、训练部署到 Agent 基础设施管理的全生命周期操作。开发者可通过终端快速执行文本对话、多模态生成、知识库检索及沙箱管理等任务，无需编写复杂代码即可集成大模型能力。本文档汇总了核心功能模块的命令结构、关键参数及使用限制。

## 1. 支持的模型与功能

CLI 的能力主要划分为三大类：模型调用、模型训练与部署、以及 Agent 基础设施。

### 1.1 模型调用
涵盖多种模态的推理能力，具体包括：
*   **文本与全模态**：支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)及 DashScope 原生接口，具备流式输出、联网搜索及思考模式（Thinking Mode）。详见 [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md)。
*   **图像与视频生成**：支持文生图、图生图、文生视频及参考生视频。默认模型随版本迭代更新（如 `qwen-image-3.0`、`happywan`），部分高级功能需特定地域或工作空间配置。详见 [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md) 和 [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md)。
*   **语音处理**：包含文本转语音（TTS）和自动语音识别（ASR），支持热词管理及多种音频格式输出。详见 [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md)。
*   **视觉理解与决策**：支持图像/视频描述、OCR 文档解析及基于状态机的决策模型判定。详见 [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md) 和 [决策模型](../../raw/cli/capabilities/model-invocation/decision.md)。
*   **批量推理**：通过异步任务处理大规模数据输入，支持 CSV 到 JSONL 的本地转换及任务跟踪。详见 [批量推理](../../raw/cli/capabilities/model-invocation/batch.md)。

### 1.2 模型训练与部署
*   **数据集管理**：支持上传 `.jsonl` 或 `.zip` 格式的数据集，并自动校验 Schema（ChatML, DPO, CPT, TTS, Image, Video 等）。详见 [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md)。
*   **微调与部署**：支持文本、音频、图像模型的 SFT、LoRA、DPO 等微调方式，以及按 Token 计费（lora）、吞吐预留（ptu）等多种部署方案。详见 [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md) 和 [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md)。
*   **模型导入**：允许从 OSS 导入自定义 LoRA 或 Full 权重模型，目前仅在北京地域开放。详见 [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md)。

### 1.3 Agent 基础设施
*   **Managed Agent & Flow Agent**：以基础设施即代码（IaC）方式管理 Agent 生命周期，或直接调用已发布的智能体应用与工作流。详见 [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md) 和 [Flow Agent](../../raw/cli/capabilities/agent-infrastructure/flow-agent.md)。
*   **Knowledge (RAG) & Memory**：提供知识库检索、问答服务调用，以及长期记忆的写入、检索与画像管理。详见 [Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md) 和 [Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md)。
*   **工具链集成**：支持 MCP 服务编排、连接器（Connector）调用、沙箱（Sandbox）实例管理及安全告警查询。详见 [MCP & Skill](../../raw/cli/capabilities/agent-infrastructure/mcp-skill.md) 和 [Sandbox](../../raw/cli/capabilities/agent-infrastructure/sandbox.md)。

## 2. 关键参数与通用行为

所有 `bl` 命令均遵循统一的参数规范，以下为核心通用参数：

| 参数 | 说明 |
| :--- | :--- |
| `--help` | **必用**。追加在任意命令后查看完整参数说明，例如 `bl text chat --help`。 |
| `--api-key <key>` | API Key 鉴权。优先级：命令行参数 > `DASHSCOPE_API_KEY` 环境变量 > `bl auth login` 保存的配置。 |
| `--workspace-id <id>` | 业务空间 ID。部分功能（如 Memory, Sandbox, Decision Model）强制要求指定 Workspace，也可通过 `BAILIAN_WORKSPACE_ID` 环境变量设置。 |
| `--base-url <url>` | API Endpoint 地址。用于切换地域或使用专属域名（如 HappyWan 需匹配地域的 Workspace Endpoint）。 |
| `--output <format>` | 输出格式，支持 `text`（默认）和 `json`。脚本集成时建议显式指定 `json`。 |
| `--dry-run` | 预览模式。仅打印将要执行的请求或变更，不实际调用 API 或修改资源。 |
| `--yes` | 确认高危操作。删除资源或创建付费部署时，若未指定此参数，CLI 将阻断执行（退出码 7）。 |

> **注意**：
> 1. **文件路径处理**：几乎所有接受 URL 的参数（如 `--image`, `--file`）也直接接受**本地文件路径**。CLI 会自动将其上传至临时存储（有效期 48 小时），无需手动托管为公网 URL。
> 2. **模型默认值差异**：不同子命令的默认模型可能不同且随版本变化。例如 `bl text chat` 默认可能为 `qwen3.8-max`，而 `bl image generate` 默认为 `qwen-image-3.0`。务必通过 `--help` 确认当前版本的默认行为。
> 3. **地域限制**：部分功能具有严格的地域绑定。例如，**模型导入**仅支持北京地域；**Sandbox** 和 **AgentStudio** 相关功能固定使用 `cn-beijing` 端点；**HappyWan** 视频生成需确保 API Key 地域与工作空间 Endpoint 一致。

## 3. 使用方式示例

### 文本对话
```bash
# 基础对话
bl text chat --message "你好"

# 启用联网搜索并流式输出
bl text chat --message "今天天气如何" --enable-search true --stream
```

### 图像生成
```bash
# 文生图并保存到本地目录
bl image generate --prompt "一只穿着宇航服的猫" --out-dir ./images
```

### 知识库检索
```bash
# 调用已发布的 RAG 服务进行语义搜索
bl knowledge search --query "百炼 CLI 怎么安装" --agent-id aid-xxx --workspace-id ws-xxx
```

### 模型微调任务创建
```bash
# 上传数据集并创建 LoRA 微调任务
bl dataset upload --file train.jsonl --schema chatml
bl finetune text create --base-model qwen3-8b --datasets <file-id> --plan lora
```

## 4. 限制与注意事项

1.  **鉴权类型区分**：
    *   **API Key**：用于大多数模型调用（Text, Image, Video, Speech, Knowledge Search 等）。
    *   **Console Login**：部分管理类命令（如 `bl flow-agent list`, `bl eval benchmark list`, `bl cmodel base-models`）需要控制台登录凭证，而非简单的 API Key。
    *   **OAuth**：自 CLI 2.16.0 起，支持 `bl auth login --oauth` 获取更广泛的权限，但不会自动创建模型 API Key，模型调用仍需单独配置。

2.  **超时与异步处理**：
    *   长耗时任务（如视频生成、批量推理）默认同步等待，可使用 `--async` 标志立即返回任务 ID，后续通过 `get` 或 `watch` 命令轮询结果。
    *   `bl text chat --batch` 是同步 Batch Chat，总超时默认 300 秒，不可与 `--prime` 或 `--stream` 混用。真正的异步文件批量推理请使用 `bl batch create`。

3.  **版本兼容性**：
    *   CLI 功能迭代较快，不同子命令的基准核实版本不同（如 Text Chat 基于 2.8.4，Video Retalk 基于 2.12.0，Memory Library 基于 2.22.0）。升级 CLI 后，旧脚本中的参数可能需要调整，特别是涉及默认模型名称或 Endpoint 逻辑的变化。

4.  **费用警告**：
    *   创建部署（`bl deploy ... create`）和运行评测（`bl eval baseline create`）等操作会直接产生云资源费用或 Token 消耗。执行前请仔细核对参数，必要时使用 `--dry-run` 预览。

## 来源文档

- [能力参考](../../raw/cli/capabilities.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/capabilities)
- [模型调用](../../raw/cli/capabilities/model-invocation.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/model-invocation)
- [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/text-chat)
- [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/video)
- [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/image)
- [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/speech)
- [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/vision)
- [决策模型](../../raw/cli/capabilities/model-invocation/decision.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/decision)
- [批量推理](../../raw/cli/capabilities/model-invocation/batch.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/batch)
- [模型训练与部署](../../raw/cli/capabilities/training-deployment.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/training-deployment)
- [模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune-deploy)
- [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/dataset)
- [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/finetune)
- [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/deploy)
- [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/cmodel)
- [模型评测](../../raw/cli/capabilities/training-deployment/eval.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/eval)
- [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/agent-infrastructure)
- [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/managed-agent)
- [Flow Agent](../../raw/cli/capabilities/agent-infrastructure/flow-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/flow-agent)
- [Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/rag)
- [Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/memory)
- [联网搜索](../../raw/cli/capabilities/agent-infrastructure/web-search.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/web-search)
- [Sandbox](../../raw/cli/capabilities/agent-infrastructure/sandbox.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/sandbox)
- [Connector](../../raw/cli/capabilities/agent-infrastructure/connector.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/connector)
- [MCP & Skill](../../raw/cli/capabilities/agent-infrastructure/mcp-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/mcp-skill)
- [Security](../../raw/cli/capabilities/agent-infrastructure/security.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/security)
- [ParseX 文档解析](../../raw/cli/capabilities/agent-infrastructure/parsex.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/parsex)
- [平台管理与工具](../../raw/cli/capabilities/platform-management.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/platform-management)
- [用量与配额](../../raw/cli/capabilities/platform-management/usage-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/usage-quota)
- [监控、日志与告警](../../raw/cli/capabilities/platform-management/monitor-log-alert.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/monitor-log-alert)
- [配置与工具](../../raw/cli/capabilities/platform-management/config.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/config)


