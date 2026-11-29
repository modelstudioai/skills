# OpenAI 兼容接口

OpenAI 兼容接口是百炼平台提供的一组标准化 REST API，严格遵循 OpenAI 的协议规范（如 `/v1/chat/completions`、`/v1/embeddings`、`/v1/responses` 等路径与请求/响应结构），使开发者能复用现有 OpenAI 生态工具链（SDK、LangChain、LlamaIndex、VS Code 插件等），无需修改业务逻辑代码，仅需替换 `base_url` 和 `api_key` 即可快速接入百炼的 Qwen 及第三方模型。

## 在百炼平台的不同场景中，这个概念如何使用

- **模型调用**：作为最主流的文本与多模态交互方式，支持 `qwen4-max`、`qwen3-vl-plus`、`text-embedding-v4` 等全系列模型；适用于简单问答、多轮对话、图像理解、向量检索等通用场景。
- **开发工具集成**：VS Code、Cursor、ZCode、WorkBuddy、Hermes Agent 等客户端均通过配置 `base_url` + `api_key` + `model` 三要素即可直连，无需额外适配层。
- **CLI 快速验证**：`bl text chat` 命令底层即调用 OpenAI 兼容 Chat 接口，支持 `--stream`、`--model`、`--tool` 等参数，适合调试与脚本化调用。
- **Agent 与基础设施构建**：Responses 接口内置联网搜索、代码解释器、知识库检索等工具链，配合 `previous_response_id` 实现上下文继承；Conversations 接口提供跨会话持久化能力，支撑无状态 Agent 应用。
- **批量与异步任务**：支持两种 Batch 模式——单请求内多消息并发（同步 Batch Chat）、JSONL 文件驱动异步批处理（`/batch` endpoint），均复用 OpenAI 兼容协议语义。

> ⚠️ 注意：并非所有百炼模型都支持 OpenAI 兼容接口。例如 `Qwen-Audio` 仅支持 DashScope 原生协议；`qwen-deep-research` 暂不支持 OpenAI 接口，必须使用 DashScope Python SDK；`qwen3-coder-flash` 等专用模型需确认控制台开通状态。

## 关键参数和配置

| 参数 | 说明 | 必填 | 示例值 | 备注 |
|------|------|------|--------|------|
| `base_url` | 服务端点地址，**必须匹配 API Key 所属地域与 Workspace** | ✅ | `https://ws-abc123.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 新域名（含 `{WorkspaceId}`）为推荐配置，旧域名已不推荐；Token Plan 用户使用 `token-plan.cn-beijing.maas.aliyuncs.com` |
| `api_key` | 百炼专属 API Key（非 DashScope 公共 Key） | ✅ | `sk-xxx` | 需从对应计费方案控制台获取（Token Plan / 按量计费 / Coding Plan），不可混用 |
| `model` | 模型 ID，区分大小写，需严格匹配支持列表 | ✅ | `qwen3.8-max`, `qwen3-vl-plus`, `text-embedding-v4` | 第三方模型（如 `deepseek-v4.1-flash`）需在控制台单独开通且仅限华北2（北京） |
| `messages` | 对话消息数组，格式为 `[{"role": "user", "content": "..."}]` | ✅（Chat/Responses） | `[{ "role": "user", "content": [{"type":"text","text":"描述这张图"},{"type":"image_url","image_url":{"url":"data:image/png;base64,..."}}]}]` | 多模态输入需按 OpenAI Vision 规范组织；`system` 消息对部分模型（如 QwQ）无效 |
| `stream` | 是否启用流式响应 | ❌ | `true` | 客户端需逐 chunk 解析 `data: {...}` 行；流式下 `choices[0].message.content` 为增量片段 |
| `max_tokens` | 最大输出 token 数 | ❌ | `1024` | 默认值因模型而异（如 `qwen3.5-ocr` 默认 32768）；注意 `qwen4-max` 在 Responses 中限制“输出+思考”总长度 |
| `temperature` / `top_p` | 控制生成随机性 | ❌ | `0.7`, `0.9` | **建议只设置其一**；确定性任务（如 OCR、意图识别）推荐设为 `0.01` 或更低 |
| `reasoning.effort` | Responses 特有，控制推理强度 | ❌ | `medium`, `high` | 影响 `output_tokens_details.reasoning_tokens` 计费，仅 Responses 接口有效 |
| `detail`（图像） | 图像处理精度 | ❌ | `"high"`, `"low"`, `"auto"` | 可置于 `image_url.detail` 内或同级；显式传 `max_pixels` 时优先于 `detail` |

## 面向开发者，简洁实用

- ✅ **快速迁移**：将 OpenAI SDK 初始化代码中的 `base_url="https://api.openai.com/v1"` 替换为百炼专属域名，其余代码（包括 `client.chat.completions.create(...)` 调用）保持不变。
- ✅ **统一调试**：使用 `curl` 直调示例：
  ```bash
  curl -X POST "https://ws-xxx.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions" \
    -H "Authorization: Bearer sk-xxx" \
    -H "Content-Type: application/json" \
    -d '{
          "model": "qwen3.8-max",
          "messages": [{"role": "user", "content": "你好"}],
          "stream": false
        }'
  ```
- ✅ **错误排查重点**：
  - `404 Not Found`：检查 `base_url` 是否误加了 `/chat/completions`（应只到 `/v1`）；
  - `401 Unauthorized`：确认 `api_key` 来源与 `base_url` 地域一致（如华北2 Key 不可用于新加坡域名）；
  - `400 Bad Request`：检查 `model` 是否拼写正确、是否在当前 Workspace 开通、是否属于 OpenAI 兼容模型列表；
  - 流式响应解析失败：确保按 SSE 格式逐行读取 `data: {...}`，忽略空行与 `event:` 行。

> 💡 提示：始终优先查阅 [官方模型支持列表](https://help.aliyun.com/zh/model-studio/user-guide/supported-models) 与控制台实际开通状态，而非仅依赖文档枚举。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [capabilities](../guides/capabilities.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [more models](../api/more-models.md)


