# get started with models model list audio understanding

百炼平台的音频理解模型支持对语音、环境声和音乐等多种音频内容进行智能分析。当前可用的音频理解模型为 Qwen-Audio-3.1-Understanding，具备语音识别、分角色转写和通用音频理解能力，输入支持文本与音频混合，输出为文本。本文汇总该模型的规格参数、调用方式及使用限制，帮助开发者快速接入。

## 支持的模型

根据 [音频理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-understanding.md) 模型列表，当前平台提供以下音频理解模型：

| 模型名称 | 核心能力 |
|---|---|
| `qwen-audio-3.1-understanding` | 语音识别、多人录音分角色转写、环境声与音乐内容理解 |

该模型的推理服务由阿里云百炼提供。详细能力说明参见 [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md)。

## 关键参数

### 输入输出模态

| 方向 | 支持的模态 |
|---|---|
| 输入 | 文本、音频 |
| 输出 | 文本 |

### 上下文长度限制

各部署区域的上下文规格一致：

| 区域 | 最大输入长度 | 最大输出长度 | 上下文总长度 |
|---|---|---|---|
| 华北2（北京） | 64K tokens | 64K tokens | 64K tokens |
| 新加坡 | 64K tokens | 64K tokens | 64K tokens |

> **注意**：最大输入 + 最大输出均标称 64K，但上下文总长度也为 64K，实际使用时输入与输出共享该窗口，不可同时占满。具体分配策略请以 API 返回为准。

## 使用方式

通过 HTTP API 调用该模型。接口详情参见 [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md) 中的调用方式章节，对应文档路径为 `model-api-reference/audio-api-directory/qwen-audio-understanding-http-api`。

典型调用流程：

1. 准备音频文件（或音频 URL）及可选的文本 prompt。
2. 构造请求体，指定 `model` 为 `qwen-audio-3.1-understanding`，将音频与文本作为多模态消息传入。
3. 发送 HTTP 请求至百炼 API endpoint，获取文本形式的理解结果。

## 限制和注意事项

- **限流**：模型存在并发和 QPS 限制，具体配额参见平台限流文档（`rate-limit#qwen-audio-understanding-rate-limit`）。
- **计费**：按 token 用量计费，价格详见模型调用计费页面（`model-pricing#qwen-audio-understanding-pricing`）。
- **区域选择**：华北2（北京）和新加坡两个区域均可使用，规格相同，请根据业务延迟需求选择就近区域。
- **音频格式**：原始文档未明确列出支持的音频编码格式和文件大小上限，建议参考 HTTP API 参考文档获取完整约束。

## 来源文档

- [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-understanding)
- [音频理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-understanding)


