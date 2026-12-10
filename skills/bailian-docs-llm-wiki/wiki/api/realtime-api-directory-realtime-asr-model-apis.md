# realtime api directory realtime asr model apis

本页面是百炼实时 API 目录中「实时语音识别（Realtime ASR）」分类的索引页，用于汇总该分类下可调用的模型 API 文档入口。原始文档本身只包含目录链接，不含参数表、请求示例或计费说明，具体接口规格需进入对应子文档查阅。参见 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md)。

## 分类定位

- 所属层级：模型 API 参考 → 实时 API 目录（realtime-api-directory）→ 实时语音识别（realtime-asr-model-apis）。
- 作用：把实时语音识别相关的模型接口按调用形态拆分为多个子文档，便于按场景选择入口。
- 内容形态：纯目录页（三个链接），无正文说明。来源：[实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md)。

## 目录下的文档入口

| 入口名称 | 原文相对路径 | 说明 |
| --- | --- | --- |
| Qwen-Audio-ASR-Streaming | `realtime-asr-model-apis/qwen-audio-asr-streaming-api.md` | 名称含 Streaming，对应流式识别形态的接口文档 |
| Qwen-Audio-ASR-Message | `realtime-asr-model-apis/qwen-asr-message-api.md` | 名称含 Message，对应基于消息交互的接口文档 |
| 其他模型 | `realtime-asr-model-apis/realtime-asr-other-models.md` | 上述两类之外的实时 ASR 模型入口汇总 |

> **注意**：上表「说明」一列仅依据入口命名推断，原始目录页未给出任何功能描述。各入口的实际协议（WebSocket / HTTP、是否双向流式）、支持的模型 ID、音频格式与采样率要求，必须以子文档正文为准，不要以入口名称作为接口契约的依据。

## 使用方式

由于目录页不承载接口细节，建议按以下顺序接入：

1. **确定入口**：根据业务是持续推流还是按消息提交，在 Streaming 与 Message 两个入口中选择一个；若两者都不匹配，再查「其他模型」。入口清单见 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md)。
2. **在子文档中确认以下要素**（原文未提供，需逐项核对）：
   - 模型 ID 与版本（是否有 `-latest` / 快照版本）；
   - 接入地址与协议、鉴权方式（API Key 传递位置）；
   - 音频输入要求：编码格式、采样率、声道数、分片大小与发送节奏；
   - 会话/连接生命周期：建立、心跳、结束与超时行为；
   - 返回结构：中间结果（partial）与最终结果（final）的区分字段、时间戳与标点能力；
   - 错误码与重试策略。
3. **联调验证**：先用短音频跑通一次完整会话，再压测长连接与并发场景。

## 关键参数

原始目录页未列出任何参数。实时 ASR 场景中通常需要在子文档里重点确认的参数维度包括：模型标识、音频格式与采样率、语言/语种提示、是否返回中间结果、是否启用标点与逆文本规整（ITN）、静音断句（VAD）阈值、单次会话最长时长。上述均为待核对项，不代表原文已声明支持。

## 限制与注意事项

- 目录页信息量极低，不能作为参数或能力清单引用；所有结论需回溯到子文档。
- 入口名称（如 `Qwen-Audio-ASR-Streaming`）是文档标题，未必等于 API 请求中填写的 `model` 值，注意区分。
- 「其他模型」是兜底入口，可能包含命名规则不同的模型，其参数与前述两类不一定兼容，切换入口时需重新核对请求结构。
- 文档目录可能随模型上下线调整，接入前建议确认子文档链接仍然有效。

> **注意**：本页仅基于一篇目录型原始文档整理，不存在多文档交叉校验，因此无法判断子文档之间是否存在参数冲突或版本过时问题。若子文档中出现与本目录不一致的模型命名或入口数量，以子文档与线上实际可用模型为准。

## 来源文档

- [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-asr-model-apis)


