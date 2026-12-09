# agent development multimodal best practices

百炼多模态交互开发套件提供了一套预置 Agent（拍照问答、图像生成、备忘录、视频通话、音乐电台、智能纪要、物理世界感知）与自定义扩展机制（自定义指令、提示词变量、直连百炼/三方 Agent），支持通过 HTTP、WebSocket、RTC 三种链路接入。本文汇总各类 Agent 的接入方式、关键参数配置、设备端 SDK 实践及常见限制，帮助开发者快速完成多模态应用的集成与调优。完整实践清单见 [最佳实践](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-best-practices.md)。

## 一、支持的 Agent 与功能概览

| Agent | 核心能力 | 推荐接入链路 |
| --- | --- | --- |
| 拍照问答（VQA） | 图片理解、拍照识图、拍学机场景 | HTTP 直通 / WebSocket + TTS |
| 图像生成 | 文生图、图生图（生图助手）、涂鸦生图 | HTTP 直通 / WebSocket 语音直通（仅文生图） |
| 多模态备忘录 | 闹钟、日程、记录的增删改查，支持视觉备忘 | SDK 语音交互 |
| 视频通话（LiveAI） | 实时视觉理解，文物讲解、导览、模拟面试等 | RTC（官方 SDK）/ WebSocket 图片序列（三方 RTC） |
| 音乐电台 | 随机播放推荐纯音乐（无人声曲库） | SDK 语音/文本指令 |
| 听悟智能纪要 | 实时转写、离线录音总结、翻译、发言人分离 | WebSocket / RTC（duplex 模式） |
| 物理世界感知 | IPC 监控视频摘要、结构化标注、自然语言检索 | HTTP |
| 百炼/三方 Agent | 透传请求至自建智能体、工作流、A2A 三方 Agent | 直连 Agent 开关 + 建联传参 |

## 二、通用接入前提

1. 开通阿里云百炼模型服务并获取 API Key（鉴权凭证）。
2. 在多模态开发套件控制台创建**多模态应用**。多数直通场景要求选择**全能版模板（不要选视觉版）**。
3. 配置完成后**必须点击发布**才能测试和调用。
4. HTTP/WebSocket 请求中 `model` 固定为 `"multimodal-dialog"`，`app_id` 从控制台"我的应用"页面获取。

> **注意**：视频通话、直连 Agent 等功能**仅多模态应用支持，语音应用不支持**；而音乐电台在语音应用和多模态应用中的返回数据格式不同（语音应用解析 `payload.output.extra_info.tool_calls`），需按应用类型分别处理。

## 三、直通链路类 Agent

"直通链路"指跳过 ASR、意图识别、TTS 等节点，将请求直接送入 Agent 并返回结果。适用于无需完整语音链路的场景（如带摄像头设备的拍照识图、AI 打印机文生图）。

### 3.1 拍照问答 Agent

两种接入方式，详见 [通过HTTP协议接入拍照问答Agent](../../raw/_short/vqa-agent-through-the-http-protocol-3a15a2a67c124417.md) 与 [通过WebSocket协议接入拍照问答Agent和语音合成](../../raw/_short/vqa-agent-via-websocket-protocol-2584339c4c55bad5.md)：

- **HTTP 直通**：图片直接送入 Agent，返回文本结果，无 TTS。控制台关闭语音交互。
- **WebSocket 直通 + TTS**：关闭语音识别、打开语音合成，Agent 回答经 TTS 合成后返回音频。

两者共同的控制台配置要点：

- 意图识别、文本模型配置**均需保持打开**（按此配置使用拍照问答不产生意图识别和文本模型费用）。
- 关闭对话承接语、知识库、联网搜索、长期记忆。
- 技能配置全部清空，Agent 只保留拍照问答。
- 拍照问答 Agent 的启动指令**置空**，模型推荐"视觉理解均衡版"，按需配置提示词。

若需在完整实时语音链路中使用拍照问答（如智能眼镜说"帮我看看这是什么"），应走标准意图识别流程而非直通链路。

### 3.2 图像生成 Agent

HTTP 方式支持文生图、图生图、涂鸦生图三种玩法，每种玩法可独立配置模型（如图生图高级版/均衡版/轻量版）、提示词、正向提示词智能优化和反向提示词。控制台建议文本模型选择"多模态交互专有模型-高速版"，携带上下文轮数设为 `5`（生图玩法本身不考虑上下文，`dialog_id` 可不填）。

语音直通方式（WebSocket）见 [语音请求直通图像生成Agent(websocket)](../../raw/_short/audio-to-generateimgagent-3a58223be82e0fc1.md)，关键约束：

- 打开语音识别、关闭语音合成，意图识别与文本模型保持开启。
- **仅支持文生图模式**，不支持涂鸦生图和生图助手。
- **必须在提示词中定义 `${query}` 自定义变量**（只定义、不赋值），系统会将 ASR 结果注入该变量。例如提示词 `${query}，二次元风格` + 语音"一只可爱小狗" → 生图 [prompt](prompt.md) 为"一只可爱的小狗，二次元风格"。未定义 `query` 变量时语音内容无法注入。

### 3.3 物理世界感知 Agent（IPC 视频摘要与检索）

面向消费级摄像头场景，通过 HTTP 接口实现两种模式（同一接口，用 `vector_mode` 区分）：

- `vector_mode=store`：对视频画面生成摘要与结构化标签（支持自定义标签），向量化入库。
- `vector_mode=retrieve`：自然语言查询历史事件，向量相似度匹配 + 大模型语义精排，按阈值或 Top-K 返回。

控制台配置：关闭语音交互，保持意图识别与文本模型开启，关闭承接语/知识库/联网搜索/长期记忆，删除全部指令、插件和 MCP 服务，仅添加"物理世界感知"应用（首次使用需单独开通服务）。详见 [IPC视频摘要&视频检索](../../raw/_short/ipc-video-summary-and-retrieval-de7b35b0d8ef4d1c.md)。

## 四、语音交互类 Agent

### 4.1 多模态备忘录 Agent

通过语音创建、查询、修改、删除备忘信息，覆盖三类场景：**闹钟**（时间+循环）、**日程**（时间+事件+循环）、**记录**（无时间的重要信息）。支持视觉理解的设备可下发拍照指令，基于图像创建视觉备忘（如"帮我记录停车位"）。

服务端将语音解析为指令，通过出参 `commands[].name` 下发：

| 指令名称 | 操作 |
| --- | --- |
| `set_reminder` | 创建备忘（单次/循环/间隔提醒、视觉备忘） |
| `update_reminder` | 修改备忘 |
| `delete_reminder` | 删除备忘 |

关键出参字段：`content`（提醒内容）、`date`（yyyy-MM-dd）、`time`（HH:mm:ss）、`reminder_id`（唯一 id）、`pic_url_list`（视觉备忘图片）；循环提醒额外支持 `daysOfWeek`/`daysOfMonth`/`monthsOfYear`（List\<Integer\>）和 `type`（间隔单位：minutely/hourly/daily/weekly/monthly/yearly，默认 none）。设备端根据指令自行实现提醒逻辑。详见 [接入多模态备忘录Agent](../../raw/_short/multimodal-memo-agent-243b387c1001b198.md)。

### 4.2 视频通话 Agent（LiveAI）

赋予 AI 实时视觉感知能力。两种接入路径：

**官方 Android/iOS SDK（内置 RTC）**：

1. 设置 `ChainMode` 为 `RTC`，`upstream.type` 为 `AudioAndVideo`。
2. 等待对话状态切换到 Listening 后发送进入指令，或语音说"进入视频通话"。
3. 通过 `requestToRespond` 提交 `parameters.biz_params.videos`，元素为 `{"action": "connect"/"exit", "type": "voicechat_video_channel"}`。
4. 收到欢迎语即进入成功；发送 exit 指令或语音"退出视频通话"退出。

**三方 RTC 集成**（已有 RTC 方案时的最小改动路径，见 [三方RTC接入视频通话](../../raw/_short/third-party-rtc-invoke-liveai-91801368bca43dc3.md)）：客户端经自有 RTC 传到您的服务端，服务端将视频帧以 **500ms/张** 的速度提交给多模交互 SDK，同时保持实时音频输入。

> **注意**：LiveAI 图片仅支持 **base64 编码**，单张图片大小需在 **180KB 以下**（设备端 C SDK 视觉模块同样限制单张 180KB）。

### 4.3 听悟智能纪要 Agent

需先开通通义听悟-智能纪要按量付费服务，并在听悟控制台创建、配置（转写模型如 paraformer-v2、角色分离人数、识别语种、翻译目标语言）并发布应用，再在多模态应用中绑定。

**实时转写**（[实时转写能力集成](../../raw/_short/realtime-tingwu-meeting-agent-integration-13caf4635d7f9e89.md)）要点：

- **仅支持全双工 duplex 模式**。
- 语音指令可携带槽位覆盖听悟应用配置，如"开启实时转写，并帮我翻译成英语，有多个发言人"。
- 服务端返回 `meeting_state_change` 端指令，包含转写状态和 `dataId`，**必须妥善保存**：暂停后恢复转写需在 Start 指令中携带 `dataId`，有效期 **24 小时**，过期后结果丢失（提示"重启失败，录音已过期"）。
- 为避免误退出，退出/暂停需"唤醒词 + 命令"（默认唤醒词"小云"），建议将唤醒词加入听悟热词提升识别率。
- 转写期间多模态服务不回复语音指令，只实时返回转写/翻译结果；暂停后自动回到多轮对话模式。

**离线录音总结**（[快速集成智能纪要Agent](../../raw/_short/fast-integrate-offline-tingwu-meeting-agent-c9061ca43c1cff3c.md)）：服务端下发 `start_local_recording` / `pause_local_recording` / `resume_local_recording` / `end_local_recording` 端指令，由 SDK 完成端侧录音。开启录音支持翻译语种和发言人分离个数槽位。

> **注意**：多模应用自带录音技能，与离线智能纪要的启动指令易产生意图识别混淆。**首选关闭录音技能只保留纪要 Agent**；次选将启动指令语料明确区分（如"开启离线纪要"）。另外退出/暂停/恢复指令依赖 SDK 端侧状态更新，无法在控制台体验。

### 4.4 音乐电台 Agent

开启后随机播放推荐音乐，当前曲库为纯音乐（无人声）。通过语音"进入音乐电台"或 `requestToRespond("prompt", "进入音乐电台", null)` 进入，服务端返回含可下载 mp3 链接的音乐信息。语音应用解析 `tool_calls[]`（`id` 为 `music_radio`，`function.name` 为 `play_music`，`arguments` 含 `music_info` JSON 字符串和 `music_keyword`）；多模态应用返回格式不同，需按应用类型分别处理。

## 五、接入百炼及三方 Agent

当预置能力不满足需求时，可将自建的百炼应用（智能体、工作流、智能体编排）或 A2A 协议三方 Agent 接入多模态应用。

### 5.1 直连 Agent 模式

在"理解和生成"面板中：**开启意图识别 → 关闭文本模型 → 开启直连 Agent**。用户请求将直接透传给目标应用。建联时通过 `parameters.bizParams.commands[]` 建立连接管道：

```json
[{
  "name": "agent_command",
  "exec_params": {
    "app_id": "xxxxx",
    "intent": "open_xxxxx"
  }
}]
```

其中 `intent` 固定为 `"open_" + agentId`。自定义参数通过 `user_defined_params`（以 agentId 为 key）传递。

> **注意**：关闭文本模型后，欢迎语、提示词、对话承接语、知识库、长期记忆**暂不可用**，仅下发意图识别结果；重新开启文本模型后恢复。该功能目前仅多模态应用支持。

详见 [百炼及三方Agent直连调用](../../raw/_short/agent-direct-call-a883fe19e8f8ef22.md)。

### 5.2 意图路由模式（接入智能体/工作流应用）

保留文本模型，在"Agent - 添加 - 我的应用"中导入已发布的百炼应用，通过语音"打开 XXX"触发意图路由。以 [接入百炼智能体应用](../../raw/_short/multimodal-call-app-d2c20dc3e66f7d6c.md) 为例：

- 百炼应用侧建议选择通义千问-Turbo-La[test 1](test-1.md)M 并**关闭思考模式**，提示词中可用 `${user_name}` 等变量接收客户端透传值。
- 客户端透传参数结构：

```json
{
  "biz_params": {
    "user_defined_params": {
      "<百炼应用id>": {
        "user_prompt_params": { "user_name": "大米" }
      }
    }
  }
}
```

- 对话中可通过 **UpdateInfo** 更新参数，更新后的同名参数在后续每次请求 Agent 时都会携带。

工作流应用（[接入百炼工作流应用](../../raw/_short/multimodal-call-workflow-77e10f2139d72e8b.md)）同理：可直连（同 5.1），也可通过 Start/UpdateInfo 透传自定义变量（`user_defined_params.<app_id>.<变量名>`）；如需增量返回结果，需打开工作流的**流式输出开关**。

## 六、自定义能力实践

### 6.1 自定义指令

指令由云端下发给终端，将用户意图转化为设备控制、媒体播放、应用跳转等业务动作。配置原则（详见 [自定义指令实践](../../raw/_short/custom-directive-dcbb03bf90592430.md)）：

- **描述清晰准确**：避免"查看天气"这类宽泛描述，用"查询指定日期的天气情况"。
- **参数无歧义**：枚举约束目前未开放定义，需在参数描述中说明取值范围。
- **精简而全面**：不过度列举示例，保留必要说明。
- **合并相似参数**：如将 play_media/pause_media 合并为 control_playback + action 参数。

闹钟/日程/备忘场景**优先使用预置的多模态备忘录 Agent**；确需自定义时参考 [通过自定义指令实现闹钟](../../raw/_short/custom-alarm-clock-f298fbb413eccb55.md) 的最佳实践：

- 参数名固定为 `time_create`（time）、`date_create`（date）、`content`（string）、`loop`（string，可选），**参数名不要修改**，参数说明可调整。
- 时间/日期提取**保留用户原始表述**，不做格式转换。跨日边界时间（"晚上12点"、"半夜12点"）必须原样提取，由下游判断日期进位。
- `date_create` 为必填：用户未提及日期时默认填"今天"。

### 6.2 动作情绪控制

通过提示词让 LLM 在一次推理中同时生成动作指令与回复，保证低时延和动作与语义的一致性，适用于机器狗、AI 眼镜等设备。两种输出格式（见 [动作情绪控制实践](../../raw/_short/action-emotion-control-practice-92906cfe946ce822.md)）：

- **标准 JSON**：`{"action_query": [{"action":"举右","value":"2"}], "response": "好的"}`，字段名和格式均可在提示词中自定义。
- **自然语言格式**：`["抓取",2], ["举右",1]。好的，我将执行这些命令。`——减少 JSON 字段冗余带来的时延，端侧按特殊符号解析。

提示词中需明确动作列表、连续重复次数统计规则（"再"表示继续前一动作、数字关联前面动作）等。

### 6.3 自定义对话角色与提示词变量

支持同一应用内多角色切换，每个角色独立配置 [prompt](prompt.md) 变量和音色：

1. 控制台提示词中新增自定义变量（如 `${name}`）。
2. 建联首帧 run-task 中传入 `payload.parameters.downstream.voice`（音色编码）和 `payload.parameters.biz_params.user_prompt_params`（变量 KV，需与控制台一致）。
3. 客户端维护用户与角色的映射关系。

> **注意**：`voice` 与 `user_prompt_params` 属于**连接级参数**，必须在建联阶段传入。**切换角色或音色需要重新建立 WebSocket 连接**，不支持同一连接内动态热切换。详见 [自定义对话角色实践](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-best-practices

## 来源文档

- [最佳实践](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-best-practices)
- [接入多模态备忘录Agent](../../raw/_short/multimodal-memo-agent-243b387c1001b198.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-memo-agent)
- [接入百炼及三方Agent](../../raw/_short/bailian-and-tripartite-agent-0becda1ff551a69e.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-and-tripartite-agent)
- [百炼及三方Agent直连调用](../../raw/_short/agent-direct-call-a883fe19e8f8ef22.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-direct-call)
- [接入百炼智能体应用](../../raw/_short/multimodal-call-app-d2c20dc3e66f7d6c.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-call-app)
- [接入百炼工作流应用](../../raw/_short/multimodal-call-workflow-77e10f2139d72e8b.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-call-workflow)
- [接入拍照问答Agent](../../raw/_short/vqa-agent-1cc7bd7c417f3824.md) · [官网](https://help.aliyun.com/zh/model-studio/vqa-agent)
- [通过HTTP协议接入拍照问答Agent](../../raw/_short/vqa-agent-through-the-http-protocol-3a15a2a67c124417.md) · [官网](https://help.aliyun.com/zh/model-studio/vqa-agent-through-the-http-protocol)
- [通过WebSocket协议接入拍照问答Agent和语音合成](../../raw/_short/vqa-agent-via-websocket-protocol-2584339c4c55bad5.md) · [官网](https://help.aliyun.com/zh/model-studio/vqa-agent-via-websocket-protocol)
- [接入图像生成Agent](../../raw/_short/generateimgagent-8151394c7801d463.md) · [官网](https://help.aliyun.com/zh/model-studio/generateimgagent)
- [通过HTTP协议接入图像生成Agent](../../raw/_short/image-agent-6d22b966bdaa5a7b.md) · [官网](https://help.aliyun.com/zh/model-studio/image-agent)
- [语音请求直通图像生成Agent(websocket)](../../raw/_short/audio-to-generateimgagent-3a58223be82e0fc1.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-to-generateimgagent)
- [接入音乐电台Agent](../../raw/_short/music-agent-a9913e80d6436ddd.md) · [官网](https://help.aliyun.com/zh/model-studio/music-agent)
- [接入视频通话Agent](../../raw/_short/live-api-integration-c17bacbcc3a0f42e.md) · [官网](https://help.aliyun.com/zh/model-studio/live-api-integration)
- [三方RTC接入视频通话](../../raw/_short/third-party-rtc-invoke-liveai-91801368bca43dc3.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-rtc-invoke-liveai)
- [接入听悟智能纪要Agent](../../raw/_short/fast-integrate-tingwu-meeting-agent-fc40c58a52f8b60f.md) · [官网](https://help.aliyun.com/zh/model-studio/fast-integrate-tingwu-meeting-agent)
- [录音纪要Agent使用教程](../../raw/_short/recording-summary-agent-tutorial-8033b70ab47a9a8f.md) · [官网](https://help.aliyun.com/zh/model-studio/recording-summary-agent-tutorial)
- [快速集成智能纪要Agent](../../raw/_short/fast-integrate-offline-tingwu-meeting-agent-c9061ca43c1cff3c.md) · [官网](https://help.aliyun.com/zh/model-studio/fast-integrate-offline-tingwu-meeting-agent)
- [实时转写能力集成](../../raw/_short/realtime-tingwu-meeting-agent-integration-13caf4635d7f9e89.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tingwu-meeting-agent-integration)
- [接入物理世界感知Agent](../../raw/_short/physical-world-perception-agent-c74e53bcc88301f5.md) · [官网](https://help.aliyun.com/zh/model-studio/physical-world-perception-agent)
- [IPC视频摘要&视频检索](../../raw/_short/ipc-video-summary-and-retrieval-de7b35b0d8ef4d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/ipc-video-summary-and-retrieval)
- [动作情绪控制实践](../../raw/_short/action-emotion-control-practice-92906cfe946ce822.md) · [官网](https://help.aliyun.com/zh/model-studio/action-emotion-control-practice)
- [自定义指令实践](../../raw/_short/custom-directive-dcbb03bf90592430.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-directive)
- [通过自定义指令实现闹钟](../../raw/_short/custom-alarm-clock-f298fbb413eccb55.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-alarm-clock)
- [声音复刻及声音设计实践](../../raw/_short/voice-cloning-and-voice-design-98fea69baef9443c.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-cloning-and-voice-design)
- [设备端C SDK最佳实践](../../raw/_short/rtos-c-sdk-best-practices-4c1ef3a920a059f8.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-c-sdk-best-practices)
- [基于设备端C SDK实现聊天能力](../../raw/_short/chat-capability-based-on-rtos-sdk-019f5c7ac38b3d0b.md) · [官网](https://help.aliyun.com/zh/model-studio/chat-capability-based-on-rtos-sdk)
- [设备端C SDK视觉模块接入](../../raw/_short/rtos-sdk-license-mode-vision-module-4064c7e2aac67ce6.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-sdk-license-mode-vision-module)
- [设备端C SDK提示词变量设置](../../raw/_short/rtos-license-prompt-params-49b25f5c9ab8c935.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-license-prompt-params)
- [实现硬件设备控制能力](../../raw/_short/device-control-158eb5b11f02efcf.md) · [官网](https://help.aliyun.com/zh/model-studio/device-control)
- [设备端C SDK实现音量控制](../../raw/_short/rtos-sdk-license-117175d09e8c35ef.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-sdk-license)
- [自定义对话角色实践](../../raw/_short/custom-role-c4d9828202bd1b6a.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-role)
- [音频采集和播放说明](../../raw/_short/audio-capture-and-playback-instructions-73592f9927f41ea9.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-capture-and-playback-instructions)


