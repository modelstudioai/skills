# get started with models model list audio understanding

百炼平台提供基于 Qwen-Audio 系列的音频理解能力，支持语音识别、分角色转写及通用音频内容分析。开发者可通过模型列表快速定位可用模型，并查阅其上下文限制、计费标准及 API 调用方式。

## 支持的模型与功能

目前音频理解类别下主要包含 **qwen-audio-3.1-understanding** 模型。该模型集语音识别、分角色转写和通用音频理解于一体，具体能力如下：

*   **多人录音处理**：支持对多人对话录音进行分角色转写。
*   **多模态输入**：接受文本和音频作为输入模态。
*   **内容理解范围**：涵盖语音内容、环境声以及音乐内容的理解与分析。
*   **输出模态**：仅支持文本输出。

详细的功能定义和能力边界请参见 [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md)。

## 关键参数与限制

### 上下文长度
在华北2（北京）和新加坡区域，`qwen-audio-3.1-understanding` 模型的上下文配置保持一致：

| 参数 | 值 |
| :--- | :--- |
| 最大输入长度 | 64K |
| 最大输出长度 | 64K |
| 上下文总长度 | 64K |

> **注意**：不同地域的模型实例可能在服务可用性上存在差异，建议根据业务部署区域选择对应的 Endpoint。

### 限流策略
模型的调用频率受到严格限制，具体的 QPS 和 TPM 限额需参考平台统一的限流文档。请在集成前确认您的账户等级是否满足预期并发需求，相关规则详见 [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md) 中引用的限流章节。

## 使用方式

开发者可以通过 HTTP API 调用音频理解服务。具体的请求格式、鉴权方式及响应结构，请参考官方提供的 API 参考文档。

*   **API 类型**：HTTP API
*   **推理供应商**：阿里云百炼

完整的接口定义和示例代码位于 [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md) 链接指向的 HTTP API 参考页面。

## 计费说明

音频理解模型的计费通常基于输入 Token 数量（包括音频转换后的 Token）和输出 Token 数量。由于音频数据转换为 Token 的规则较为复杂，建议在正式接入前查阅最新的[模型调用计费](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md)页面以获取准确单价。

## 来源文档

- [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-understanding)
- [音频理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-understanding)


