# get started with models model list audio understanding

百炼平台目前主要提供 `qwen-audio-3.1-understanding` 模型用于音频理解任务。该模型集成了语音识别、分角色转写及通用音频内容理解能力，支持处理包含多人对话、环境声及音乐的复杂音频场景。开发者可通过 HTTP API 调用该服务，实现从原始音频到结构化文本信息的转换与分析。

## 核心功能与模型能力

根据 [音频理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-understanding.md) 的列表指引，当前可用的音频理解模型为 `qwen-audio-3.1-understanding`。该模型的具体能力定义如下：

*   **多模态输入**：支持同时接收文本指令和音频文件作为输入。
*   **文本输出**：模型最终输出为文本格式的分析结果或转写内容。
*   **细分场景支持**：
    *   **语音识别与转写**：具备高精度的语音转文字能力。
    *   **分角色转写（Speaker Diarization）**：特别支持多人录音场景下的说话人分离与对应转写。
    *   **通用音频理解**：能够理解非语音类的音频内容，如环境声音特征及音乐元素。

详细的能力矩阵可参考 [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md)。

## 关键参数与限制

在使用前，需重点关注模型的上下文窗口限制及地域可用性。目前该模型在华北2（北京）和新加坡区域均可用，且各区域的参数配置保持一致。

| 参数项 | 数值/说明 |
| :--- | :--- |
| **最大输入长度** | 64K tokens |
| **最大输出长度** | 64K tokens |
| **总上下文长度** | 64K tokens |
| **推理服务供应商** | 阿里云百炼 |

> **注意**：虽然文档中列出了“新加坡”区域，但请确认您的账号权限及网络连通性是否支持该区域调用。若遇到连接问题，建议优先使用华北2（北京）端点。此外，具体的限流策略（QPS/RPM）并未在模型列表中直接给出，需查阅独立的 [限流](../../raw/rate-limit.md) 文档以获取实时配额信息。

## 使用方式

开发者应通过标准的 HTTP API 接口进行集成。具体的请求结构、认证方式及响应解析逻辑，请严格遵循官方提供的 API 参考文档。

*   **API 类型**：HTTP API
*   **参考文档**：[HTTP API 参考](../../raw/model-api-reference/audio-api-directory/qwen-audio-understanding-http-api.md)

建议在开发初期先使用小样本音频测试接口的连通性及返回格式，再逐步接入生产环境的大批量处理流程。

## 来源文档

- [音频理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-understanding)
- [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-understanding)


