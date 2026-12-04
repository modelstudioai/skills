# OpenAI 兼容接口

OpenAI 兼容接口是百炼平台提供的一层协议适配层：它按 OpenAI 的请求/响应规范暴露百炼模型，使开发者可以直接使用 OpenAI SDK、HTTP 客户端和生态工具调用百炼，通常只需替换 `api_key`、`base_url`、`model` 三个参数。它与 Anthropic 兼容接口、DashScope 原生接口并列，面向同一批模型资源，差异在于协议形态、内置工具能力与参数覆盖范围。

## 协议定位

| 维度 | OpenAI 兼容 | DashScope 原生 |
| --- | --- | --- |
| 路径前缀 | `/compatible-mode/v1`（Coding Plan 为 `/v1`） | `/api/v1` |
| 客户端 | OpenAI SDK / 任意 OpenAI 生态工具 | DashScope SDK / 原生 HTTP |
| 参数覆盖 | 常用参数，部分原生参数不暴露或被忽略 | 最完整 |
| 适用 | 存量 OpenAI 应用迁移、第三方框架接入 | 需要百炼独有能力或全量参数控制 |

**兼容 ≠ 等价**：兼容层只保证协议层可用。需要 Qwen-Audio、多模态向量、稀疏向量等 DashScope 独有能力时，必须走原生协议。

## 接口清单

以下路径均相对 `base_url`：

| 能力 | 路径 | 说明 |
| --- | --- | --- |
| Chat Completions | `/chat/completions` | 文本生成主力接口，标准 function call 回路 |
| Responses | `/responses` | 服务端内置联网搜索、代码解释器、网页内容提取；自动管理对话历史 |
| Conversations | `/conversations` | 会话持久化 |
| Vision | `/chat/completions` | 图像理解，复用 Chat 路径 |
| Embeddings | `/embeddings` | 文本向量 |
| Files | `/files` | 文件上传与管理，新项目推荐替代原生 `/api/v1/files` |
| Batch（文件输入） | `/batches` | 异步批量任务 |
| Batch Chat | `batch.dashscope.aliyuncs.com` 下的 `/chat/completions` | 单请求同步批量 |

此外，部分专用能力也挂在兼容前缀下但并非 OpenAI 标准协议，例如决策模型的 `/compatible-mode/v1/systemone`（返回结构化判定，不生成文本）。

## 关键配置

### 三要素

- **`api_key`**：百炼 API Key，建议置于环境变量 `DASHSCOPE_API_KEY`，避免硬编码。
- **`base_url`**：必须与 Key 的**地域**和**计费方案**匹配。
- **`model`**：模型 ID，需在该地域、该计费方案的支持列表内。

### Base URL 形态（以北京为例）

| 计费方案 | Base URL |
| --- | --- |
| 按量付费 · 业务空间专属域名（推荐） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| 按量付费 · 共享域名（旧） | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| 按量付费 · 试用域名 | `https://trial.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| Token Plan | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| Coding Plan | `https://coding.dashscope.aliyuncs.com/v1` |

`{WorkspaceId}` 在控制台「业务空间详情」查看。region 片段可替换为 `ap-southeast-1`、`us-east-1`、`ap-northeast-1`、`eu-central-1`、`cn-hongkong`；各地域接口覆盖不完全一致，以控制台模型市场为准。旧共享域名仍可用，官方建议迁移到专属域名。

### 常用请求参数

- `messages`：多轮上下文，由调用方自行拼接（Responses 可托管历史）。
- `stream`：流式输出，逐段消费增量内容。
- `tools` / function call：模型返回调用意图 → 客户端执行 → 回传结果；Responses 的内置工具由服务端执行。
- `extra_body`（Python）或请求体顶层（Node.js / HTTP）：承载百炼扩展参数，如 Qwen-MT 的 `translation_options`（`source_lang`、`target_lang`、`terms`、`tm_list`、`domains`）。
- 思考类参数：`enable_thinking`、`reasoning_effort`、`thinking_budget`。是否生效取决于模型与接口，例如 `auto` 模型在 OpenAI 兼容下不支持 `thinking_budget`，需先固定到具体模型；部分模型不允许同时设置 `reasoning_effort` 与 `thinking_budget`。

## 典型使用场景

- **文本生成（Qwen 系列）**：Chat Completions 用于常规对话与工具调用；需要联网搜索、代码执行、网页提取且不想手动维护上下文时选 Responses。
- **图像理解与图像生成**：Vision 走 `/chat/completions`；Qwen-Image 3.0 / 2.1 等新模型同时提供 OpenAI 兼容通道（仅同步），能力与 DashScope 一致。
- **机器翻译**：Qwen-MT 文本模型走兼容 `/chat/completions`，待译文本放在最后一条 `user` 消息，不支持多轮语义；图像翻译与 Qwen-MT-Uni 只能走 DashScope。
- **向量与文件**：Embeddings、Files、Batch 均有兼容接口，可与 OpenAI 生态的数据处理流水线直接对接。
- **框架接入**：LangChain / LangChain4j 等可复用 OpenAI 兼容通道。
- **第三方客户端与编程工具**：Chatbox、Cline、Cursor、Codex、Qwen Code、OpenClaw 等填入「API Key + Base URL + 模型 ID」即可。Codex 通过 `wire_api` 选择协议：Token Plan / 按量计费用 `responses`，Coding Plan 用 `chat`。Anthropic 协议工具（如 Claude Code）应改用 `/apps/anthropic`，不要填兼容路径。

## 最小示例

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

resp = client.chat.completions.create(
    model="qwen3.8-flash",
    messages=[{"role": "user", "content": "你好"}],
)
print(resp.choices[0].message.content)
```

## 限制与排查

- **401 `invalid_api_key`**：多为地域或计费方案不匹配（如北京 Key 调弗吉尼亚 endpoint、Token Plan Key 配按量域名），并非 Key 失效。套餐 Key 与按量 Key 混用还可能产生无法用 Credits 抵扣的按量费用。
- **404 / `model_not_found`**：核对模型是否在该地域上线、是否在当前套餐支持列表内；工具预置的模型列表可能大于实际可用范围。
- **Base URL 结尾**：一般只填到 `/compatible-mode/v1` 或 `/v1`，不要追加 `/chat/completions`（VS Code 的 `models[].url` 等少数配置例外，需完整路径）。
- **参数不可跨接口套用**：兼容接口之间、兼容与原生之间的字段名与默认值不统一，须以对应子文档为准。
- **上下文管理差异**：Chat Completions 需自行回传历史，Responses 自动托管，切换时注意避免重复或丢失。
- **使用方式约束**：Coding Plan 仅限交互式编程工具，禁止 API 脚本调用；Token Plan 面向工具交互式使用，后端服务应使用按量付费。
- **模型覆盖**：并非所有模型都在兼容接口上可用，上线前以目标模型在目标接口下的实际调用结果验证。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [preparations](../api/preparations.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [token plan guide](../guides/token-plan-guide.md)
- [coding plan guide](../guides/coding-plan-guide.md)
- [file management api](../api/file-management-api.md)
- [decision model](../api/decision-model.md)
- [qwen mt translation models](../api/qwen-mt-translation-models.md)
- [image generation](../api/image-generation.md)


