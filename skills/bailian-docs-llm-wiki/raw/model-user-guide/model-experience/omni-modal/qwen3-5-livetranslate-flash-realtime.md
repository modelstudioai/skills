---
source_url: https://help.aliyun.com/zh/model-studio/qwen3-5-livetranslate-flash-realtime
---

# 实时语音/音视频翻译-千问

本文介绍千问实时语音/音视频翻译模型的能力、支持的模型和接入方式。模型可结合音频与图像输入进行实时翻译，输出目标语种的文本或语音，适用于实时语音交流和视频翻译等场景。

> 在线体验参见[通过函数计算一键部署](qwen3-5-livetranslate-flash-realtime.md#7727c7c1ed6du)。

<a id="功能特性"></a>

<a id="b980204d56gh6"></a>

## 功能特性

-   **多语言支持**：支持 60 种语言互译，其中 29 种支持音频+文本输出、31 种仅支持文本输出，覆盖中文、英语、法语、德语、俄语、日语、韩语、西班牙语、葡萄牙语、阿拉伯语等主流语种。
-   **视觉增强**：利用视觉内容提升翻译准确性。模型通过分析画面中的口型、动作和文字，改善在嘈杂环境下或一词多义场景中的翻译效果。
-   **2.3 秒时延**：实现低至 2.3 秒的同传时延。
-   **实时说话人分离**：支持在多人交替发言时区分不同说话人及其发言内容，让听众清晰了解“谁说了什么”。
-   **无损同传**：通过语义单元预测技术，解决跨语言语序问题。实时翻译质量接近离线翻译结果。
-   **音色自然**：生成音色自然的拟人语音。模型能根据源语音内容，自适应调节语气和情感。
-   **[配置热词](#lt-hotword-config)**：通过热词提升特定词汇的翻译准确性。
-   **声音复刻**：支持复刻发言人音色用于翻译播报，让输出听起来像本人说外语。支持实时复刻和使用预先复刻的固定音色。

<a id="如何使用"></a>

<a id="7e1da95c25ej6"></a>

## 如何使用

<a id="1-配置连接"></a>

<a id="bdaa43cdd7hsd"></a>

### 1\. 配置连接

连接时通过 `model` 指定[支持的模型](#8f2355abeb4ei)。以下连接示例使用 `qwen3.8-livetranslate-flash-realtime`。

通过 WebSocket 接入时，需要以下配置项：

> **说明**
>
> 支持通过 AOQ、WebRTC 和 WebSocket 协议接入。如果是客户端对接，且更看重稳定的延迟、弱网下的交互能力、实时双工的降噪与回声消除，可优先考虑 AOQ，协议对比与选型请参见[API 参考](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md)。

<table><thead><tr><th><strong>配置项</strong></th><th><strong>说明</strong></th></tr></thead><tbody><tr><td><p>调用地址</p></td><td><p>华北2（北京）地域：<code>wss://WorkspaceId.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime</code></p><p>新加坡地域：<code>wss://WorkspaceId.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime</code></p><p>调用时，将地址中的 <code>WorkspaceId</code> 替换为实际的<a href="../../get-started-with-models/regions.md#h2_migrate_domain">业务空间 ID</a>。</p></td></tr><tr><td><p>查询参数</p></td><td><p>查询参数为model，需指定为访问的模型名。示例：<code>?model=qwen3.8-livetranslate-flash-realtime</code></p></td></tr><tr><td><p>消息头</p></td><td><p>使用 Bearer Token 鉴权：Authorization: Bearer DASHSCOPE_API_KEY</p><blockquote><p>DASHSCOPE_API_KEY 是您在百炼上申请的API-KEY。</p></blockquote></td></tr></tbody></table>

可通过以下 Python 示例代码建立连接。

<a id="code-block"></a>

```python
# pip install websocket-client
import json
import websocket
import os

API_KEY=os.getenv("DASHSCOPE_API_KEY")
# 默认示例为华北2（北京），请填写业务空间 ID，并使用同地域的 API Key。
API_URL = "wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=qwen3.8-livetranslate-flash-realtime"

headers = [
    "Authorization: Bearer " + API_KEY
]

def on_open(ws):
    print(f"Connected to server: {API_URL}")
def on_message(ws, message):
    data = json.loads(message)
    print("Received event:", json.dumps(data, indent=2))
def on_error(ws, error):
    print("Error:", error)

ws = websocket.WebSocketApp(
    API_URL,
    header=headers,
    on_open=on_open,
    on_message=on_message,
    on_error=on_error
)

ws.run_forever()
```

<a id="2-配置语种-输出模态与音色"></a>

<a id="6905316411elw"></a>

### 2\. 配置语种、输出模态与音色

通过 [session.update](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md#af43722339yva) 配置会话：

-   **目标语种**：通过 `session.translation.language` 配置，例如 `en` 表示英语。使用 `qwen3.8-livetranslate-flash-realtime` 时，源语种由模型自动识别。
    
    > **说明**
    >
    > 使用 `qwen3.5-livetranslate-flash-realtime` 时，如需指定源语种，需通过 `session.input_audio_transcription.language` 配置；省略时自动识别。
    
-   **输出模态**：使用 `qwen3.8-livetranslate-flash-realtime` 时，通过 `session.output_modalities` 配置，`["text"]` 为仅文本，`["text", "audio"]` 为文本和音频（默认）。
    
    > **说明**
    >
    > 使用 `qwen3.5-livetranslate-flash-realtime` 时，输出模态字段为 `session.modalities`，可选值及默认值相同。
    
-   **原文识别**：使用 `qwen3.8-livetranslate-flash-realtime` 时，原文识别始终开启，不支持关闭。原文由同传模型直接输出，图片中的相关信息可以帮助模型消除歧义。通过 `conversation.item.input_audio_transcription.delta` 接收识别增量，通过 `conversation.item.input_audio_transcription.completed` 接收完整结果。
    
    > **说明**
    >
    > 使用 `qwen3.5-livetranslate-flash-realtime` 时，原文识别默认开启。原文由独立的 ASR 模型根据输入音频生成。如需调整，需通过 `session.input_audio_transcription.model` 配置：`qwen3-asr-flash-realtime` 表示开启，`null` 表示关闭。识别增量通过 `conversation.item.input_audio_transcription.text` 返回，完整结果通过 `conversation.item.input_audio_transcription.completed` 返回。
    
-   **音频与音色**：使用 `qwen3.8-livetranslate-flash-realtime` 时，默认输入为 16000 Hz PCM，译音以 PCM 输出，采样率固定为 24000 Hz，默认音色为 `Tina`。也可输入 Opus 音频，需将 `session.audio.input.format.type` 设为 `opus`。可通过 [session.created](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md#39689ed6e90ag) 返回的 `session.audio.output.voice` 查看音色。如需保留说话人的音色，参见[声音复刻](#8q75hr4eu55j0)。
    
    > **说明**
    >
    > 使用 `qwen3.5-livetranslate-flash-realtime` 时，通过 `session.sample_rate`、`session.input_audio_format` 和 `session.output_audio_format` 配置音频，通过 `session.voice` 配置音色，默认音色同样为 `Tina`。
    
-   **热词**：通过 `session.translation.corpus.phrases` 配置固定译法，详见[配置热词](#lt-hotword-config)。
    
    > **说明**
    >
    > 建议热词不超过1000个。
    

<a id="3-输入音频与图片"></a>

<a id="82b7d6329836b"></a>

### 3\. 输入音频与图片

客户端通过 [input\_audio\_buffer.append](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md#8d11313f2198k) 和 [input\_image\_buffer.append](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md#e27908854eaht) 事件发送 Base64 编码的音频和图片数据。音频输入是必需的；图片输入是可选的。

用 `qwen3.8-livetranslate-flash-realtime` 处理图片时，先在 [session.update](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md#af43722339yva) 中将 `session.input_modalities` 设为 `["audio", "video"]`。省略此字段时，模型只处理音频。

> 图片可以来自本地文件，或从视频流中实时采集。

使用 `qwen3.8-livetranslate-flash-realtime` 时，默认采用 `session.audio.input.turn_detection.type = speaker_detection`，持续发送音频后由服务端自动检测语音起止并生成翻译响应，无需逐句手动提交。配置方法及说话人标识的处理见[区分发言人](#lt-speaker-detection)。

<a id="accordion-qwen3-5-livetranslate-flash-realtime-vad-与-manual-模式"></a>

qwen3.5-livetranslate-flash-realtime：VAD 与 Manual 模式

模型判断一段语音"说完了"的方式，取决于[turn\_detection](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md)参数配置的 VAD 模式或 Manual 模式：

-   **VAD 模式**（默认）：客户端持续发送[input\_audio\_buffer.append](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md#8d11313f2198k)事件；服务端检测到语音开始/结束时，分别返回[input\_audio\_buffer.speech\_started](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md#vad001speechstartedh2)、[input\_audio\_buffer.speech\_stopped](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md#vad002speechstoppedh2)事件，并自动提交音频缓冲区、触发翻译。翻译响应基于流式语音同步生成，通常在语音输入过程中就已开始，无需等待语音结束。
-   **Manual 模式**：将`session.turn_detection`设为`null`。客户端发送完一段完整的语音后，主动发送[input\_audio\_buffer.commit](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md#ltcommit001h2)事件提交音频缓冲区；服务端返回[input\_audio\_buffer.committed](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md#ltcommitted001h2)事件确认后，自动开始生成翻译响应，客户端无需再发送其他事件触发响应。提交前若需清空未提交的音频，可发送[input\_audio\_buffer.clear](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md#ltclear001h2)事件。

<a id="4-接收模型响应"></a>

<a id="87c543412esso"></a>

### 4\. 接收模型响应

使用 `qwen3.8-livetranslate-flash-realtime` 时，根据输出模态接收响应：

-   **仅文本**：将 `response.text.delta` 的 `delta` 字段按顺序追加到字幕末尾，不覆盖已显示的文本。
-   **文本和音频**：累加 `response.audio_transcript.delta` 的 `delta` 字段获得译文，并对 `response.audio.delta` 的 `delta` 字段进行 Base64 解码，获取音频分片。

收到 `response.done` 表示本次响应结束。事件字段参见[服务端事件](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md#text-delta)。

<a id="accordion-qwen3-5-livetranslate-flash-realtime-响应事件差异"></a>

qwen3.5-livetranslate-flash-realtime：响应事件差异

-   **输出源语言识别结果**
    
    通过`session.input_audio_transcription.model`参数配置。设置为`qwen3-asr-flash-realtime`后，服务端会在翻译的同时返回输入音频的语音识别结果（源语言原文）。
    
    启用后，服务端会返回以下事件：
    
    -   `conversation.item.input_audio_transcription.text`：流式返回识别结果。
    -   `conversation.item.input_audio_transcription.completed`：识别完成后返回最终结果。
    -   `conversation.item.input_audio_transcription.failed`：识别失败时返回错误信息。

翻译响应基于流式语音同步生成，通常无需等待语音结束（参见上一节 VAD/Manual 模式说明）。模型的响应格式取决于配置的输出模态。

-   **仅输出文本**
    
    服务端通过[response.text.text](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md#0c54be63e0c3w)事件流式返回增量翻译文本（含已确认文本和待确认的预测文本）；翻译完成后，通过[response.text.done](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md#d675635a94jfb)事件返回完整的翻译文本。
    
    `stash` 是临时译文，能让字幕更早显示，但后续可能被改写。可根据需要在客户端展示 `text` 与 `stash` 的拼接结果，或只显示已确认的 `text`。按 `item_id` 更新对应字幕，收到 `response.text.done` 后再显示完整译文。
    
-   **输出文本+音频**
    -   **文本**
        
        通过[response.audio\_transcript.text](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md#35396453cfood)事件流式返回增量翻译文本；翻译完成后，通过[response.audio\_transcript.done](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md#f4d1698567bsm)事件返回完整的翻译文本。
        
    -   **音频**
        
        通过[response.audio.delta](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md#a25cc50a15car)事件返回 Base64 编码的增量音频数据。
        

> **重要**
>
> `qwen3.5-livetranslate-flash-realtime` 使用 `response.text.text` 事件返回增量文本，与全双工语音对话（Omni）模型的 `response.text.delta` 事件不同，两者字段结构和语义有差异，请勿混用。

**关联原文和译文**

同时展示原文和译文时，可通过译文的 `conversation.item.created` 事件建立对应关系。其中，`item.id` 是译文 ID，事件顶层的 `previous_item_id` 是对应的原文 ID。

原文和译文的到达顺序并不固定。应用可先分别保存结果，再按上述关系配对，并根据各自的 `item_id` 更新对应字幕。字段说明参见[原文、译文关联](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md#ltitemcreated001h2)。

<a id="5-结束会话"></a>

<a id="sf002endh3"></a>

### 5\. 结束会话

音频发送完毕后，客户端必须发送 [session.finish](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md#f8075550b26jf) 事件通知服务端，然后等待服务端返回 `session.finished` 事件后再关闭 WebSocket 连接。

> **重要**
>
> 如果不发送 `session.finish`，服务端无法得知音频输入已完成，会导致最后一段语音的识别和翻译结果丢失，连接也可能长时间处于等待状态。请务必在关闭连接前发送该事件。

<a id="支持的模型"></a>

<a id="8f2355abeb4ei"></a>

## 支持的模型

<a id="推荐模型"></a>

<a id="sm_rec_h3"></a>

### 推荐模型

<table><thead><tr><th rowspan="2"><strong>模型名称</strong></th><th rowspan="2"><strong>版本</strong></th><th><strong>上下文长度</strong></th><th><strong>最大输入</strong></th><th><strong>最大输出</strong></th></tr><tr><th colspan="3"><strong>（Token数）</strong></th></tr></thead><tbody><tr><td><strong><a href="../../../_short/qwen3-8-livetranslate-flash-realtime-ff0ad972469d86fe.md">qwen3.8-livetranslate-flash-realtime</a></strong></td><td><p>稳定版</p></td><td><p>53248</p></td><td><p>49152</p></td><td><p>4096</p></td></tr><tr><td><strong>qwen3.5-livetranslate-flash-realtime</strong><blockquote><p>当前能力等同 qwen3.5-livetranslate-flash-realtime-2026-05-19</p></blockquote></td><td><p>稳定版</p></td><td rowspan="2"><p>53248</p></td><td rowspan="2"><p>49152</p></td><td rowspan="2"><p>4096</p></td></tr><tr><td><p>qwen3.5-livetranslate-flash-realtime-2026-05-19</p></td><td><p>快照版</p></td></tr></tbody></table>

<a id="快速开始"></a>

<a id="a36e6dc44fucp"></a>

## 快速开始

<a id="实时翻译麦克风输入"></a>

### 实时翻译麦克风输入

1.  使用 Python 3.10 或更高版本，安装 `pyaudio`：
    
    <a id="sec-tabs"></a>
    
    <a id="macos"></a>
    
    <a id="macos-h4"></a>
    
    #### macOS
    
    <a id="code-block-2"></a>
    
    ```bash
    brew install portaudio && pip install pyaudio
    ```
    
    <a id="debian-ubuntu"></a>
    
    <a id="debian-ubuntu-h4"></a>
    
    #### Debian/Ubuntu
    
    <a id="code-block-3"></a>
    
    ```bash
    sudo apt-get install python3-pyaudio
    ```
    
    <a id="centos"></a>
    
    <a id="centos-h4"></a>
    
    #### CentOS
    
    <a id="code-block-4"></a>
    
    ```bash
    sudo yum install -y portaudio portaudio-devel && pip install pyaudio
    ```
    
    <a id="windows"></a>
    
    <a id="windows-h4"></a>
    
    #### Windows
    
    <a id="code-block-5"></a>
    
    ```powershell
    pip install pyaudio
    ```
    
    安装 WebSocket 依赖：`pip install websocket-client`。
    
2.  设置环境变量 `DASHSCOPE_API_KEY`，并在下面的连接地址中填写同地域的业务空间 ID。获取方式见[获取 API Key](../../../model-api-reference/preparations/get-api-key.md)。
    
3.  将下面的代码保存为 `livetranslate_client.py`，运行 `python livetranslate_client.py`，然后对着麦克风说话。
    

示例使用 `qwen3.8-livetranslate-flash-realtime`，将麦克风输入翻译为英语，实时打印译文并播放译音。输入为 16000 Hz、单声道、16 位 PCM，播放的译音为 24000 Hz、单声道、16 位 PCM。按 `Ctrl+C` 停止录音后，示例发送 `session.finish`，继续接收并播放剩余结果，收到 `session.finished` 后关闭连接。建议使用耳机，避免译音再次进入麦克风。

<a id="code-block-6"></a>

```python
import base64
import json
import os
import signal
import threading
import time

import pyaudio
import websocket

model = "qwen3.8-livetranslate-flash-realtime"
api_key = os.environ["DASHSCOPE_API_KEY"]
url = (
    "wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com"
    f"/api-ws/v1/realtime?model={model}"
)
stop_recording = False
send_errors = []
ws = None
audio = None
input_stream = None
output_stream = None
sender = None
previous_sigint_handler = None


def receive():
    event = json.loads(ws.recv())
    if event.get("type") == "error" or event.get("code"):
        raise RuntimeError(event)
    return event


def stop_input(signum, frame):
    global stop_recording
    stop_recording = True


def send_audio():
    try:
        while not stop_recording:
            chunk = input_stream.read(1600)
            ws.send(json.dumps({
                "type": "input_audio_buffer.append",
                "audio": base64.b64encode(chunk).decode("ascii"),
            }))
    except Exception as error:
        send_errors.append(error)
    finally:
        try:
            ws.send(json.dumps({"type": "session.finish"}))
        except Exception as error:
            send_errors.append(error)
            ws.close()


def receive_translation():
    while True:
        event = receive()
        event_type = event.get("type")
        if event_type in ("response.text.delta", "response.audio_transcript.delta"):
            print(event["delta"], end="", flush=True)
        elif event_type == "response.audio.delta":
            output_stream.write(base64.b64decode(event["delta"]))
        elif event_type == "response.done":
            if event["response"]["status"] != "completed":
                raise RuntimeError(event["response"])
            print()
        elif event_type == "session.finished":
            return


try:
    ws = websocket.create_connection(
        url, header={"Authorization": f"Bearer {api_key}"}, timeout=30
    )
    while receive().get("type") != "session.created":
        pass
    ws.send(json.dumps({
        "type": "session.update",
        "session": {
            "output_modalities": ["text", "audio"],
            "translation": {"language": "en"},
        },
    }))
    while receive().get("type") != "session.updated":
        pass
    audio = pyaudio.PyAudio()
    input_stream = audio.open(
        format=pyaudio.paInt16, channels=1, rate=16000,
        input=True, frames_per_buffer=1600,
    )
    output_stream = audio.open(
        format=pyaudio.paInt16, channels=1, rate=24000, output=True,
    )
    print("请开始说话；按 Ctrl+C 停止录音并等待剩余翻译。")
    previous_sigint_handler = signal.signal(signal.SIGINT, stop_input)
    sender = threading.Thread(target=send_audio, daemon=True)
    sender.start()
    receive_translation()
    stop_recording = True
    sender.join()
    if send_errors:
        raise send_errors[0]
except Exception:
    if send_errors:
        raise send_errors[0]
    raise
finally:
    stop_recording = True
    if ws is not None:
        ws.close()
    if sender is not None:
        sender.join()
    for stream in (input_stream, output_stream):
        if stream is not None:
            stream.stop_stream()
            stream.close()
    if audio is not None:
        audio.terminate()
    if previous_sigint_handler is not None:
        signal.signal(signal.SIGINT, previous_sigint_handler)
```

<a id="配置热词"></a>

<a id="lt-hotword-config"></a>

## 配置热词

对于需要固定译法或区分同音词的翻译场景，添加热词可以提升翻译准确性。例如：

-   **固定译法**：阿里云 slogan“计算，为了无法计算的价值。”约定的英文是“Computing, for the value beyond computation.”，需要保留措辞和语序。
-   **同音品牌名**：[Qoder](https://docs.qoder.com/zh/desktop/overview) 与普通词 coder 发音相同。如果说的是产品 Qoder，译文需要保留品牌拼写。

下面是两组测试的输出对照，每组使用相同音频，仅改变热词配置。

| 输入音频内容 | 未配置热词 | 配置热词 |
| --- | --- | --- |
| 计算，为了无法计算的价值。 | Calculate. For values that cannot be calculated. | Computing, for the value beyond computation. |
| Qoder 是面向真实工作的 Agentic 平台。 | Coder is an agentic system designed for real-world work. platform. | Qoder, is an agentic platform designed for real-world work. |

<a id="配置方法"></a>

<a id="lt-hotword-setup"></a>

### 配置方法

热词通过 `session.translation.corpus.phrases` 配置，以 key-value 形式将源语言词语或短语映射为目标译法。

在[快速开始](#a36e6dc44fucp)的首次 `session.update` 请求中，将下列 `translation` 对象合入现有 `session`，保留会话已有的输出模态、音色等设置。

<a id="code-block-7"></a>

```json
{
  "event_id": "configure-hotwords",
  "type": "session.update",
  "session": {
    "translation": {
      "language": "en",
      "corpus": {
        "phrases": {
          "计算，为了无法计算的价值。": "Computing, for the value beyond computation.",
          "Qoder": "Qoder"
        }
      }
    }
  }
}
```

发送音频前完成配置，收到服务端的 `session.updated` 后，再开始发送 `input_audio_buffer.append`。

<a id="区分发言人"></a>

<a id="lt-speaker-detection"></a>

## 区分发言人

`qwen3.8-livetranslate-flash-realtime` 可识别不同发言人，通过 `speaker_id` 标识。根据该标识关联原文和译文后，可以按发言人展示字幕。

在 `session.update` 中保留默认 `speaker_detection`，或显式配置如下。`threshold` 用于区分静音和有效人声，低于阈值的声音会被过滤，不会输入模型。该阈值固定为 `0.5`。

<a id="code-block-8"></a>

```json
{
  "type": "session.update",
  "session": {
    "audio": {
      "input": {
        "turn_detection": {"type": "speaker_detection", "threshold": 0.5}
      }
    }
  }
}
```

收到事件后，按以下顺序关联：

1.  从 `input_audio_buffer.speech_started` 获取 `speaker_id` 和 `item_id`，记录原文消息项对应的说话人。
2.  从 `conversation.item.input_audio_transcription.delta` 获取同一 `item_id` 的原文。
3.  从译文的 `conversation.item.created` 获取 `item.id` 和事件顶层的 `previous_item_id`，把译文消息项关联到原文消息项。
4.  收到译文增量后，通过其 `item_id` 找到原文和说话人，再更新对应字幕。

将以下变量和函数放在[快速开始](#a36e6dc44fucp)的麦克风示例中，位于 `def receive_translation():` 之前。在该函数内，紧接 `event = receive()` 调用 `handle_speaker_event(event)`，并将原来的 `print(event["delta"], end="", flush=True)` 替换为 `pass`，由下面的片段统一输出字幕。每次原文或译文更新时，片段会打印发言人标识、原文和译文，便于按发言人展示字幕。保留原有音频处理和会话结束逻辑。

<a id="code-block-9"></a>

```python
speaker_by_source = {}
source_by_translation = {}
source_text = {}
translation_text = {}


def show_subtitle(translation_id):
    source_id = source_by_translation.get(translation_id)
    if source_id not in speaker_by_source or translation_id not in translation_text:
        return
    print({
        "speaker_id": speaker_by_source[source_id],
        "source": source_text.get(source_id, ""),
        "translation": translation_text[translation_id],
    })


def handle_speaker_event(event):
    event_type = event.get("type")
    if event_type in ("response.text.delta", "response.audio_transcript.delta"):
        item_id = event["item_id"]
        translation_text[item_id] = translation_text.get(item_id, "") + event["delta"]
        show_subtitle(item_id)
        return
    if event_type == "conversation.item.created":
        item = event["item"]
        if any(part.get("type") == "input_audio" for part in item.get("content", [])):
            return
        source_id = event.get("previous_item_id")
        if item.get("role") == "assistant" and source_id is not None:
            source_by_translation[item["id"]] = source_id
            show_subtitle(item["id"])
        return
    if event_type == "input_audio_buffer.speech_started" and "speaker_id" in event:
        source_id = event["item_id"]
        speaker_by_source[source_id] = event["speaker_id"]
    elif event_type == "conversation.item.input_audio_transcription.delta":
        source_id = event["item_id"]
        source_text[source_id] = source_text.get(source_id, "") + event["delta"]
    elif event_type == "conversation.item.input_audio_transcription.completed":
        source_id = event["item_id"]
        source_text[source_id] = event["transcript"]
    else:
        return
    for translation_id, mapped_source in source_by_translation.items():
        if mapped_source == source_id:
            show_subtitle(translation_id)
```

字段定义见[说话人标识](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md#vad001speechstartedh2)和[原文、译文关联](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md#ltitemcreated001h2)。

<a id="利用图像提升翻译准确率"></a>

<a id="de2138642c40d"></a>

## 利用图像提升翻译准确率

千问实时翻译系列模型支持图像输入，辅助音频翻译，适用于同音异义、低频专有名词识别场景。建议每秒发送不超过2张图片。

将以下示例图片下载到本地：[口罩.png](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20250923/wbclir/%E5%8F%A3%E7%BD%A9.png)[面具.png](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20250923/ohelwv/%E9%9D%A2%E5%85%B7.png)

复用快速开始的麦克风输入和连接配置：

1.  安装图像处理依赖：`pip install Pillow`。
2.  在麦克风示例的 `session.update` 请求中，将 `session.input_modalities` 设为 `["audio", "video"]`，将 `session.translation.language` 改为 `zh`。运行示例时，对着麦克风说 `What is mask?`。
3.  在麦克风示例的 `def send_audio():` 之前加入下面的图像读取代码，并用新的 `send_audio()` 替换原函数。片段使用已有的 `input_stream`、`stop_recording`、`ws`、`send_errors` 和导入项。

<a id="code-block-10"></a>

```python
import io
from PIL import Image

IMAGE_PATH = "口罩.png"
# IMAGE_PATH = "面具.png"
with Image.open(IMAGE_PATH) as image:
    buffer = io.BytesIO()
    image.convert("RGB").save(buffer, format="JPEG")
image_bytes = buffer.getvalue()
if len(image_bytes) > 500_000:
    raise ValueError("JPEG > 500 KB")
image_b64 = base64.b64encode(image_bytes).decode("ascii")


def send_audio():
    try:
        last_image_time = None
        while not stop_recording:
            chunk = input_stream.read(1600)
            ws.send(json.dumps({
                "type": "input_audio_buffer.append",
                "audio": base64.b64encode(chunk).decode("ascii"),
            }))
            now = time.monotonic()
            if last_image_time is None or now - last_image_time >= 0.5:
                ws.send(json.dumps({
                    "type": "input_image_buffer.append",
                    "image": image_b64,
                }))
                last_image_time = now
    except Exception as error:
        send_errors.append(error)
    finally:
        try:
            ws.send(json.dumps({"type": "session.finish"}))
        except Exception as error:
            send_errors.append(error)
            ws.close()
```

图片与音频交错发送，每 0.5 秒最多发送一帧。分别使用口罩和面具图片，对照译文中的 mask 是否译成对应物品；按 `Ctrl+C` 停止录音后，示例会请求结束会话并接收剩余结果。

<a id="声音复刻"></a>

<a id="8q75hr4eu55j0"></a>

## 声音复刻

模型支持发言人声音复刻功能，支持使用预先复刻的固定音色，也支持在翻译过程中实时复刻，让翻译播报听起来像本人说外语。适用于跨语言演讲、个人主播、视频翻译等需要保留个人音色的场景。

**实时复刻**：`qwen3.8-livetranslate-flash-realtime` 和 `qwen3.5-livetranslate-flash-realtime` 在翻译过程中从输入音频复刻音色，不额外收取复刻费用；模型调用仍按 Token 用量计费。

**提前创建音色**：通过[声音复刻 API](https://help.aliyun.com/zh/model-studio/qwen-omni-voice-cloning#h2-create)提前创建音色，按 **0.01 元/个**计费，创建失败不计费；免费额度的地域、次数与有效期见[计费说明](qwen-omni-voice-cloning-user-guide.md#b819f697047nb)。使用已创建的音色翻译时，仍按模型调用的 Token 用量计费。

在 [session.update](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md#af43722339yva) 中设置以下参数启用：

-   `session.enable_voice_clone`：设置为 `true`，启用声音复刻。
    
-   `session.voice_clone_options.frequency`：控制声音复刻时机，取值如下：
    
    -   `never`：使用预先准备的固定音色，不在本次翻译过程中重新提取音色。此时 `session.voice` 需设置为用户自己的复刻音色 ID。
    -   `once`：在会话开始时从输入音频提取一次音色，本次会话后续的翻译输出复用这一音色。“一次”指提取次数，并非只生成一次译音。适合单人演讲场景。此时 `session.voice` 需设置为 `default`。
    -   `always`：每次生成翻译音频前，从输入音频重新提取音色；发言人变化时，译音的音色也随之变化。适合双人及以上对话场景。此时 `session.voice` 需设置为 `default`。
-   `session.voice`：指定输出音色，取值取决于 `frequency` 的设置。
    
    -   设置为 `default`：搭配 `frequency` 为 `once` 或 `always` 使用，复刻输入音频的音色，复刻完成前使用默认音色过渡。
    -   设置为用户复刻的音色 ID（如 `qwen-translate-vc-xxx-yyy-zzz`）：搭配 `frequency` 为 `never` 使用。需提前通过[声音复刻API](https://help.aliyun.com/zh/model-studio/qwen-omni-voice-cloning#h2-create)准备音色，`target_model` 需指定为实际使用的翻译模型。

> 当 `frequency` 为 `once` 或 `always` 时，`voice` 必须设置为 `default`，不可设置为其他预设音色，否则服务端会返回错误。

<a id="声音复刻配置示例"></a>

<a id="vc006exampleh3"></a>

### 声音复刻配置示例

使用 `qwen3.8-livetranslate-flash-realtime` 时，将对应的 `session.update` 配置替换到[快速开始](#a36e6dc44fucp)的该模型示例中。

> **说明**
>
> 使用 `qwen3.5-livetranslate-flash-realtime` 时，将示例中的 `session.output_modalities` 替换为 `session.modalities`，其余复刻参数相同。连接时需将 `model` 指定为该模型，并按[接收模型响应](#87c543412esso)中的对应说明处理响应事件。

**使用预先复刻的音色**（适合需要固定音色的场景）：

<a id="code-block-11"></a>

```json
{
    "type": "session.update",
    "session": {
        "output_modalities": ["text","audio"],
        "voice": "qwen-translate-vc-xxx-yyy-zzz",
        "translation": {
            "language": "en"
        },
        "enable_voice_clone": true,
        "voice_clone_options": {
            "frequency": "never"
        }
    }
}
```

**在当前会话中复用同一音色**（适合单人演讲）：

<a id="code-block-12"></a>

```json
{
    "type": "session.update",
    "session": {
        "output_modalities": ["text","audio"],
        "voice": "default",
        "translation": {
            "language": "en"
        },
        "enable_voice_clone": true,
        "voice_clone_options": {
            "frequency": "once"
        }
    }
}
```

**让译音跟随发言人变化**（适合多人对话）：

<a id="code-block-13"></a>

```json
{
    "type": "session.update",
    "session": {
        "output_modalities": ["text","audio"],
        "voice": "default",
        "translation": {
            "language": "en"
        },
        "enable_voice_clone": true,
        "voice_clone_options": {
            "frequency": "always"
        }
    }
}
```

<a id="通过函数计算一键部署"></a>

<a id="7727c7c1ed6du"></a>

## 通过函数计算一键部署

控制台暂不支持体验。可通过以下方式一键部署：

1.  打开我们写好的[函数计算模板](https://fcnext.console.aliyun.com/applications/create?template=qwen-livetranslate-flash-realtime@dev)，填入 API Key 和业务空间 ID，单击**创建并部署默认环境**即可在线体验。
    
    获取方式参见[获取 API Key](../../../model-api-reference/preparations/get-api-key.md#c38fb45bc6sje)和[获取业务空间 ID](../../../application-api-reference/flow-agent-api/application-call/obtain-the-app-id-and-workspace-id.md#6cc9270e83h9d)。
    
2.  等待约一分钟，在 **环境详情 > 环境信息** 中获取访问域名，**将访问域名的**`http`**改成**`https`（例如[https://qwen-livetranslate-flash-realtime.fcv3.xxx.cn-hangzhou.fc.devsapp.net/），通过该链接与模型交互。](https://qwen-livetranslate-flash-realtime.fcv3.xxx.cn-hangzhou.fc.devsapp.net/%EF%BC%89%EF%BC%8C%E9%80%9A%E8%BF%87%E8%AF%A5%E9%93%BE%E6%8E%A5%E4%B8%8E%E6%A8%A1%E5%9E%8B%E4%BA%A4%E4%BA%92%E3%80%82)
    
    > **重要**
    >
    > 此链接使用自签名证书，仅用于临时测试。首次访问时，浏览器会显示安全警告，这是预期行为，**请勿在生产环境使用**。如需继续，请按浏览器提示操作（如点击“高级” → “继续前往（不安全）”）。
    

> 如需开通访问控制权限，请跟随页面指引操作。

> 通过**资源信息**\-**函数资源**查看项目源代码。

> [函数计算](https://help.aliyun.com/zh/functioncompute/trial-quota-1)与[阿里云百炼](../../test-1/new-free-quota.md)均为新用户提供免费额度，可以覆盖简单调试所需成本，额度耗尽后按量计费。只有在访问的情况下会产生费用。

<a id="交互流程"></a>

<a id="b93454ed9e636"></a>

## 交互流程

使用 `qwen3.8-livetranslate-flash-realtime` 时，默认通过服务端断句生成响应，主要交互环节如下。事件字段详见[服务端事件](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md)。

| 阶段 | 客户端操作 | 服务端事件 |
| --- | --- | --- |
| 创建和配置会话 | 建立连接，发送 `session.update` | `session.created`、`session.updated` |
| 输入音频 | `input_audio_buffer.append` | 原文通过 `conversation.item.input_audio_transcription.delta` 增量返回，完成后返回 `conversation.item.input_audio_transcription.completed`。 |
| 接收译文与音频 | 持续接收服务端事件 | 译文通过 `response.text.delta`（仅文本）或 `response.audio_transcript.delta`（文本和音频）返回；音频通过 `response.audio.delta` 返回。`response.done` 表示一次响应完成。 |
| 结束会话 | `session.finish` | 收到 `session.finished` 后关闭连接。 |

<a id="accordion-qwen3-5-livetranslate-flash-realtime-交互流程"></a>

qwen3.5-livetranslate-flash-realtime：交互流程

实时语音翻译的交互流程遵循标准的 WebSocket 事件驱动模型。语音起止的判断方式取决于 VAD 模式或 Manual 模式（参见[3\. 输入音频与图片](qwen3-5-livetranslate-flash-realtime.md#82b7d6329836b)），下表以 VAD 模式（默认）为主线，并标注了 Manual 模式下不同的服务端事件。

<table><thead><tr><th><strong>生命周期</strong></th><th><strong>客户端事件</strong></th><th><strong>服务端事件</strong></th></tr></thead><tbody><tr><td><p>会话初始化</p></td><td><p>session.update</p><blockquote><p>会话配置</p></blockquote></td><td><p>session.created</p><blockquote><p>会话已创建</p></blockquote><p>session.updated</p><blockquote><p>会话配置已更新</p></blockquote></td></tr><tr><td><p>用户音频输入</p></td><td><p>input_audio_buffer.append</p><blockquote><p>添加音频到缓冲区</p></blockquote><p>input_image_buffer.append</p><blockquote><p>添加图片到缓冲区</p></blockquote><p>input_audio_buffer.commit</p><blockquote><p>（仅 Manual 模式）提交音频缓冲区</p></blockquote></td><td><p><strong>VAD 模式</strong>：</p><p>input_audio_buffer.speech_started</p><blockquote><p>检测到语音开始</p></blockquote><p>input_audio_buffer.speech_stopped</p><blockquote><p>检测到语音结束，服务端自动提交音频缓冲区</p></blockquote><p><strong>Manual 模式</strong>：</p><p>input_audio_buffer.committed</p><blockquote><p>客户端发送 input_audio_buffer.commit 后返回，确认音频缓冲区已提交</p></blockquote></td></tr><tr><td><p>服务端音频输出</p></td><td><p>无</p></td><td><p>response.created</p><blockquote><p>服务端开始生成响应</p></blockquote><p>response.output_item.added</p><blockquote><p>响应时有新的输出内容</p></blockquote><p>conversation.item.created</p><blockquote><p>对话中创建新的消息项</p></blockquote><p>response.content_part.added</p><blockquote><p>新的输出内容添加到assistant message</p></blockquote><p>response.text.text</p><blockquote><p>仅文本模态下增量生成的翻译文本</p></blockquote><p>response.audio_transcript.text</p><blockquote><p>音频+文本模态下增量生成的译文</p></blockquote><p>response.audio.delta</p><blockquote><p>模型增量生成的音频</p></blockquote><p>response.text.done</p><blockquote><p>仅文本模态下翻译文本完成</p></blockquote><p>response.audio_transcript.done</p><blockquote><p>音频+文本模态下译文生成完成</p></blockquote><p>response.audio.done</p><blockquote><p>音频生成完成</p></blockquote><p>response.content_part.done</p><blockquote><p>Assistant message 的文本或音频内容流式输出完成</p></blockquote><p>response.output_item.done</p><blockquote><p>Assistant message 的整个输出项流式传输完成</p></blockquote><p>response.done</p><blockquote><p>响应完成</p></blockquote></td></tr><tr><td><p>会话结束</p></td><td><p>session.finish</p><blockquote><p>通知服务端音频发送完毕</p></blockquote></td><td><p>session.finished</p><blockquote><p>服务端完成处理，会话结束</p></blockquote></td></tr></tbody></table>

> **重要**
>
> 音频发送结束后，必须发送 `session.finish` 事件并等待 `session.finished` 响应后再断开连接。如果直接关闭 WebSocket 而不发送 `session.finish`，服务端无法得知音频输入已结束，将导致最后一段语音的识别和翻译结果丢失。

<a id="api-参考"></a>

<a id="46fcc43673t0z"></a>

## API 参考

通过 AOQ 接入的流程和示例，请参见[AOQ 接入](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/livetranslate-realtime-aoq-access.md)。协议选型和参考入口请参见[API 参考](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md)。

-   [实时音视频翻译（Qwen-LiveTranslate-Realtime）](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md)。
-   [WebRTC 接入](../../../_short/livetranslate-realtime-webrtc-access-ddb4e390439cd632.md)

<a id="计费说明"></a>

<a id="e02a82e668y2c"></a>

## 计费说明

-   **Qwen3.8-LiveTranslate-Flash-Realtime、Qwen3.5-LiveTranslate-Flash-Realtime**
    -   **音频**：输入每秒音频消耗 7 Token，输出每秒音频消耗 12.5 Token。
        
        使用服务端语音检测时，按过滤后送入模型的音频时长计算，被过滤的静音不计入该时长。实际音频输入 Token 数可查看 `response.done` 事件中的 `response.usage.input_tokens_details.audio_tokens`。
        
    -   **图片**：每输入 32\*32 像素消耗 0.5 Token。 各模型的 Token 单价请参见[模型调用计费](../../test-1/model-pricing.md)。
        

**实时复刻**：`qwen3.8-livetranslate-flash-realtime` 和 `qwen3.5-livetranslate-flash-realtime` 在翻译过程中从输入音频复刻音色，不额外收取复刻费用；模型调用仍按 Token 用量计费。

**提前创建音色**：通过[声音复刻 API](https://help.aliyun.com/zh/model-studio/qwen-omni-voice-cloning#h2-create)提前创建音色，按 **0.01 元/个**计费，创建失败不计费；免费额度的地域、次数与有效期见[计费说明](qwen-omni-voice-cloning-user-guide.md#b819f697047nb)。使用已创建的音色翻译时，仍按模型调用的 Token 用量计费。

<a id="限流说明"></a>

<a id="lt-rate-limits-title"></a>

## 限流说明

模型的限流规则请参见[限流](../../get-started-with-models/rate-limit.md)。

<a id="支持的语种"></a>

<a id="4ffd192226f0s"></a>

## 支持的语种

下表中的语种代码可用于指定源语种与目标语种。

> 部分目标语种仅支持输出文本，不支持输出音频。

| 语种代码 | 语种 | 支持的输出模态 |
| --- | --- | --- |
| zh | 中文 | 音频+文本 |
| en | 英语 | 音频+文本 |
| ar | 阿拉伯语 | 音频+文本 |
| de | 德语 | 音频+文本 |
| fr | 法语 | 音频+文本 |
| es | 西班牙语 | 音频+文本 |
| pt | 葡萄牙语 | 音频+文本 |
| id | 印度尼西亚语 | 音频+文本 |
| it | 意大利语 | 音频+文本 |
| ko | 韩语 | 音频+文本 |
| ru | 俄语 | 音频+文本 |
| th | 泰语 | 音频+文本 |
| vi | 越南语 | 音频+文本 |
| ja | 日语 | 音频+文本 |
| tr | 土耳其语 | 音频+文本 |
| hi | 印地语 | 音频+文本 |
| ms | 马来语 | 音频+文本 |
| nl | 荷兰语 | 音频+文本 |
| ur | 乌尔都语 | 音频+文本 |
| nb | 挪威语 | 音频+文本 |
| sv | 瑞典语 | 音频+文本 |
| da | 丹麦语 | 音频+文本 |
| he | 希伯来语 | 音频+文本 |
| fi | 芬兰语 | 音频+文本 |
| pl | 波兰语 | 音频+文本 |
| is | 冰岛语 | 音频+文本 |
| cs | 捷克语 | 音频+文本 |
| fil | 菲律宾语 | 音频+文本 |
| fa | 波斯语 | 音频+文本 |
| yue | 粤语 | 文本 |
| el | 希腊语 | 文本 |
| af | 南非荷兰语 | 文本 |
| ast | 阿斯图里亚斯语 | 文本 |
| be | 白俄罗斯语 | 文本 |
| bg | 保加利亚语 | 文本 |
| bn | 孟加拉语 | 文本 |
| bs | 波斯尼亚语 | 文本 |
| ca | 加泰罗尼亚语 | 文本 |
| ceb | 宿务语 | 文本 |
| et | 爱沙尼亚语 | 文本 |
| gl | 加利西亚语 | 文本 |
| gu | 古吉拉特语 | 文本 |
| hr | 克罗地亚语 | 文本 |
| hu | 匈牙利语 | 文本 |
| jv | 爪哇语 | 文本 |
| kk | 哈萨克语 | 文本 |
| kn | 卡纳达语 | 文本 |
| ky | 柯尔克孜语 | 文本 |
| lv | 拉脱维亚语 | 文本 |
| mk | 马其顿语 | 文本 |
| ml | 马拉雅拉姆语 | 文本 |
| mr | 马拉地语 | 文本 |
| pa | 旁遮普语 | 文本 |
| ro | 罗马尼亚语 | 文本 |
| sk | 斯洛伐克语 | 文本 |
| sl | 斯洛文尼亚语 | 文本 |
| sw | 斯瓦希里语 | 文本 |
| tg | 塔吉克语 | 文本 |
| az | 阿塞拜疆语 | 文本 |
| uk | 乌克兰语 | 文本 |

<a id="支持的音色"></a>

<a id="0a5bde7593gdk"></a>

## 支持的音色

实时翻译支持的音色与`voice`参数取值参见[音色列表](omni-voice-list.md)。

<a id="常见问题"></a>

<a id="realtime-faq"></a>

## 常见问题

<a id="qwen-livetranslate-realtime-是否支持返回时间戳"></a>

<a id="faq-input-speech-timestamps"></a>

### Qwen-LiveTranslate-Realtime 是否支持返回时间戳？

使用服务端自动分段时，Qwen-LiveTranslate-Realtime 会返回每段输入语音的起止时间：

-   `input_audio_buffer.speech_started` 事件中的 `audio_start_ms` 表示该段语音的开始时间；
-   `input_audio_buffer.speech_stopped` 事件中的 `audio_end_ms` 表示该段语音的结束时间。

单位都是相对于输入音频起点的毫秒数。做翻译字幕时可以用这两个值把整段译文对齐到对应的原声片段。

接口不提供逐词时间戳，也不提供每句译文在译音中的起止时间。

<a id="连接着但不说话-也会计费吗"></a>

<a id="faq-silence-billing"></a>

### 连接着但不说话，也会计费吗？

保持连接本身不计费。上传的静音是否计入音频输入用量，取决于所用模式：

-   **服务端语音检测**：被服务端过滤的静音不会计入音频输入用量。
-   **Manual 模式**：客户端手动提交的静音会计入音频输入用量。

音频输入 Token 数记录在 [response.done](../../../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md) 事件中，字段位置为 `response` → `usage` → `input_tokens_details` → `audio_tokens`。模型按输入、输出 Token 计费，单价和计量规则见[计费说明](#e02a82e668y2c)。

<a id="如何迁移gummy模型到livetranslate"></a>

<a id="faq-migrate-gummy"></a>

### 如何迁移Gummy模型到Livetranslate？

`gummy-realtime-v1` 和 `qwen3.8-livetranslate-flash-realtime` 使用不同的协议，只换模型名无法完成迁移。下面以 Python SDK 输出英文字幕为例。已有的 16 kHz 单声道、16 位 PCM 录音可以直接用。

| 环节 | Gummy | LiveTranslate |
| --- | --- | --- |
| 建连与配置 | `TranslationRecognizerRealtime(..., translation_target_languages=["en"])`<br><br>`start()` | `client.audio.realtime.connect(model="qwen3.8-livetranslate-flash-realtime")`<br><br>`session.update_session(output_modalities=["text"], translation_params={"language": "en"})`<br><br>收到 `session.updated` 后开始发音频。 |
| 发送音频 | `send_audio_frame(data)` | `session.append_audio(data)` |
| 显示译文 | `on_event(..., translation_result, ...)`<br><br>`translation_result.get_translation("en").text` | `session.events()`<br><br>`response.text.delta`<br><br>边发音频边读事件，把每段 `delta` 追加到字幕末尾。 |
| 结束会话 | `stop()` | `session.end_session()`<br><br>收完最后一句字幕，等 `session.finished` 到达后关闭连接。 |

<a id="accordion-python-示例-将录音翻译成英文字幕"></a>

Python 示例：将录音翻译成英文字幕

用北京地域的 API Key 设置 `DASHSCOPE_API_KEY`，用同一业务空间的 ID 设置 `DASHSCOPE_WORKSPACE`。把示例保存为 `subtitles.py`，把录音保存为 `input.wav`，然后运行：

<a id="code-block-14"></a>

```bash
python -m pip install dashscope==2.0.2
python subtitles.py input.wav
```

<a id="code-block-15"></a>

```python
import os
import sys
import time
import wave
from concurrent.futures import ThreadPoolExecutor

import dashscope


def send_audio(session, recording):
    while chunk := recording.readframes(1600):
        session.append_audio(chunk)
        time.sleep(len(chunk) / 32000)
    session.end_session()


def translate(path):
    client = dashscope.Client(api_key=os.environ["DASHSCOPE_API_KEY"],
                              workspace=os.environ["DASHSCOPE_WORKSPACE"],
                              region="cn-beijing")
    with wave.open(path, "rb") as recording:
        if (recording.getframerate(), recording.getnchannels(), recording.getsampwidth()) != (16000, 1, 2):
            raise ValueError("需要 16 kHz、单声道、16 位 PCM WAV 文件")
        with client.audio.realtime.connect(model="qwen3.8-livetranslate-flash-realtime", timeout=30) as session:
            events = session.events()
            for event in events:
                if event["type"] == "session.created":
                    session.update_session(output_modalities=["text"], translation_params={"language": "en"})
                elif event["type"] == "session.updated":
                    break
                elif event["type"] == "error":
                    raise RuntimeError(event["error"])
            else:
                raise RuntimeError("会话在配置完成前关闭")

            with ThreadPoolExecutor(max_workers=1) as pool:
                sender = pool.submit(send_audio, session, recording)
                try:
                    for event in events:
                        kind = event["type"]
                        if kind == "response.text.delta":
                            print(event["delta"], end="", flush=True)
                        elif kind == "response.text.done":
                            print(flush=True)
                        elif kind == "response.done" and event["response"]["status"] != "completed":
                            raise RuntimeError(event["response"].get("status_details"))
                        elif kind == "error":
                            raise RuntimeError(event["error"])
                        elif kind == "session.finished":
                            break
                    else:
                        raise RuntimeError("未收到 session.finished")
                except BaseException:
                    session.close()
                    raise
                sender.result()


if __name__ == "__main__":
    translate(sys.argv[1])
```

**直接使用 WebSocket**

1.  **连接地址**　Gummy 使用 `/api-ws/v1/inference`。LiveTranslate 使用 `/api-ws/v1/realtime?model=qwen3.8-livetranslate-flash-realtime`。
2.  **发送音频**　使用 Gummy 时，直接发送二进制帧。使用 LiveTranslate 时，把 PCM 编成 Base64，放进 `input_audio_buffer.append` 事件的 `audio` 字段。
3.  **接收译文**　使用 Gummy 时，从 `result-generated` 读取译文。使用 LiveTranslate 时，从 `response.text.delta` 读取 `delta`，逐段追加到字幕末尾。

音频发完后发送 `session.finish`，收到 `session.finished` 后关闭连接。 [完整示例](#a36e6dc44fucp)

<a id="rpm-限制什么-是否限制同时保持的连接总数"></a>

<a id="faq-realtime-rate-limits"></a>

### RPM 限制什么？是否限制同时保持的连接总数？

RPM 限制每分钟的 WebSocket 建连请求次数。同一连接内的多轮响应不重复计数；重连计为新请求。目前没有单独限制同时保持的连接总数。

建连时，若 WebSocket 以 `1007` 关闭，且原因为 `Requests rate limit exceeded, please try again later.`，说明触发了请求速率限流。降低建连频率，并采用指数退避重连。

<a id="翻译中断后如何恢复"></a>

<a id="faq-livetranslate-reconnect"></a>

### 翻译中断后如何恢复？

收到 `no semantic result after merged audio exceeded 60s` 并断开 WebSocket 连接时，需要新建会话后继续翻译：

1.  停止向旧连接发送音频。
2.  重新建立连接，发送 `session.update`，恢复目标语种、输出模态等配置。
3.  收到 `session.updated` 后，再继续发送音频。

参数错误且连接未断开时，修正请求后可继续使用原连接。使用 `dashscope.Client()` 时，还需[恢复事件接收](../../../_short/realtime-websocket-python-sdk-qwen-livetranslate-8af00207378f749b.md#model-qwen-livetranslate-realtime-lt-sdk-error-receive)。

![](data:image/png;base64,)
