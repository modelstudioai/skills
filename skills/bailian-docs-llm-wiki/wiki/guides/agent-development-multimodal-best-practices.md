# agent development multimodal best practices

本页汇总百炼多模态交互开发套件（Multimodal Dialog）中各类预置 Agent 的接入方式、关键参数与工程约束，面向需要在 App、Web 或 RTOS/Linux 硬件上落地语音+视觉交互的开发者。内容按「能力选型 → 参数 → 接入链路 → 定制技巧 → 限制」组织，便于按需查阅。完整实践清单见 [最佳实践](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-best-practices.md)。

## 一、能力选型：预置 Agent 与适用链路

| Agent | 核心能力 | 推荐链路 | 参考 |
| --- | --- | --- | --- |
| 多模态备忘录 | 语音创建/修改/删除闹钟、日程、记录；支持视觉备忘 | WebSocket / SDK | [接入多模态备忘录Agent](../../raw/_short/multimodal-memo-agent-243b387c1001b198.md) |
| 拍照问答（VQA） | 图片理解、拍照识图 | HTTP 直通 / WebSocket 直通+TTS | [通过HTTP协议接入拍照问答Agent](../../raw/_short/vqa-agent-through-the-http-protocol-3a15a2a67c124417.md) |
| 图像生成 | 文生图、图生图（生图助手）、涂鸦生图 | HTTP 直通 / WebSocket 语音直通 | [通过HTTP协议接入图像生成Agent](../../raw/_short/image-agent-6d22b966bdaa5a7b.md) |
| 视频通话（LiveAI） | 实时视觉理解、导览/讲解/模拟面试 | 官方 RTC SDK / 三方 RTC + 图片序列 | [接入视频通话Agent](../../raw/_short/live-api-integration-c17bacbcc3a0f42e.md) |
| 听悟智能纪要 | 实时转写、离线录音总结、翻译、角色分离 | WebSocket / RTC（duplex） | [实时转写能力集成](../../raw/_short/realtime-tingwu-meeting-agent-integration-13caf4635d7f9e89.md) |
| 物理世界感知（IPC） | 视频摘要、结构化标注、自然语言视频检索 | HTTP | [IPC视频摘要&视频检索](../../raw/_short/ipc-video-summary-and-retrieval-de7b35b0d8ef4d1c.md) |
| 音乐电台 | 随机播放推荐音乐（当前曲库为纯音乐，无人声） | SDK | [接入音乐电台Agent](../../raw/_short/music-agent-a9913e80d6436ddd.md) |
| 百炼/三方 Agent 直连 | 请求透传至自建智能体、工作流、编排或 A2A Agent | WebSocket / SDK | [百炼及三方Agent直连调用](../../raw/_short/agent-direct-call-a883fe19e8f8ef22.md) |

**模型选择建议**

- 拍照问答：视觉理解「均衡版」。
- 图像生成：文本模型选「多模态交互专有模型-高速版」；涂鸦生图可选图生图高级版/均衡版/轻量版。
- 自建百炼智能体：示例使用通义千问-Turbo-La[test 1](test-1.md)M，**需关闭思考模式**以降低时延（见 [接入百炼智能体应用](../../raw/_short/multimodal-call-app-d2c20dc3e66f7d6c.md)）。
- 音色定制：声音复刻支持 CosyVoice-v3.5/v3/v2 系列与千问3-TTS-声音复刻（样本 10~20 秒）；声音设计仅支持 CosyVoice-v3.5-Plus/Flash 与千问3-TTS-声音设计。CosyVoice 创建音色免费，Qwen 系列复刻 0.01 元/个、设计 0.2 元/个，失败不计费。详见 [声音复刻及声音设计实践](../../raw/_short/voice-cloning-and-voice-design-98fea69baef9443c.md)。

## 二、关键参数

### 2.1 请求骨架

```json
{
  "header": { "action": "run-task", "streaming": "duplex", "task_id": "..." },
  "payload": {
    "task_group": "aigc", "task": "multimodal-generation",
    "function": "generation", "model": "multimodal-dialog",
    "input": { "workspace_id": "...", "app_id": "...", "directive": "Start" },
    "parameters": {
      "upstream":   { "sample_rate": 16000, "type": "AudioAndVideo", "mode": "tap2talk", "audio_format": "pcm" },
      "downstream": { "voice": "longanhuan", "sample_rate": 16000, "audio_format": "mp3" },
      "biz_params": { "user_prompt_params": { "name": "阿云" } }
    }
  }
}
```

- `model` 固定为 `multimodal-dialog`；HTTP 直通链路 `input.directive` 为 `Request`，WebSocket 建联为 `Start`，对话中主动请求为 `RequestToRespond`，参数热更新为 `UpdateInfo`。
- `dialog_id` 不填表示新对话，服务端生成并下发（36 字符 UUID）；续聊时回传。

### 2.2 音频格式（音频采集和播放说明）

| 方向 | 参数 | 取值 |
| --- | --- | --- |
| 上行 ASR | `upstream.audio_format` | `pcm`（16bit 单声道）、`raw-opus`（定长发送）；采样率默认 16000 Hz |
| 下行 TTS | `downstream.audio_format` | `pcm`、`opus`（OGG 封装）、`raw-opus`、`mp3` |
| 下行采样率 | `downstream.sample_rate` | 8000 / 16000 / 24000 / 48000，默认 **24000** |
| 下行帧长 | `downstream.frame_size` | 10/20/40/60/100/120 ms，默认 60，仅 opus/raw-opus 生效 |

### 2.3 业务透传参数

| 场景 | 参数路径 | 说明 |
| --- | --- | --- |
| 应用级提示词变量 | `parameters.biz_params.user_prompt_params` | 连接级，建联首帧传入 |
| 自建百炼应用变量 | `biz_params.user_defined_params.<百炼app_id>.user_prompt_params` | 对应百炼应用 Prompt 中的 `${var}` |
| 工作流变量 | `parameters.bizParams.user_defined_params.<agentId>` | 可通过 Start 或 UpdateInfo 更新 |
| 直连 Agent | `parameters.bizParams.commands[]` | `name="agent_command"`，`exec_params.app_id=<agentId>`，`exec_params.intent="open_"+agentId` |
| 视频通话切换 | `parameters.biz_params.videos[]` | `{"action":"connect"/"exit","type":"voicechat_video_channel"}` |
| IPC 模式 | `vector_mode` | `store` 生成摘要入库 / `retrieve` 检索，同一 HTTP 接口 |

### 2.4 备忘录指令出参

`commands[].name` 取 `set_reminder` / `update_reminder` / `delete_reminder`；`params[]` 含 `content`、`date`(yyyy-MM-dd)、`time`(HH:mm:ss)、`daysOfWeek`/`daysOfMonth`/`monthsOfYear`、`type`(minutely/hourly/daily/weekly/monthly/yearly)、`pic_url_list`、`reminder_id`。设备端据此落地本地提醒。

## 三、接入方式

### 3.1 HTTP 直通链路（无语音）

适用于带摄像头产品的图片理解、拍学机识图、壁纸/涂鸦生成、IPC 视频入库与检索。控制台配置要点：

1. 创建多模态交互应用，模板选**全能版**（不要选视觉版），关闭语音交互；**意图识别与文本模型保持开启**。
2. 关闭对话承接语、知识库、联网搜索、长期记忆；清空技能与 MCP 服务，Agent 只保留目标 Agent。
3. 目标 Agent 的启动指令置空，配置模型与提示词。
4. **必须点击右上角发布后才能测试**。

> **注意**：图像生成 HTTP 文档一方面要求把「携带上下文轮数」设为 `5`，另一方面在 `dialog_id` 说明中写明「生图玩法不考虑上下文，不填即可」。两处描述不一致，实际以「生图不依赖上下文」为准，上下文轮数设置可视为冗余配置。

### 3.2 WebSocket 直通 + TTS

不需要 ASR、但要把 Agent 结果播报出来时使用（如智能眼镜「帮我看看这是什么」的简化链路）。配置差异：**关闭语音识别、打开语音合成**，其余同上。参见 [通过WebSocket协议接入拍照问答Agent和语音合成](../../raw/_short/vqa-agent-via-websocket-protocol-2584339c4c55bad5.md)。

语音直通生图（AI 打印机、拍学机）则相反：**打开语音识别、关闭语音合成**，且必须在提示词中声明 `${query}` 变量——系统会把 ASR 结果注入该变量，未声明则语音内容无法进入生图 prompt。详见 [语音请求直通图像生成Agent(websocket)](../../raw/_short/audio-to-generateimgagent-3a58223be82e0fc1.md)。

> **注意**：多篇文档把「直通」定义为「不经过 ASR/意图识别/TTS」，但控制台又要求意图识别与文本模型开关保持打开。二者并不冲突：开关是应用级前置条件，直通场景下这两个节点不参与计费与推理，切勿为了「直通」而关闭它们。

### 3.3 视频通话

- **官方 Android/iOS SDK**：内置 RTC，设置 `ChainMode=RTC`、`upstream.type=AudioAndVideo`；建联后等待 `Listening` 状态再发 `connect` 指令，或直接语音说「进入视频通话」；收到欢迎语即成功，`exit` 或语音退出。
- **三方 RTC**：客户端↔自有服务端走三方 RTC，服务端把视频帧以 **500ms/张（约 2 fps）** 送入多模交互 SDK，同时保持实时音频输入。图片仅支持 **base64**，单张 **< 180KB**。见 [三方RTC接入视频通话](../../raw/_short/third-party-rtc-invoke-liveai-91801368bca43dc3.md)。

### 3.4 直连百炼 / 三方 Agent

在「理解和生成」面板中：**开启意图识别 → 关闭文本模型 → 开启直连 Agent**，随后在 Agent 面板添加百炼应用或 A2A 三方应用。建联时通过 `agent_command` 建立管道，本次请求的文本与识别结果全部透传。

- 关闭文本模型后，欢迎语、提示词、对话承接语、知识库、长期记忆均不可用，仅下发意图识别结果。
- 该功能**仅多模态应用支持，语音应用不支持**。
- 工作流如需增量返回，需打开工作流自身的流式输出开关（[接入百炼工作流应用](../../raw/_short/multimodal-call-workflow-77e10f2139d72e8b.md)）。

### 3.5 设备端 C SDK（RTOS / Linux）

先完成 [基于设备端C SDK实现聊天能力](../../raw/_short/chat-capability-based-on-rtos-sdk-019f5c7ac38b3d0b.md) 中的 license/AppSecret 准备与 HAL 适配（mem/mutex/random/storage/time 五类函数必须自行实现），再按需加载模块：

| 功能 | 头文件 | 静态库 |
| --- | --- | --- |
| 核心 | `libqwen_sdk.h` | `libqwen_sdk.a`（必需） |
| License 模式 | `lib_c_license.h` | `libc_license.a`（后付费模式**不可**加载） |
| 视觉 | `c_visual.h` | `libc_visual.a` |
| 指令 | `c_mmi_cmd.h` / `c_mmi_cmd_<module>.h` | `libc_mmi_cmd.a` + `libc_mmi_cmd_<module>.a` |

视觉初始化关键项（[设备端C SDK视觉模块接入](../../raw/_short/rtos-sdk-license-mode-vision-module-4064c7e2aac67ce6.md)）：

```c
c_visual_config_t config = {
    .visual_mode = C_VISUAL_MODE_VQA | C_VISUAL_MODE_LIVE_AI | C_VISUAL_MODE_OMNI,
    .data_type   = C_VISUAL_DATA_BASE64,   // 必选
    .image_size  = 180 * 1024,             // 云端单张上限 180KB
    .fps         = 2,                      // 建议值
    .event_callback = _visual_callback
};
```

指令模块通过 `c_mmi_cmd_<module>_register` 注册统一回调 `int32_t cb(uint32_t event, char *req_id, void *params)`。以音量为例，事件为 `INCREASE/DECREASE/SET/MUTE/UNMUTE`，参数 `c_mm_volume_param_t.value` 取值 0–100（`C_MMI_CMD_VALUE_UNDEFINED` 表示按默认步长调整），实际映射由应用层决定。

> **注意**：`libhal_dummy.a` 仅用于 HAL 未适配前的编译验证，`libqwen_test.a` 仅用于自动化测试，量产固件务必移除。

## 四、定制技巧

### 4.1 角色与提示词变量

在控制台提示词中声明 `${name}` 等自定义变量，客户端建联时通过 `biz_params.user_prompt_params` 传值；C SDK 使用 `c_mmi_data_set_prompt_param()`。可以把整个提示词作为变量下发，实现不换 App ID 的角色切换。

**音色 `downstream.voice` 与 `user_prompt_params` 均为连接级参数，只能在首帧 `run-task` 传入；切换角色/音色必须重建 WebSocket 连接，不支持同连接热切换**（[自定义对话角色实践](../../raw/_short/custom-role-c4d9828202bd1b6a.md)）。客户端需自行维护「用户 → 角色（prompt + voice）」映射。

### 4.2 动作与情绪输出

让 LLM 一次推理同时产出动作指令与回复文本，保证动作与语义一致、链路时延可控。两种输出格式（[动作情绪控制实践](../../raw/_short/action-emotion-control-practice-92906cfe946ce822.md)）：

- JSON：`{"action_query":[{"action":"举右","value":"2"}],"response":"好的"}`，字段名与含义均可在提示词中自定义，解析稳定。
- 自然语言：`["抓取",2], ["举右",1]。好的，我将执行这些命令。`，冗余更少、时延更低，但需按特殊符号自行解析。

### 4.3 自定义指令设计原则

参见 [自定义指令实践](../../raw/_short/custom-directive-dcbb03bf90592430.md)：

- 描述精确到动作边界，如「查询指定日期的天气情况」优于「查看天气」；在指令说明中显式排除易混场景（「如果是更新、删除、查询闹钟请绝不要使用此命令」）。
- 参数含义与取值范围写清楚，相似操作合并为一个工具 + `action` 枚举参数（如 `control_playback`）。
- 时间/日期类参数**原样提取用户表述**，不做归一化：「晚上12点」不得转成 `00:00:00`，日期未提及时默认填「今天」，跨日进位交由下游处理（[通过自定义指令实现闹钟](../../raw/_short/custom-alarm-clock-f298fbb413eccb55.md)）。

> **注意**：自定义指令文档正文说明「目前暂未开放枚举值定义，请在描述中定义」，但同页示例 JSON 中仍使用了 `enum` 字段。以文字说明为准——枚举约束应写进 `description`，示例中的 `enum` 仅作语义示意。

> **注意**：闹钟/日程/备忘类需求应优先使用预置的多模态备忘录 Agent，仅在其无法满足时才走自定义指令，避免重复造轮子与意图冲突。

## 五、限制与常见坑

**图像与视频**
- 单张图片 base64 编码后 < 180KB；宽高均需 > 10 像素，宽高比不超过 200:1 或 1:200。
- LiveAI 图片序列建议 500ms/张（fps=2），过快无收益且增加带宽。
- 语音直通生图**只支持文生图**，不支持涂鸦生图与生图助手。

**应用与链路**
- 视频通话、直连 Agent 仅多模态应用支持，语音应用不支持。
- 听悟实时转写**只能在 duplex 全双工模式下使用**；开启后多模态服务不再回复语音指令，只返回转写/翻译结果。
- 转写 `dataId` 有效期 24 小时，暂停后超期结果丢失；恢复时须在 Start 指令中携带 `dataId`，否则报错。
- 音乐电台返回格式在语音应用与多模态应用下不同：语音应用解析 `payload.output.extra_info.tool_calls`（`id=music_radio`），多模态应用按 domain 解析，需分别处理。

**意图冲突**
- 离线智能纪要与多模应用自带「录音技能」启动指令语义相近，**首选关闭录音技能**，次选把启动指令改为「开启离线纪要」等可区分语料。
- 听悟退出/暂停依赖唤醒词（默认「小云」），建议把唤醒词加入听悟热词表以提升识别率。
- 未进入视频通话/极速视频通话时，「我前面有什么」类问答走 VQA，带翻译意图的走拍照翻译；进入视频通话后所有图片问答统一由视频通话处理。

**发布与依赖**
- 所有控制台配置改动必须**发布**后才生效，网页测试同理。
- 听悟、物理世界感知为独立后付费服务，需先开通并在各自控制台创建并发布应用，再在多模应用中绑定。
- 离线纪要的退出/暂停/恢复依赖端侧 SDK 更新录音状态，**无法在控制台体验**，只能通过 SDK 验证。

## 来源文档

- [最佳实践](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-best-practices)
- [接入百炼及三方Agent](../../raw/_short/bailian-and-tripartite-agent-0becda1ff551a69e.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-and-tripartite-agent)
- [接入多模态备忘录Agent](../../raw/_short/multimodal-memo-agent-243b387c1001b198.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-memo-agent)
- [百炼及三方Agent直连调用](../../raw/_short/agent-direct-call-a883fe19e8f8ef22.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-direct-call)
- [接入百炼智能体应用](../../raw/_short/multimodal-call-app-d2c20dc3e66f7d6c.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-call-app)
- [接入百炼工作流应用](../../raw/_short/multimodal-call-workflow-77e10f2139d72e8b.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-call-workflow)
- [接入拍照问答Agent](../../raw/_short/vqa-agent-1cc7bd7c417f3824.md) · [官网](https://help.aliyun.com/zh/model-studio/vqa-agent)
- [通过HTTP协议接入拍照问答Agent](../../raw/_short/vqa-agent-through-the-http-protocol-3a15a2a67c124417.md) · [官网](https://help.aliyun.com/zh/model-studio/vqa-agent-through-the-http-protocol)
- [接入图像生成Agent](../../raw/_short/generateimgagent-8151394c7801d463.md) · [官网](https://help.aliyun.com/zh/model-studio/generateimgagent)
- [通过HTTP协议接入图像生成Agent](../../raw/_short/image-agent-6d22b966bdaa5a7b.md) · [官网](https://help.aliyun.com/zh/model-studio/image-agent)
- [语音请求直通图像生成Agent(websocket)](../../raw/_short/audio-to-generateimgagent-3a58223be82e0fc1.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-to-generateimgagent)
- [接入音乐电台Agent](../../raw/_short/music-agent-a9913e80d6436ddd.md) · [官网](https://help.aliyun.com/zh/model-studio/music-agent)
- [接入视频通话Agent](../../raw/_short/live-api-integration-c17bacbcc3a0f42e.md) · [官网](https://help.aliyun.com/zh/model-studio/live-api-integration)
- [三方RTC接入视频通话](../../raw/_short/third-party-rtc-invoke-liveai-91801368bca43dc3.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-rtc-invoke-liveai)
- [接入听悟智能纪要Agent](../../raw/_short/fast-integrate-tingwu-meeting-agent-fc40c58a52f8b60f.md) · [官网](https://help.aliyun.com/zh/model-studio/fast-integrate-tingwu-meeting-agent)
- [录音纪要Agent使用教程](../../raw/_short/recording-summary-agent-tutorial-8033b70ab47a9a8f.md) · [官网](https://help.aliyun.com/zh/model-studio/recording-summary-agent-tutorial)
- [实时转写能力集成](../../raw/_short/realtime-tingwu-meeting-agent-integration-13caf4635d7f9e89.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tingwu-meeting-agent-integration)
- [接入物理世界感知Agent](../../raw/_short/physical-world-perception-agent-c74e53bcc88301f5.md) · [官网](https://help.aliyun.com/zh/model-studio/physical-world-perception-agent)
- [快速集成智能纪要Agent](../../raw/_short/fast-integrate-offline-tingwu-meeting-agent-c9061ca43c1cff3c.md) · [官网](https://help.aliyun.com/zh/model-studio/fast-integrate-offline-tingwu-meeting-agent)
- [通过WebSocket协议接入拍照问答Agent和语音合成](../../raw/_short/vqa-agent-via-websocket-protocol-2584339c4c55bad5.md) · [官网](https://help.aliyun.com/zh/model-studio/vqa-agent-via-websocket-protocol)
- [自定义对话角色实践](../../raw/_short/custom-role-c4d9828202bd1b6a.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-role)
- [自定义指令实践](../../raw/_short/custom-directive-dcbb03bf90592430.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-directive)
- [通过自定义指令实现闹钟](../../raw/_short/custom-alarm-clock-f298fbb413eccb55.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-alarm-clock)
- [声音复刻及声音设计实践](../../raw/_short/voice-cloning-and-voice-design-98fea69baef9443c.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-cloning-and-voice-design)
- [音频采集和播放说明](../../raw/_short/audio-capture-and-playback-instructions-73592f9927f41ea9.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-capture-and-playback-instructions)
- [IPC视频摘要&视频检索](../../raw/_short/ipc-video-summary-and-retrieval-de7b35b0d8ef4d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/ipc-video-summary-and-retrieval)
- [基于设备端C SDK实现聊天能力](../../raw/_short/chat-capability-based-on-rtos-sdk-019f5c7ac38b3d0b.md) · [官网](https://help.aliyun.com/zh/model-studio/chat-capability-based-on-rtos-sdk)
- [设备端C SDK视觉模块接入](../../raw/_short/rtos-sdk-license-mode-vision-module-4064c7e2aac67ce6.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-sdk-license-mode-vision-module)
- [设备端C SDK提示词变量设置](../../raw/_short/rtos-license-prompt-params-49b25f5c9ab8c935.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-license-prompt-params)
- [实现硬件设备控制能力](../../raw/_short/device-control-158eb5b11f02efcf.md) · [官网](https://help.aliyun.com/zh/model-studio/device-control)
- [设备端C SDK实现音量控制](../../raw/_short/rtos-sdk-license-117175d09e8c35ef.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-sdk-license)
- [设备端C SDK最佳实践](../../raw/_short/rtos-c-sdk-best-practices-4c1ef3a920a059f8.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-c-sdk-best-practices)
- [动作情绪控制实践](../../raw/_short/action-emotion-control-practice-92906cfe946ce822.md) · [官网](https://help.aliyun.com/zh/model-studio/action-emotion-control-practice)


