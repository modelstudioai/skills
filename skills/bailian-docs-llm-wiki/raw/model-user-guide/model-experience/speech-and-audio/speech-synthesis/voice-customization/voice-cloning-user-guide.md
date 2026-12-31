---
source_url: https://help.aliyun.com/zh/model-studio/voice-cloning-user-guide
---

# 音色复刻

根据音频样本创建自定义音色，用于语音合成或实时语音对话。

<a id="功能介绍"></a>

## 功能介绍

音色复刻适用于个性化语音助手、品牌专属播报和有声内容定制等场景，无需训练模型。

<a id="vc00_overview_h2"></a>

> **说明**
>
> 如需通过自然语言描述创建音色，无需提供音频样本，请使用[音色设计](voice-design-user-guide.md)。

<a id="准备工作"></a>

<a id="vc00_prereq_h2"></a>

## 准备工作

> **说明**
>
> 本文示例通过 API 进行音色复刻。如需在控制台操作，可前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/experience/voice/sound-cloning)。

-   [获取 API Key](../../../../../model-api-reference/preparations/get-api-key.md)，并将其配置到环境变量 `DASHSCOPE_API_KEY`。
    
-   获取业务空间 ID，将示例中的 `YOUR_WORKSPACE_ID`（SDK 示例中的 `{WorkspaceId}`）替换为真实值。获取方式请参见[地域与接入域名](../../../../get-started-with-models/regions.md)。
    
-   使用 HTTP 方式时，安装 Python HTTP 库 `requests`：
    
    <a id="code-block"></a>
    
    ```bash
    pip install requests
    ```
    
-   使用 Python SDK 方式时，安装 [DashScope SDK](../../../../../model-api-reference/preparations/install-sdk.md)（需 2.0.1 及以上版本）：
    
    <a id="code-block-2"></a>
    
    ```bash
    # 本文档示例基于 DashScope Python SDK 2.0 编写，需 2.0.1 及以上版本
    pip install -U "dashscope>=2.0.1"
    ```
    
-   准备符合[音频要求](#vc02_audio_h2)的音频文件。Qwen-Audio-TTS、Qwen-Audio-Realtime 和 CosyVoice 支持公网 URL 或 Base64 Data URI；MiniMax 仍使用公网 URL。以下示例使用[示例音频](https://dashscope.oss-cn-beijing.aliyuncs.com/samples/audio/cosyvoice/cosyvoice-zeroshot-sample.wav)的 URL，本地音频的编码和传参方式请参见 [HTTP API](../../../../../_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md#h3-create-enrollment)。
    

<a id="开始使用"></a>

<a id="vc03_qs_h2"></a>

<a id="vc05_faq_h2"></a>

## 开始使用

> **说明**
>
> Qwen-Audio-TTS / Qwen-Audio-Realtime / Qwen-Audio-Live / CosyVoice 的复刻音色在创建时绑定到 `target_model`，不能跨模型使用。如需让多个模型使用同一段音频的声音，应为每个模型分别创建音色。
>
> <a id="vc05_q1_h3"></a>

<a id="sec-tabs"></a>

<a id="qwen-audio-tts-cosyvoice"></a>

<a id="qwen-audio-tts-cosyvoice-h4"></a>

#### Qwen-Audio-TTS / CosyVoice

<a id="qat_vc_h3"></a>

<a id="vc03_cosy_h3"></a>

<a id="qwen-tts4-cloning"></a>

**选择音色和韵律 (qwen-audio-4-tts)**

创建两个复刻音色时，将 `target_model` 设为 qwen-audio-4-tts。要使用 A 的音色和 B 的韵律，建议将 `voice` 和 `speaker_timbre` 都设为 A 的 ID，将 `speaker_prosody` 设为 B 的 ID，并将 `speech_mode` 设为 `similarity`。即使指定了两个参考音色，`voice` 仍为必填参数。

Qwen-Audio-TTS 和 CosyVoice 使用相同的音色创建和基础合成流程。以下以 qwen-audio-3.1-tts-plus 为例。

1.  **创建音色**：传入参考音频 URL（HTTP 方式还支持 Base64 Data URI，SDK 方式使用公网 URL），`target_model` 指定目标模型，`prefix` 为音色名称前缀。
2.  **合成语音**：将返回的音色 ID 传入 `voice`，使用同一个目标模型合成语音并保存音频。

<a id="sec-tabs-2"></a>

<a id="python-sdk"></a>

<a id="python-sdk-h4"></a>

#### Python SDK

<a id="code-block-3"></a>

```python
import os

import dashscope

# 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
client = dashscope.Client(
    # 若没有将API Key配置到环境变量中，请将下行替换为自己的API Key：api_key="sk-xxx"
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

target_model = "qwen-audio-3.1-tts-plus"

# 创建音色。
voice = client.audio.voices.create(
    target_model=target_model,
    prefix="myvoice",
    url="https://dashscope.oss-cn-beijing.aliyuncs.com/samples/audio/cosyvoice/cosyvoice-zeroshot-sample.wav",
)
voice_id = voice.voice_id
print(f"voice_id: {voice_id}")

# 使用绑定模型和返回的音色 ID 合成语音。
audio = client.audio.tts.synthesize(
    "今天天气晴朗，适合外出散步。祝你度过愉快的一天。",
    model=target_model,
    voice=voice_id,
    format="wav",
    sample_rate=24000,
)
with open("output.wav", "wb") as f:
    f.write(audio)
```

<a id="http"></a>

<a id="http-h4"></a>

#### HTTP

<a id="code-block-4"></a>

```python
import os
import time
import requests

workspace_id = "YOUR_WORKSPACE_ID"
target_model = "qwen-audio-3.1-tts-plus"
base_url = f"https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1"
headers = {"Authorization": f"Bearer {os.environ['DASHSCOPE_API_KEY']}"}

response = requests.post(
    f"{base_url}/services/audio/tts/customization",
    headers=headers,
    json={
        "model": "voice-enrollment",
        "input": {
            "action": "create_voice",
            "target_model": target_model,
            "prefix": "myvoice",
            "audio": "https://dashscope.oss-cn-beijing.aliyuncs.com/samples/audio/cosyvoice/cosyvoice-zeroshot-sample.wav",
        },
    },
    timeout=60,
)
response.raise_for_status()
voice_id = response.json()["output"]["voice_id"]
print(f"voice_id: {voice_id}")

for _ in range(30):
    response = requests.post(
        f"{base_url}/services/audio/tts/customization",
        headers=headers,
        json={
            "model": "voice-enrollment",
            "input": {"action": "query_voice", "voice_id": voice_id},
        },
        timeout=60,
    )
    response.raise_for_status()
    status = response.json()["output"]["status"]
    if status == "OK":
        break
    if status != "DEPLOYING":
        raise RuntimeError(f"Voice status: {status}")
    time.sleep(1)
else:
    raise TimeoutError("Voice is not ready")

response = requests.post(
    f"{base_url}/services/audio/tts/SpeechSynthesizer",
    headers=headers,
    json={
        "model": target_model,
        "input": {
            "text": "今天天气晴朗，适合外出散步。祝你度过愉快的一天。",
            "voice": voice_id,
            "format": "wav",
            "sample_rate": 24000,
        },
    },
    timeout=60,
)
response.raise_for_status()
audio_url = response.json()["output"]["audio"]["url"]
audio_response = requests.get(audio_url, timeout=60)
audio_response.raise_for_status()
with open("output.wav", "wb") as f:
    f.write(audio_response.content)
```

运行后，合成音频保存为 `output.wav`。保存打印的音色 ID，后续可继续使用。

<a id="qwen-audio-realtime"></a>

<a id="qwen-audio-realtime-h4"></a>

#### Qwen-Audio-Realtime

<a id="qar_vc_h3"></a>

Qwen-Audio-Realtime 的复刻音色用于自定义实时语音对话的回复声音。以下以 qwen-audio-3.1-realtime-plus 为例创建音色。

<a id="sec-tabs-3"></a>

<a id="python-sdk-2"></a>

<a id="python-sdk-2-h4"></a>

#### Python SDK

<a id="code-block-5"></a>

```python
import os

import dashscope

# 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
client = dashscope.Client(
    # 若没有将API Key配置到环境变量中，请将下行替换为自己的API Key：api_key="sk-xxx"
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

target_model = "qwen-audio-3.1-realtime-plus"

# 创建音色。
voice = client.audio.voices.create(
    target_model=target_model,
    prefix="myvoice",
    url="https://dashscope.oss-cn-beijing.aliyuncs.com/samples/audio/cosyvoice/cosyvoice-zeroshot-sample.wav",
)
print(f"voice_id: {voice.voice_id}")
```

<a id="http-2"></a>

<a id="http-2-h4"></a>

#### HTTP

<a id="code-block-6"></a>

```python
import os
import time
import requests

workspace_id = "YOUR_WORKSPACE_ID"
target_model = "qwen-audio-3.1-realtime-plus"
base_url = f"https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1"
headers = {"Authorization": f"Bearer {os.environ['DASHSCOPE_API_KEY']}"}

response = requests.post(
    f"{base_url}/services/audio/tts/customization",
    headers=headers,
    json={
        "model": "voice-enrollment",
        "input": {
            "action": "create_voice",
            "target_model": target_model,
            "prefix": "myvoice",
            "audio": "https://dashscope.oss-cn-beijing.aliyuncs.com/samples/audio/cosyvoice/cosyvoice-zeroshot-sample.wav",
        },
    },
    timeout=60,
)
response.raise_for_status()
voice_id = response.json()["output"]["voice_id"]
print(f"voice_id: {voice_id}")

for _ in range(30):
    response = requests.post(
        f"{base_url}/services/audio/tts/customization",
        headers=headers,
        json={
            "model": "voice-enrollment",
            "input": {"action": "query_voice", "voice_id": voice_id},
        },
        timeout=60,
    )
    response.raise_for_status()
    status = response.json()["output"]["status"]
    if status == "OK":
        break
    if status != "DEPLOYING":
        raise RuntimeError(f"Voice status: {status}")
    time.sleep(1)
else:
    raise TimeoutError("Voice is not ready")
```

建立实时语音对话连接后，在**首次** `session.update` 事件中，将 `session.voice` 设置为返回的音色 ID（替换下方的 `VOICE_ID`）。会话模型必须与创建音色时的 `target_model` 一致。

<a id="code-block-7"></a>

```json
{
    "type": "session.update",
    "session": {
        "voice": "VOICE_ID"
    }
}
```

<a id="qwen-audio-live"></a>

<a id="qwen-audio-live-h4"></a>

#### Qwen-Audio-Live

<a id="qal_vc_h3"></a>

**创建并查询音色**

以下示例在华北2（北京）地域通过 HTTP API 为 qwen-audio-4-live 创建音色。如需使用自己的录音，请将 `audio` 的值替换为录音的公网 URL。

<a id="code-block-8"></a>

```python
import os
import time

import requests

workspace_id = "YOUR_WORKSPACE_ID"
url = f"https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/customization"
headers = {"Authorization": f"Bearer {os.environ['DASHSCOPE_API_KEY']}"}


def request_voice(action, **params):
    response = requests.post(
        url,
        headers=headers,
        json={"model": "voice-enrollment", "input": {"action": action, **params}},
        timeout=60,
    )
    response.raise_for_status()
    return response.json()["output"]


voice_id = request_voice(
    "create_voice",
    target_model="qwen-audio-4-live",
    prefix="mylive",
    audio="https://dashscope.oss-cn-beijing.aliyuncs.com/samples/audio/cosyvoice/cosyvoice-zeroshot-sample.wav",
)["voice_id"]
print(f"voice_id: {voice_id}")

for _ in range(30):
    status = request_voice("query_voice", voice_id=voice_id)["status"]
    if status == "OK":
        print("音色已就绪")
        break
    if status != "DEPLOYING":
        raise RuntimeError(f"音色状态异常：{status}")
    time.sleep(1)
else:
    raise TimeoutError(f"音色尚未就绪，请稍后使用 {voice_id} 再次查询")
```

**在 Live 会话中使用音色**

音色状态为 `OK` 后，在创建音色的业务空间中连接 qwen-audio-4-live。发送 `session.update` 时，将 `session.voice` 设为上一步返回的 `voice_id`，替换示例中的 `VOICE_ID`。

<a id="code-block-9"></a>

```json
{
  "type": "session.update",
  "event_id": "evt_voice",
  "session": {
    "model": "beta",
    "voice": "VOICE_ID",
    "delegation": {"type": "none"},
    "instructions": "你是口算陪练。用简短的中文回答，数数时逐个读出数字。听不清时请用户重复，不猜测题目。"
  }
}
```

要运行[完整对话示例](../../speech-to-speech/qwen-audio-live.md#live-first-session)，将其中的 `zhixia` 替换为复刻音色 ID。

<a id="minimax"></a>

<a id="minimax-h4"></a>

#### MiniMax

<a id="vc03_mm_h3"></a>

MiniMax 通过 HTTP API 创建音色，并支持非实时语音合成。

**创建音色**：用 `voice_id` 指定新音色的 ID，`audio_url` 指定可访问的音频 URL，`text` 指定试听文本。请求返回试听音频，费用见[计费说明](#vc07_billing_h3)。

<a id="code-block-10"></a>

```bash
curl -X POST 'https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation' \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H 'Content-Type: application/json; charset=utf-8' \
-d '{
    "input": {
      "action": "voice_clone",
      "voice_id": "my-custom-voice",
      "audio_url": "https://your-audio-url.wav",
      "text": "你说是什么就是什么"
    },
    "model": "MiniMax/speech-2.8-turbo"
  }'
```

**合成语音**：将创建时指定的 `voice_id` 传入 `voice_setting.voice_id`。

<a id="code-block-11"></a>

```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H "Content-Type: application/json" \
-d '{
  "model": "MiniMax/speech-2.8-turbo",
  "input": {
    "text": "今天天气怎么样？",
    "voice_setting": {
      "voice_id": "my-custom-voice",
      "speed": 1,
      "vol": 1,
      "pitch": 0
    },
    "audio_setting": {
      "sample_rate": 32000,
      "bitrate": 128000,
      "format": "mp3",
      "channel": 1
    }
  }
}'
```

更多音色复刻参数与示例请参见 [HTTP API](../../../../../_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)、[Python SDK](../../../../../_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)、[Go SDK](../../../../../_short/voice-clone-go-sdk-b9a710411d4428d0.md)和 [Java SDK](../../../../../_short/voice-clone-java-sdk-d83b31cde2e2050b.md)。

使用复刻音色进行语音合成或实时语音对话的调用方式，请参见：

-   **Qwen-Audio-TTS**：[WebSocket 接入](../../../../../_short/qwen-audio-tts-websocket-api-6f9e2d20cf04ea96.md)、[AOQ 接入](../../../../../model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api/qwen-audio-tts-aoq-access.md)
-   **CosyVoice**：[WebSocket 接入](../../../../../_short/cosyvoice-websocket-api-5929268331632771.md)、[AOQ 接入](../../../../../_short/cosyvoice-aoq-access-c0e8e4035486f433.md)
-   **Qwen-Audio-Realtime**：[WebSocket 接入](../../../../../model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-websocket-access.md)、[WebRTC 接入](../../../../../model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-webrtc-access.md)、[AOQ 接入](../../../../../model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-aoq-access.md)
-   **Qwen-Audio-Live**：[WebSocket 接入](../../../../../model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md)、[WebRTC 接入](../../../../../_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md)、[AOQ 接入](../../../../../_short/qwen-audio-live-aoq-access-7fc752b6a8e53044.md)
-   **MiniMax**：[非实时语音合成 API 参考](../../../../../_short/minimax-synchronous-speech-synthesis-api-cddb40af595ff320.md)

<a id="音频要求"></a>

<a id="vc02_audio_h2"></a>

<a id="vc05_q3_h3"></a>

## 音频要求

输入音频的质量会影响音色的相似度和自然度。按目标模型的规格准备样本，并参照下方录音建议减少噪声、混响和其他人声。

<a id="sec-tabs-4"></a>

<a id="qwen-audio-tts-qwen-audio-realtime-cosyvoice"></a>

<a id="qwen-audio-tts-qwen-audio-realtime-cosyvoice-h4"></a>

#### Qwen-Audio-TTS / Qwen-Audio-Realtime / CosyVoice

<table><thead><tr><th><strong>项目</strong></th><th><strong>要求</strong></th></tr></thead><tbody><tr><td><p>支持格式</p></td><td><p>WAV（16-bit）、MP3、M4A</p></td></tr><tr><td><p>音频时长</p></td><td><p>推荐 10～20 秒，最长不超过 60 秒。</p></td></tr><tr><td><p>文件大小</p></td><td><p>≤ 10 MB</p></td></tr><tr><td><p>采样率</p></td><td><p>≥ 16 kHz</p></td></tr><tr><td><p>声道</p></td><td><p>单声道或双声道。双声道音频仅处理首声道，首声道需包含有效人声。</p></td></tr><tr><td><p>内容</p></td><td><p>至少包含 5 秒连续清晰的朗读内容，其余部分仅允许短暂停顿（≤ 2 秒）。避免背景音乐、环境噪声和其他人声。使用正常语速的说话音频，不使用歌曲或唱歌录音。</p></td></tr><tr><td><p>支持语言</p></td><td><ul><li><strong>Qwen-Audio-TTS / Qwen-Audio-Realtime</strong>：中文（普通话、广东话、重庆话、东北话、甘肃话、贵州话、浙江话、河北话、河南话、湖北话、湖南话、江西话、宁波话、宁夏话、青岛话、陕西话、山西话、山东话、上海话、四川话、云南话）、英语、日语、韩语、俄语、法语、德语、葡萄牙语、泰语、印尼语、越南语、西班牙语、意大利语、马来西亚语、菲律宾语、阿拉伯语</li><li><strong>CosyVoice</strong>：参考音频支持的语言因驱动音色的目标模型而异。</li></ul><a id="accordion-点击查看-cosyvoice-各模型支持的语言"></a><section><p>点击查看 CosyVoice 各模型支持的语言</p><div><ul><li><strong>cosyvoice-v3.5-plus、cosyvoice-v3.5-flash、cosyvoice-v3-flash</strong>：中文（普通话、广东话、东北话、甘肃话、贵州话、河南话、湖北话、江西话、闽南话、宁夏话、山西话、陕西话、山东话、上海话、四川话、天津话、云南话）、英文、法语、德语、日语、韩语、俄语、葡萄牙语、泰语、印尼语、越南语</li><li><strong>cosyvoice-v3-plus</strong>：中文（普通话、广东话、东北话、甘肃话、贵州话、河南话、湖北话、江西话、闽南话、宁夏话、山西话、陕西话、山东话、上海话、四川话、天津话、云南话）、英文、法语、德语、日语、韩语、俄语</li><li><strong>cosyvoice-v2</strong>：中文（普通话）、英文</li></ul></div></section></td></tr></tbody></table>

<a id="minimax-2"></a>

<a id="minimax-2-h4"></a>

#### MiniMax

| 项目 | 要求 |
| --- | --- |
| 支持格式 | MP3、M4A、WAV |
| 音频时长 | 不低于 10 秒，最长不超过 5 分钟 |
| 文件大小 | ≤ 20 MB |
| 内容 | 音频应包含连续清晰的朗读内容（无背景音），停顿时长不超过 2 秒。整段音频应避免出现背景音乐、环境噪音或其他人声。请使用正常语速的说话音频，不要上传歌曲或唱歌录音。 |
| 支持语言 | 无特殊限制 |

清晰、自然的录音有助于获得高质量的参考音频并保留声音特征。录音前可参考以下录音与操作建议。

<a id="vc_rec_h2"></a>

<a id="accordion-点击查看录音与操作建议"></a>

点击查看录音与操作建议

**录音设备**

<a id="vc_rec_device_h3"></a>

可使用手机、数字录音笔、专业录音机等。建议使用支持高采样率（≥ 24 kHz）录音的设备，以满足音频要求。

**录音环境**

<a id="vc_rec_env_h3"></a>

**场地**

-   建议在 10 平方米以内的小型封闭空间录音。
-   优先选择配有吸音材料（如吸音棉、地毯、窗帘）的房间。
-   避免空旷大厅、会议室、教室等高混响场所。

**噪音控制**

-   室外噪音：关闭门窗，避免交通、施工等干扰。
-   室内噪音：关闭空调、风扇、日光灯镇流器等设备；可通过手机录制环境音并放大播放，识别潜在噪音源。

**混响控制**

-   混响会导致声音模糊、清晰度下降。
-   减少光滑表面反射：拉上窗帘、打开衣柜门、铺放衣物或床单覆盖桌面/柜面。
-   利用不规则物体（如书架、软包家具）实现声波漫反射。

**录音文案**

<a id="vc_rec_script_h3"></a>

-   内容无特殊限制，建议与目标应用场景一致。
-   避免短句（如你好、是的），应使用完整句子。
-   保持语义连贯，朗读时避免频繁停顿（建议至少连续 3 秒无中断）。
-   录音全程保持一致的语速，避免开头或结尾语速过快导致合成时出现卡顿。
-   可加入适当情绪表达（如温暖、亲切、严肃），避免机械朗读。
-   不包含敏感词汇（如政治、色情、暴力相关内容），否则会导致复刻失败。

**操作建议**

<a id="vc_rec_steps_h3"></a>

以普通卧室为例，完成降噪和混响控制后：

1.  提前熟悉文案，设定角色语气，自然演绎。
2.  与录音设备保持约 10 厘米距离，避免喷麦或信号过弱。

<a id="音色管理"></a>

<a id="vc04_manage_h2"></a>

<a id="vc06_apiref_h2"></a>

<a id="vc05_q2_h3"></a>

## 音色管理

Qwen-Audio-TTS、Qwen-Audio-Realtime 和 CosyVoice 使用相同的音色查询、更新与删除接口。具体接口与参数请参见[音色复刻 HTTP API 参考](../../../../../_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)。

-   **查询音色列表**：查看账号下已有的自定义音色。
-   **查询音色详情**：查看创建时间、绑定模型等信息。
-   **更新音色**：替换参考音频，保留原有音色 ID。
-   **删除音色**：删除不再使用的音色，释放配额。

创建的音色默认长期有效。保存音色 ID，需要时可通过查询接口确认音色是否可用。

查询或删除 qwen-audio-4-live 的复刻音色时，在[音色复刻 HTTP API](../../../../../_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md#h3-create-enrollment) 中传入 `input.voice_id`。将 `input.action` 设为 `query_voice` 可查询音色状态，设为 `delete_voice` 可删除音色。

> **说明**
>
> MiniMax 的音色查询与删除请参见[声音管理](https://help.aliyun.com/zh/model-studio/sound-management)。

<a id="支持模型"></a>

<a id="vc01_scope_h2"></a>

## 支持模型

<a id="sec-tabs-5"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

-   **Qwen-Audio-TTS**：qwen-audio-4-tts、qwen-audio-3.1-tts-plus、qwen-audio-3.1-tts-flash、qwen-audio-3.0-tts-plus、qwen-audio-3.0-tts-flash
    
-   **Qwen-Audio-Realtime**：qwen-audio-3.1-realtime-plus、qwen-audio-3.1-realtime-flash、qwen-audio-3.0-realtime-plus、qwen-audio-3.0-realtime-flash
    
-   **Qwen-Audio-Live**：qwen-audio-4-live
    
-   **CosyVoice**：cosyvoice-v3.5-plus、cosyvoice-v3.5-flash、cosyvoice-v3-plus、cosyvoice-v3-flash、cosyvoice-v2
    
-   **MiniMax**：MiniMax/speech-2.8-hd、MiniMax/speech-02-hd、MiniMax/speech-2.8-turbo、MiniMax/speech-02-turbo
    

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

-   **Qwen-Audio-TTS**：qwen-audio-4-tts、qwen-audio-3.1-tts-plus、qwen-audio-3.1-tts-flash、qwen-audio-3.0-tts-plus、qwen-audio-3.0-tts-flash
    
-   **Qwen-Audio-Live**：qwen-audio-4-live
    
-   **CosyVoice**：cosyvoice-v3-plus、cosyvoice-v3-flash
    

<a id="配额与限制"></a>

<a id="vc07_quota_h2"></a>

<a id="vc07_count_h3"></a>

## 配额与限制

-   **音色数量**：每个阿里云百炼账号的自定义音色总数上限为 1000 个。音色复刻和音色设计共用该配额，不按模型分别计算。
    
    > **说明**
    >
    > -   达到上限后，新的音色复刻或音色设计创建请求将失败。需先删除不再使用的音色，释放配额后再创建。
    > -   MiniMax 创建的音色不受上述数量配额约束。
    

<a id="计费说明"></a>

<a id="vc07_billing_h3"></a>

## 计费说明

-   **Qwen-Audio-TTS / Qwen-Audio-Realtime / CosyVoice**：创建音色免费。使用复刻音色合成语音或进行实时语音对话时，按目标模型计费。具体费用请参见[模型计费](../../../../test-1/model-pricing.md)。
    
-   **Qwen-Audio-Live**：实时语音对话费用见[模型调用计费](../../../../test-1/model-pricing.md#qwen-audio-live-pricing)。
    
-   **MiniMax**：音色复刻本身不计费。复刻请求生成的试听音频按同步语音合成单价计费；首次使用复刻音色进行语音合成时，扣除 9.9 元音色解锁费用，且无免费额度。
    

<a id="常见问题"></a>

## 常见问题

<a id="音色复刻支持直接录制声音吗"></a>

<a id="faq-console-voice-cloning-input"></a>

### 音色复刻支持直接录制声音吗？

支持。在[百炼音色复刻控制台](https://bailian.console.aliyun.com/cn-beijing/model/experience/voice/sound-cloning)，您可以选择**上传声音**或**录制声音**进行音色复刻。

本文介绍的上传音频方式适用于通过 API 进行音色复刻的场景。
