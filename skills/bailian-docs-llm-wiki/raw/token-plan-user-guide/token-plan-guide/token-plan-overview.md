---
source_url: https://help.aliyun.com/zh/model-studio/token-plan-overview
---

# Token Plan 概览

Token Plan 是阿里云百炼的 AI 模型订阅服务，以 Credits 统一计量，支持在兼容的 AI 工具中交互式使用。

<a id="token-plan-quickstart"></a>

## 快速开始

选择套餐并获取 API Key，按使用的工具复制命令完成接入。

[购买套餐](https://bailian.console.aliyun.com/cn-beijing/subscription/overview)[获取 API Key](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal)

<a id="sec-tabs"></a>

<a id="connect-claude-code"></a>

<a id="connect-claude-code-h4"></a>

#### Claude Code

<a id="code-block"></a>

```bash
# 自动安装阿里云百炼 CLI 并为所选 Agent 完成接入；将 sk-sp-xxxx 替换为你的 Token Plan API Key
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent claude-code --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

<a id="connect-codex"></a>

<a id="connect-codex-h4"></a>

#### Codex

<a id="code-block-2"></a>

```bash
# 自动安装阿里云百炼 CLI 并为所选 Agent 完成接入；将 sk-sp-xxxx 替换为你的 Token Plan API Key
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent codex --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

<a id="connect-qwen-code"></a>

<a id="connect-qwen-code-h4"></a>

#### Qwen Code

<a id="code-block-3"></a>

```bash
# 自动安装阿里云百炼 CLI 并为所选 Agent 完成接入；将 sk-sp-xxxx 替换为你的 Token Plan API Key
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent qwen-code --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

<a id="connect-openclaw"></a>

<a id="connect-openclaw-h4"></a>

#### OpenClaw

<a id="code-block-4"></a>

```bash
# 自动安装阿里云百炼 CLI 并为所选 Agent 完成接入；将 sk-sp-xxxx 替换为你的 Token Plan API Key
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent openclaw --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

<a id="connect-hermes"></a>

<a id="connect-hermes-h4"></a>

#### Hermes Agent

<a id="code-block-5"></a>

```bash
# 自动安装阿里云百炼 CLI 并为所选 Agent 完成接入；将 sk-sp-xxxx 替换为你的 Token Plan API Key
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent hermes --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

<a id="快速开始"></a>

## 快速开始

选择套餐并获取 API Key，按使用的工具复制命令完成接入。

**[购买套餐](https://bailian.console.aliyun.com/cn-beijing/subscription/overview)[获取 API Key](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal)**

<a id="code-block-6"></a>

```bash
# 自动安装阿里云百炼 CLI 并为所选 Agent 完成接入；将 sk-sp-xxxx 替换为你的 Token Plan API Key
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent claude-code --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

<a id="code-block-7"></a>

```text
  </Tab>
  <Tab title="Codex" id="connect-codex">
```

<a id="code-block-8"></a>

```bash
# 自动安装阿里云百炼 CLI 并为所选 Agent 完成接入；将 sk-sp-xxxx 替换为你的 Token Plan API Key
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent codex --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

<a id="code-block-9"></a>

```text
  </Tab>
  <Tab title="Qwen Code" id="connect-qwen-code">
```

<a id="code-block-10"></a>

```bash
# 自动安装阿里云百炼 CLI 并为所选 Agent 完成接入；将 sk-sp-xxxx 替换为你的 Token Plan API Key
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent qwen-code --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

<a id="code-block-11"></a>

```text
  </Tab>
  <Tab title="OpenClaw" id="connect-openclaw">
```

<a id="code-block-12"></a>

```bash
# 自动安装阿里云百炼 CLI 并为所选 Agent 完成接入；将 sk-sp-xxxx 替换为你的 Token Plan API Key
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent openclaw --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

<a id="code-block-13"></a>

```text
  </Tab>
  <Tab title="Hermes Agent" id="connect-hermes">
```

<a id="code-block-14"></a>

```bash
# 自动安装阿里云百炼 CLI 并为所选 Agent 完成接入；将 sk-sp-xxxx 替换为你的 Token Plan API Key
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent hermes --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

<a id="code-block-15"></a>

```text
  </Tab>
  </Tabs>
```

<a id="接入-ai-工具"></a>

## 接入 AI 工具

选择你使用的工具，按对应指南配置 Token Plan 个人版或团队版。

[

![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9234.svg)

**Qoder**

面向真实软件开发的 Agentic 编码平台









](../use-chat-client-or-development-tool/qoder-agent.md)[

![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f923d.svg)

**Claude Code**

AI 终端编码助手，支持自然语言编程









](../use-chat-client-or-development-tool/claude-code.md)[

![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9232.svg)

**Codex**

OpenAI 推出的命令行编程工具









](../use-chat-client-or-development-tool/codex.md)[

![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9231.svg)

**Qwen Code**

开源命令行 AI 编码工具









](../use-chat-client-or-development-tool/qwen-code.md)[

![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f923f.svg)

**OpenClaw**

开源、自托管个人 AI 助手









](../use-chat-client-or-development-tool/openclaw.md)[

![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f923e.svg)

**Hermes Agent**

开源 AI 代理框架，内置自学习循环









](../use-chat-client-or-development-tool/hermes-agent.md)[

![](https://api.iconify.design/thesvg-color/trae.svg)

**Trae**

自定义模型接入，无需安装插件









](../use-chat-client-or-development-tool/trae-tool-guide.md)[

![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9249.svg)

**DeepSeek Harness**

开源插件化 Agent 框架，Web UI 与命令行双模式









](../use-chat-client-or-development-tool/deepseek-harness.md)[

![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9248.svg)

**WorkBuddy**

桌面 AI Agent 工作台









](../use-chat-client-or-development-tool/workbuddy.md)[

![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f93bb.svg)

**通用接入指南**

其他编程工具









](../use-chat-client-or-development-tool/more-tools-guide/more-tools.md)

<a id="接入其他模型"></a>

## 接入其他模型

AI 工具原生只处理文本协议，图像、视频、语音等能力需要通过扩展机制接入，详见[接入概览](../token-plan-best-practice/token-plan-integration-overview.md)。

[

**接入决策模型**

使用 decision-model，按置信度自动放行、隐藏或转人工。









](../token-plan-best-practice/token-plan-decision-model.md)[

**接入图像生成模型**

根据文字描述生成图片。









](../token-plan-best-practice/token-plan-image-generation.md)[

**接入视频生成模型**

提交异步任务并下载视频。









](../token-plan-best-practice/token-plan-video-generation.md)[

**接入语音合成模型**

将文本转为音频。









](../token-plan-best-practice/token-plan-speech-synthesis.md)[

**接入语音识别模型**

将音频转为转写文本。









](../token-plan-best-practice/token-plan-speech-recognition.md)[

**接入实时语音对话模型**

创建并运行实时语音客户端。









](../token-plan-best-practice/token-plan-realtime-voice.md)

<a id="用量与问题"></a>

## 用量与问题

[

**用量与额度**

Credits 怎么计算、额度何时重置、用完了怎么办。









](token-plan-usage-quota.md)[

**个人版订阅与权益**

升级、续费、退订，以及 Harness 权益。









](../token-plan-personal/token-plan-personal-overview.md)[

**团队版订阅与权益**

坐席、成员、共享用量包和团队管理。









](../token-plan-team-edition/token-plan-team-overview.md)[

**常见问题**

购买、退订、使用限制和接入报错。









](token-plan-faq.md)

<a id="接入-harness"></a>

## 接入 Harness

个人版 Standard 与 Pro 套餐附赠 Harness 权益，可调用 AgentStudio 工具，不占用 Credits。复制下方提示词并发送给本地 AI 工具，即可让它完成配置。

Harness 服务本地配置指南

<a id="code-block-16"></a>

```text
## Harness 服务本地配置指南

请按照以下步骤配置 Harness 服务给本地 AI 工具使用。

### 前置依赖安装与检查
1. 检查是否安装百炼 CLI，如没有安装请参照如下文档进行安装：https://bailian.aliyun.com/cli/install.md
2. 使用百炼 CLI 完成登录：bl auth login --console
3. 执行如下命令：bl config show，拿到 config_file 文件路径，并读取文件内部api_key。

### 需要配置的服务 — 自研工具
将以下 MCP 服务器配置写入本地全局配置（请识别准确目录），直接通过 MCP 协议调用，不经 bailian-cli 中转。所有服务的公共信息：
- 类型：HTTP Streamable
- 请求头：Authorization: Bearer ${DASHSCOPE_API_KEY}

需要配置的服务清单：

| 服务名 | URL |
|---|---|
| 图像生成 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/TextGenerateImage/mcp` |
| 视频生成 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/VideoGenerate/mcp` |
| 代码解释器 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/CodeInterpreter/mcp` |
| 联网搜索增强版 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp` |
| 网页解析 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/WebFetch/mcp` |
| 垂类搜索 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/VerticalSearch/mcp` |
| 语音合成 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/TextGenerateSpeech/mcp` |
| 语音识别 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/SpeechGenerateText/mcp` |

### 需要配置的服务 — 基础设施
以下服务登录后先询问用户需求，根据需求走不同路径：

- **体验**：通过 bailian-cli 对应命令直接调用，针对不同场景操作。
- **写代码接入**：使用前置步骤中获取的 `api_key`，帮助用户书写代码调用相关 API。

具体服务：

| 服务名 | CLI 命令 | API 文档 |
|---|---|---|
| RAG-知识库服务 | bl knowledge 系列 | https://docs.agent.bailian.aliyun.com/zh/api/rag/overview |
| Memory-记忆库服务 | bl memory 系列 | https://docs.agent.bailian.aliyun.com/zh/api/memory/overview |
| Managed Agent-托管智能体 | bl managed-agent 系列 | https://docs.agent.bailian.aliyun.com/zh/api/managed-agents/introduction |
```

查看配置指南

\## Harness 服务本地配置指南 请按照以下步骤配置 Harness 服务给本地 AI 工具使用。 ### 前置依赖安装与检查 1. 检查是否安装百炼 CLI，如没有安装请参照如下文档进行安装：[https://bailian.aliyun.com/cli/install.md](https://bailian.aliyun.com/cli/install.md) 2. 使用百炼 CLI 完成登录：bl auth login --console 3. 执行如下命令：bl config show，拿到 config\_file 文件路径，并读取文件内部api\_key。 ### 需要配置的服务 — 自研工具 将以下 MCP 服务器配置写入本地全局配置（请识别准确目录），直接通过 MCP 协议调用，不经 bailian-cli 中转。所有服务的公共信息： - 类型：HTTP Streamable - 请求头：Authorization: Bearer ${DASHSCOPE\_API\_KEY} 需要配置的服务清单： | 服务名 | URL | |---|---| | 图像生成 MCP | \`[https://dashscope.aliyuncs.com/api/v1/mcps/TextGenerateImage/mcp\`](https://dashscope.aliyuncs.com/api/v1/mcps/TextGenerateImage/mcp%60) | | 视频生成 MCP | \`[https://dashscope.aliyuncs.com/api/v1/mcps/VideoGenerate/mcp\`](https://dashscope.aliyuncs.com/api/v1/mcps/VideoGenerate/mcp%60) | | 代码解释器 MCP | \`[https://dashscope.aliyuncs.com/api/v1/mcps/CodeInterpreter/mcp\`](https://dashscope.aliyuncs.com/api/v1/mcps/CodeInterpreter/mcp%60) | | 联网搜索增强版 MCP | \`[https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp\`](https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp%60) | | 网页解析 MCP | \`[https://dashscope.aliyuncs.com/api/v1/mcps/WebFetch/mcp\`](https://dashscope.aliyuncs.com/api/v1/mcps/WebFetch/mcp%60) | | 垂类搜索 MCP | \`[https://dashscope.aliyuncs.com/api/v1/mcps/VerticalSearch/mcp\`](https://dashscope.aliyuncs.com/api/v1/mcps/VerticalSearch/mcp%60) | | 语音合成 MCP | \`[https://dashscope.aliyuncs.com/api/v1/mcps/TextGenerateSpeech/mcp\`](https://dashscope.aliyuncs.com/api/v1/mcps/TextGenerateSpeech/mcp%60) | | 语音识别 MCP | \`[https://dashscope.aliyuncs.com/api/v1/mcps/SpeechGenerateText/mcp\`](https://dashscope.aliyuncs.com/api/v1/mcps/SpeechGenerateText/mcp%60) | ### 需要配置的服务 — 基础设施 以下服务登录后先询问用户需求，根据需求走不同路径： - \*\*体验\*\*：通过 bailian-cli 对应命令直接调用，针对不同场景操作。 - \*\*写代码接入\*\*：使用前置步骤中获取的 \`api\_key\`，帮助用户书写代码调用相关 API。 具体服务： | 服务名 | CLI 命令 | API 文档 | |---|---|---| | RAG-知识库服务 | bl knowledge 系列 | [https://docs.agent.bailian.aliyun.com/zh/api/rag/overview](https://docs.agent.bailian.aliyun.com/zh/api/rag/overview) | | Memory-记忆库服务 | bl memory 系列 | [https://docs.agent.bailian.aliyun.com/zh/api/memory/overview](https://docs.agent.bailian.aliyun.com/zh/api/memory/overview) | | Managed Agent-托管智能体 | bl managed-agent 系列 | [https://docs.agent.bailian.aliyun.com/zh/api/managed-agents/introduction](https://docs.agent.bailian.aliyun.com/zh/api/managed-agents/introduction) |

Harness 服务本地配置指南

<a id="code-block-17"></a>

```text
## Harness 服务本地配置指南

请按照以下步骤配置 Harness 服务给本地 AI 工具使用。

### 前置依赖安装与检查
1. 检查是否安装百炼 CLI，如没有安装请参照如下文档进行安装：https://bailian.aliyun.com/cli/install.md
2. 使用百炼 CLI 完成登录：bl auth login --console
3. 执行如下命令：bl config show，拿到 config_file 文件路径，并读取文件内部api_key。

### 需要配置的服务 — 自研工具
将以下 MCP 服务器配置写入本地全局配置（请识别准确目录），直接通过 MCP 协议调用，不经 bailian-cli 中转。所有服务的公共信息：
- 类型：HTTP Streamable
- 请求头：Authorization: Bearer ${DASHSCOPE_API_KEY}

需要配置的服务清单：

| 服务名 | URL |
|---|---|
| 图像生成 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/TextGenerateImage/mcp` |
| 视频生成 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/VideoGenerate/mcp` |
| 代码解释器 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/CodeInterpreter/mcp` |
| 联网搜索增强版 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp` |
| 网页解析 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/WebFetch/mcp` |
| 垂类搜索 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/VerticalSearch/mcp` |
| 语音合成 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/TextGenerateSpeech/mcp` |
| 语音识别 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/SpeechGenerateText/mcp` |

### 需要配置的服务 — 基础设施
以下服务登录后先询问用户需求，根据需求走不同路径：

- **体验**：通过 bailian-cli 对应命令直接调用，针对不同场景操作。
- **写代码接入**：使用前置步骤中获取的 `api_key`，帮助用户书写代码调用相关 API。

具体服务：

| 服务名 | CLI 命令 | API 文档 |
|---|---|---|
| RAG-知识库服务 | bl knowledge 系列 | https://docs.agent.bailian.aliyun.com/zh/api/rag/overview |
| Memory-记忆库服务 | bl memory 系列 | https://docs.agent.bailian.aliyun.com/zh/api/memory/overview |
| Managed Agent-托管智能体 | bl managed-agent 系列 | https://docs.agent.bailian.aliyun.com/zh/api/managed-agents/introduction |
```

查看配置指南

<a id="harness-服务本地配置指南-请按照以下步骤配置-harness-服务给本地-ai-工具使用-前置依赖安装与检查-1-检查是否安装百炼-cli-如没有安装请参照如下文档进行安装-https-bailian-aliyun-com-cli-install-md-2-使用百炼-cli-完成登录-bl-auth-login-console-3-执行如下命令-bl-config-show-拿到-config-file-文件路径-并读取文件内部api-key-需要配置的服务-自研工具-将以下-mcp-服务器配置写入本地全局配置-请识别准确目录-直接通过-mcp-协议调用-不经-bailian-cli-中转-所有服务的公共信息-类型-http-streamable-请求头-authorization-bearer-dashscope-api-key-需要配置的服务清单-服务名-url-图像生成-mcp-https-dashscope-aliyuncs-com-api-v1-mcps-textgenerateimage-mcp-视频生成-mcp-https-dashscope-aliyuncs-com-api-v1-mcps-videogenerate-mcp-代码解释器-mcp-https-dashscope-aliyuncs-com-api-v1-mcps-codeinterpreter-mcp-联网搜索增强版-mcp-https-dashscope-aliyuncs-com-api-v1-mcps-enhancedsearch-mcp-网页解析-mcp-https-dashscope-aliyuncs-com-api-v1-mcps-webfetch-mcp-垂类搜索-mcp-https-dashscope-aliyuncs-com-api-v1-mcps-verticalsearch-mcp-语音合成-mcp-https-dashscope-aliyuncs-com-api-v1-mcps-textgeneratespeech-mcp-语音识别-mcp-https-dashscope-aliyuncs-com-api-v1-mcps-speechgeneratetext-mcp-需要配置的服务-基础设施-以下服务登录后先询问用户需求-根据需求走不同路径-体验-通过-bailian-cli-对应命令直接调用-针对不同场景操作-写代码接入-使用前置步骤中获取的-api-key-帮助用户书写代码调用相关-api-具体服务-服务名-cli-命令-api-文档-rag-知识库服务-bl-knowledge-系列-https-docs-agent-bailian-aliyun-com-zh-api-rag-overview-memory-记忆库服务-bl-memory-系列-https-docs-agent-bailian-aliyun-com-zh-api-memory-overview-managed-agent-托管智能体-bl-managed-agent-系列-https-docs-agent-bailian-aliyun-com-zh-api-managed-agents-introduction"></a>

## Harness 服务本地配置指南 请按照以下步骤配置 Harness 服务给本地 AI 工具使用。 ### 前置依赖安装与检查 1. 检查是否安装百炼 CLI，如没有安装请参照如下文档进行安装：[https://bailian.aliyun.com/cli/install.md](https://bailian.aliyun.com/cli/install.md) 2. 使用百炼 CLI 完成登录：bl auth login --console 3. 执行如下命令：bl config show，拿到 config\_file 文件路径，并读取文件内部api\_key。 ### 需要配置的服务 — 自研工具 将以下 MCP 服务器配置写入本地全局配置（请识别准确目录），直接通过 MCP 协议调用，不经 bailian-cli 中转。所有服务的公共信息： - 类型：HTTP Streamable - 请求头：Authorization: Bearer ${DASHSCOPE\_API\_KEY} 需要配置的服务清单： | 服务名 | URL | |---|---| | 图像生成 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/TextGenerateImage/mcp` | | 视频生成 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/VideoGenerate/mcp` | | 代码解释器 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/CodeInterpreter/mcp` | | 联网搜索增强版 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp` | | 网页解析 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/WebFetch/mcp` | | 垂类搜索 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/VerticalSearch/mcp` | | 语音合成 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/TextGenerateSpeech/mcp` | | 语音识别 MCP | `https://dashscope.aliyuncs.com/api/v1/mcps/SpeechGenerateText/mcp` | ### 需要配置的服务 — 基础设施 以下服务登录后先询问用户需求，根据需求走不同路径： - **体验**：通过 bailian-cli 对应命令直接调用，针对不同场景操作。 - **写代码接入**：使用前置步骤中获取的 `api_key`，帮助用户书写代码调用相关 API。 具体服务： | 服务名 | CLI 命令 | API 文档 | |---|---|---| | RAG-知识库服务 | bl knowledge 系列 | [https://docs.agent.bailian.aliyun.com/zh/api/rag/overview](https://docs.agent.bailian.aliyun.com/zh/api/rag/overview) | | Memory-记忆库服务 | bl memory 系列 | [https://docs.agent.bailian.aliyun.com/zh/api/memory/overview](https://docs.agent.bailian.aliyun.com/zh/api/memory/overview) | | Managed Agent-托管智能体 | bl managed-agent 系列 | [https://docs.agent.bailian.aliyun.com/zh/api/managed-agents/introduction](https://docs.agent.bailian.aliyun.com/zh/api/managed-agents/introduction) |

<a id="场景-playbook"></a>

## 场景 Playbook

接入完成后，可以按场景开始使用。

[

**AI Coding / 开发**

给现有系统加功能、搭建个人小工具或评审代码。









](../../_short/token-plan-playbook-ai-coding-feature-e154a3b75b51dad5.md)[

**自媒体 / 内容创作**

制作封面与文案、故事配音或商品展示视频。









](../../_short/token-plan-playbook-cinematic-broll-c43be96de389e198.md)[

**资料与数据处理**

分析表格、提取网页字段或阅读长文并问答。









](../../_short/token-plan-playbook-sheet-analysis-469d63b26deef69d.md)[

**生活娱乐**

修复老照片、规划周末出游或排查居家隐患。









](../../_short/token-plan-playbook-brand-spokesperson-5e3affba92899eba.md)[

**求职职场**

按岗位要求改写简历、练习面试或制作解题讲解网页。









](../../_short/token-plan-playbook-resume-doctor-b470a9b687423f13.md)
