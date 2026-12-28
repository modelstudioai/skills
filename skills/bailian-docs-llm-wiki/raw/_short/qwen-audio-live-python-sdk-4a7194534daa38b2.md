---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-live-python-sdk
---

# Qwen-Audio-Live Python SDK

通过 DashScope Python SDK 建立 Qwen-Audio-Live 全双工语音会话，流式上传音频、处理任务委托并接收回复字幕与语音。

<a id="前提条件"></a>

## 前提条件

-   Python 3.9 及以上，并按[安装 Python SDK](../model-api-reference/preparations/install-sdk.md) 将 `dashscope` 升级到 2.1.7 及以上：
    
    <a id="code-block"></a>
    
    ```bash
    python -m pip install -U "dashscope>=2.1.7"
    ```
    
-   将环境变量 `DASHSCOPE_API_KEY` 设为[API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)，`DASHSCOPE_WORKSPACE` 设为同地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)。Qwen-Audio-Live 仅支持业务空间专属域名，两者须属于同一地域。
    
-   准备 16 kHz、16 位小端、单声道裸 PCM 音频文件 `input.pcm`。可用 FFmpeg 转换录音：
    
    <a id="code-block-2"></a>
    
    ```bash
    ffmpeg -i input.wav -ar 16000 -ac 1 -f s16le input.pcm
    ```
    

<a id="接口地址"></a>

## 接口地址

| 地域 | WebSocket 地址 |
| --- | --- |
| 华北2（北京） | `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/live` |
| 新加坡 | `wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/live` |

`connect()` 的 `model` 是入口路由，固定为 `qwen-audio-3.1-live`；前台语音模型在 `update_session()` 的 `model` 中另行指定，两者独立。

Qwen-Audio-Live 使用 `/api-ws/v1/live` 协议接入，连接与鉴权见 [WebSocket 接入](../model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md)，能力与限制见 [Qwen-Audio-Live](../model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md)。

<a id="快速开始"></a>

## 快速开始

本示例使用华北2（北京）的接入地址，前台语音模型为 `qwen-audio-3.1-realtime-flash`。设置 `delegation={"type": "none"}`，由前台模型直接回答，不委托任务。

<a id="调用流程"></a>

### 调用流程

1.  通过 `client.audio.live.connect()` 建立连接，调用 `update_session()` 配置会话。
2.  收到 `session.updated` 后，每 100 ms 调用一次 `append_audio()`，发送一帧 3200 字节的 PCM 音频。同时接收转写和回复音频。
3.  示例在录音末尾补 10 秒静音，然后调用 `end_session()` 挂断。继续接收事件，直到收到 `session.closed`。

<a id="运行示例"></a>

### 运行示例

将以下代码保存为 `example.py`，运行 `python example.py input.pcm`。脚本在终端输出用户转写和模型回复的字幕，并将回复音频保存为 `reply_live.pcm`（24 kHz、16 位小端、单声道 PCM）。

<a id="code-block-3"></a>

```python
import base64
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event

from dashscope import Client

FRAME_BYTES = 3200  # 100 ms 的 16 kHz/16 bit/单声道 PCM


def upload(session, pcm, stopped):
    try:
        for offset in range(0, len(pcm), FRAME_BYTES):
            frame = pcm[offset : offset + FRAME_BYTES].ljust(FRAME_BYTES, b"\0")
            session.append_audio(frame)
            if stopped.wait(0.1):
                return
        if not stopped.is_set():
            session.end_session()  # 挂断后主线程继续接收 session.closed
    except Exception:
        session.cancel()  # 发送失败时立即断开，唤醒接收方
        raise


def main(input_path):
    pcm = Path(input_path).read_bytes()
    if not pcm or len(pcm) % 2:
        raise ValueError("input.pcm 需为非空、偶数字节的 PCM16LE")
    pcm += bytes(16000 * 2 * 10)  # 录音结束后补 10 秒静音
    stopped = Event()
    reply = bytearray()
    with Client() as client:  # 读取 DASHSCOPE_API_KEY / DASHSCOPE_WORKSPACE
        with client.audio.live.connect(
            model="qwen-audio-3.1-live",
            ws_url=(
                f"wss://{client.config.workspace}.cn-beijing"
                ".maas.aliyuncs.com/api-ws/v1/live"
            ),
            timeout=30,
        ) as session:
            session.update_session(
                model="qwen-audio-3.1-realtime-flash",
                delegation={"type": "none"},
                instructions="用简洁中文回答用户的语音问题。",
                input_audio_format="pcm",
                output_audio_format="pcm",
            )
            with ThreadPoolExecutor(max_workers=1) as pool:
                sender = None
                try:
                    for event in session.events():
                        kind = event["type"]
                        if kind == "session.updated" and sender is None:
                            sender = pool.submit(upload, session, pcm, stopped)
                        elif kind == "session.input_transcript.delta":
                            print(f"\n[用户] {event['delta']}", flush=True)
                        elif kind == "session.output_transcript.delta":
                            print(event["delta"], end="", flush=True)
                        elif kind == "session.output_audio.delta":
                            reply.extend(base64.b64decode(event["delta"], validate=True))
                        elif kind == "error":
                            raise RuntimeError(event.get("error"))
                        elif kind == "session.closed":
                            if event.get("reason") != "close_requested":
                                raise RuntimeError(f"会话提前结束：{event.get('reason')}")
                            print("\n关闭原因：", event.get("reason"))
                            break
                finally:
                    stopped.set()
                    session.close()
                if sender is not None:
                    sender.result()  # 上抛发送线程的异常
    Path("reply_live.pcm").write_bytes(bytes(reply))


if __name__ == "__main__":
    main(sys.argv[1])
```

<a id="收发音频"></a>

### 收发音频

在独立线程中发送音频，让事件接收循环在等待服务端响应时不阻塞上传。SDK 不会自动控制发送速率或补偿发送抖动，应用需要按音频的播放速率持续发送。

示例使用固定静音时长，可能截断尚未结束的回复。实际通话中，在用户挂断时调用 `end_session()`，不要依赖固定延时结束会话。

<a id="请求参数"></a>

## 请求参数

<a id="建立连接"></a>

### 建立连接

`client.audio.live.connect()` 创建会话对象。进入 `with` 语句或显式调用会话对象的 `connect()` 时，SDK 才发起 WebSocket 握手。

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `model` | `str` | 必填。入口路由模型，固定 `qwen-audio-3.1-live`，只用于拼接 URL，不是前台语音模型。 |
| `ws_url` | `str` | 完整 `/api-ws/v1/live` 地址。省略时使用 SDK 默认的 `/api-ws/v1/realtime` 路径，Live 场景必须显式传入。 |
| `api_key`、`workspace` | `str` | 默认读取 `DASHSCOPE_API_KEY` 与 `DASHSCOPE_WORKSPACE`，须与接口地址同地域。 |
| `timeout` | `float` | 建连与读写超时（秒），默认取 `Client` 配置。 |
| `headers` | `Mapping[str, str]` | 附加请求头，同名覆盖 SDK 默认头。 |
| `connector` | `Callable` | 自定义建连函数，用于代理或测试场景。 |

<a id="配置会话"></a>

### 配置会话

调用 `update_session()` 设置前台模型和委托方式。`model` 和 `delegation` 为必填参数，其他字段仅在传入时发送。收到 `session.updated` 后再发送音频。

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `model` | `str` | 必填。前台语音模型：`qwen-audio-4.0-realtime-preview` 或 `qwen-audio-3.1-realtime-flash`。传入不支持的模型会收到可恢复的 `invalid_request_error`，错误信息中列出当前可用的前台模型。 |
| `delegation` | `dict` | 必填。任务执行方式，取值见下表。 |
| `instructions` | `str` | 前台系统提示词。省略时使用内置提示词，填写后覆盖。 |
| `voice` | `str` | 音色 ID，默认 `yunshu`，推荐 `zhixia`。可选 `zhixia`、`yunshu`、`xiaoman`、`wanfeng`、`qingyou`、`poxiao`、`maiya`、`wulong`、`xuesong`，须由所选前台模型支持。 |
| `turn_detection` | `dict` | 双工对话传 `{"type": "duplex"}`，且前台模型须为 `qwen-audio-4.0-realtime-preview`。 |
| `input_audio_format`、`output_audio_format` | `str` | 固定 `"pcm"`，其他取值 SDK 直接拒绝。输入 16 kHz、输出 24 kHz，均为 16 位小端单声道，不通过参数协商。 |
| `modalities` | `list[str]` | 输出模态，默认 `["text", "audio"]`。 |
| `tools` | `list[dict]` | 前台函数定义（`type="function"` 加 `name`、`description`、`parameters`），默认空。 |
| `tts`、`context`、`input_audio_transcription` | `dict` | TTS 扩展、上下文与输入转写配置。上下文压缩可省略，例如 `{"compaction": {"enabled": False, "mode": "local"}}`。 |
| `transport` | `dict` | 省略或空对象使用 WebSocket。`rtc`、`aoq` 的媒体连接由对应接入方式处理，本 SDK 只承载控制 WebSocket。 |
| `parameters` | `dict` | 透传合并进 `session` 节点的扩展字段，不得与上述已命名参数同名。 |
| `event_id` | `str` | 自定义事件 ID（1~128 字符），省略时自动生成。 |

<a id="选择委托模式"></a>

### 选择委托模式

通过 `delegation.type` 指定由谁执行任务。

| `type` | 说明 |
| --- | --- |
| `none` | 不委托，前台模型直接回答。 |
| `responses` | 由后台 Responses 模型执行任务，必须同时提供非空的 `delegation.responses.model`（例如 `qwen4-max`），可选 `instructions`、`tools`。 |
| `client` | 应用自行执行任务，通过 `session.delegation.created` 接收任务并回传结果。 |

非 `responses` 模式携带 `delegation.responses` 会被 SDK 拒绝。

<a id="关键接口"></a>

## 关键接口

<a id="发送和接收事件"></a>

### 发送和接收事件

发送方法返回 `event_id`（`str`），仅表示 SDK 已写入该事件。要确认服务端是否已处理，请读取对应的服务端事件。

| 方法 | 协议事件 | 说明 |
| --- | --- | --- |
| `update_session(...)` | `session.update` | 配置会话，由 `session.updated` 确认。 |
| `append_audio(bytes \| str)` | `session.input_audio.append` | 发送一帧 PCM，`bytes` 自动 Base64 编码；要求非空、偶数字节的 PCM16LE。 |
| `mute_input_audio()`、`unmute_input_audio()` | `session.input_audio.mute`、`.unmute` | 将后续输入替换为静音或恢复输入，只影响上行，不重放静音期间的音频，也不是挂断。 |
| `create_session_item(item)` | `session.item.create` | 提交用户文本或回传前台函数结果。 |
| `submit_function_output(call_id, output)` | `session.item.create` | 以 `function_call_output` 回传前台函数结果，`output` 非字符串时自动 JSON 序列化。 |
| `append_thinking(content, *, delegation_id)` | `session.thinking.append` | 回传任务进度。 |
| `append_instruction(content, *, delegation_id, task_id=None)` | `session.instruction.append` | 提供需要用户补充的问题。 |
| `append_commentary(content=None, *, delegation_id=None, error=None)` | `session.commentary.append` | 回传任务结果或业务错误；不带 `delegation_id` 时用于提交用户文本。 |
| `create_response_item(item)` | `response.item.create` | Responses 模式下缓存下一个后台任务的输入。 |
| `create_response(response=None)` | `response.create` | 发起后台任务，或请求前台模型回复。 |
| `end_session()` | `session.close` | 挂断，继续接收直到 `session.closed`。 |
| `send_event({...})` | 任意 | 发送原始事件，自动补充 `event_id`。 |
| `recv_event()`、`events()` | — | 阻塞读取一个事件，或迭代事件流；`events()` 在 `session.closed` 后结束。 |
| `close()`、`cancel()` | — | `close()` 是标准 WebSocket Close，最多等待在途发送 1 秒、再等待 Close 握手 1 秒，超时强制释放，可重复调用；`cancel()` 立即中止连接，不做 Close 握手，服务端不会返回 `session.closed`。 |

`append_thinking()`、`append_instruction()` 和 `append_commentary()` 可指定会话时间窗。`start_ms` 和 `end_ms` 必须成对传入，均为有限的非负数，且 `end_ms >= start_ms`。

<a id="结束会话"></a>

### 结束会话

正常挂断时调用 `end_session()`，继续接收事件，收到 `session.closed` 后再调用 `close()`。挂断请求发出后，只允许再次发送 `session.close`；重复调用返回同一个 `event_id`，发送其他事件会抛出 `RuntimeError`。

可通过会话对象的 `session_id` 查看会话 ID，`last_message` 查看最近一条事件，`close_reason` 查看 `session.closed` 中的 `reason`。

<a id="事件与错误"></a>

## 事件与错误

<a id="常用事件"></a>

### 常用事件

事件字段详见[客户端事件](../model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md)和[服务端事件](../model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-server-events.md)。

| 事件 | 说明 |
| --- | --- |
| `session.created`、`session.updated` | 会话创建与配置确认，收到 `session.updated` 后才能发送音频。 |
| `session.input_transcript.delta`、`session.output_transcript.delta` | 用户语音转写与前台回复字幕。 |
| `session.output_audio.delta` | Base64 编码的 24 kHz PCM16LE 回复音频。 |
| `session.output_audio.interrupted` | 双工模式下回复被打断，播放器应立即清空缓冲。 |
| `session.input_audio.muted`、`.unmuted` | 静音与恢复确认。 |
| `session.delegation.created` | 前台模型派发委托任务。 |
| `session.instructions.appended`、`session.thinking.appended`、`session.commentary.appended` | 任务回传确认。 |
| `session.event` | 前台模型内部事件流，含前台函数调用。 |
| `response.event` | 后台 Responses 任务事件流，含 `delegation.completed`、`execution.updated` 等生命周期事件。 |
| `session.usage.updated` | 累计用量。 |
| `session.closed` | 会话结束，`reason` 说明原因（主动挂断为 `close_requested`），`usage.seconds` 为最终计费时长。 |
| `error` | 错误事件。 |

<a id="处理错误"></a>

### 处理错误

-   **可恢复错误**（`error.type == "invalid_request_error"`）：连接仍可用。`events()` 返回 `error` 事件，`recv_event()` 则抛出 `DashScopeError`。修正请求后可以继续使用当前连接。
-   **致命错误**：无论使用 `events()` 还是 `recv_event()`，SDK 都会关闭连接并抛出异常。
-   **意外断开**：未收到 `session.closed` 就断开时，SDK 抛出 `APIConnectionError`。

以下片段演示如何在 `events()` 循环中区分错误事件和异常。

<a id="code-block-4"></a>

```python
from dashscope import DashScopeError

try:
    for event in session.events():
        if event["type"] == "error":
            print("可恢复错误：", event.get("error"))  # 修正请求后会话继续
            continue
        # 按 event["type"] 分发处理
except DashScopeError as error:
    print(type(error).__name__, error.request_id, error)
```

如果可恢复错误的 `error.event_id` 与挂断事件 `session.close` 的 `event_id` 相同，SDK 会重置挂断状态。修正请求后可再次调用 `end_session()`。

<a id="查看计费用量"></a>

### 查看计费用量

`session.usage.updated` 报告当前累计用量；最终计费时长以 `session.closed` 中的 `usage.seconds` 为准。

<a id="任务委托"></a>

## 任务委托

<a id="由应用执行任务-client"></a>

### 由应用执行任务（`client`）

设置 `delegation={"type": "client"}` 后，前台模型通过 `session.delegation.created` 派发任务。事件包含 `delegation_id`、`task_id`、`summary` 和 `arguments`。

收到事件后，将任务放入应用已有的有界队列，不要在事件接收线程中执行任务。队列满时应报错或终止，不能静默丢弃任务。下面的函数由队列的工作线程调用，`execute` 是应用提供的任务执行函数。

<a id="code-block-5"></a>

```python
def handle_task(session, task, execute):
    delegation_id = task.get("delegation_id")
    if not delegation_id:
        raise ValueError("缺少 delegation_id")
    session.append_thinking("正在处理任务", delegation_id=delegation_id)
    session.append_instruction(
        "结果返回前不要编造回答。",
        delegation_id=delegation_id,
        task_id=task.get("task_id"),
    )
    try:
        output = execute(task)
    except Exception as exc:
        session.append_commentary(
            delegation_id=delegation_id,
            error={"code": "client_task_failed", "message": str(exc)},
        )
    else:
        session.append_commentary(output, delegation_id=delegation_id)
```

回传任务结果时必须使用 `delegation_id`，不能用 `task_id` 替代。回传后通话继续，不会因此创建新的 Responses 任务。

<a id="由-responses-模型执行任务-responses"></a>

### 由 Responses 模型执行任务（`responses`）

设置 `delegation={"type": "responses", "responses": {"model": "qwen4-max"}}` 后，由后台 Responses 模型执行任务。通过 `response.event` 查看执行进度。应用也可主动发起后台任务：先调用 `create_response_item()` 添加输入，再调用 `create_response()`。

<a id="code-block-6"></a>

```python
session.create_response_item(
    {
        "type": "message",
        "role": "user",
        "content": [{"type": "input_text", "text": "请查询雨伞库存。"}],
    },
)
session.create_response()
```

-   `create_response_item()` 缓存下一个 Responses 任务的输入，不用于提交当前委托任务的结果。`delegation.type` 为 `none` 时，服务端会拒绝该事件。
-   后台任务需要调用函数时，从 `response.event` 取得 `call_id`，并通过 `create_response_item()` 回传 `function_call_output`。
-   可以通过 `create_response(response={...})` 传入 Responses API 风格的生成配置。

<a id="处理前台函数调用"></a>

### 处理前台函数调用

前台函数调用不依赖任务委托，按以下步骤处理：

1.  在 `update_session()` 的 `tools` 中注册函数。
2.  在 `session.event` 中收到 `response.function_call_arguments.done` 后，读取 `call_id` 和完整的 `arguments`。同一 `call_id` 只执行一次函数。
3.  调用 `submit_function_output()` 回传结果。如果需要模型给出语音回答，再调用 `create_response()`。

以下片段演示事件分发和结果回传。实际接入时，需由应用按 `call_id` 去重。

<a id="code-block-7"></a>

```python
for event in session.events():
    if event["type"] != "session.event":
        continue
    inner = event.get("event") or {}
    if inner.get("type") == "response.function_call_arguments.done":
        result = execute_tool(inner["name"], inner["arguments"])
        session.submit_function_output(inner["call_id"], result)
        session.create_response()
```

<a id="提交用户文本"></a>

### 提交用户文本

调用 `create_session_item()` 创建 `input_text` 消息，再调用 `create_response()` 请求回复。也可以调用不带 `delegation_id` 的 `append_commentary(content)` 提交用户文本。

在双工模式下，服务端通常会根据输入音频自动触发回复，不要为每帧音频调用 `create_response()`。
