# get started with models model list audio understanding

百炼平台的音频理解模型支持对语音、环境声和音乐等多种音频内容进行智能分析与理解。当前提供 Qwen-Audio-3.1-Understanding 模型，集语音识别、分角色转写和通用音频理解于一体，适用于会议记录、音频内容分析等场景。本文介绍该模型的能力、参数限制及调用方式。

## 支持的模型与功能

当前音频理解类目下提供以下模型：

| 模型名称 | 说明 |
|---|---|
| qwen-audio-3.1-understanding | 集语音识别、分角色转写和通用音频理解于一体的音频语言模型 |

根据 [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md) 文档，该模型的核心能力包括：

- **语音识别**：将语音内容转为文本
- **分角色转写**：支持多人录音场景下的说话人区分与转写
- **通用音频理解**：对环境声、音乐等非语音音频进行内容理解

### 输入输出模态

| 方向 | 支持的模态 |
|---|---|
| 输入 | 文本、音频 |
| 输出 | 文本 |

推理服务供应商为阿里云百炼。

## 关键参数

根据 [音频理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-understanding.md) 模型列表，qwen-audio-3.1-understanding 在各部署区域的上下文限制如下：

| 参数 | 华北2（北京） | 新加坡 |
|---|---|---|
| 最大输入长度 | 64K | 64K |
| 最大输出长度 | 64K | 64K |
| 上下文长度 | 64K | 64K |

> **注意**：两个区域当前的上下文限制参数一致，但实际可用性和限流策略可能存在差异，请以各区域最新配置为准。

## 使用方式

qwen-audio-3.1-understanding 通过 HTTP API 调用。详细的接口参数和请求格式请参考 [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md) 中列出的 HTTP API 参考文档。

基本调用流程：

1. 获取百炼平台 API Key
2. 构造包含音频输入和文本指令的请求体
3. 通过 HTTP API 发送请求并获取文本输出

## 限制和注意事项

- **输出模态限制**：模型仅输出文本，不支持生成音频。
- **上下文窗口**：输入 + 输出总长度不超过 64K tokens，处理长音频时需注意截断风险。
- **计费**：模型按调用量计费，具体价格参见百炼平台的模型调用计费页面。
- **限流**：存在并发和 QPS 限制，高并发场景请提前确认配额，详见平台限流说明。
- **部署区域**：当前支持华北2（北京）和新加坡两个区域，选择就近区域可降低网络延迟。

## 来源文档

- [音频理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-understanding)
- [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-understanding)


