# get started with models model list audio understanding

百炼平台的音频理解模型支持语音识别、分角色转写和通用音频内容理解。当前提供 Qwen-Audio-3.1-Understanding 模型，可处理多人录音的分角色转写，以及语音、环境声和音乐的内容分析。本文介绍该模型的能力规格、上下文限制及调用方式。

## 支持的模型

目前音频理解类别下提供以下模型：

| 模型名称 | 说明 |
|---------|------|
| qwen-audio-3.1-understanding | 集语音识别、分角色转写和通用音频理解于一体的音频语言模型 |

详细模型列表参见 [音频理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-understanding.md)。

## 模型能力

根据 [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md) 文档：

- **输入模态**：文本、音频
- **输出模态**：文本
- **核心功能**：
  - 语音识别（ASR）
  - 多人录音分角色转写
  - 通用音频理解（环境声、音乐等）

推理服务供应商为阿里云百炼。

## 关键参数与上下文限制

### 华北2（北京）区域

| 参数 | 值 |
|------|-----|
| 最大输入长度 | 64K tokens |
| 最大输出长度 | 64K tokens |
| 上下文长度 | 64K tokens |

### 新加坡区域

| 参数 | 值 |
|------|-----|
| 最大输入长度 | 64K tokens |
| 最大输出长度 | 64K tokens |
| 上下文长度 | 64K tokens |

两个区域的上下文限制一致，均为 64K。

## 使用方式

通过 HTTP API 调用音频理解模型。具体接口规范请参考 [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md) 中的调用方式章节，其中链接至完整的 HTTP API 参考文档。

## 计费与限流

- **模型价格**：参见模型调用计费文档中 `qwen-audio-understanding-pricing` 部分
- **限流规则**：参见限流文档中 `qwen-audio-understanding-rate-limit` 部分

> **注意**：原始文档中计费和限流的具体数值未直接列出，需跳转至对应页面查看最新信息。开发前请确认当前配额是否满足业务需求。

## 来源文档

- [音频理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-understanding)
- [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-understanding)


