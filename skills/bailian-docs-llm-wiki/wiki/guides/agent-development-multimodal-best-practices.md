# agent development multimodal best practices

本页汇总百炼多模态交互开发套件（Multimodal Dialog）中各类 Agent 的接入方式、关键参数与工程约束，覆盖拍照问答、图像生成、视频通话、听悟纪要、物理世界感知、备忘录等官方 Agent，以及百炼自建应用与三方 A2A Agent 的直连调用。内容面向设备端与服务端开发者，重点说明「全链路」与「直通链路」两种模式的配置差异、参数透传路径和常见踩坑点。完整实践清单见 [最佳实践](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-best-practices.md)。

## 一、能力矩阵与链路选择

| Agent / 能力 | 典型场景 | 支持链路 | 参考文档 |
| --- | --- | --- | --- |
| 拍照问答（VQA） | 智能眼镜、拍学机拍照识图 | HTTP 直通、WebSocket 直通+TTS、全链路 | [通过HTTP协议接入拍照问答Agent](../../raw/_short/vqa-agent-through-the-http-protocol-3a15a2a67c124417.md) |
| 图像生成 | 壁纸、涂鸦作画、AI 打印机 | HTTP 直通（文生图/图生图/涂鸦）、WebSocket 语音直通（仅文生图） | [接入图像生成Agent](../../raw/_short/generateimgagent-8151394c7801d463.md) |
| 视频通话（LiveAI） | 导览、烹饪指导、模拟面试 | 官方 SDK RTC、三方 RTC + 图片序列 | [接入视频通话Agent](../../raw/_short/live-api-integration-c17bacbcc3a0f42e.md) |
| 听悟智能纪要 | 会议实时转写、录音总结 | WebSocket / RTC 全链路（duplex） | [实时转写能力集成](../../raw/_short/realtime-tingwu-meeting-agent-integration-13caf4635d7f9e89.md) |
| 物理世界感知 | IPC 视频摘要与语义检索 | HTTP（`vector_mode` 区分入库/检索） | [IPC视频摘要&视频检索](../../raw/_short/ipc-video-summary-and-retrieval-de7b35b0d8ef4d1c.md) |
| 多模态备忘录 | 闹钟、日程、记录（含视觉备忘） | 全链路，返回结构化指令 | [接入多模态备忘录Agent](../../raw/_short/multimodal-memo-agent-243b387c1001b198.md) |
| 音乐电台 | 随机播放推荐纯音乐 | 语音 / 文本指令进入 | [接入音乐电台Agent](../../raw/_short/music-agent-a9913e80d6436ddd.md) |
| 百炼应用 / 三方 Agent | 自定义业务智能体、工作流、A2A | 意图路由 或 直连透传 | [百炼及三方Agent直连调用](../../raw/_short/agent-direct-call-a883fe19e8f8ef22.md) |

**链路选择原则**：只需要「图片/文本进、结果出」时用 HTTP 直通；需要语音播报结果时用 WebSocket 直通 + TTS；需要 ASR、多轮对话、意图路由时用全链路。

> **注意**：各文档对「直通链路」的定义并不统一。[通过HTTP协议接入拍照问答Agent](../../raw/_short/vqa-agent-through-the-http-protocol-3a15a2a67c124417.md) 定义为不经过 ASR、意图识别、TTS；而 [语音请求直通图像生成Agent(websocket)](../../raw/_short/audio-to-generateimgagent-3a58223be82e0fc1.md) 定义为仅不经过意图识别（仍走 ASR）。实现时以「控制台开关组合 + 是否计费」为准，不要依赖名词本身。

## 二、支持的模型与音色

- **文本模型**：接入百炼智能体应用时示例使用 `通义千问-Turbo-Latest 1M`，需**关闭思考模式**以降低时延；图像生成直通链路推荐 `多模态交互专有模型-高速版`。
- **视觉理解**：拍照问答推荐「视觉理解均衡版」。
- **图像生成**：涂鸦生图可选「图生图高级版 / 均衡版 / 轻量版」；每种玩法均支持提示词、正向提示词智能优化、反向提示词，提示词内可插入变量。
- **转写模型**：听悟应用侧可选 `paraformer-v2`，并配置角色分离人数、识别语种、翻译目标语言。
- **音色定制**（见 [声音复刻及声音设计实践](../../raw/_short/voice-cloning-and-voice-design-98fea69baef9443c.md)）：
  - 声音复刻：10~20 秒样本，无需训练。支持 CosyVoice-v3.5-Plus/Flash、v3-Plus/Flash、v2，以及千问3-TTS-声音复刻。
  - 声音设计：仅自然语言描述。支持 CosyVoice-v3.5-Plus/Flash、千问3-TTS-声音设计。
  - 计费：CosyVoice 系列创建音色免费；Qwen 系列复刻 0.01 元/个、设计 0.2 元/个，创建失败不计费。控制台必须先选中上述模型之一才能执行复刻/设计。

## 三、关键参数

### 3.1 建联参数（WebSocket `run-task`）

```json
{
  "header": {"action": "run-task", "streaming": "duplex", "task_id": "..."},
  "payload": {
    "task_group": "aigc", "task": "multimodal-generation",
    "function": "generation", "model": "multimodal-dialog",
    "input": {"workspace_id": "...", "app_id": "...", "directive": "Start"},
    "parameters": {
      "upstream": {"sample_rate": 16000, "type": "AudioAndVideo", "mode": "tap2talk",
                   "audio_format": "pcm", "enable_server_vad_start": false},
      "downstream": {"voice": "longanhuan", "sample_rate": 16000, "audio_format": "mp3",
                     "volume": 50, "speech_rate": 100, "pitch_rate": 100,
                     "intermediate_text": "transcript,dialog"},
      "biz_params": {"user_prompt_params": {"name": "阿云", "skill": "唱歌"}}
    }
  }
}
```

- `model` 固定为 `multimodal-dialog`；HTTP 直通时 `input.directive` 为 `Request`。
- `dialog_id` 不填即新对话，服务端下发 36 字符 ID；续聊时回传。
- `upstream.type` 为 `AudioAndVideo` 且 `ChainMode=RTC` 时才能使用视频通话。

### 3.2 音频格式（音频采集和播放说明）

| 方向 | 参数 | 取值 |
| --- | --- | --- |
| 上行 ASR | `upstream.audio_format` | `pcm`（16bit 单声道）、`raw-opus`（定长发送）；采样率默认 16000 Hz |
| 下行 TTS | `downstream.audio_format` | `pcm`、`opus`（OGG 封装）、`raw-opus`、`mp3` |
| 下行 TTS | `downstream.sample_rate` | 8000 / 16000 / 24000 / 48000 Hz，默认 24000 |
| 下行 TTS | `downstream.frame_size` | 10/20/40/60/100/120 ms，默认 60，仅 opus / raw-opus 生效 |

文件大小估算：`采样率 × 位深 × 声道 × 时长(s) / (8×1024×1024)` MiB。

### 3.3 图像与视频约束

- 图片仅支持 **base64** 编码，单张 **≤180 KB**（云端硬限制）。
- 宽高均需 >10 px，宽高比不超过 200:1 或 1:200。
- 三方 RTC 方案推荐 **500 ms/张**（即 fps=2）发送视频帧，同时保持实时音频输入，参见 [三方RTC接入视频通话](../../raw/_short/third-party-rtc-invoke-liveai-91801368bca43dc3.md)。
- 设备端 C SDK 中对应 `c_visual_config_t`：`data_type=C_VISUAL_DATA_BASE64`（必选）、`image_size=180*1024`、`fps=2`；`visual_mode` 可按位或组合 `C_VISUAL_MODE_VQA | C_VISUAL_MODE_LIVE_AI | C_VISUAL_MODE_OMNI`，不可取 `C_VISUAL_MODE_NONE`。

### 3.4 参数透传路径（易混淆）

| 目标 | 路径 | 说明 |
| --- | --- | --- |
| 多模应用自身提示词变量 | `parameters.biz_params.user_prompt_params` | 连接级，建联首帧传入 |
| 百炼智能体应用 [prompt](prompt.md) 变量 | `biz_params.user_defined_params.<app_id>.user_prompt_params` | 见 [接入百炼智能体应用](../../raw/_short/multimodal-call-app-d2c20dc3e66f7d6c.md) |
| 百炼工作流自定义变量 | `biz_params.user_defined_params.<agentId>.{变量名}` | 无 `user_prompt_params` 层级，见 [接入百炼工作流应用](../../raw/_short/multimodal-call-workflow-77e10f2139d72e8b.md) |
| 直连 Agent 建管道 | `bizParams.commands[]` | `name="agent_command"`，`exec_params.app_id=<agentId>`，`exec_params.intent="open_"+agentId` |

```json
{
  "biz_params": {
    "user_defined_params": {
      "84***********************acc": {
        "user_prompt_params": {"user_name": "大米"}
      }
    }
  }
}
```

对话过程中可用 `UpdateInfo` 更新同名参数，**下一次请求 Agent 时生效**，且此后每次请求都会携带。工作流如需增量返回，需同时打开工作流侧的流式输出开关。

### 3.5 下行指令与结果解析

- **备忘录**：`commands[].name` 取 `set_reminder` / `update_reminder` / `delete_reminder`；`params` 含 `content`、`date`(yyyy-MM-dd)、`time`(HH:mm:ss)、`pic_url_list`、`reminder_id`，循环场景另有 `daysOfWeek` / `daysOfMonth` / `monthsOfYear` 与 `type`（`none/minutely/hourly/daily/weekly/monthly/yearly`）。
- **听悟**：离线录音返回 `start_local_recording` / `pause_local_recording` / `resume_local_recording` / `end_local_recording`；实时转写返回 `meeting_state_change`，其中 `dataId` 必须持久化，**有效期 24 小时**，恢复时通过 Start 指令回传，过期会回复「重启失败，录音已过期」。
- **视频通话**：通过 `requestToRespond` 提交 `parameters.biz_params.videos`，元素为 `{"action":"connect|exit","type":"voicechat_video_channel"}`。
- **音乐电台**：语音应用解析 `payload.output.extra_info.tool_calls`（`id=music_radio`，`function.name=play_music`，`arguments.music_info` 为 JSON 字符串含 mp3 链接）。

> **注意**：音乐电台在**语音应用与多模态应用中的返回数据结构不同**（前者为 `tool_calls`，后者按 `domain` 组织），需按接入的应用类型分别实现解析分支，不要复用同一套解析代码。

## 四、使用方式

### 4.1 直通链路控制台配置（通用模板）

1. 在多模态开发套件创建**多模态交互应用**，模板选**全能版**（不要选视觉版）。
2. 按需关闭语音交互 / 语音识别 / 语音合成；**保持意图识别与文本模型开启**。
3. 关闭对话承接语、知识库、联网搜索、长期记忆。
4. 清空技能、插件与 MCP 服务，Agent 只保留目标 Agent。
5. 配置 Agent：启动指令置空，选择模型与提示词。
6. **点击右上角发布**——未发布无法测试与调用。

按链路差异：HTTP 直通关闭全部语音；WebSocket 直通+TTS 关闭 ASR、打开 TTS；语音直通生图打开 ASR、关闭 TTS。

### 4.2 直连百炼 / 三方 Agent

在「理解和生成」面板中开启**意图识别**、关闭**文本模型**、开启**直连 Agent**，用户请求将直接透传给百炼应用（Agent / 工作流 / 智能体编排）或 A2A 三方 Agent。建联时通过 `agent_command` 指定 `app_id` 与 `intent` 建立管道。

> **注意**：直连 Agent 与直通 Agent 的开关要求相反——直连要求**关闭文本模型**，而拍照问答/生图直通要求**保持文本模型开启**。关闭文本模型后，欢迎语、提示词、对话承接语、知识库、长期记忆均不可用，仅下发意图识别结果。此外直连 Agent **仅多模态应用支持，语音应用不支持**。

### 4.3 设备端 C SDK

参见 [基于设备端C SDK实现聊天能力](../../raw/_short/chat-capability-based-on-rtos-sdk-019f5c7ac38b3d0b.md) 与 [设备端C SDK视觉模块接入](../../raw/_short/rtos-sdk-license-mode-vision-module-4064c7e2aac67ce6.md)。

- 必须加载 `libqwen_sdk.a`；License 模式加载 `libc_license.a`，**后付费模式不能加载该库**；`libqwen_test.a`、`libhal_dummy.a` 生产环境需移除。
- 需自行适配 HAL：`hal_util_mem/mutex/random/storage/time`。
- 视觉模块加载 `c_visual.h` + `libc_visual.a`；指令模块加载 `libc_mmi_cmd.a` + 对应 `libc_mmi_cmd_<module>.a`，注册 `c_mmi_cmd_<module>_register`，回调签名 `int32_t (*)(uint32_t event, char *req_id, void *params)`。
- 音量事件：`INCREASE/DECREASE/SET/MUTE/UNMUTE`，`value` 取值 0–100（`C_MMI_CMD_VALUE_UNDEFINED` 表示默认档位），实际映射由应用层决定。
- 提示词变量通过 `c_mmi_data_set_prompt_param()` 在建联 `cmd_start` 中下发。
- 视觉路由规则：未进入视频通话/极速视频通话时，「我前面有什么」走 VQA、带翻译意图走拍照翻译；**一旦进入视频通话，所有图片问答由视频通话接管**。

## 五、自定义能力实践

### 5.1 自定义角色与音色

控制台配置自定义变量（`${name}` 等）→ 编写角色 [prompt](prompt.md) → 选配音色；客户端维护「用户 ↔ 角色」映射。

> **注意**：`downstream.voice` 与 `biz_params.user_prompt_params` 均为**连接级参数**，必须在建联首帧 `run-task` 中传入，**同一 WebSocket 连接内不支持热切换**，切换角色/音色需重建连接（见 [自定义对话角色实践](../../raw/_short/custom-role-c4d9828202bd1b6a.md)）。[设备端C SDK提示词变量设置](../../raw/_short/rtos-license-prompt-params-49b25f5c9ab8c935.md) 中「不切换 App Id 即可切换角色」指的是复用同一应用，并不意味着可以免重连。

### 5.2 自定义指令设计规范

参见 [自定义指令实践](../../raw/_short/custom-directive-dcbb03bf90592430.md)：

- 描述清晰具体（「查询指定日期的天气情况」优于「查看天气」）。
- 参数无歧义；**枚举值定义暂未开放**，需在参数描述中文字约定取值。
- 精简而全面，避免堆砌示例；相似操作合并为单指令 + `action` 参数（如 `control_playback`）。
- 系统预置指令的固定字段不可修改，否则模块无法解析。

闹钟场景优先使用预置备忘录 Agent；确需自定义时参考 [通过自定义指令实现闹钟](../../raw/_short/custom-alarm-clock-f298fbb413eccb55.md) 的参数命名（`time_create` / `date_create` / `content` / `loop`，**参数名不要改**）：时间原样提取自然语言表述，「晚上12点」等跨日边界**不得**归一化为 `00:00:00`；`date_create` 必填，用户未提日期时默认填「今天」。

### 5.3 动作与情绪控制

通过提示词让 LLM 一次推理同时产出动作指令与回复，保证动作与语义一致、链路时延可控。两种输出格式（见 [动作情绪控制实践](../../raw/_short/action-emotion-control-practice-92906cfe946ce822.md)）：

- 标准 JSON：`{"action_query":[{"action":"举右","value":"2"}],"response":"好的"}`，字段名与含义均可在提示词中自定义。
- 自然语言紧凑格式：`["抓取",2], ["举右",1]。好的，我将执行这些命令。`，减少字段冗余带来的时延，端侧按分隔符解析。

## 六、限制与注意事项清单

1. **应用类型限制**：视频通话、直连 Agent 仅多模态应用支持，语音应用不支持。
2. **必须发布**：所有控制台配置改动需发布后才生效并可测试。
3. **模板选择**：直通链路一律选「全能版」，不要选「视觉版」。
4. **计费澄清**：直通配置下虽保持意图识别与文本模型开启，但使用拍照问答 / 图像生成**不产生**这两项费用。
5. **语音直通生图**：仅支持文生图，不支持涂鸦生图与生图助手；提示词中**必须自定义 `${query}` 变量**（只定义、不赋值），系统才会把 ASR 结果注入 [prompt](prompt.md)，否则语音内容丢失。
6. **上下文**：生图玩法不考虑上下文，`dialog_id` 可不填。
   > **注意**：[通过HTTP协议接入图像生成Agent](../../raw/_short/image-agent-6d22b966bdaa5a7b.md) 一方面要求控制台「携带上下文轮数」设为 5，另一方面说明生图不使用上下文；两处描述存在冗余，实际以「生图不依赖上下文」为准。
7. **实时转写**：只能在**全双工 duplex** 模式下使用；开启后多模态服务不再回复语音指令，只返回转写/翻译结果；暂停后自动退回多轮对话模式。
8. **听悟离线纪要意图冲突**：多模应用自带录音技能会与离线纪要启动指令混淆，首选关闭录音技能，次选把启动指令改为「开启离线纪要」等可区分语料；退出/暂停/恢复依赖端侧 SDK 更新录音状态，**无法在控制台体验**。
9. **唤醒词**：实时转写退出/暂停需「唤醒词 + 命令」（默认「小云」），建议将唤醒词加入听悟热词；每条指令字符上限 100。
10. **IPC 检索**：`vector_mode=store` 入库、`vector_mode=retrieve` 检索共用同一 HTTP 接口；需单独开通物理世界感知服务，且只勾选该 Agent。
11. **音乐电台曲库**：当前仅纯音乐（无人声），随机推荐播放。
12. **未适配芯片**：C SDK 未覆盖的芯片平台需联系阿里云获取 SDK 与 toolchain 支持。

## 来源文档

- [最佳实践](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-best-practices)
- [接入百炼及三方Agent](../../raw/_short/bailian-and-tripartite-agent-0becda1ff551a69e.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-and-tripartite-agent)
- [接入多模态备忘录Agent](../../raw/_short/multimodal-memo-agent-243b387c1001b198.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-memo-agent)
- [接入百炼智能体应用](../../raw/_short/multimodal-call-app-d2c20dc3e66f7d6c.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-call-app)
- [百炼及三方Agent直连调用](../../raw/_short/agent-direct-call-a883fe19e8f8ef22.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-direct-call)
- [接入拍照问答Agent](../../raw/_short/vqa-agent-1cc7bd7c417f3824.md) · [官网](https://help.aliyun.com/zh/model-studio/vqa-agent)
- [接入百炼工作流应用](../../raw/_short/multimodal-call-workflow-77e10f2139d72e8b.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-call-workflow)
- [通过HTTP协议接入拍照问答Agent](../../raw/_short/vqa-agent-through-the-http-protocol-3a15a2a67c124417.md) · [官网](https://help.aliyun.com/zh/model-studio/vqa-agent-through-the-http-protocol)
- [通过WebSocket协议接入拍照问答Agent和语音合成](../../raw/_short/vqa-agent-via-websocket-protocol-2584339c4c55bad5.md) · [官网](https://help.aliyun.com/zh/model-studio/vqa-agent-via-websocket-protocol)
- [通过HTTP协议接入图像生成Agent](../../raw/_short/image-agent-6d22b966bdaa5a7b.md) · [官网](https://help.aliyun.com/zh/model-studio/image-agent)
- [接入图像生成Agent](../../raw/_short/generateimgagent-8151394c7801d463.md) · [官网](https://help.aliyun.com/zh/model-studio/generateimgagent)
- [语音请求直通图像生成Agent(websocket)](../../raw/_short/audio-to-generateimgagent-3a58223be82e0fc1.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-to-generateimgagent)
- [三方RTC接入视频通话](../../raw/_short/third-party-rtc-invoke-liveai-91801368bca43dc3.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-rtc-invoke-liveai)
- [接入听悟智能纪要Agent](../../raw/_short/fast-integrate-tingwu-meeting-agent-fc40c58a52f8b60f.md) · [官网](https://help.aliyun.com/zh/model-studio/fast-integrate-tingwu-meeting-agent)
- [录音纪要Agent使用教程](../../raw/_short/recording-summary-agent-tutorial-8033b70ab47a9a8f.md) · [官网](https://help.aliyun.com/zh/model-studio/recording-summary-agent-tutorial)
- [快速集成智能纪要Agent](../../raw/_short/fast-integrate-offline-tingwu-meeting-agent-c9061ca43c1cff3c.md) · [官网](https://help.aliyun.com/zh/model-studio/fast-integrate-offline-tingwu-meeting-agent)
- [接入音乐电台Agent](../../raw/_short/music-agent-a9913e80d6436ddd.md) · [官网](https://help.aliyun.com/zh/model-studio/music-agent)
- [接入物理世界感知Agent](../../raw/_short/physical-world-perception-agent-c74e53bcc88301f5.md) · [官网](https://help.aliyun.com/zh/model-studio/physical-world-perception-agent)
- [IPC视频摘要&视频检索](../../raw/_short/ipc-video-summary-and-retrieval-de7b35b0d8ef4d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/ipc-video-summary-and-retrieval)
- [接入视频通话Agent](../../raw/_short/live-api-integration-c17bacbcc3a0f42e.md) · [官网](https://help.aliyun.com/zh/model-studio/live-api-integration)
- [自定义对话角色实践](../../raw/_short/custom-role-c4d9828202bd1b6a.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-role)
- [自定义指令实践](../../raw/_short/custom-directive-dcbb03bf90592430.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-directive)
- [通过自定义指令实现闹钟](../../raw/_short/custom-alarm-clock-f298fbb413eccb55.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-alarm-clock)
- [实时转写能力集成](../../raw/_short/realtime-tingwu-meeting-agent-integration-13caf4635d7f9e89.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tingwu-meeting-agent-integration)
- [声音复刻及声音设计实践](../../raw/_short/voice-cloning-and-voice-design-98fea69baef9443c.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-cloning-and-voice-design)
- [音频采集和播放说明](../../raw/_short/audio-capture-and-playback-instructions-73592f9927f41ea9.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-capture-and-playback-instructions)
- [设备端C SDK最佳实践](../../raw/_short/rtos-c-sdk-best-practices-4c1ef3a920a059f8.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-c-sdk-best-practices)
- [设备端C SDK视觉模块接入](../../raw/_short/rtos-sdk-license-mode-vision-module-4064c7e2aac67ce6.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-sdk-license-mode-vision-module)
- [设备端C SDK提示词变量设置](../../raw/_short/rtos-license-prompt-params-49b25f5c9ab8c935.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-license-prompt-params)
- [实现硬件设备控制能力](../../raw/_short/device-control-158eb5b11f02efcf.md) · [官网](https://help.aliyun.com/zh/model-studio/device-control)
- [设备端C SDK实现音量控制](../../raw/_short/rtos-sdk-license-117175d09e8c35ef.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-sdk-license)
- [动作情绪控制实践](../../raw/_short/action-emotion-control-practice-92906cfe946ce822.md) · [官网](https://help.aliyun.com/zh/model-studio/action-emotion-control-practice)
- [基于设备端C SDK实现聊天能力](../../raw/_short/chat-capability-based-on-rtos-sdk-019f5c7ac38b3d0b.md) · [官网](https://help.aliyun.com/zh/model-studio/chat-capability-based-on-rtos-sdk)


