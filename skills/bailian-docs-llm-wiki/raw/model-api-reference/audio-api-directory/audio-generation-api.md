---
source_url: https://help.aliyun.com/zh/model-studio/audio-generation-api
---

# 音频生成 API参考

通过 HTTPS API 提交提示词，可同时提供参考音频和参考视频。默认返回音频，也可同时返回配音后的视频。

<a id="接入前准备"></a>

## 接入前准备

> **说明**
>
> 将 `{WorkspaceId}` 替换为[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并将环境变量 `DASHSCOPE_API_KEY` 设为该地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。各模型支持地域请参见[音频生成](../../model-user-guide/model-experience/speech-and-audio/audio-generation.md#%E6%94%AF%E6%8C%81%E7%9A%84%E6%A8%A1%E5%9E%8B)。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

POST`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer`

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

POST`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer`

<a id="请求头"></a>

### 请求头

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| Authorization | 是 | `Bearer <API Key>` |
| Content-Type | 是 | `application/json` |

<a id="调用示例"></a>

## 调用示例

以下示例使用北京地域。

<a id="code-block"></a>

```bash
curl --request POST \
  "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer" \
  --max-time 300 \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
    "model": "qwen-audio-3.1-tts-next",
    "input": {
      "text_prompt": "一位女性清晰地说：“你好，欢迎使用。”",
      "format": "wav",
      "sample_rate": 48000,
      "channels": 2
    }
  }'
```

响应示例（ID 和下载地址已替换为示意值）：

<a id="code-block-2"></a>

```json
{
  "request_id": "example-request-id",
  "output": {
    "audio": {
      "data": "",
      "id": "audio_example-request-id",
      "expires_at": 1798190542,
      "url": "https://example.com/generated.wav",
      "duration": 1.997
    },
    "finish_reason": "stop"
  },
  "usage": {
    "input_tokens": 148,
    "output_tokens": 86,
    "total_tokens": 234,
    "duration": 2
  }
}
```

使用实际响应中的 `output.audio.url` 下载文件，URL 有效期为 24 小时。不要使用上述示意地址下载。

<a id="请求参数"></a>

## 请求参数

`model` 位于请求体顶层，其余生成参数位于 `input` 对象内。

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| model | string | 是 | — | 模型 ID，见[支持的模型](../../model-user-guide/model-experience/speech-and-audio/audio-generation.md#%E6%94%AF%E6%8C%81%E7%9A%84%E6%A8%A1%E5%9E%8B)。 |
| input | object | 是 | — | 音频生成输入。 |
| input.text\_prompt | string | 是 | — | 音频描述或待合成文本。参考音频按顺序使用 `@voice1`、`@voice2`、`@voice3` 引用。提示词长度上限请参见[使用限制](../../model-user-guide/model-experience/speech-and-audio/audio-generation.md#audio-generation-limits)。 |
| input.references | array | 否 | — | 参考素材列表，每项只填一个字段。可同时提供最多 3 条音频和 1 个视频。每条音频最长 30 秒，不超过 10 MB。只有音频按出现顺序从 `@voice1` 开始编号。 |
| input.references\[\].audio | string | 否 | — | 参考音频的公网 HTTPS URL 或 Base64 data URI。每条音频只填 `audio`、`audio_url`、`audio_data` 中的一个。 |
| input.references\[\].audio\_url | string | 否 | — | 参考音频的公网 URL。 |
| input.references\[\].audio\_data | string | 否 | — | 参考音频的 Base64 data URI：`data:audio/wav;base64,...`。 |
| input.references\[\].video | string | 否 | — | 参考视频的公网 HTTPS URL 或 Base64 data URI，例如`data:video/mp4;base64,...`。详情请参见[参考视频规格](../../model-user-guide/model-experience/speech-and-audio/audio-generation.md#reference-video-specs)。 |
| input.additional\_outputs | array | 否 | `[]` | 提供参考视频时，设为 `["video"]` 可同时返回配音后的 MP4 视频。默认只返回音频。 |
| input.format | string | 否 | wav | 音频输出格式：`wav`、`mp3`、`pcm`。不支持 Opus 输出。 |
| input.sample\_rate | integer | 否 | 48000 | 输出采样率，单位 Hz：8000、16000、24000、44100、48000。 |
| input.channels | integer | 否 | 2 | 声道数：1（单声道）、2（双声道）。 |
| input.volume | integer | 否 | 50 | 音量，取值范围 \[0, 100\]。 |
| input.enable\_cbr | boolean | 否 | false | 仅 MP3 生效。true 为恒定码率（CBR），false 为可变码率（VBR）。 |
| input.bit\_rate | integer | 否 | 128 | 仅 MP3 CBR 生效，单位 kbps。实际输出受采样率及 MP3 编码档位约束，见下表。 |
| input.quality | integer | 否 | 5 | 仅 MP3 VBR 生效。取值范围 \[0, 9\]，0 为最高质量。 |
| input.rate | float | 否 | 1.0 | 语速，取值范围 \[0.5, 2.0\]。 |
| input.seed | integer | 否 | 42 | 请求级别随机种子。 |
| input.enable\_aigc\_tag | boolean | 否 | false | 是否在生成音频中添加 AIGC 标识水印。 |

参考音频支持 WAV、MP3 和 OGG Opus，不支持裸 PCM。参考音频格式与输出格式是两套限制：可以输入 OGG Opus，但不能输出 Opus。

参考音频须通过 URL 或 Base64 提交，不支持使用系统音色或声音复刻音色 ID。

<a id="mp3-cbr-码率"></a>

### MP3 CBR 码率

| 采样率（Hz） | 输出码率下限（kbps） | 输出码率上限（kbps） |
| --- | --- | --- |
| 8000 | 8 | 64 |
| 16000、24000 | 8 | 160 |
| 44100、48000 | 32 | 320 |

码率由采样率和 MP3 编码档位共同决定。表中为输出码率范围，不表示支持区间内的任意整数；超出范围的指定值会被限制在对应范围内。

<a id="提交参考音频"></a>

## 提交参考音频

以下 Python 示例使用两条参考音频生成双人对话。先安装 `requests`，准备分别包含两位说话人声音、符合模型限制的 `reference1.wav` 和 `reference2.wav`，并配置前述环境变量。

`references` 按列表顺序分配槽位：第一项 `reference1.wav` 对应 `@voice1`，第二项 `reference2.wav` 对应 `@voice2`。示例将两条音频分别编码为 Base64，并在提示词中引用对应说话人。

<a id="code-block-3"></a>

```python
import base64
import os
from pathlib import Path

import requests

reference1 = base64.b64encode(Path("reference1.wav").read_bytes()).decode("ascii")
reference2 = base64.b64encode(Path("reference2.wav").read_bytes()).decode("ascii")
endpoint = (
    "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com"
    "/api/v1/services/audio/tts/SpeechSynthesizer"
)
response = requests.post(
    endpoint,
    headers={
        "Authorization": f"Bearer {os.environ['DASHSCOPE_API_KEY']}",
        "Content-Type": "application/json",
    },
    json={
        "model": "qwen-audio-3.1-tts-next",
        "input": {
            "text_prompt": "@voice1 说：“今天阳光很好，一起去散步吧。”@voice2 回答：“好啊，我们去公园。”",
            "references": [
                {"audio": f"data:audio/wav;base64,{reference1}"},
                {"audio": f"data:audio/wav;base64,{reference2}"}
            ],
            "format": "wav",
        },
    },
    timeout=300,
)
response.raise_for_status()
result = response.json()
audio_response = requests.get(result["output"]["audio"]["url"], timeout=60)
audio_response.raise_for_status()
Path("output.wav").write_bytes(audio_response.content)
```

使用公网 HTTPS URL 时，将对应的列表元素替换为 `{"audio": "https://example.com/reference.wav"}`。也可用 `audio_url` 传 URL，或用 `audio_data` 传 Base64 data URI。

<a id="提交参考视频"></a>

<a id="reference-video"></a>

## 提交参考视频

以下示例为视频添加旁白，并通过 `additional_outputs` 同时获取音频和配音后的视频。

<a id="code-block-4"></a>

```bash
curl --request POST \
  "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer" \
  --max-time 300 \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
    "model": "qwen-audio-3.1-tts-next",
    "input": {
      "text_prompt": "配合画面，加入微风吹过草地的沙沙声。女声轻快地旁白：“看，女孩身后还有两头小毛驴。”",
      "additional_outputs": ["video"],
      "references": [
        {
          "video": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260331/vpefhu/wan-t2v-no-audio-video.mp4"
        }
      ]
    }
  }'
```

响应示例（ID 和下载地址已替换为示意值）：

<a id="code-block-5"></a>

```json
{
  "request_id": "example-request-id",
  "output": {
    "audio": {
      "data": "",
      "id": "audio_example-request-id",
      "expires_at": 1798190590,
      "url": "https://example.com/generated.wav",
      "duration": 5.364
    },
    "video": {
      "url": "https://example.com/generated.mp4",
      "id": "video_example-request-id",
      "expires_at": 1798190590,
      "duration": 5.367
    },
    "finish_reason": "stop"
  },
  "usage": {
    "input_tokens": 336,
    "output_tokens": 231,
    "total_tokens": 567,
    "duration": 5
  }
}
```

通过响应中的 `output.audio.url` 下载音频，通过 `output.video.url` 下载配音后的视频。

<a id="响应参数"></a>

## 响应参数

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| request\_id | string | 请求 ID，用于问题排查。 |
| output.audio.data | string | 此调用方式下为空字符串；通过 output.audio.url 下载完整音频。 |
| output.audio.id | string | 生成音频的 ID。 |
| output.audio.expires\_at | integer | 下载 URL 的过期时间戳。 |
| output.audio.url | string | 完整音频文件的下载 URL，有效期 24 小时。 |
| output.audio.duration | float | 生成音频的时长，单位秒。 |
| output.video | object | 仅在提供参考视频并将 `input.additional_outputs` 设为 `["video"]` 时返回。 |
| output.video.url | string | 合成视频的下载 URL，有效期 24 小时。生成的音频会替换原视频的音轨。 |
| output.video.id | string | 合成视频 ID。 |
| output.video.expires\_at | integer | 下载 URL 过期的 Unix 时间戳，单位为秒。 |
| output.video.duration | float | 合成视频的时长，单位为秒。 |
| output.finish\_reason | string | 正常结束时为 "stop"。 |
| usage.input\_tokens | integer | 输入 Token 数。 |
| usage.output\_tokens | integer | 输出 Token 数。 |
| usage.total\_tokens | integer | 输入和输出 Token 总数。 |
| usage.duration | integer | 本次生成音频的时长，按秒四舍五入。此字段不用于计算 Token 费用。 |

单价请参见[模型调用计费](../../model-user-guide/test-1/model-pricing.md#qwen-audio-tts-next-pricing)。

<a id="错误处理"></a>

## 错误处理

错误响应示例：

<a id="code-block-6"></a>

```json
{
  "request_id": "example-request-id",
  "code": "InvalidParameter",
  "message": "text_prompt exceeds the maximum length of 10000 characters."
}
```

| HTTP 状态码 | code | 处理方式 |
| --- | --- | --- |
| 400 | InvalidParameter | 检查提示词长度、参考素材规格和音频引用编号，每个素材对象只填写一个来源字段。 |
| 400 | CLIENT\_ERROR | 检查提示词长度、参考素材的数量和时长，以及音频引用编号。每项只指定一个来源，不支持 `voice` 字段。 |
| 404 | InvalidParameter | 若 message 为 "Model not exist."，核对模型 ID、地域及当前账号可用范围。 |
| 401 | InvalidApiKey | 核对 API Key 是否有效。 |
| 403 | AccessDenied | 检查模型调用权限。 |
| 429 | Throttling.RateQuota | 降低请求频率。 |
| 400 | DataInspectionFailed | 检查文本、参考音频和参考视频是否符合内容安全要求。 |
| 500 | InternalError | 保留 request\_id，稍后重试或联系技术支持。 |
