---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-live-android-wake-word
---

# 在 Android 上实现本地语音唤醒与 Qwen-Audio-Live 任务委派

在 Android 上用唤醒词启动连续对话。用户提出业务请求时，可由应用自行处理，也可交给百炼托管的后台模型处理。

<a id="方案概述"></a>

## 方案概述

以手机助手为例，用户先说唤醒词，等应用提示可以说话后再问“这是什么型号的手机？”。助手播报完毕后，用户可以直接追问。如果想在播报中换个话题，再说一次唤醒词即可打断当前回复。

-   **何时开始对话？** 待机时，麦克风录音只送给本地唤醒引擎。识别到唤醒词后，应用将录音送给 Qwen-Audio-Live。用户一段时间没有续说，应用就回到待唤醒状态。
-   **谁来处理业务任务？** 前台模型可以直接回答一般问题。需要委派任务时，前台模型按会话配置把任务交给应用或后台模型。任务处理期间，前台模型仍可与用户交流。

![本地唤醒后，前台模型按会话配置委派任务并根据结果回复用户](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f8a21.png)

<a id="选择任务处理模式"></a>

### 选择任务处理模式

| 对比项 | 应用处理（Client） | 百炼托管（Responses） |
| --- | --- | --- |
| 适用场景 | 读取本机信息、复用业务流程，或在播报前核对结果。 | 由后台模型根据任务指令分析问题、规划步骤或调用工具。 |
| 应用职责 | 在本机执行任务或调用自有服务，决定向前台返回什么。 | 配置后台模型、指令和工具。后台模型请求调用应用提供的工具时，执行工具并回传结果。 |
| 示例 | 应用读取手机厂商和型号，前台模型播报结果。 | 后台模型请求绘图，应用调用图像生成服务并展示图片，百炼将后台处理结果交给前台模型。 |

同样是生成图片，如果已有绘图工作流可以直接接收任务，选择 Client 模式即可。如果希望由后台模型判断何时调用绘图工具，可以选择 Responses 模式。

<a id="准备工作"></a>

## 准备工作

从[移动端语音 SDK](../../../model-api-reference/more-about-models/sdk-selection-and-download.md) 下载 Android 2.7.7 标准整合包 `049`，将 `MinSizeRel/nuisdk-release.aar` 和示例工程中的 Fastjson JAR 放入 `app/libs/`。在 `AndroidManifest.xml` 声明 `INTERNET` 和 `RECORD_AUDIO` 权限，录音前向用户申请麦克风权限。

<a id="code-block"></a>

```groovy
dependencies {
    implementation files('libs/nuisdk-release.aar')
    implementation files('libs/fastjson-1.1.46.android.jar')
}
```

-   本例适用于已取得离线语音唤醒授权的项目。准备授权对应的 `kws.bin`、项目 AppKey、`sdk_code` 和 NLS 鉴权地址。使用业务服务端下发的 STS 临时凭证，组装 `auth`（`app_key`、`sdk_code`、`ak_id`、`ak_secret`、`sts_token`、`url`）。`url` 填写授权项目指定的完整地址，例如 `wss://nls-gateway.cn-shanghai.aliyuncs.com:443/ws/v1`。
-   准备华北2（北京）的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 和[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，替换下方地址中的 `WorkspaceId`。将完整地址作为 `endpoint` 传入。长期密钥不要写入 APK 或日志。
-   查询手机型号只需读取本机信息。生成图片还需要在对应业务空间开通后台模型和图像生成服务的调用权限。

`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/live?model=qwen-audio-3.1-live`

<a id="实现本地唤醒与连续对话"></a>

## 实现本地唤醒与连续对话

应用通过一个录音器采集音频，按交互阶段分发给两个 `NativeNui` 实例。唤醒实例在本地识别唤醒词（KWS），Live 实例负责与 [Qwen-Audio-Live](../../model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md) 通信。待唤醒时只向本地实例送入麦克风录音；播报时同时送给两个实例，既能听到用户续说，也能识别唤醒词。

![唤醒、对话、播放期间的录音分发和打断流程](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f8a28.png)

| 阶段 | 麦克风录音去向 | 切换条件 |
| --- | --- | --- |
| 待唤醒 | 仅唤醒实例 | 收到可信唤醒事件后，等待用户开口。 |
| 等开口 | 仅 Live | 检测到人声或收到非空输入转写后进入对话。5 秒内未开口则返回待唤醒状态。 |
| 对话中 | 仅 Live | 开始播放回复时进入播报。连续 6 秒没有有效回复或任务进展则返回待唤醒。 |
| 播报中 | 唤醒实例和 Live | 再次唤醒时停止播放并重建 Live；正常播完后等待续说。 |
| 等续说 | 仅 Live | 用户续说时沿用当前连接，5 秒内未续说则返回待唤醒。 |

> **说明**
>
> 这些超时时间由应用设置。为降低首次响应延迟，本例在启动唤醒时预先连接 Live，也可以等唤醒后再建连。端侧语音活动检测（VAD）可减少静音音频上传，但静音和空闲时间仍计入 [Live 会话时长](../../test-1/model-pricing.md#qwen-audio-live-pricing)。

本例超时后只切换录音去向，不主动关闭 Live。异步任务完成时，先确认原连接和任务仍然有效，再回传结果。

以下 Java 片段是同一个类的成员。将导入语句放在类外。应用负责录音、播放、计时和界面更新；SDK 调用放在同一工作线程，网络请求与播放不要阻塞该线程。

<a id="code-block-2"></a>

```java
import android.os.Build;
import android.os.Handler;
import com.alibaba.fastjson.JSON;
import com.alibaba.fastjson.JSONArray;
import com.alibaba.fastjson.JSONObject;
import com.alibaba.idst.nui.*;
import java.io.File;
import java.util.Map;
import java.util.UUID;
```

<a id="初始化两个实例"></a>

### 初始化两个实例

`workspace` 是设备上的 SDK 资源目录，与百炼业务空间 ID 不同。两个实例都采用手动送音和回声消除（AEC）。麦克风输入为 16 kHz，播放参考为 24 kHz，均为单声道、16 位小端 PCM。

<a id="code-block-3"></a>

```java
static void check(int code) {
    if (code != Constants.NuiResultCode.SUCCESS)
        throw new IllegalStateException("NUI: " + code);
}

static JSONObject common(String dir, boolean live) {
    JSONObject init = new JSONObject();
    init.put("workspace", dir);
    init.put("sample_rate", "16000");
    init.put("audio_update_manually", "true");
    init.put("audio_config", "{\"mic\":{\"sample_rate\":16000},"
            + "\"speaker\":{\"sample_rate\":24000}}");
    init.put("aec_params", "{\"enable_aec\":true,\"enable_aec_data_callback\":true}");
    JSONObject vad = new JSONObject();
    vad.put("enable_vad", true);
    vad.put("save_audio", false);
    if (live) vad.put("tail_timeout", 3000);
    init.put("vad_params", vad.toJSONString());
    return init;
}
```

使用 `TYPE_ONLY_KWS` 启动本地唤醒。为每台设备设置稳定、唯一的 `deviceId`，避免重复鉴权。将唤醒授权项目使用的 NLS 鉴权地址填入 `auth` 的 `url` 字段，与 Live 的 `endpoint` 分开配置。

`word` 传 `null` 时使用 `kws.bin` 的默认唤醒词。指定其他唤醒词时，如需禁用默认词，在 `wuw` 中另加一项，将 `name` 设为默认词、`activation` 设为 `false`。

<a id="code-block-4"></a>

```java
static void startWake(NativeNui wake, INativeNuiCallback callback,
                      String dir, String deviceId, JSONObject auth, String word) {
    JSONObject init = common(dir, false);
    if (auth == null || !auth.containsKey("url"))
        throw new IllegalArgumentException("Missing NLS authorization URL");
    init.putAll(auth);
    init.put("device_id", deviceId);
    init.put("service_mode", Constants.ModeFullLocal);
    init.put("authspace", dir);
    init.put("authname", "nui_" + deviceId + ".bin");
    init.put("upgrade_file", new File(dir, "kws.bin").getAbsolutePath());
    check(wake.initialize(callback, init.toJSONString(),
            Constants.LogLevel.LOG_LEVEL_ERROR, false));

    JSONObject params = new JSONObject();
    params.put("service_type", Constants.kServiceTypeASR);
    params.put("single_round", "false");
    params.put("nls_config", JSON.parseObject("{\"sample_rate\":16000}"));
    if (word != null && !word.trim().isEmpty()) {
        JSONObject w = new JSONObject();
        w.put("name", word);
        w.put("type", "main");
        w.put("activation", true);
        JSONArray words = new JSONArray();
        words.add(w);
        params.put("wuw", words);
    }
    check(wake.setParams(params.toJSONString()));
    check(wake.startDialog(Constants.VadMode.TYPE_ONLY_KWS, "{}"));
}
```

<a id="配置并启动-live"></a>

### 配置并启动 Live

连接地址中的 qwen-audio-3.1-live 指定服务入口。`nls_config.model` 指定前台模型，本例使用 qwen-audio-4.0-realtime-preview 开启全双工。启动前，将下文的 `phoneConfig()` 或 `imageConfig()` 的返回值作为 `config` 传给 `begin`。

<a id="code-block-5"></a>

```java
static JSONObject liveParams(JSONObject cfg) {
    cfg.put("model", "qwen-audio-4.0-realtime-preview");
    cfg.put("voice", "yunshu");
    cfg.put("modalities", JSON.parseArray("[\"audio\",\"text\"]"));
    cfg.put("turn_detection", JSON.parseObject("{\"type\":\"duplex\"}"));
    cfg.put("sample_rate", 16000);
    cfg.put("sr_format", "pcm");
    JSONObject params = new JSONObject();
    params.put("service_type", Constants.kServiceTypeSpeechTranscriber);
    params.put("nls_config", cfg);
    return params;
}
```

初始化时将 `audio_config`、`aec_params` 和 `vad_params` 序列化为字符串。`setParams` 中的 `nls_config` 和 `delegation` 则保留为对象。启动后先送 20 ms 全零参考帧和麦克风帧，分别为 960 和 640 字节，无需上传待唤醒时的录音。

<a id="code-block-6"></a>

```java
static void startLive(NativeNui live, INativeNuiCallback callback, String dir,
                      String endpoint, String apiKey, JSONObject config) {
    JSONObject init = common(dir, true);
    init.put("service_mode", Constants.ModeFullCloud);
    init.put("service_protocol", "1");
    init.put("url", endpoint);
    init.put("apikey", apiKey);
    check(live.initialize(callback, init.toJSONString(),
            Constants.LogLevel.LOG_LEVEL_ERROR, false));
    check(live.setParams(liveParams(config).toJSONString()));
    check(live.startDialog(Constants.VadMode.TYPE_P2T, "{}"));

    check(live.updateRefAudio(new byte[960], 960, true));
    check(live.updateAudio(new byte[640], 640, true));
}
```

<a id="按阶段分发音频"></a>

### 按阶段分发音频

录音回调只复制本次读取的有效字节，交给 `mic`。不要用 `if/else` 分流，否则播报时会漏掉一路。Live 已通过零值帧标记首包；唤醒实例的录音和播放参考分别记录首包。每次向播放器写入成功后，把实际写入的 PCM 交给 `played`。

用 `enter` 切换阶段，定期调用 `tick`，两者都传入 `SystemClock.elapsedRealtime()`。收到人声或非空输入转写时进入 `CONVERSING`；等待回复时，每次收到任务进展都重新计时。`tail_timeout` 的 3000 ms 只用于端侧 VAD。图片任务单独计时，本例最多轮询 2 分钟。

<a id="code-block-7"></a>

```java
enum Phase { WAIT_WAKEUP, WAIT_SPEECH, CONVERSING, PLAYING, FOLLOW_UP }

static final class Router {
    final NativeNui wake;
    NativeNui live;
    Phase phase = Phase.WAIT_WAKEUP;
    boolean firstMic = true, firstRef = true;

    Router(NativeNui wake) { this.wake = wake; }

    long lastActivity;
    volatile long revision;

    void enter(Phase next, long nowMs) {
        if (phase != next) {
            phase = next;
            revision++;
        }
        lastActivity = nowMs;
    }

    void tick(long nowMs) {
        long elapsed = nowMs - lastActivity;
        if ((phase == Phase.WAIT_SPEECH || phase == Phase.FOLLOW_UP) && elapsed >= 5000
                || phase == Phase.CONVERSING && elapsed >= 6000) {
            enter(Phase.WAIT_WAKEUP, nowMs);
        }
    }

    void enqueueMic(Handler worker, byte[] data, int count) {
        long captured = revision;
        byte[] frame = java.util.Arrays.copyOf(data, count);
        worker.post(() -> {
            if (captured == revision) mic(frame);
        });
    }

    void mic(byte[] pcm) {
        if (phase != Phase.WAIT_WAKEUP && live != null) {
            check(live.updateAudio(pcm.clone(), pcm.length, false));
        }
        if (phase == Phase.WAIT_WAKEUP || phase == Phase.PLAYING) {
            check(wake.updateAudio(pcm, pcm.length, firstMic));
            firstMic = false;
        }
    }

    void played(byte[] pcm) {
        if (live != null) check(live.updateRefAudio(pcm.clone(), pcm.length, false));
        check(wake.updateRefAudio(pcm, pcm.length, firstRef));
        firstRef = false;
    }
}
```

<a id="处理唤醒和播放回调"></a>

### 处理唤醒和播放回调

分别实现 `Events`，为唤醒和 Live 传入 `isLive=false` 和 `isLive=true`。回调中先复制数据再入队。切换阶段时递增录音队列的版本号，丢弃旧阶段的录音。重建 Live 时禁用旧回调，异步工具也要核对连接是否仍有效。

<a id="code-block-8"></a>

```java
abstract static class Events implements INativeNuiCallback {
    final Handler worker;
    final boolean isLive;
    volatile boolean active = true;
    volatile Router router;

    Events(Handler worker, boolean isLive) {
        this.worker = worker;
        this.isLive = isLive;
    }

    abstract void onWake();
    abstract void onEvent(String json);
    abstract void onAudio(byte[] pcm);
    abstract void onAudioEnd();

    @Override public void onNuiEventCallback(Constants.NuiEvent event, int code,
            int arg, KwsResult kws, AsrResult asr) {
        Router current = router;
        long revision = current == null ? -1 : current.revision;
        String json = asr == null ? null : asr.allResponse;
        worker.post(() -> {
            if (!active) return;
            if (!isLive && event == Constants.NuiEvent.EVENT_WUW_TRUSTED
                    && current != null && current == router && revision == current.revision
                    && (current.phase == Phase.WAIT_WAKEUP || current.phase == Phase.PLAYING)) {
                onWake();
            }
            if (isLive && json != null && !json.isEmpty()) onEvent(json);
        });
    }

    @Override public void onNuiAssistEventCallback(Constants.NuiEvent event,
            String info, int infoLen, byte[] data) {
        if (isLive && event == Constants.NuiEvent.EVENT_ASR_TTS_COMPLETE) {
            worker.post(() -> { if (active) onAudioEnd(); });
            return;
        }
        if (!isLive || event != Constants.NuiEvent.EVENT_ASR_TTS_DATA
                || data == null || data.length == 0) return;
        byte[] frame = data.clone();
        worker.post(() -> { if (active) onAudio(frame); });
    }

    @Override public int onNuiNeedAudioData(byte[] buffer, int len) { return 0; }
    @Override public void onNuiAudioStateChanged(Constants.AudioState state) {}
    @Override public void onNuiAudioRMSChanged(float value) {}
    @Override public void onNuiVprEventCallback(Constants.NuiVprEvent event) {}
}
```

-   `onWake`：仅在待唤醒和播报中接受 `EVENT_WUW_TRUSTED`。确认 Live 已收到 `session.updated` 后，调用 `router.enter(Phase.WAIT_SPEECH, nowMs)` 并提示用户开口。不补发唤醒前的录音。
-   `onEvent`：解析 `AsrResult.allResponse` 中的 JSON。`session.input_transcript.delta` 和 `session.output_transcript.delta` 分别是用户和助手的字幕。任务事件按下节处理。
-   `onAudio`：将 `EVENT_ASR_TTS_DATA` 中的音频放入播放队列。首次写入时进入 `PLAYING` 并通知 `play_start`。`EVENT_ASR_TTS_COMPLETE` (`onAudioEnd`) 只表示下发结束，等实际播放完毕再通知 `play_over` 并进入 `FOLLOW_UP`。

<a id="code-block-9"></a>

```java
static void notifyPlayer(NativeNui live, boolean playing) {
    JSONObject action = new JSONObject();
    action.put("type", "action");
    action.put("command", playing ? "play_start" : "play_over");
    check(live.updateAction(action.toJSONString()));
}
```

两个回调和播放器就绪后调用 `begin`，再启动录音。将返回的 `Router` 交给录音和播放回调使用。

<a id="code-block-10"></a>

```java
static Router begin(android.content.Context context, String deviceId, JSONObject auth,
                    String word, String endpoint, String apiKey, JSONObject config,
                    Events wakeEvents, Events liveEvents) {
    if (!CommonUtils.copyAssetsDataWithMd5(context))
        throw new IllegalStateException("Cannot copy NUI assets");
    String dir = CommonUtils.getModelPath(context);
    NativeNui wake = new NativeNui();
    NativeNui live = new NativeNui();
    Router router = new Router(wake);
    wakeEvents.router = router;
    boolean started = false;
    try {
        startWake(wake, wakeEvents, dir, deviceId, auth, word);
        started = true;
        startLive(live, liveEvents, dir, endpoint, apiKey, config);
        router.live = live;
        return router;
    } catch (RuntimeException e) {
        wakeEvents.active = liveEvents.active = false;
        live.release();
        if (started) wake.cancelDialog();
        wake.release();
        throw e;
    }
}
```

<a id="分发任务事件并回传结果"></a>

### 分发任务事件并回传结果

在 `onEvent` 中解析[服务端事件](../../../model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-server-events.md)。两种模式都可能收到 `session.delegation.created`，根据当前会话的 `nls_config.delegation.type` 选择下文对应的处理流程。`updateAction` 的 `function_call` 命令用于转发事件。

<a id="code-block-11"></a>

```java
static void send(NativeNui live, JSONObject event) {
    event.put("event_id", UUID.randomUUID().toString());
    JSONObject action = new JSONObject();
    action.put("type", "action");
    action.put("command", "function_call");
    action.put("context", event);
    check(live.updateAction(action.toJSONString()));
}

static void functionOutput(NativeNui live, boolean backend,
                           String callId, JSONObject result) {
    JSONObject item = new JSONObject();
    item.put("type", "function_call_output");
    item.put("call_id", callId);
    item.put("output", result.toJSONString());
    JSONObject event = new JSONObject();
    event.put("type", backend ? "response.item.create" : "session.item.create");
    event.put("item", item);
    send(live, event);
}
```

<a id="由应用处理任务-查询手机型号-client"></a>

## 由应用处理任务：查询手机型号（Client）

用户问“这台手机是什么型号？”时，前台模型将查询任务交给应用。将 `delegation.type` 设为 `client`，并在前台指令中说明需要委派的任务。

<a id="code-block-12"></a>

```java
static JSONObject phoneConfig() {
    JSONObject cfg = new JSONObject();
    cfg.put("instructions", "Delegate requests for the phone manufacturer and model "
            + "to the app. Do not guess the device model.");
    JSONObject mode = new JSONObject();
    mode.put("type", "client");
    cfg.put("delegation", mode);
    return cfg;
}
```

收到 `session.delegation.created` 后，根据 `summary` 和 `context` 确认是允许执行的设备查询，再调用 `replyWithPhone`。应用读取厂商和型号，通过 `session.commentary.append` 回传结果，供前台模型播报。每个连接维护一个 `answered` 集合，按 `delegation_id` 避免重复回传。

<a id="code-block-13"></a>

```java
static void replyWithPhone(NativeNui live, JSONObject task, java.util.Set<String> answered) {
    if (!"session.delegation.created".equals(task.getString("type"))) return;
    String id = task.getString("delegation_id");
    if (id == null || id.isEmpty() || answered.contains(id)) return;
    JSONObject event = new JSONObject();
    event.put("type", "session.commentary.append");
    event.put("delegation_id", id);
    event.put("content", Build.MANUFACTURER + " " + Build.MODEL);
    send(live, event);
    answered.add(id);
}
```

任务耗时较长时，可用 `session.thinking.append` 更新进度。需要追问时，用 `session.instruction.append` 请求补充信息，再从同一任务后续委派事件的 `supplements` 中读取用户补充的内容。

如果只需要[前台调用函数](../../model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md#live-call-frontend-functions)，两种模式都支持。此时从 `session.event` 的 `event.item` 读取函数调用，按 `call_id` 用 `session.item.create` 回传，不需要发送 `response.create`。

<a id="由百炼调用后台模型-生成图片-responses"></a>

## 由百炼调用后台模型：生成图片（Responses）

将 `delegation.type` 设为 `responses`。前台指令决定何时委派绘图任务。百炼调用 `delegation.responses.model` 指定的后台模型 qwen4-max，由它根据后台指令决定是否请求应用执行 `generate_image`。

<a id="code-block-14"></a>

```java
static JSONObject imageConfig() {
    JSONObject cfg = new JSONObject();
    JSONObject mode = new JSONObject();
    mode.put("type", "responses");
    cfg.put("instructions", "Delegate image requests to the backend.");
    JSONObject backend = new JSONObject();
    backend.put("model", "qwen4-max");
    backend.put("instructions", "Call generate_image for image requests.");
    backend.put("tools", JSON.parseArray("[{\"type\":\"function\","
            + "\"name\":\"generate_image\",\"parameters\":{\"type\":\"object\","
            + "\"properties\":{\"prompt\":{\"type\":\"string\"}},"
            + "\"required\":[\"prompt\"]}}]"));
    mode.put("responses", backend);
    cfg.put("delegation", mode);
    return cfg;
}
```

用户说“生成一张森林俯瞰图”后，将每条 `response.event` 内层的 `event` 依次传给 `ImageCalls.take`。每个 Live 连接共用一个 `ImageCalls` 实例。按响应 ID 暂存 `response.output_item.done` 的函数项，在 `response.completed` 时取出并合并最终输出。响应失败或未完成时，丢弃该响应的缓存。

<a id="code-block-15"></a>

```java
static void collectImageCall(Map<String, String> calls, JSONObject item) {
    if (item == null || !"function_call".equals(item.getString("type"))
            || !"generate_image".equals(item.getString("name"))) return;
    String id = item.getString("call_id");
    if (id == null || id.isEmpty() || calls.containsKey(id)) return;
    String prompt = null;
    try {
        JSONObject args = JSON.parseObject(item.getString("arguments"));
        if (args != null) prompt = args.getString("prompt");
    } catch (com.alibaba.fastjson.JSONException e) {
        prompt = null;
    }
    calls.put(id, prompt);
}

static final class ImageCalls {
    private final Map<String, Map<String, String>> pending = new java.util.HashMap<>();
    private final java.util.Set<String> started = new java.util.HashSet<>();

    Map<String, String> take(JSONObject event) {
        String type = event.getString("type");
        JSONObject response = event.getJSONObject("response");
        String id = response == null ? null : response.getString("id");
        if (id == null) id = event.getString("response_id");
        if (id != null && id.isEmpty()) id = null;

        if ("response.output_item.done".equals(type) && id != null) {
            Map<String, String> calls = pending.get(id);
            if (calls == null) {
                calls = new java.util.LinkedHashMap<>();
                pending.put(id, calls);
            }
            collectImageCall(calls, event.getJSONObject("item"));
        }
        if ("response.failed".equals(type) || "response.incomplete".equals(type)) {
            pending.remove(id);
        }
        if (!"response.completed".equals(type)) return java.util.Collections.emptyMap();

        Map<String, String> batch = pending.remove(id);
        if (batch == null) batch = new java.util.LinkedHashMap<>();
        JSONArray output = response == null ? null : response.getJSONArray("output");
        if (output != null) {
            for (int i = 0; i < output.size(); i++)
                collectImageCall(batch, output.getJSONObject(i));
        }
        java.util.Iterator<String> keys = batch.keySet().iterator();
        while (keys.hasNext()) {
            if (!started.add(keys.next())) keys.remove();
        }
        return batch;
    }
}
```

只为返回的非空批次执行绘图。`started` 按 `call_id` 排除已经开始处理的调用，避免后台续跑或重复事件触发重复绘图。提示词为空或无效时，回传对应的错误，不发起绘图请求。

应用校验提示词后，异步调用[图像生成 API](../../../model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)（如 qwen-image-2.1-pro）。按 `task_id` 查询任务，成功后展示图片。将本批每个 `call_id` 对应的结果或错误放入 `results`。逐个提交 `response.item.create`，全部成功后仅发送一次 `response.create`。后台响应结束不代表语音会话结束。

<a id="code-block-16"></a>

```java
static void finishBatch(NativeNui live, Map<String, JSONObject> results) {
    if (results.isEmpty()) return;
    for (Map.Entry<String, JSONObject> entry : results.entrySet()) {
        functionOutput(live, true, entry.getKey(), entry.getValue());
    }
    JSONObject next = new JSONObject();
    next.put("type", "response.create");
    send(live, next);
}
```

`response.completed` 只表示一次后台响应结束。Live 按会话时长计费，后台模型按实际 Token 用量另计，图像生成服务单独计费。

<a id="打断与释放"></a>

## 打断与释放

播报期间再次唤醒时，停止播放并清空队列，保留录音器和唤醒实例。保存旧 Live 实例，将 `router.live` 置为 `null`，切回 `WAIT_WAKEUP`，再调用 `stop` 释放旧实例。用新实例和新回调调用 `startLive`，启动成功后更新 `router.live`，收到 `session.updated` 后进入 `WAIT_SPEECH`。启动失败时释放新实例并保持待唤醒。用户退出时先停止录音和播放，再依次关闭 Live 和唤醒实例。

<a id="code-block-17"></a>

```java
static void stop(Events events, NativeNui nui, boolean started) {
    events.active = false;
    try {
        if (started) check(nui.cancelDialog());
    } finally {
        check(nui.release());
    }
}
```

<a id="验证与排查"></a>

## 验证与排查

-   单独说唤醒词，再等提示后提问。未唤醒时检查授权、`kws.bin` 和唤醒词；能唤醒但没有回复时，检查 `session.updated` 和麦克风录音去向。
-   播报中再次唤醒，确认旧回复停止。若助手听到自己的声音，检查是否将实际播放的 24 kHz 音频送回两个实例。正常播完后直接追问，确认无需再次唤醒。
-   任务没有播报结果时，对照[客户端事件](../../../model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md)检查回传 ID 和发送顺序。工具请求的超时单独设置，等待图片时不要把后台任务进展当成空闲。
-   查询手机型号时，核对实际播报与设备信息是否一致。生成图片时，分别检查图片是否展示、工具结果是否回传以及后台是否继续处理。
