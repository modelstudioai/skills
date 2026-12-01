# capabilities

百炼平台的 capabilities 指 CLI 工具所支持的全部模型调用、智能体基础设施、训练部署及平台管理能力集合。它覆盖从单次推理（文本/图像/视频/语音/视觉）到批量异步任务、从 RAG 知识库到 MCP 技能编排、从模型微调到沙箱环境的全栈 AI 工程链路。所有能力均通过统一 CLI 命令接口暴露，支持本地验证、异步轮询、Workspace 隔离与多模态参数透传。

## 支持的模型与功能

百炼 CLI 提供开箱即用的多模态模型调用能力，按语义划分为以下核心类别：

- **文本与全模态对话**：支持 `bl text chat`（兼容 OpenAI Chat Completions）、`bl omni`（Qwen-Omni 多模态语音交互），可启用联网搜索（`--enable-search`）、思考模式（`--enable-thinking`）及工具调用（`--tool`）[原文标题](../../raw/cli/capabilities/model-invocation/text-chat.md)  
- **图像生成与编辑**：`bl image generate`（文生图）与 `bl image edit`（图生图），支持尺寸控制、负向提示词、水印开关及异步任务提交；`--model auto` 启用 MCP 自动路由，但会拒绝不兼容参数（如 `--seed`）[原文标题](../../raw/cli/capabilities/model-invocation/image.md)  
- **视频生成与编辑**：`bl video generate`（文/图生视频）、`bl video ref`（参考生视频）、`bl video retalk`（口型驱动）等，支持首尾帧控制（`--last-frame`）、分辨率（`--resolution`）和时长（`--duration`）配置  
- **语音与视觉理解**：`bl speech synthesize`/`recognize`（TTS/ASR）、`bl vision describe`（Qwen-VL 图像/视频描述），均支持本地文件路径自动上传（有效期 48 小时）  
- **决策模型**：`bl decision` 专用于结构化判定（`choice`/`noul`/`score`），需 Workspace 专属 Endpoint 和 `--workspace-id`，单次请求建议 ≤16 个问题 [原文标题](../../raw/cli/capabilities/model-invocation/decision.md)  
- **Agent 基础设施**：涵盖 Flow Agent（`bl flow-agent call`）、Managed Agent（IaC 风格部署）、Knowledge（RAG 检索/问答）、Memory（长期记忆）、MCP & Skill（工具编排）、Sandbox（安全执行环境）及 ParseX（文档/音视频解析）  
- **模型生命周期管理**：包括数据集上传（`bl dataset upload`）、微调（`bl finetune text create`）、部署（`bl deploy text create`）、自定义模型导入（`bl cmodel import`）  

> **注意**：文档中 `bl video retalk` 和 `bl video style` 的 CLI 版本基准为 bl 2.12.0，而其他视频命令为 bl 2.8.0，实际使用时需确认 CLI 版本兼容性，避免因参数变更导致命令失败。

## 关键参数

所有模型调用命令共享以下通用设计原则与关键参数：

- **输入灵活性**：绝大多数接受 `<url-or-path>` 的参数（如 `--image`, `--file-url`, `--prompt-file`）均支持本地路径，CLI 自动上传至临时存储（有效期 48 小时），无需手动托管 [原文标题](../../raw/cli/capabilities/model-invocation/image.md)  
- **异步控制**：`--async`（立即返回任务 ID）、`--concurrent <n>`（并行请求数）、`--poll-interval <s>`（轮询间隔）、`--follow`（阻塞等待完成）是批量与长耗时任务的标准组合  
- **模型路由**：`--model <id>` 显式指定模型；`--model auto` 启用 MCP 自动路由，但**严格限制参数集**——不兼容参数（如 `--seed`, `--watermark`, `--prime`）将直接报错，不回退到 REST 调用  
- **Workspace 隔离**：`--workspace-id <id>` 是决策模型、Knowledge、Memory、Sandbox 等能力的强制参数，亦可通过 `BAILIAN_WORKSPACE_ID` 环境变量或 Profile 配置全局生效  
- **输出控制**：`--output <format>`（json/text）、`--stream`（流式响应）、`--out <path>`（文件保存）、`--dry-run`（预览不执行）为通用调试参数  

## 使用方式

典型工作流遵循“准备 → 调用 → 跟踪 → 获取结果”四步：

1. **认证与配置**：`bl auth login --api-key <key>` 完成鉴权；`bl config set workspace_id <id>` 设置默认 Workspace  
2. **单次调用**：  
   ```bash
   bl text chat --message "解释量子计算" --model qwen3-plus --enable-search
   bl image generate --prompt "赛博朋克城市夜景" --size 1024x1024 --n 2
   ```  
3. **批量任务**：先转换格式，再创建异步任务  
   ```bash
   bl batch convert --file input.csv --model qwen-plus --output-file input.jsonl
   bl batch create --file input.jsonl --completion-window 7d
   bl batch get --batch-id <id> --follow  # 阻塞等待
   bl batch download --batch-id <id> --csv
   ```  
4. **Agent 与基础设施**：  
   - 调用已发布知识库：`bl knowledge search --query "RAG原理" --agent-id aid-xxx`  
   - 执行 MCP 工具：`bl mcp call --target market-cmapi00073529.SmartStockSelection --query "ROE>15%的消费股"`  
   - 解析 PDF 并抽取字段：`bl parsex parse submit --file-url doc.pdf && bl parsex extract submit --parsed-file-biz-id <parse-id> --schema-file schema.json`  

## 限制和注意事项

- **地域限制**：Sandbox、模型导入（`bl cmodel`）、部分 Memory API 仅支持 `cn-beijing` 地域；首次使用 Sandbox 需完成 SLR 授权  
- **配额与限流**：  
  - Memory API 全局限流：`add` 120 QPM、`search` 300 QPM、合计 3000 QPM；HTTP 429 时需退避重试（≥1 秒间隔）  
  - [Token](../concepts/token.md) Plan 订阅 Key **不支持 MCP 模式**（`bl search web --mode mcp`），必须使用 `--mode model`  
- **文件约束**：  
  - 数据集上传上限：SFT/DPO 文本 ≤200MB，CPT ≤300MB，媒体 ZIP ≤2GB  
  - `bl dataset upload` 使用 `/compatible-mode/v1/files` Endpoint 以保留 `purpose` 标签；原生 `/api/v1/files` 会丢弃该标签  
- **模型兼容性**：  
  - `--model auto` 模式下，`bl image generate` 与 `bl video generate` 不兼容 `--seed`/`--watermark`；`bl speech synthesize` 不兼容 `--format`/`--sample-rate`  
  - 决策模型 `--state` 参数始终按字符串发送；若需传入对象/数组，必须使用 `--state-file` 或 `--request-file`  
- **安全与高危操作**：删除类命令（如 `bl dataset delete`, `bl memory delete`, `bl cmodel delete`）默认阻断执行，必须显式添加 `--yes` 确认，退出码 7 表示被拦截  

> **注意**：文档 26（用量与配额）中 `bl usage freetier` 的 `--on` 开关为默认行为，但其说明未明确 `--off` 是否为幂等操作；生产环境禁用自动停止前，应结合 `bl usage free` 确认额度到期时间，避免服务意外中断。

## 来源文档

- [模型调用](../../raw/cli/capabilities/model-invocation.md)
- [图像生成与编辑](../../raw/cli/capabilities/model-invocation/image.md)
- [文本对话与全模态](../../raw/cli/capabilities/model-invocation/text-chat.md)
- [视频生成与编辑](../../raw/cli/capabilities/model-invocation/video.md)
- [视觉理解](../../raw/cli/capabilities/model-invocation/vision.md)
- [语音合成与识别](../../raw/cli/capabilities/model-invocation/speech.md)
- [批量推理](../../raw/cli/capabilities/model-invocation/batch.md)
- [决策模型](../../raw/cli/capabilities/model-invocation/decision.md)
- [模型训练与部署](../../raw/cli/capabilities/training-deployment.md)
- [数据集管理](../../raw/cli/capabilities/training-deployment/dataset.md)
- [模型微调与部署](../../raw/cli/capabilities/training-deployment/finetune-deploy.md)
- [模型微调](../../raw/cli/capabilities/training-deployment/finetune.md)
- [模型部署](../../raw/cli/capabilities/training-deployment/deploy.md)
- [模型导入](../../raw/cli/capabilities/training-deployment/cmodel.md)
- [Agent 基础设施](../../raw/cli/capabilities/agent-infrastructure.md)
- [Flow Agent](../../raw/cli/capabilities/agent-infrastructure/flow-agent.md)
- [Managed Agent](../../raw/cli/capabilities/agent-infrastructure/managed-agent.md)
- [Knowledge（原RAG）](../../raw/cli/capabilities/agent-infrastructure/rag.md)
- [联网搜索](../../raw/cli/capabilities/agent-infrastructure/web-search.md)
- [Memory](../../raw/cli/capabilities/agent-infrastructure/memory.md)
- [MCP & Skill](../../raw/cli/capabilities/agent-infrastructure/mcp-skill.md)
- [Sandbox](../../raw/cli/capabilities/agent-infrastructure/sandbox.md)
- [ParseX 文档解析](../../raw/cli/capabilities/agent-infrastructure/parsex.md)
- [Security](../../raw/cli/capabilities/agent-infrastructure/security.md)
- [平台管理与工具](../../raw/cli/capabilities/platform-management.md)
- [用量与配额](../../raw/cli/capabilities/platform-management/usage-quota.md)
- [配置与工具](../../raw/cli/capabilities/platform-management/config.md)
- [监控、日志与告警](../../raw/cli/capabilities/platform-management/monitor-log-alert.md)


