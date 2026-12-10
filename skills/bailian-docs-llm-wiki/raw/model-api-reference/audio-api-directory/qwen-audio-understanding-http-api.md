---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-understanding-http-api
---

# Qwen-Audio-Understanding HTTP API

Qwen-Audio-Understanding HTTP API 参考，介绍音频与提示词输入、请求参数、响应字段及 SSE 流式输出。

<a id="调用模型"></a>

## 调用模型

> **说明**
>
> 将 `{WorkspaceId}` 替换为[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并将环境变量 `DASHSCOPE_API_KEY` 设为该地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。 各模型支持地域请参见[音频理解](../../model-user-guide/model-experience/speech-and-audio/audio-understanding.md#%E6%94%AF%E6%8C%81%E7%9A%84%E6%A8%A1%E5%9E%8B)。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

POST`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

POST`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`

<a id="请求头"></a>

### 请求头

`Authorization`string必填

使用 `Bearer <API Key>` 格式，填写调用地域和业务空间对应的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。

`Content-Type`string必填

固定为 `application/json`。

`X-DashScope-SSE`string可选

是否使用 SSE 流式输出，默认值为 `disable`。

-   `disable`：一次性返回 JSON 响应。
-   `enable`：通过 SSE 返回 `result` 事件。

<a id="请求体"></a>

### 请求体

`model`string必填

模型名称，如 qwen-audio-3.1-understanding。

`instruction`string可选

人设描述，可不填。

`input`object必填

输入内容。

`messages`array必填

消息列表。

> **说明**
>
> 当前仅支持一条 `user` 消息。

`role`string必填

消息角色，固定为 `user`。

`content`array必填

内容块列表。

> **说明**
>
> 恰好包含一个 `text` 和一个 `input_audio`。

`type`string必填

内容类型。取值：

-   `text`：文字提示词。
-   `input_audio`：音频输入。

`text`string可选

文字提示词，说明需要对音频完成的任务。`type` 为 `text` 时必填。

`input_audio`object可选

音频信息。`type` 为 `input_audio` 时必填。

`data`string必填

音频的公网 HTTP(S) URL，或 `data:audio/...;base64,...` 格式的 Base64 Data URI。

`format`string必填

音频格式，必须与实际输入一致。支持的格式请参见[输入要求](../../model-user-guide/model-experience/speech-and-audio/audio-understanding.md#audio-understanding-input)。

`parameters`object可选

请求配置。

`sample_rate`integer可选

音频采样率，单位为 Hz，默认值为 `16000`。PCM 输入需显式设置实际采样率。

`incremental_output`boolean可选

是否增量输出，默认值为 `false`。

-   `false`：每个事件返回累积全文。
-   `true`：每个事件仅返回本次新增的文本片段，按顺序拼接各事件的 `text` 得到完整回答。

> **说明**
>
> 仅在 SSE 模式下生效。

<a id="返回参数"></a>

### 返回参数

`request_id`string

请求的唯一标识。

`output`object

模型输出。

`choices`array

模型回答列表。

`finish_reason`string

结束原因，回答完成时为 `stop`。

`message`object

模型回答消息。

`role`string

回答角色，固定为 `assistant`。

`content`array

输出内容块列表，本接口返回文本内容块。

`text`string

模型生成的回答文本。

`usage`object

本次请求的 Token 用量。SSE 模式下，各事件携带当前累计用量。

`input_tokens`integer

输入 Token 总量，包括音频和文本。

`input_tokens_details`object

输入 Token 明细。

`audio_tokens`integer

音频输入的 Token 数。

`text_tokens`integer

文本的 Token 数。

`output_tokens`integer

输出文本的 Token 数。

`output_tokens_details`object

输出 Token 明细。

`text_tokens`integer

文本的 Token 数。

`total_tokens`integer

输入与输出 Token 数之和。

<a id="sec-tabs-2"></a>

<a id="非流式调用"></a>

<a id="非流式调用-h4"></a>

#### 非流式调用

<a id="code-block"></a>

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-SSE: disable" \
  -d '{
  "model": "qwen-audio-3.1-understanding",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "type": "text",
            "text": "请准确转写这段音频中的说话内容。"
          },
          {
            "type": "input_audio",
            "input_audio": {
              "data": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/audios/6a4b3c2d1e0f9093.wav",
              "format": "wav"
            }
          }
        ]
      }
    ]
  },
  "parameters": {
    "sample_rate": 16000,
    "incremental_output": false
  }
}'
```

<a id="code-block-2"></a>

```json
{
  "output": {
    "choices": [
      {
        "finish_reason": "stop",
        "message": {
          "role": "assistant",
          "content": [
            {
              "text": "请把七元项目的报告发给罗科，下周我们要上线玄枢系统。"
            }
          ]
        }
      }
    ]
  },
  "usage": {
    "input_tokens": 88,
    "input_tokens_details": {
      "audio_tokens": 78,
      "text_tokens": 10
    },
    "output_tokens": 17,
    "output_tokens_details": {
      "text_tokens": 17
    },
    "total_tokens": 105
  },
  "request_id": "example-request-id"
}
```

<a id="增量流式调用"></a>

<a id="增量流式调用-h4"></a>

#### 增量流式调用

<a id="code-block-3"></a>

```bash
curl -N "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-SSE: enable" \
  -d '{
  "model": "qwen-audio-3.1-understanding",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "type": "text",
            "text": "请准确转写这段音频中的说话内容。"
          },
          {
            "type": "input_audio",
            "input_audio": {
              "data": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/audios/6a4b3c2d1e0f9093.wav",
              "format": "wav"
            }
          }
        ]
      }
    ]
  },
  "parameters": {
    "sample_rate": 16000,
    "incremental_output": true
  }
}'
```

<a id="code-block-4"></a>

```text
event: result
data: {"output":{"choices":[{"message":{"role":"assistant","content":[{"text":"请把七元项目的报告发给罗"}]}}]},"usage":{"input_tokens":88,"input_tokens_details":{"audio_tokens":78,"text_tokens":10},"output_tokens":7,"output_tokens_details":{"text_tokens":7},"total_tokens":95},"request_id":"example-request-id"}

event: result
data: {"output":{"choices":[{"message":{"role":"assistant","content":[{"text":"科，下周我们要上线玄"}]}}]},"usage":{"input_tokens":88,"input_tokens_details":{"audio_tokens":78,"text_tokens":10},"output_tokens":13,"output_tokens_details":{"text_tokens":13},"total_tokens":101},"request_id":"example-request-id"}

event: result
data: {"output":{"choices":[{"finish_reason":"stop","message":{"role":"assistant","content":[{"text":"枢系统。"}]}}]},"usage":{"input_tokens":88,"input_tokens_details":{"audio_tokens":78,"text_tokens":10},"output_tokens":17,"output_tokens_details":{"text_tokens":17},"total_tokens":105},"request_id":"example-request-id"}
```

<a id="错误码"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 输入消息、内容块、音频 URL 或 Data URI 格式不正确，或文件中没有音频流。 |
| 400 | `FILE_DOWNLOAD_FAILED` | 音频下载失败。 |
| 400 | `FILE_TOO_LARGE` | 音频文件超过大小限制。 |
| 400 | `FILE_NORMALIZE_FAILED` | 音频探测、解码或格式转换失败。 |
| 400 | `NO_VALID_AUDIO_ERROR` | 未检测到有效音频。 |
| 400 | `AUDIO_DURATION_TOO_LONG` | 音频超过时长限制。 |
| 400 | `DataInspectionFailed` | 输入或输出内容未通过内容安全审核。 |
| 500 | `ASR_RESPONSE_ERROR` | 音频理解响应处理失败，例如响应解析失败、未收到最终结果或结果为空。 |
