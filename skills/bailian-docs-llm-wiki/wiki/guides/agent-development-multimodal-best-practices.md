# agent development multimodal best practices

百炼多模态交互开发套件通过统一的 WebSocket/HTTP/RTC 链路，将语音识别、意图识别、视觉理解、语音合成与各类官方 Agent 组合成可配置的实时交互应用。本文汇总官方 Agent 接入方式、关键参数、直通链路配置、自定义指令与角色实践，以及设备端 C SDK 的集成要点，帮助开发者在智能眼镜、机器狗、拍学机、IPC 摄像头等硬件场景中快速落地。完整实践清单见 [最佳实践](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-best-practices.md)。

## 一、能力总览与适用场景

| Agent / 能力 | 典型场景 | 支持链路 |
| --- | --- | --- |
| 拍照问答（VQA） | 智能眼镜"帮我看看这是什么"、拍学机识图 | HTTP 直通、WebSocket 直通+TTS、完整语音链路 |
| 图像生成 | 壁纸生成、涂鸦作画、AI 打印机文生图 | HTTP 直通（三种玩法）、WebSocket 语音直通（仅文生图） |
| 视频通话（LiveAI） | 文物讲解、景点导览、烹饪指导、模拟面试 | RTC（Android/iOS SDK 内置）、三方 RTC + 图片序列 |
| 多模态备忘录 | 闹钟、日程、记录，支持视觉备忘 | 语音链路 + 端侧指令回调 |
| 音乐电台 | 随机播放推荐纯音乐 | 语音/文本进入，SDK 解析 mp3 链接 |
| 听悟智能纪要 | 会议实时转写、离线录音总结 | WebSocket / RTC，实时转写仅 duplex |
| 物理世界感知 | IPC 视频摘要、结构化标注、自然语言检索 | HTTP（`vector_mode` 区分入库/检索） |
| 百炼及三方 Agent | 自建智能体、工作流、A2A 三方服务 | 意图路由或直连透传 |

> **注意**：视频通话与"直连 Agent"功能**仅多模态应用支持，语音应用不支持**。创建应用时请选择多模态应用；直通链路场景需选择"全能版"模板而非"视觉版"。

## 二、通用接入流程

所有 Agent 接入遵循同一套流程：

1. 开通百炼模型服务并获取 API Key（鉴权凭证）。
2. 在多模态开发套件控制台创建应用，按需开关语音识别、语音合成、意图识别、文本模型。
3. 关闭不需要的对话承接语、知识库、联网搜索、长期记忆；清空无关技能/MCP 服务，Agent 列表只保留目标能力。
4. 配置 Agent 的启动指令、模型档位与提示词。
5. **点击右上角发布**——未发布的应用无法测试和调用。
6. 客户端通过 SDK 或协议接入，`model` 固定为 `multimodal-dialog`，`app_id` 取自控制台"我的应用"。

### 直通链路的配置约定

直通链路指绕过 ASR / 意图识别 / TTS，把请求直接送入 Agent 并原样返回结果。

> **注意**：多篇直通文档（[通过HTTP协议接入拍照问答Agent](../../raw/_short/vqa-agent-through-the-http-protocol-3a15a2a67c124417.md)、[通过HTTP协议接入图像生成Agent](../../raw/_short/image-agent-6d22b966bdaa5a7b.md)）均强调：**即使走直通链路，控制台的"意图识别"和"文本模型"开关也必须保持打开**，只需关闭语音交互。按此配置使用直通 Agent 不会产生意图识别与文本模型费用。这与"直连 Agent"模式（需关闭文本模型）是两套不同机制，不要混淆。

各场景的语音开关差异：

- HTTP 直通 VQA / 生图：关闭语音交互。
- WebSocket 直通 VQA + TTS：关闭语音识别，打开语音合成。
- WebSocket 语音直通生图：打开语音识别，关闭语音合成。

## 三、关键参数速查

### 3.1 音频格式

参见 [音频采集和播放说明](../../raw/_short/audio-capture-and-playback-instructions-73592f9927f41ea9.md)。

| 方向 | 参数 | 取值 |
| --- | --- | --- |
| 上行（ASR） | `upstream.audio_format` | `pcm`（16bit 单声道）、`raw-opus`（定长发送） |
| 上行采样率 | `upstream.sample_rate` | 默认 16000 Hz |
| 下行（TTS） | `downstream.audio_format` | `pcm`、`opus`（OGG 封装）、`raw-opus`、`mp3` |
| 下行采样率 | `downstream.sample_rate` | 8000 / 16000 / 24000 / 48000 Hz，默认 24000 |
| 帧长 | `downstream.frame_size` | 10/20/40/60/100/120 ms，默认 60，仅 opus 系生效 |

文件大小估算：`采样率 × 采样位数 × 声道数 × 秒数 / (8×1024×1024)` MiB。

### 3.2 视觉数据约束

- 图片仅支持 **base64** 编码，单张 **≤ 180 KB**。
- 宽高均需 > 10 像素，宽高比不超过 200:1 或 1:200。
- LiveAI 建议 **500 ms/张**（约 2 fps）提交视频帧，同时保持实时音频输入。
- C SDK 中对应 `c_visual_config_t` 的 `image_size = 180*1024`、`fps = 2`、`data_type = C_VISUAL_DATA_BASE64`。

### 3.3 参数透传结构

给自建百炼应用/工作流传参统一走 `biz_params`：

```json
{
  "biz_params": {
    "user_defined_params": {
      "<app_id>": { "user_prompt_params": { "user_name": "大米" } }
    }
  }
}
```

- `user_defined_params` 以 **agentId / app_id 为 key**，对象内参数传给对应 Agent。
- 百炼智能体应用的 prompt 变量放在 `user_prompt_params` 下；工作流自定义变量直接平铺。
- 会话中可通过 `UpdateInfo` 更新同名参数，更新后每次请求都会携带，下一次请求 Agent 时生效。
- 连接级参数 `downstream.voice` 与 `biz_params.user_prompt_params` 必须在首帧 `run-task` 中传入。

### 3.4 直连 Agent 建联指令

关闭"文本模型"、开启"直连 Agent"后，通过 `commands[]` 建立透传管道：

```json
[{
  "name": "agent_command",
  "exec_params": { "app_id": "xxxxx", "intent": "open_xxxxx" }
}]
```

`intent` 固定为 `"open_" + agentId`。详见 [百炼及三方Agent直连调用](../../raw/_short/agent-direct-call-a883fe19e8f8ef22.md)。

> **注意**：关闭文本模型后，欢迎语、提示词、对话承接语、知识库、长期记忆全部失效，仅下发意图识别结果；重新开启文本模型即可恢复。

## 四、分场景实践要点

### 4.1 拍照问答

两种接入形态见 [接入拍照问答Agent](../../raw/_short/vqa-agent-1cc7bd7c417f3824.md)：仅需图片理解结果用 HTTP；需要把结果播报出来用 WebSocket + TTS。若要在完整语音链路中使用（用户直接说"帮我看看这是什么"），应走标准 VQA 流程而非直通。

配置要点：启动指令置空，模型推荐"视觉理解均衡版"，提示词按场景编写（物体/场景、人物动作、文字信息、环境氛围、视角构图）。HTTP 请求 `input.directive` 为 `Request`。

### 4.2 图像生成

HTTP 直通支持涂鸦生图、生图助手（图生图）、文生图三种玩法；涂鸦生图可选图生图高级版/均衡版/轻量版。每种玩法均可配置提示词、正向提示词智能优化、反向提示词，提示词支持变量动态注入。生图不考虑上下文，`dialog_id` 可不填。

> **注意**：语音直通生图**只支持文生图**，不支持涂鸦生图和生图助手。且必须在提示词中定义 `${query}` 变量（只定义、不赋值），系统才会把 ASR 结果注入 prompt；未定义该变量则语音内容无法传入生图模型。参见 [语音请求直通图像生成Agent(websocket)](../../raw/_short/audio-to-generateimgagent-3a58223be82e0fc1.md)。

### 4.3 视频通话

- 官方 Android/iOS SDK 内置 RTC：设置 `ChainMode = RTC`、`upstream.type = AudioAndVideo`，等待 Listening 状态后发送切换指令，或语音说"进入视频通话"。
- 进出视频模式通过 `biz_params.videos` 下发 `{"action":"connect"/"exit","type":"voicechat_video_channel"}`。
- 已有三方 RTC 的项目可保留原链路，由服务端抽帧后按图片序列提交，见 [三方RTC接入视频通话](../../raw/_short/third-party-rtc-invoke-liveai-91801368bca43dc3.md)。

### 4.4 备忘录与自定义指令

优先使用预置的多模态备忘录 Agent，它把语音解析为 `set_reminder` / `update_reminder` / `delete_reminder` 三类指令，出参含 `content`、`date`、`time`、`daysOfWeek`、`daysOfMonth`、`monthsOfYear`、`type`（间隔单位）、`reminder_id`，视觉备忘还带 `pic_url_list`。设备端据 `name` 字段执行本地操作。

需要自定义时参考 [自定义指令实践](../../raw/_short/custom-directive-dcbb03bf90592430.md) 与其中的闹钟示例，核心原则：

- 工具描述清晰准确，避免"查看天气"这类过宽表述。
- 参数无歧义，枚举约束目前只能写在描述里（控制台暂未开放 enum 定义）。
- 精简而全面，合并相似参数（如 play/pause 合并为 `control_playback` + `action`）。
- 时间/日期参数**原样提取用户表述**，不做格式转换；"晚上12点"不得转成 `00:00:00`，跨日进位交由下游处理；未提日期时 `date_create` 默认填"今天"。

### 4.5 听悟智能纪要

需先开通通义听悟-智能纪要按量付费服务并发布听悟应用，再在多模应用中绑定。

- 实时转写**只能在 duplex 全双工模式下使用**；开启后服务端不再回复语音，改为持续下发转写/翻译结果。
- 服务端返回 `meeting_state_change` 端指令，携带状态与 `dataId`，**必须妥善保存**，恢复转写时在 Start 指令中回传。
- `dataId` 有效期 **24 小时**，过期或错误会返回"重启失败，录音已过期"。
- 退出/暂停需"唤醒词 + 命令"（默认唤醒词"小云"），建议把唤醒词加入听悟热词。
- 离线纪要依赖端侧录音，返回 `start_local_recording` / `pause_local_recording` / `resume_local_recording` / `end_local_recording`；暂停/恢复/退出指令无法在控制台体验，只能用 SDK 验证。
- 为避免与自带录音技能的意图冲突，首选关闭录音技能，次选把启动指令语料区分开（如"开启离线纪要"）。

详见 [实时转写能力集成](../../raw/_short/realtime-tingwu-meeting-agent-integration-13caf4635d7f9e89.md)。

### 4.6 IPC 视频摘要与检索

同一个 HTTP 接口通过 `vector_mode` 区分两种行为：`store` 生成摘要与结构化标签并向量化入库，`retrieve` 做自然语言检索（向量相似度 + 大模型语义精排，按阈值或 Top-K 返回）。首次使用需单独开通物理世界感知服务，控制台只勾选该应用。参见 [IPC视频摘要&视频检索](../../raw/_short/ipc-video-summary-and-retrieval-de7b35b0d8ef4d1c.md)。

### 4.7 音乐电台

语音说"进入音乐电台"或 `requestToRespond("prompt", "进入音乐电台", null)`。当前曲库为纯音乐（无人声）。

> **注意**：语音应用与多模态应用的返回数据结构不同——语音应用需解析 `payload.output.extra_info.tool_calls`（`id` 为 `music_radio`，`function.name` 为 `play_music`，`arguments.music_info` 是 JSON 字符串，内含 `audios` mp3 链接）。接入前请先确认应用类型，避免解析失败。

## 五、个性化与表现力

### 5.1 自定义角色与音色

角色 = 自定义变量 + prompt + 音色的组合。控制台在提示词中新增 `${name}` 等变量，客户端建联时传入：

| 参数路径 | 说明 |
| --- | --- |
| `payload.parameters.downstream.voice` | 角色音色编码，如 `longanhuan` |
| `payload.parameters.biz_params.user_prompt_params` | 变量 KV，需与控制台配置一致 |

> **注意**：`voice` 与 `user_prompt_params` 属于**连接级参数**，只能在首帧 `run-task` 传入。切换角色或音色必须重建 WebSocket 连接，系统不支持同一连接内热切换。若只想换人设不换音色，可用提示词变量在同一 `app_id` 下切换，甚至把整段提示词作为变量由设备端下发。参见 [自定义对话角色实践](../../raw/_short/custom-role-c4d9828202bd1b6a.md)。

### 5.2 声音复刻与声音设计

- **声音复刻**：提供 10~20 秒音频样本即可生成定制音色，无需训练。支持 CosyVoice-v3.5-Plus/Flash、v3-Plus/Flash、v2，以及千问3-TTS-声音复刻。
- **声音设计**：无需样本，用自然语言描述创建音色。支持 CosyVoice-v3.5-Plus/Flash 与千问3-TTS-声音设计。
- 计费差异：CosyVoice 系列创建音色免费；Qwen 系列复刻 0.01 元/个、设计 0.2 元/个，创建失败不计费。
- 控制台必须先选中上述支持模型之一，才能执行复刻/设计；同步音色列表前需先创建音色列表，再通过 Prefix 拉取。

### 5.3 动作与情绪控制

通过提示词让 LLM 一次推理同时产出动作指令与回复文本，保证低时延与动作-语义一致性。两种输出风格：

- **JSON 格式**：`{"action_query":[{"action":"举右","value":"2"}],"response":"好的"}`，字段名与含义均可在提示词中自定义，便于严格解析。
- **自然语言格式**：`["抓取",2], ["举右",1]。好的，我将执行这些命令。`，减少字段冗余带来的时延，端侧按特殊符号解析。

提示词需明确连续动作的次数统计规则（"再"表示延续前一动作、数字关联前序动作）。参见 [动作情绪控制实践](../../raw/_short/action-emotion-control-practice-92906cfe946ce822.md)。

## 六、设备端 C SDK 集成

面向 RTOS/Linux 设备，入口见 [设备端C SDK最佳实践](../../raw/_short/rtos-c-sdk-best-practices-4c1ef3a920a059f8.md)。

**基础聊天能力**：创建应用、购买 license、获取 APP ID 与 AppSecret，按芯片型号下载 SDK 包。

- `libqwen_sdk.a` 必须加载；license 模式加载 `libc_license.a`，**后付费模式不能加载该库**。
- `libhal_dummy.a` 仅用于编译环境检查，HAL 移植完成后应删除；`libqwen_test.a` 生产环境需去除。
- 必须自行实现 HAL 层：内存、互斥锁、随机数、存储、时间等模块，否则 SDK 无法工作。

**视觉模块**：加载 `c_visual.h` 与 `libc_visual.a`，`visual_mode` 支持按位或组合（`C_VISUAL_MODE_VQA | C_VISUAL_MODE_LIVE_AI | C_VISUAL_MODE_OMNI`），`C_VISUAL_MODE_NONE` 不可作为取值。未进入视频通话时，"我前面有什么"触发 VQA、带翻译意图的问句触发拍照翻译；进入视频通话/极速视频通话后，所有图片问答由该模式接管。

**提示词变量**：`c_mmi_data_set_prompt_param(prompt, ARRAY_SIZE(prompt))` 在初始化后设置，键值对会出现在建联 `cmd_start` 的 `biz_params.user_prompt_params` 中。

**硬件控制**：按模块加载 `libc_mmi_cmd_<module>.

## 来源文档

- [最佳实践](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-best-practices)
- [接入百炼及三方Agent](../../raw/_short/bailian-and-tripartite-agent-0becda1ff551a69e.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-and-tripartite-agent)
- [接入多模态备忘录Agent](../../raw/_short/multimodal-memo-agent-243b387c1001b198.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-memo-agent)
- [接入百炼智能体应用](../../raw/_short/multimodal-call-app-d2c20dc3e66f7d6c.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-call-app)
- [百炼及三方Agent直连调用](../../raw/_short/agent-direct-call-a883fe19e8f8ef22.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-direct-call)
- [接入拍照问答Agent](../../raw/_short/vqa-agent-1cc7bd7c417f3824.md) · [官网](https://help.aliyun.com/zh/model-studio/vqa-agent)
- [接入百炼工作流应用](../../raw/_short/multimodal-call-workflow-77e10f2139d72e8b.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-call-workflow)
- [通过WebSocket协议接入拍照问答Agent和语音合成](../../raw/_short/vqa-agent-via-websocket-protocol-2584339c4c55bad5.md) · [官网](https://help.aliyun.com/zh/model-studio/vqa-agent-via-websocket-protocol)
- [通过HTTP协议接入拍照问答Agent](../../raw/_short/vqa-agent-through-the-http-protocol-3a15a2a67c124417.md) · [官网](https://help.aliyun.com/zh/model-studio/vqa-agent-through-the-http-protocol)
- [接入图像生成Agent](../../raw/_short/generateimgagent-8151394c7801d463.md) · [官网](https://help.aliyun.com/zh/model-studio/generateimgagent)
- [通过HTTP协议接入图像生成Agent](../../raw/_short/image-agent-6d22b966bdaa5a7b.md) · [官网](https://help.aliyun.com/zh/model-studio/image-agent)
- [语音请求直通图像生成Agent(websocket)](../../raw/_short/audio-to-generateimgagent-3a58223be82e0fc1.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-to-generateimgagent)
- [接入音乐电台Agent](../../raw/_short/music-agent-a9913e80d6436ddd.md) · [官网](https://help.aliyun.com/zh/model-studio/music-agent)
- [接入听悟智能纪要Agent](../../raw/_short/fast-integrate-tingwu-meeting-agent-fc40c58a52f8b60f.md) · [官网](https://help.aliyun.com/zh/model-studio/fast-integrate-tingwu-meeting-agent)
- [录音纪要Agent使用教程](../../raw/_short/recording-summary-agent-tutorial-8033b70ab47a9a8f.md) · [官网](https://help.aliyun.com/zh/model-studio/recording-summary-agent-tutorial)
- [快速集成智能纪要Agent](../../raw/_short/fast-integrate-offline-tingwu-meeting-agent-c9061ca43c1cff3c.md) · [官网](https://help.aliyun.com/zh/model-studio/fast-integrate-offline-tingwu-meeting-agent)
- [实时转写能力集成](../../raw/_short/realtime-tingwu-meeting-agent-integration-13caf4635d7f9e89.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tingwu-meeting-agent-integration)
- [接入物理世界感知Agent](../../raw/_short/physical-world-perception-agent-c74e53bcc88301f5.md) · [官网](https://help.aliyun.com/zh/model-studio/physical-world-perception-agent)
- [接入视频通话Agent](../../raw/_short/live-api-integration-c17bacbcc3a0f42e.md) · [官网](https://help.aliyun.com/zh/model-studio/live-api-integration)
- [IPC视频摘要&视频检索](../../raw/_short/ipc-video-summary-and-retrieval-de7b35b0d8ef4d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/ipc-video-summary-and-retrieval)
- [动作情绪控制实践](../../raw/_short/action-emotion-control-practice-92906cfe946ce822.md) · [官网](https://help.aliyun.com/zh/model-studio/action-emotion-control-practice)
- [自定义对话角色实践](../../raw/_short/custom-role-c4d9828202bd1b6a.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-role)
- [通过自定义指令实现闹钟](../../raw/_short/custom-alarm-clock-f298fbb413eccb55.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-alarm-clock)
- [自定义指令实践](../../raw/_short/custom-directive-dcbb03bf90592430.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-directive)
- [声音复刻及声音设计实践](../../raw/_short/voice-cloning-and-voice-design-98fea69baef9443c.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-cloning-and-voice-design)
- [音频采集和播放说明](../../raw/_short/audio-capture-and-playback-instructions-73592f9927f41ea9.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-capture-and-playback-instructions)
- [设备端C SDK最佳实践](../../raw/_short/rtos-c-sdk-best-practices-4c1ef3a920a059f8.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-c-sdk-best-practices)
- [基于设备端C SDK实现聊天能力](../../raw/_short/chat-capability-based-on-rtos-sdk-019f5c7ac38b3d0b.md) · [官网](https://help.aliyun.com/zh/model-studio/chat-capability-based-on-rtos-sdk)
- [设备端C SDK视觉模块接入](../../raw/_short/rtos-sdk-license-mode-vision-module-4064c7e2aac67ce6.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-sdk-license-mode-vision-module)
- [设备端C SDK提示词变量设置](../../raw/_short/rtos-license-prompt-params-49b25f5c9ab8c935.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-license-prompt-params)
- [实现硬件设备控制能力](../../raw/_short/device-control-158eb5b11f02efcf.md) · [官网](https://help.aliyun.com/zh/model-studio/device-control)
- [设备端C SDK实现音量控制](../../raw/_short/rtos-sdk-license-117175d09e8c35ef.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-sdk-license)
- [三方RTC接入视频通话](../../raw/_short/third-party-rtc-invoke-liveai-91801368bca43dc3.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-rtc-invoke-liveai)


