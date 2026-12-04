# audio api directory

本页整理百炼平台「音视频（非实时）」类 API 的目录结构与使用入口，覆盖语音识别、语音合成、音频打标、音频生成与音视频翻译五大能力。原始目录见 [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md)，其中每个条目对应一份独立的接口参考文档。本页用于快速定位能力与文档，具体请求参数、响应结构以各子文档为准。

## 能力与文档索引

| 能力 | 说明 | 参考文档 |
| --- | --- | --- |
| 概述 | 音视频非实时接口的整体说明与公共约定 | [概述](../../raw/model-api-reference/audio-api-directory/audio-api-references.md) |
| 语音识别 | 将音频/视频中的语音转为文本（ASR） | [语音识别](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference.md) |
| 语音合成 | 将文本转为语音音频（TTS） | [语音合成](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference.md) |
| 音频打标 | 对音频内容做理解与描述/标注（Qwen-Audio ASR-Captioner，HTTP 接口） | [音频打标](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md) |
| 音频生成 | 生成音频内容 | [音频生成](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md) |
| 音视频翻译 | 音视频内容的跨语言翻译（Qwen3-LiveTranslate-Flash） | [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md) |

上述条目与 [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) 中的目录顺序一致，未在该目录中列出的音频能力（如实时流式接口）不属于本页范围。

## 关键参数：查阅指引

目录页本身不定义参数，各能力的参数集合差异较大。接入前建议在对应子文档中确认以下几类信息：

- **模型标识**：`model` 取值及其版本后缀（如 `qwen-audio-asr-captioner`、`qwen3-livetranslate-flash` 等具体可用版本）。
- **输入形式**：音频/视频以公网 URL、OSS 路径还是 Base64 传入；是否支持多文件批量。
- **音频约束**：支持的容器与编码格式、采样率、声道数、单文件大小与时长上限。
- **输出控制**：语音合成的音色、语速、音量、输出音频格式；识别/翻译的目标语言、时间戳与分句选项。
- **调用模式**：同步返回还是「提交任务 + 轮询/回调获取结果」的异步模式。
- **配额与计费**：QPS/并发限制、计费单位（音频时长或 token）。

> **注意**：不要跨能力复用参数名。语音识别、语音合成、音频打标分属不同模型系列，请求体结构（`input` / `parameters` 的字段命名与嵌套层级）并不通用，需以各自子文档为准。

## 使用方式

1. 在百炼控制台开通对应模型服务并获取 API Key，通过环境变量注入，避免硬编码。
2. 按能力选择接入方式：目录中的音频打标明确为 HTTP API；其余能力是否同时提供 DashScope SDK 封装，请在子文档中确认。
3. 非实时场景的典型流程：准备可访问的音视频文件 → 调用接口（或提交任务）→ 获取文本/音频结果 → 落库或后处理。
4. 长音频建议先做切分与格式归一化，再结合异步任务接口处理，降低单次请求超时风险。
5. 生产环境需实现重试与退避、任务状态持久化，以及对失败原因（文件不可访问、格式不支持、超长）的分类处理。

## 限制与注意事项

- **非实时定位**：本目录下的接口面向文件级/离线处理，不适用于要求首包延迟的实时对话或直播字幕场景。
- **文件可达性**：以 URL 方式传入时，需保证服务端可下载，注意鉴权链接的有效期。
- **能力边界**：音频打标偏重内容理解与描述，不等同于逐字转写；需要精确文本时使用语音识别接口。
- **文档时效**：模型版本与限流数值变动较快，目录页仅反映能力划分。

> **注意**：[音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) 是纯索引页，不含参数、限流与计费细节；若子文档与本概述描述不一致，一律以子文档的最新内容为准。

## 来源文档

- [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md)


