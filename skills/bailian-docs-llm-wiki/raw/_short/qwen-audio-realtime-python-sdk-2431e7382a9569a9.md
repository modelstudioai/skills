---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-python-sdk
---

# Qwen-Audio-Realtime Python SDK

通过 DashScope Python SDK 与 Qwen-Audio-Realtime 实时对话，流式上传 PCM 音频并接收文本与语音应答。

<a id="前提条件"></a>

## 前提条件

-   Python 3.9 及以上，并按[安装 Python SDK](../model-api-reference/preparations/install-sdk.md) 将 `dashscope` 升级到 2.1.7 及以上：
    
    <a id="code-block"></a>
    
    ```bash
    python -m pip install -U "dashscope>=2.1.7"
    ```
    
-   将环境变量 `DASHSCOPE_API_KEY` 设为[API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。使用业务空间专属域名时，再把 `DASHSCOPE_WORKSPACE` 设为同地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)。
    
-   准备 16 kHz、16 位小端、单声道裸 PCM 音频文件 `input.pcm`，不是 WAV 或 MP3。可用 FFmpeg 转换录音：
    
    <a id="code-block-2"></a>
    
    ```bash
    ffmpeg -i input.wav -ar 16000 -ac 1 -f s16le input.pcm
    ```
    

适用模型：`qwen-audio-3.1-realtime-plus`、`qwen-audio-3.1-realtime-flash`、`qwen-audio-3.0-realtime-plus`、`qwen-audio-3.0-realtime-flash`。交互模式、音色和会话参数取值见[模型使用说明](../model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-realtime-user-guides.md)。

<a id="接口地址"></a>

## 接口地址

| 接入方式 | WebSocket 地址 |
| --- | --- |
| 业务空间专属域名（华北2（北京）） | `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime` |
| 业务空间专属域名（新加坡） | `wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime` |

可以使用 `connect(..., ws_url=...)` 显式指定请求地址。连接地址与地域见 [WebSocket 接入](../model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-websocket-access.md)。

<a id="快速开始"></a>

## 快速开始

本示例以华北2（北京）为例，使用 `qwen-audio-3.1-realtime-plus` 和音色 `longanqian_v3.1`。将 `enable_turn_detection` 设为 `False`，使用 Push-to-Talk 模式，由客户端提交音频并请求模型生成一轮回答。

<a id="调用流程"></a>

### 调用流程

1.  建立连接后，先接收 `session.created`，再调用 `update_session()` 配置会话。
2.  收到 `session.updated` 后，按实时节奏调用 `append_audio()`，每 100 ms 发送一帧 3200 字节的 PCM 音频。
3.  音频发送完毕后，调用 `commit()` 提交缓冲区，再调用 `create_response()` 请求回答。
4.  接收并解码 `response.audio.delta` 中的回复音频。收到 `response.done` 后检查 `response.status`；`completed` 表示本轮正常完成。

<a id="运行示例"></a>

### 运行示例

将以下代码保存为 `example.py`，把 `input.pcm` 放在当前目录，运行 `python example.py`。脚本在终端输出用户转写和模型回复的字幕，并将回复音频保存为 `output.pcm`（24 kHz、16 位小端、单声道 PCM）。

<a id="code-block-3"></a>

```python
import base64
import time
from pathlib import Path

from dashscope import Client

pcm = Path("input.pcm").read_bytes()
reply = bytearray()

with Client() as client:  # 读取 DASHSCOPE_API_KEY / DASHSCOPE_WORKSPACE
    with client.audio.realtime.connect(
        model="qwen-audio-3.1-realtime-plus",
    ) as session:
        if session.recv_event()["type"] != "session.created":
            raise RuntimeError("未收到 session.created")

        session.update_session(
            ["text", "audio"],
            voice="longanqian_v3.1",
            input_audio_format="pcm",
            output_audio_format="pcm",
            enable_turn_detection=False,
            input_audio_transcription_model="fun-asr",
            transcription_params={"language": "zh"},
            instructions="请用简洁的中文回答。",
        )
        while session.recv_event()["type"] != "session.updated":
            pass

        for offset in range(0, len(pcm), 3200):
            session.append_audio(pcm[offset : offset + 3200])
            time.sleep(0.1)

        session.commit()
        session.create_response(modalities=["text", "audio"])

        while True:
            event = session.recv_event()
            if event is None:
                raise RuntimeError("连接在 response.done 之前关闭")
            kind = event["type"]
            if kind == "response.audio.delta":
                reply.extend(base64.b64decode(event["delta"], validate=True))
            elif kind == "response.audio_transcript.done":
                print("助手：", event.get("transcript"))
            elif kind == "conversation.item.input_audio_transcription.completed":
                print("用户：", event.get("transcript"))
            elif kind == "response.done":
                status = event["response"]["status"]
                if status != "completed":
                    raise RuntimeError(f"回答未正常完成：{status}")
                break

Path("output.pcm").write_bytes(bytes(reply))
```

<a id="音频发送节奏"></a>

### 音频发送节奏

按音频的播放速率分帧发送，不要一次性发送整段录音或加速发送。示例每帧为 100 ms（3200 字节）；要降低首包延迟，可改为每帧 20～40 ms（640～1280 字节），并相应缩短发送间隔。

<a id="复用连接"></a>

### 复用连接

多轮 Push-to-Talk 对话可复用同一条连接。每轮依次发送音频、调用 `commit()`、调用 `create_response()`，收到 `response.done` 后再开始下一轮。

<a id="请求参数"></a>

## 请求参数

<a id="建立连接"></a>

### 建立连接

调用 `client.audio.realtime.connect()` 创建会话对象。进入 `with` 语句或调用会话对象的 `connect()` 后才发起 WebSocket 握手。模型 ID 以 `qwen-audio-` 开头时，SDK 自动选择 Qwen-Audio 协议；该入口与 Qwen-Omni-Realtime 共用 WebSocket 传输，无需另装 SDK 或创建其他资源类。

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `model` | `str` | 必填。模型 ID，以 `qwen-audio-` 开头时自动使用 Qwen-Audio 协议。 |
| `ws_url` | `str` | 完整 WebSocket 地址。省略时按 `workspace` 与 `region` 构造。 |
| `api_key`、`workspace` | `str` | 默认读取 `DASHSCOPE_API_KEY` 与 `DASHSCOPE_WORKSPACE`。 |
| `timeout` | `float` | 建连与读写超时（秒），默认取 `Client` 配置。 |
| `headers` | `Mapping[str, str]` | 附加请求头，同名覆盖 SDK 默认头。 |
| `connector` | `Callable` | 自定义建连函数，用于代理或测试场景。 |

<a id="配置会话"></a>

### 配置会话

收到 `session.created` 后，调用 `update_session()` 配置音色、VAD 和转写等选项。第一个位置参数是 `output_modalities`，其余参数按名称传入。SDK 仅发送本次传入的字段；首次更新时，未传入的配置沿用服务端默认值。

| 参数 | 协议字段 | 说明 |
| --- | --- | --- |
| `output_modalities` | `modalities` | `["text"]` 或 `["text", "audio"]`，默认 `["text", "audio"]`。 |
| `voice` | `voice` | 3.1 默认 `longanqian_v3.1`，3.0 默认 `longanqian`。仅第一次 `session.update` 可设置，可选音色见[模型使用说明](../model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-realtime-user-guides.md#fc60h311)。 |
| `input_audio_format`、`output_audio_format` | 同名 | 固定 `"pcm"`。输入 16 kHz、输出 24 kHz，均为 16 位小端单声道，不通过参数协商。 |
| `enable_turn_detection=False` | `turn_detection: null` | 切换为 Push-to-Talk 手动模式。默认开启 `server_vad`。 |
| `turn_detection_type` | `turn_detection.type` | `server_vad`（默认）、`smart_turn`、`smart_turn_v2`。 |
| `turn_detection_threshold` | `turn_detection.threshold` | 灵敏度，范围 `[-1.0, 1.0]`，默认 `0.5`。 |
| `turn_detection_silence_duration_ms` | `turn_detection.silence_duration_ms` | 静音判定，范围 `[200, 6000]`，默认 `800`，仅 `server_vad` 生效。 |
| `turn_detection_param` | 合并进 `turn_detection` | 例如 `{"voiceprint_audio_urls": [...]}`，声纹 URL 仅第一次 `session.update` 生效。 |
| `enable_input_audio_transcription` | `input_audio_transcription` | 是否开启输入转写。 |
| `input_audio_transcription_model` | `input_audio_transcription.model` | 默认 `"fun-asr"`。 |
| `transcription_params` | 合并进 `input_audio_transcription` | 3.1 用 `{"language": "zh"}` 指定输入音频源语种，可选语言代码见[客户端事件](../model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md#fc65a1b2c3d5f)。 |
| `**kwargs` | 合并进 `session` | 协议演进扩展字段，与显式参数同名时以 kwargs 为准，显式 `False`、`0` 等假值原样下发。 |

<a id="扩展会话配置"></a>

### 扩展会话配置

以下参数通过 `**kwargs` 传入 `update_session()`。

| 参数 | 说明 |
| --- | --- |
| `instructions` | 系统指令，设定角色与回答风格。 |
| `speech_rate` | 语速，范围 `[0.5, 2.0]`，默认 `1.0`。 |
| `enable_speech_emotion` | 是否开启情绪增强，默认 `true`。 |
| `output_audio` | 输出音频配置，3.1 用 `{"language": "zh"}` 指定语音输出的目标语种，不改变回复文本的语种。 |
| `max_history_turns` | 最大历史轮数，范围 `[1, 50]`，默认 `20`。 |
| `enable_search`、`search_options` | 是否开启联网搜索（默认 `false`）及搜索配置，例如 `{"enable_source": true}`。 |
| `tools` | Function Calling 工具定义列表。 |

<a id="配置限制与生效确认"></a>

### 配置限制与生效确认

-   **首次发送音频前**：设置 `voice` 和 `turn_detection`。`voice` 只在第一次 `session.update` 时设置；对话开始后再修改音色或 VAD，服务端可能忽略修改或返回 `invalid_request_error`。
-   **查看生效配置**：`session.created` 包含服务端默认配置，`session.updated` 只回显本次生效的字段。关闭 VAD 时，`session.updated` 不回显 `turn_detection`。
-   **音频格式**：在 `input_audio_format` 和 `output_audio_format` 中传入字符串 `"pcm"`。不要用 `input_audio_config={"type": "pcm", "sample_rate": 16000}` 替代：它会生成嵌套 `audio` 结构，与 Qwen-Audio 所需的顶层字段不同。Omni 3.8 的嵌套格式，以及 Omni 的 VAD 类型、输入转写默认模型和音色，见 [Qwen-Omni-Realtime Python SDK](realtime-websocket-python-sdk-qwen-omni-realtime-e50924065f85dda8.md)。

<a id="关键接口"></a>

## 关键接口

<a id="发送和接收事件"></a>

### 发送和接收事件

`recv_event()` 返回已解析的事件字典，连接正常关闭时返回 `None`。要连续接收事件，请遍历 `session.events()`。

| 方法 | 协议事件 | 说明 |
| --- | --- | --- |
| `update_session(...)` | `session.update` | 更新会话配置，由 `session.updated` 确认生效。 |
| `append_audio(bytes \| str)` | `input_audio_buffer.append` | 发送音频，`bytes` 自动 Base64 编码，也可传入已编码的 Base64 字符串。 |
| `commit()` | `input_audio_buffer.commit` | 手动模式提交音频缓冲区。 |
| `clear_appended_audio()` | `input_audio_buffer.clear` | 清空尚未提交的音频缓冲区。 |
| `create_item(item, previous_item_id=...)` | `conversation.item.create` | 添加对话历史或工具结果。 |
| `retrieve_item(item_id)`、`delete_item(item_id)` | `conversation.item.retrieve`、`.delete` | 查询或删除对话项。 |
| `create_response(modalities=..., **kwargs)` | `response.create` | 请求模型生成回答，`**kwargs` 合并进 `response` 节点。 |
| `cancel_response()` | `response.cancel` | 取消当前回答，保留会话。 |
| `send_event({...})` | 任意 | 发送原始事件，SDK 自动补充 `event_id`。 |
| `recv_event()`、`events()` | — | 阻塞读取一个事件（正常关闭返回 `None`），或迭代事件流。 |
| `close()` | — | 标准 WebSocket Close（1000），最多等待在途发送 1 秒、再等待 Close 握手 1 秒，超时强制释放，可重复调用。 |

仅在 Push-to-Talk 模式下使用 `commit()` 和 `clear_appended_audio()`。当前回答仍在生成时，不要再次调用 `create_response()`。

<a id="播放回复音频"></a>

### 播放回复音频

使用 `base64.b64decode(event["delta"])` 解码 `response.audio.delta`，再将 PCM 写入播放器或文件。按 24 kHz、16 位小端、单声道播放，每 100 ms 对应 4800 字节；按 16 kHz 播放会变慢，按 48 kHz 播放会变快。

<a id="关闭连接"></a>

### 关闭连接

`response.done` 表示一轮回答结束，不表示会话关闭。单轮问答在收到 `response.done` 后调用 `close()`；多轮问答由应用决定何时退出接收循环，例如用户挂断或达到所需轮次。不要等待 `session.finished`，也不要调用 `end_session()`，后者会抛出 `NotImplementedError`。如果连接在回答结束前断开，`recv_event()` 和 `events()` 会抛出 `APIConnectionError`。

<a id="连续对话"></a>

## 连续对话

<a id="使用-server-vad"></a>

### 使用 Server VAD

在 `update_session()` 中启用 `server_vad`。服务端检测到用户说完后，会自动提交音频并触发回答，客户端不需要为每轮调用 `commit()` 或 `create_response()`。将发送和接收放在不同线程中，避免接收阻塞时中断音频上传。

<a id="code-block-4"></a>

```python
import base64
import threading
import time


def stream_frames(session, frames, stopped):
    for frame in frames:
        if stopped.is_set():
            return
        session.append_audio(frame)
        time.sleep(0.1)


def conversation(client, frames):
    with client.audio.realtime.connect(
        model="qwen-audio-3.1-realtime-plus",
    ) as session:
        session.recv_event()  # session.created
        session.update_session(
            ["text", "audio"],
            voice="longanqian_v3.1",
            input_audio_format="pcm",
            output_audio_format="pcm",
            enable_turn_detection=True,
            turn_detection_type="server_vad",
            input_audio_transcription_model="fun-asr",
            transcription_params={"language": "zh"},
            instructions="你是一个实时语音助手。",
        )
        stopped = threading.Event()
        sender = threading.Thread(
            target=stream_frames,
            args=(session, frames, stopped),
            daemon=True,
        )
        sender.start()
        try:
            for event in session.events():
                kind = event["type"]
                if kind == "response.audio.delta":
                    pcm = base64.b64decode(event["delta"], validate=True)
                    play(pcm)  # 写入 24 kHz 播放器
                elif kind == "response.audio_transcript.done":
                    print("回答：", event.get("transcript"))
                elif kind == "conversation.item.input_audio_transcription.completed":
                    print("用户：", event.get("transcript"))
                elif kind == "input_audio_buffer.speech_started":
                    print("检测到语音开始")
                elif kind == "input_audio_buffer.speech_stopped":
                    print("检测到语音结束")
                elif kind == "response.done":
                    print("本轮结束：", event["response"]["status"])
        finally:
            stopped.set()
            session.close()
            sender.join(timeout=2)
```

<a id="识别对话轮次"></a>

### 识别对话轮次

示例中的 `frames` 是按实时发送节奏切分的 PCM 帧序列，`play()` 是应用提供的播放函数。以 `response.done` 判断每轮是否结束；需要区分音频属于哪一轮回答时，读取事件中的 `response_id`。

<a id="function-calling"></a>

## Function Calling

<a id="注册工具并回传结果"></a>

### 注册工具并回传结果

1.  通过 `update_session(..., tools=[...])` 注册工具。
2.  收到 `response.function_call_arguments.done` 后，解析并校验 `arguments`（完整的 JSON 字符串），再执行工具。
3.  使用事件中的 `call_id`，通过 `create_item()` 回传 `function_call_output`。收到本轮的 `response.done` 后，再调用 `create_response()`，让模型根据工具结果生成回答。

以下片段使用固定的示例结果演示如何回传。实际接入时请在事件循环中处理函数调用事件，并替换为工具执行结果。

<a id="code-block-5"></a>

```python
call = session.recv_event()
if call["type"] == "response.function_call_arguments.done":
    session.create_item(
        {
            "type": "function_call_output",
            "call_id": call["call_id"],
            "output": '{"temperature": 18, "condition": "晴"}',
        },
    )
    while True:
        event = session.recv_event()
        if event is None:
            raise RuntimeError("连接在 response.done 之前关闭")
        if event["type"] == "response.done":
            break
    session.create_response(modalities=["text", "audio"])
```

联网搜索通过 `enable_search=True` 开启，不需要自定义工具。

<a id="事件与错误"></a>

## 事件与错误

<a id="常用事件"></a>

### 常用事件

完整事件字段见[客户端事件](../model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md)与[服务端事件](../model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-server-events.md)。

| 分组 | 事件 |
| --- | --- |
| 会话 | `session.created`、`session.updated` |
| 音频缓冲 | `input_audio_buffer.speech_started`、`.speech_stopped`、`.committed`、`.cleared` |
| 输入转写 | `conversation.item.input_audio_transcription.delta`、`.completed`、`.failed` |
| 对话项 | `conversation.item.created`、`.retrieved`、`.deleted` |
| 回答 | `response.created`、`response.output_item.added`、`.done`、`response.content_part.added`、`.done` |
| 文本与字幕 | `response.text.delta`、`.done`、`response.audio_transcript.delta`、`.done` |
| 语音数据 | `response.audio.delta`（Base64 PCM）、`response.audio.done` |
| Function Call | `response.function_call_arguments.delta`、`.done` |
| 结束 | `response.done`，`status` 为 `completed`、`cancelled` 或 `failed` |
| smart\_turn | `conversation.item.ambient_audio_transcription.delta`、`.completed` |
| 声纹 | `voiceprint_audio_list.in_progress`、`.completed`、`.failed` |
| 错误 | `error` |

<a id="更新输入转写"></a>

### 更新输入转写

收到 `conversation.item.input_audio_transcription.delta` 时，用 `text`（确定文本）和 `stash`（暂存文本）替换当前显示，不要逐条累加。收到 `.completed` 时，以该事件的最终转写为准。`smart_turn` 模式下的环境音转写（`conversation.item.ambient_audio_transcription.*`）不写入会话上下文。

<a id="处理服务端错误"></a>

### 处理服务端错误

SDK 将服务端 `error` 事件转为 `DashScopeError` 或其子类。排查时可以从异常读取 `request_id`。

-   **可恢复错误**（`error.type == "invalid_request_error"`）：连接仍可用，修正请求后可以继续。
-   **致命错误**（如 `server_error`）：SDK 会关闭连接。

<a id="code-block-6"></a>

```python
from dashscope import DashScopeError

try:
    while True:
        event = session.recv_event()
        if event is None:
            break
        print(event["type"])
except DashScopeError as error:
    print(type(error).__name__, error.request_id, error)
```

<a id="排查-websocket-握手失败"></a>

### 排查 WebSocket 握手失败

以下错误发生在 HTTP 握手阶段，尚未建立会话。

| 现象 | 原因 |
| --- | --- |
| `400 BadRequest.IllegalEndpoint` | 业务空间专属 Key 用了共享网关，或业务空间域名无效。 |
| `401 InvalidApiKey` | Key 与地域或业务空间不匹配，或 Key 已失效。 |
| `403` | Key 没有该模型或业务空间的访问权限。 |
