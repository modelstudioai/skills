---
source_url: https://help.aliyun.com/zh/model-studio/managed-agents-ai-native
---

# AI Native 接入

在 Claude Code、Qwen Code 等 AI 工具中安装 alibabacloud-bailian-managed-agent Skill，或用百炼 CLI 操作 Managed Agents。

AI Native 接入提供两种方式：安装 Skill 后由 AI 工具用自然语言操作 Managed Agents，或直接使用百炼 CLI。

<a id="skill-接入"></a>

<a id="skill"></a>

## Skill 接入

在 Claude Code、Qwen Code 等 AI 工具中安装 `alibabacloud-bailian-managed-agent` Skill 后，用自然语言描述任务，由 AI 调度 Managed Agents。

<a id="安装-skill"></a>

### 安装 Skill

在 AI 工具中发送下面的提示词：

<a id="code-block"></a>

```text
请通过 https://skills.aliyun.com/api/public/skills/alibabacloud-bailian-managed-agent/download，帮我下载并安装 alibabacloud-bailian-managed-agent Skill。安装后提醒我是否需要重启对话。
```

AI 工具会下载 Skill 包并安装到本机的 Skills 目录。安装完成后，按提示重启对话，让 AI 工具加载新的 Skill。

执行实际操作时，按 Skill 提示完成账号鉴权。

<a id="使用"></a>

### 使用

重启对话后，直接用自然语言描述 Managed Agents 任务。例如：

<a id="code-block-2"></a>

```text
创建一个网页设计 Agent，模型用 qwen3.8-max，挂上 xlsx Skill。
创建一个会话，让它设计一个个人主页模板，完成后把产物下载到本地。
```

涉及云端资源变更时，Skill 会先展示变更计划，确认后再执行。

<a id="可以完成的操作"></a>

### 可以完成的操作

| 能力 | 说明 |
| --- | --- |
| 产品与技术咨询 | 查询 Managed Agents 的产品能力、API 字段、错误码、计费与用量口径。 |
| 资源创建与管理 | 创建和管理 Agent、Environment、Session、Skill、Vault、Deployment 等资源。 |
| 方案与示例 | 按场景给出接入方案、教程和 Python/Java 集成示例。 |
| 会话诊断 | 按 sessionId 查询事件，分析结果、延迟、成本和稳定性问题。 |
| 用量查询 | 查询工作空间、Agent 和 Session 的用量汇总与趋势。 |

<a id="安全机制"></a>

### 安全机制

-   变更云端资源前，Skill 会先展示变更计划。
-   只有明确确认后，才会执行创建、更新或删除操作。
-   删除类操作会先说明影响范围。

<a id="cli-接入"></a>

<a id="cli"></a>

## CLI 接入

<a id="h-cli-deploy"></a>

<a id="h-cli-project"></a>

<a id="h-cli-resources"></a>

阿里云百炼 CLI（命令 `bl` / `bailian`）是面向 AI Agent 的命令行工具，把百炼的模型调用、Agent、MCP、知识库等能力封装为命令。Managed Agents 通过 `agents.yaml` 以基础设施即代码方式管理：声明 Agent、Environment、Skill、Vault、Deployment 等资源，再用 `plan` 预览、`apply` 创建。

<a id="安装与登录"></a>

### 安装与登录

<a id="code-block-3"></a>

```bash
npm install -g bailian-cli
bl auth login --console
```

也可使用二进制安装脚本或 API Key 登录。

<a id="基础用法"></a>

### 基础用法

<a id="code-block-4"></a>

```bash
bl managed-agent init          # 生成 agents.yaml 模板
# 编辑 agents.yaml，配置 Agent、Environment 等资源
bl managed-agent validate      # 离线校验配置
bl managed-agent plan          # 预览将要创建/变更的资源
bl managed-agent apply --yes   # 确认 plan 后应用配置
bl managed-agent session run --prompt "分析 sales.csv 的 Q3 销售趋势"
```

<a id="可以完成的操作-2"></a>

### 可以完成的操作

| 能力 | 说明 |
| --- | --- |
| Agent | 创建、查询、搜索 Agent，查看版本。 |
| Environment | 创建、查询环境，配置预装包和网络。 |
| Session / Event | 创建会话、发送消息、读取事件流。 |
| Skill / Vault / Deployment | 管理 Skill、凭据仓库和定时部署。 |
| 项目与状态 | 管理 `agents.yaml` 状态、目录式项目和本地版本。 |

完整命令和参数见 [Managed Agent CLI 文档](../../../../cli/capabilities/agent-infrastructure/managed-agent.md)。

<a id="安全机制-2"></a>

### 安全机制

-   变更前先执行 `bl managed-agent plan`，确认预览后再执行 `apply --yes`。
-   `destroy`、删除会话或文件等操作，先说明影响范围。
-   任意命令追加 `--help` 查看参数。

<a id="下一步"></a>

## 下一步

-   [快速开始](managed-agents-quick-start.md)：在控制台完成第一次会话。
-   [CLI 接入](#cli)：查看 `bl managed-agent` 命令。
-   [Agent Skills](../managed-agents-agent/managed-agents-skill.md)：给 Agent 挂载能力包。
