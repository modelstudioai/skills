# agent development multimodal best practices

百炼多模态交互开发套件支持将语音、图像、视频等输入接入官方 Agent 或自建应用，覆盖拍照问答、图像生成、视频通话、备忘录、智能纪要、物理世界感知等场景。本文汇总各场景的接入链路选择、关键参数与配置约束，帮助开发者在 HTTP / WebSocket / RTC 及移动端、设备端 C SDK 之间做出正确选型并规避常见坑点。完整实践清单见 [最佳实践](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-best-practices.md)。

## 一、能力矩阵与适用场景

| Agent | 核心能力 | 可用链路 | 典型场景 |
| --- | --- | --- | --- |
| 拍照问答（VQA） | 图片理解、识图问答 | HTTP 直通、WebSocket 直通 + TTS、完整语音链路 | 拍学机、AI 眼镜 |
| 图像生成 | 文生图、图生图（生图助手）、涂鸦生图 | HTTP 直通（三种玩法）、WebSocket 语音直通（仅文生图） | AI 打印机、壁纸生成 |
| 视频通话（LiveAI） | 实时视觉理解 | 官方 Android/iOS SDK（RTC）、三方 RTC + 图片序列 | 导览、烹饪指导、模拟面试 |
| 多模态备忘录 | 闹钟 / 日程 / 记录，支持视觉备忘 | 语音链路 | 闹钟、日程管理 |
| 音乐电台 | 随机播放推荐纯音乐 | 语音 / 文本指令 | 陪伴音箱 |
| 听悟智能纪要 | 实时转写、离线录音总结 | WebSocket / RTC（实时需 duplex） | 会议纪要、课堂记录 |
| 物理世界感知 | IPC 视频摘要、结构化标注、自然语言检索 | HTTP | 消费级摄像头 |
| 百炼 / 三方 Agent | 透传至自建智能体、工作流、A2A 服务 | 直连 Agent | 业务定制 |

**通用前提**：开通百炼模型服务并获取 API Key；在多模态开发套件中创建应用（多数直通场景要求选择**全能版**模板，不要选视觉版）；配置完成后**必须点击右上角发布**才能测试。

## 二、链路选型

- **HTTP 直通**：不经过 ASR、意图识别、TTS，请求直接送入 Agent 并返回结果。适合纯图片输入、无需语音输出的场景，参见 [通过HTTP协议接入拍照问答Agent](../../raw/_short/vqa-agent-through-the-http-protocol-3a15a2a67c124417.md) 与 [通过HTTP协议接入图像生成Agent](../../raw/_short/image-agent-6d22b966bdaa5a7b.md)。
- **WebSocket 直通 + TTS**：跳过 ASR / 意图识别，但保留语音合成，适合"拍照后播报答案"。需先理解实时多模态交互协议。
- **WebSocket 语音直通**：保留 ASR，跳过意图识别，把识别结果注入 Agent prompt（如语音生图）。
- **完整链路**：ASR → 意图识别 → Agent → TTS，通过唤醒词/启动指令进入 Agent，是设备端默认形态。
- **RTC**：官方 Android/iOS SDK 内置 RTC，原生支持音视频采集传输；已有三方 RTC 的项目可改用图片序列方式接入 LiveAI。

> **注意**：不同文档对"直通链路"的定义并不一致——拍照问答 HTTP 文档定义为绕过 ASR、意图识别、TTS 三者，而语音直通生图文档定义为仅绕过意图识别（仍走 ASR）。阅读时请以具体文档的流程图为准，不要按名词推断链路组成。

## 三、控制台配置基线

直通类场景的配置高度一致，可作为模板复用：

1. 创建多模态交互应用，模板选**全能版**。
2. 按需开关语音链路：HTTP 直通关闭语音交互；WebSocket + TTS 关闭语音识别、打开语音合成；语音直通生图打开语音识别、关闭语音合成。
3. **保持意图识别、文本模型开启**（这是最容易配错的一步）。
4. 关闭对话承接语、知识库、联网搜索、长期记忆。
5. 技能、MCP 服务全部清空，Agent 只保留目标 Agent。
6. 配置 Agent 的启动指令（直通场景置空）、模型与提示词，发布应用。

> **注意**：直通场景虽然要求"意图识别、文本模型均需打开"，但按官方说明，此配置下使用拍照问答/图像生成**不产生意图识别和文本模型的费用**。不要因为担心计费而关闭这两项，否则链路无法工作。

模型选择建议：拍照问答选"视觉理解均衡版"；图像生成的涂鸦生图提供图生图高级版/均衡版/轻量版；HTTP 生图场景文本模型选"多模态交互专有模型-高速版"，并将携带上下文轮数设为 `5`。

## 四、关键参数

### 4.1 HTTP 请求公共字段

| 参数 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `model` | string | 是 | 固定为 `multimodal-dialog` |
| `input.directive` | string | 是 | `Request` |
| `input.app_id` | string | 是 | 多模态应用 ID |
| `input.dialog_id` | string | 否 | 不填为新对话；生图玩法不考虑上下文，可不填 |
| `input.text` | string | — | 文本指令 |

### 4.2 自定义变量透传

自建百炼应用的 prompt 变量通过 `biz_params.user_defined_params.<app_id>.user_prompt_params` 传入：

```json
{
  "biz_params": {
    "user_defined_params": {
      "84***********************acc": {
        "user_prompt_params": { "user_name": "大米" }
      }
    }
  }
}
```

工作流应用的自定义变量则直接以 `agentId` 为 key 平铺，例如 `{"2009506107285893120": {"name": "小熊食堂"}}`，可通过 `Start` 或 `UpdateInfo` 指令下发；`UpdateInfo` 设置的参数会在后续每次请求 Agent 时携带，同名参数可覆盖更新。详见 [接入百炼智能体应用](../../raw/_short/multimodal-call-app-d2c20dc3e66f7d6c.md) 与 [接入百炼工作流应用](../../raw/_short/multimodal-call-workflow-77e10f2139d72e8b.md)。

> **注意**：智能体应用与工作流应用的透传结构不同——前者需要嵌套 `user_prompt_params`，后者直接平铺业务字段。混用会导致变量注入失败。

### 4.3 直连 Agent

关闭"文本模型"、开启"直连 Agent"后，用户请求直接透传给百炼应用或 A2A 三方 Agent。建联时通过 `parameters.bizParams.commands[]` 指定管道：

```json
[{
  "name": "agent_command",
  "exec_params": { "app_id": "xxxxx", "intent": "open_xxxxx" }
}]
```

`intent` 固定为 `"open_" + agentId`。限制：仅多模态应用支持，语音应用不支持；关闭文本模型后欢迎语、提示词、对话承接语、知识库、长期记忆均不可用，仅下发意图识别结果。完整说明见 [百炼及三方Agent直连调用](../../raw/_short/agent-direct-call-a883fe19e8f8ef22.md)。

### 4.4 音频格式

| 方向 | 参数 | 取值 |
| --- | --- | --- |
| 上行（ASR） | `upstream.audio_format` | `pcm`（16bit 单声道）、`raw-opus`；采样率默认 16000 Hz |
| 下行（TTS） | `downstream.audio_format` | `pcm`、`opus`（OGG 封装）、`raw-opus`、`mp3` |
| 下行 | `downstream.sample_rate` | 8000 / 16000 / 24000 / 48000 Hz，默认 24000 |
| 下行 | `downstream.frame_size` | 10/20/40/60/100/120 ms，默认 60，仅 opus / raw-opus 生效 |

排查格式问题可用 `file input.wav`（Linux）或文件属性（Windows）确认采样率、位深与声道数。详见 [音频采集和播放说明](../../raw/_short/audio-capture-and-playback-instructions-73592f9927f41ea9.md)。

### 4.5 图像与视频约束

- LiveAI 图片仅支持 **base64 编码**，单张 **≤180 KB**，推荐 **500 ms/张**（约 2 fps）。
- 设备端 C SDK 视觉模块：宽高均需 >10 像素，宽高比不超过 200:1 或 1:200，`image_size = 180 * 1024`，`fps` 建议 2。
- 视频通话需设置 `ChainMode = RTC`、`upstream.type = AudioAndVideo`，通过 `biz_params.videos` 下发 `action: connect / exit`，`type: voicechat_video_channel`。语音应用不支持视频通话。

## 五、角色、指令与情绪控制

### 自定义角色与音色

角色由「自定义变量 + prompt + 音色」三要素构成。`voice` 与 `user_prompt_params` 属于**连接级参数**，必须在建联首帧 `run-task` 中传入：

- `payload.parameters.downstream.voice`：音色编码，如 `longanhuan`
- `payload.parameters.biz_params.user_prompt_params`：KV 需与控制台变量名一致

切换角色或音色需**重建 WebSocket 连接**，不支持同一连接内热切换。客户端应维护用户与角色的映射关系。参见 [自定义对话角色实践](../../raw/_short/custom-role-c4d9828202bd1b6a.md)。

声音定制方面，声音复刻需 10~20 秒音频样本，支持 CosyVoice-v3.5-Plus/Flash、v3-Plus/Flash、v2 及千问3-TTS-声音复刻；声音设计仅需自然语言描述，支持 CosyVoice-v3.5-Plus/Flash 与千问3-TTS-声音设计。CosyVoice 系列创建音色免费，Qwen 系列复刻 0.01 元/个、设计 0.2 元/个，创建失败不计费。

### 自定义指令设计原则

指令用于把用户意图转成设备动作（硬件控制、媒体播放、应用跳转）。设计上遵循：描述清晰准确、参数无歧义（枚举约束目前需在描述中说明）、精简而全面、合理合并相似参数（如 `play_media` / `pause_media` 合并为带 `action` 的 `control_playback`）。规范见 [自定义指令实践](../../raw/_short/custom-directive-dcbb03bf90592430.md)。

闹钟场景的关键约定（[通过自定义指令实现闹钟](../../raw/_short/custom-alarm-clock-f298fbb413eccb55.md)）：

- `time_create`、`date_create` 保留用户**原始自然语言表述**，不做格式转换。
- 跨日边界时间（"晚上12点""半夜12点"）必须原样提取，禁止转成 `00:00:00`，日期进位交由下游判断。
- `date_create` 为必填，用户未提日期时默认填 `"今天"`。
- 参数名称不建议修改，参数说明可按业务调整。

> **注意**：闹钟/日程/备忘能力应**优先使用预置的多模态备忘录 Agent**（返回 `set_reminder` / `update_reminder` / `delete_reminder` 结构化指令），仅在需要深度定制时才走自定义指令路线，避免重复造轮子与意图冲突。

### 动作与情绪输出

通过提示词让 LLM 一次推理同时产出动作指令与回复，保证时延与语义一致性。两种输出风格：

- **JSON 格式**：`{"action_query": [{"action":"举右","value":"2"}], "response": "好的"}`，结构清晰、易解析。
- **自然语言格式**：`["抓取",2], ["举右",1]。好的，我将执行这些命令。`，字段冗余更少、时延更低，需按特殊符号解析。

动作列表、字段名与含义均可在提示词中自定义，参考 [动作情绪控制实践](../../raw/_short/action-emotion-control-practice-92906cfe946ce822.md)。

## 六、设备端 C SDK 要点

面向 RTOS / Linux 设备，基础流程为：创建应用 → 购买 license → 获取 APP ID 与 AppSecret → 按芯片型号下载 SDK → 适配 HAL 层（内存、互斥锁、随机数、存储、时间五个模块必须实现）。

库加载规则：

- `libqwen_sdk.a` 必须加载。
- `libc_license.a` 仅 license 模式加载，**后付费模式不能加载**。
- `libhal_dummy.a` 仅用于编译环境验证，HAL 移植完成后应删除。
- `libqwen_test.a` 仅自动化测试使用，生产必须去除。
- 视觉能力加载 `c_visual.h` + `libc_visual.a`；指令能力加载 `libc_mmi_cmd.a` + 对应模块库（如 `libc_mmi_cmd_volume.a`）。

提示词变量通过 `c_mmi_data_set_prompt_param()` 在建联前设置，可在不切换 App ID 的前提下切换角色，甚至将整个 prompt 作为变量重写。指令模块通过 `c_mmi_cmd_<module>_register` 注册回调，音量事件包含 INCREASE / DECREASE / SET / MUTE / UNMUTE，`value` 取值 0–100，实际映射由应用层决定。相关文档：[基于设备端C SDK实现聊天能力](../../raw/_short/chat-capability-based-on-rtos-sdk-019f5c7ac38b3d0b.md)、[设备端C SDK视觉模块接入](../../raw/_short/rtos-sdk-license-mode-vision-module-4064c7e2aac67ce6.md)、[实现硬件设备控制能力](../../raw/_short/device-control-158eb5b11f02efcf.md)。

视觉路由规则：未进入视频通话/极速视频通话时，"我前面有什么"类问答触发 VQA，带翻译意图的触发拍照翻译；一旦进入视频通话，所有图片问答由视频通话接管。

## 七、其他场景注意事项

**语音直通生图**：必须在提示词中定义 `${query}` 变量（只定义、不赋值），系统会把 ASR 结果注入该位置；未定义则语音内容无法进入 prompt。该链路**仅支持文生图**，不支持涂鸦生图与生图助手。

**智能纪要**：需先开通通义听悟-智能纪要后付费服务并发布听悟应用，再在多模应用中绑定。实时转写**只能在 duplex 全双工模式下使用**；退出/暂停需"唤醒词 + 命令"（默认唤醒词"小云"，建议加入听悟热词）；服务端返回 `meeting_state_change` 端指令携带 `dataId`，**有效期 24 小时**，恢复转写需在 Start 指令中携带，过期会返回"重启失败，录音已过期"。离线纪要的退出/暂停/恢复依赖端侧 SDK，无法在控制台体验；且与自带录音技能存在意图冲突，首选关闭录音技能，次选把启动指令语料区分开（如"开启离线纪要"）。参见 [实时转写能力集成](../../raw/_short/realtime-tingwu-meeting-agent-integration-13caf4635d7f9e89.md)。

**IPC 视频摘要与检索**：同一 HTTP 接口通过 `vector_mode` 区分行为，`store` 生成摘要并入库，`retrieve` 检索历史视频；检索结合向量相似度与大模型语义精排，按阈值或 Top-K 返回。首次使用需单独开通物理世界感知服务。详见 [IPC视频摘要&视频检索](../../raw/_short/ipc-video-summary-and-retrieval-de7b35b0d8ef4d1c.md)。

**音乐电台**：当前曲库为纯音乐（无人声）。语音应用与多模态应用返回结构不同——语音应用需解析 `payload.output.extra_info.tool_calls`（`id` 为 `music_radio`，`function.name` 为 `play_music`，`arguments.music_info` 为 JSON 字符串含 mp3 链接），接入时务必按应用类型分别处理。

## 八、常见踩坑清单

1. 直通场景误关意图识别或文本模型 → 链路不通。
2. 选了"视觉版"模板而非"全能版" → 配置项缺失。
3. 配置后忘记发布 → 测试无效。
4. 试图在同一 WebSocket 连接内切换音色/角色 → 不生效，必须重连。
5. 语音生图未定义 `${query}` → ASR 结果丢失。
6. LiveAI

## 来源文档

- [最佳实践](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-best-practices)
- [接入百炼及三方Agent](../../raw/_short/bailian-and-tripartite-agent-0becda1ff551a69e.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-and-tripartite-agent)
- [百炼及三方Agent直连调用](../../raw/_short/agent-direct-call-a883fe19e8f8ef22.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-direct-call)
- [接入多模态备忘录Agent](../../raw/_short/multimodal-memo-agent-243b387c1001b198.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-memo-agent)
- [接入百炼工作流应用](../../raw/_short/multimodal-call-workflow-77e10f2139d72e8b.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-call-workflow)
- [接入拍照问答Agent](../../raw/_short/vqa-agent-1cc7bd7c417f3824.md) · [官网](https://help.aliyun.com/zh/model-studio/vqa-agent)
- [接入百炼智能体应用](../../raw/_short/multimodal-call-app-d2c20dc3e66f7d6c.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-call-app)
- [接入图像生成Agent](../../raw/_short/generateimgagent-8151394c7801d463.md) · [官网](https://help.aliyun.com/zh/model-studio/generateimgagent)
- [通过HTTP协议接入拍照问答Agent](../../raw/_short/vqa-agent-through-the-http-protocol-3a15a2a67c124417.md) · [官网](https://help.aliyun.com/zh/model-studio/vqa-agent-through-the-http-protocol)
- [通过WebSocket协议接入拍照问答Agent和语音合成](../../raw/_short/vqa-agent-via-websocket-protocol-2584339c4c55bad5.md) · [官网](https://help.aliyun.com/zh/model-studio/vqa-agent-via-websocket-protocol)
- [通过HTTP协议接入图像生成Agent](../../raw/_short/image-agent-6d22b966bdaa5a7b.md) · [官网](https://help.aliyun.com/zh/model-studio/image-agent)
- [语音请求直通图像生成Agent(websocket)](../../raw/_short/audio-to-generateimgagent-3a58223be82e0fc1.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-to-generateimgagent)
- [接入音乐电台Agent](../../raw/_short/music-agent-a9913e80d6436ddd.md) · [官网](https://help.aliyun.com/zh/model-studio/music-agent)
- [接入视频通话Agent](../../raw/_short/live-api-integration-c17bacbcc3a0f42e.md) · [官网](https://help.aliyun.com/zh/model-studio/live-api-integration)
- [三方RTC接入视频通话](../../raw/_short/third-party-rtc-invoke-liveai-91801368bca43dc3.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-rtc-invoke-liveai)
- [接入听悟智能纪要Agent](../../raw/_short/fast-integrate-tingwu-meeting-agent-fc40c58a52f8b60f.md) · [官网](https://help.aliyun.com/zh/model-studio/fast-integrate-tingwu-meeting-agent)
- [录音纪要Agent使用教程](../../raw/_short/recording-summary-agent-tutorial-8033b70ab47a9a8f.md) · [官网](https://help.aliyun.com/zh/model-studio/recording-summary-agent-tutorial)
- [快速集成智能纪要Agent](../../raw/_short/fast-integrate-offline-tingwu-meeting-agent-c9061ca43c1cff3c.md) · [官网](https://help.aliyun.com/zh/model-studio/fast-integrate-offline-tingwu-meeting-agent)
- [接入物理世界感知Agent](../../raw/_short/physical-world-perception-agent-c74e53bcc88301f5.md) · [官网](https://help.aliyun.com/zh/model-studio/physical-world-perception-agent)
- [实时转写能力集成](../../raw/_short/realtime-tingwu-meeting-agent-integration-13caf4635d7f9e89.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tingwu-meeting-agent-integration)
- [IPC视频摘要&视频检索](../../raw/_short/ipc-video-summary-and-retrieval-de7b35b0d8ef4d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/ipc-video-summary-and-retrieval)
- [自定义对话角色实践](../../raw/_short/custom-role-c4d9828202bd1b6a.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-role)
- [动作情绪控制实践](../../raw/_short/action-emotion-control-practice-92906cfe946ce822.md) · [官网](https://help.aliyun.com/zh/model-studio/action-emotion-control-practice)
- [自定义指令实践](../../raw/_short/custom-directive-dcbb03bf90592430.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-directive)
- [通过自定义指令实现闹钟](../../raw/_short/custom-alarm-clock-f298fbb413eccb55.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-alarm-clock)
- [声音复刻及声音设计实践](../../raw/_short/voice-cloning-and-voice-design-98fea69baef9443c.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-cloning-and-voice-design)
- [音频采集和播放说明](../../raw/_short/audio-capture-and-playback-instructions-73592f9927f41ea9.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-capture-and-playback-instructions)
- [设备端C SDK最佳实践](../../raw/_short/rtos-c-sdk-best-practices-4c1ef3a920a059f8.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-c-sdk-best-practices)
- [基于设备端C SDK实现聊天能力](../../raw/_short/chat-capability-based-on-rtos-sdk-019f5c7ac38b3d0b.md) · [官网](https://help.aliyun.com/zh/model-studio/chat-capability-based-on-rtos-sdk)
- [设备端C SDK视觉模块接入](../../raw/_short/rtos-sdk-license-mode-vision-module-4064c7e2aac67ce6.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-sdk-license-mode-vision-module)
- [设备端C SDK提示词变量设置](../../raw/_short/rtos-license-prompt-params-49b25f5c9ab8c935.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-license-prompt-params)
- [实现硬件设备控制能力](../../raw/_short/device-control-158eb5b11f02efcf.md) · [官网](https://help.aliyun.com/zh/model-studio/device-control)
- [设备端C SDK实现音量控制](../../raw/_short/rtos-sdk-license-117175d09e8c35ef.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-sdk-license)


