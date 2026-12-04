# 地域、Endpoint 与 Base URL

地域（Region）是百炼模型服务的物理部署位置，Endpoint / Base URL 则是调用该地域服务时使用的 HTTP 接入地址。百炼的每个地域拥有**独立的接入域名、API Key 和模型列表**，三者必须与目标模型、计费方案、调用协议同时匹配，才能成功发起调用。

## 概念关系

一次调用能否成功，取决于以下四项是否一致：

| 维度 | 决定什么 | 不匹配的典型后果 |
| --- | --- | --- |
| 地域 | 域名中的 Region ID、API Key 归属、模型是否部署 | 模型不存在 / 鉴权失败 |
| 计费方案 | 域名前缀（共享 / 业务空间 / 试用 / Token Plan / Coding Plan）与 Key 类型 | 401，或误走按量付费扣费 |
| 协议 | 域名后的路径（`/compatible-mode/v1`、`/apps/anthropic`、`/api/v1`） | `404 status code (no body)` |
| 模型 ID | 该地域、该套餐是否提供该模型及版本 | “模型不存在” |

**地域不可跨用**：北京的 API Key 不能调用新加坡的 Endpoint，反之亦然；切换地域时必须同步更换 Base URL 与凭证。

## 地域标识

文档中明确出现的 Region ID：

| 地域 | Region ID |
| --- | --- |
| 华北2（北京） | `cn-beijing` |
| 新加坡 | `ap-southeast-1` |
| 美国（弗吉尼亚） | `us-east-1` |

此外，业务空间专属域名还覆盖中国香港、日本（东京）、德国（法兰克福）。其余地域的 Region ID 与可用性以控制台业务空间详情页展示为准。

**模型部署范围受地域约束**，例如：

- `qwen-deep-research`、`wanx-v1`：仅华北2（北京）。
- `gui-plus` 系列：文档仅给出北京 Endpoint。
- Qwen-OCR 系列：北京、新加坡、美国（弗吉尼亚）。
- `tongyi-intent-detect-v3`：北京、新加坡等。
- Token Plan 个人版：仅支持华北2（北京）。

选型时应先确认模型在目标地域可用，再据此配置 Endpoint。

## Base URL 形态（按计费方案）

以华北2（北京）为例：

| 计费方案 | Base URL（OpenAI 兼容） | 适用范围 |
| --- | --- | --- |
| 按量付费 · DashScope 共享域名 | `https://dashscope.aliyuncs.com/compatible-mode/v1` | 中心化域名，支持跨业务空间 Key |
| 按量付费 · 业务空间专属域名 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | **推荐生产使用**，仅限本空间 Key |
| 按量付费 · 试用域名 | `https://trial.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 临时测试，限流值较小 |
| Token Plan | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 仅交互式工具（Claude Code / Codex 等） |
| Coding Plan | `https://coding.dashscope.aliyuncs.com/v1` | 仅交互式编程工具，禁止后端脚本调用 |

- `{WorkspaceId}` 为业务空间 ID，在控制台**业务空间详情**页查看。
- 国际站旧域名 `dashscope-intl.aliyuncs.com` 与 `dashscope.aliyuncs.com` 仍可用，但推荐迁移到业务空间专属域名。
- 域名类型的地域覆盖不同：共享域名覆盖北京、新加坡、美国（弗吉尼亚）、中国香港；业务空间专属域名额外覆盖东京、法兰克福；试用域名仅北京、新加坡、中国香港。

## 协议与路径规则

同一域名下，通过替换路径切换协议：

| 协议 | 路径 | 说明 |
| --- | --- | --- |
| OpenAI 兼容 | `/compatible-mode/v1` | Coding Plan 例外，使用 `/v1` |
| Anthropic 兼容 | `/apps/anthropic` | Claude Code 等工具必须使用 |
| DashScope 原生 | `/api/v1` | 图像、视频、Deep-Research 等原生接口 |

典型完整 Endpoint：

```text
# OpenAI 兼容对话
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions

# DashScope 原生文本生成
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/text-generation/generation

# 异步任务查询（视频生成等）
GET  {同一域名}/api/v1/tasks/{task_id}
```

异步任务的创建与查询必须使用**同一地域、同一域名**，否则查不到 `task_id`。

## 各场景中的使用方式

### 模型 API 调用

- **文本 / 专用模型**（意图理解、OCR、GUI-Plus）：OpenAI 兼容或 DashScope 原生均可，Base URL 按上表选择。
- **图像生成**（Qwen-Image、万相、Z-Image、可灵、Vidu）：调用前确认**模型、Endpoint、API Key 属于同一地域**；部分模型仅北京可用。注意 `wan2.6-t2i` 与 `wan2.6-image` 的 Endpoint 与参数结构不同，不能只换 model 名。
- **视频生成**：全部走 DashScope 原生异步接口，请求头需带 `X-DashScope-Async: enable`，创建与轮询共用同一 Base URL。
- **仅 DashScope 协议的模型**（如 `qwen-deep-research`）不能通过 `/compatible-mode/v1` 调用。

### 第三方客户端

## 关联主题页

- [preparations](../api/preparations.md)
- [get started with models](../guides/get-started-with-models.md)
- [image generation](../api/image-generation.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [token plan personal](../guides/token-plan-personal.md)
- [coding plan guide](../guides/coding-plan-guide.md)
- [more models](../api/more-models.md)
- [agent legacy](../guides/agent-legacy.md)
- [video generation api](../api/video-generation-api.md)


