# agent development multimodal best practices

本页汇总百炼多模态交互开发套件（Multimodal Dialog）在 Agent 接入侧的工程实践：官方 Agent 的能力边界与链路选择、直通链路（HTTP/WebSocket）的控制台配置基线、建联与透传参数规范，以及设备端 C SDK 的集成要点。内容面向已完成 API Key 开通、准备把多模态能力落到 App / 硬件设备上的开发者，重点标注各文档间的配置差异与易踩坑处。完整实践清单见 [最佳实践](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-best-practices/multimodal-best-practices.md)。

## 1. 能力矩阵与链路选择

### 1.1 官方 Agent 一览

| Agent | 核心能力 | 支持链路 | 应用类型限制 |
| --- | --- | --- | --- |
| 多模态备忘录 | 语音创建/查询/修改/删除闹钟、日程、记录；视觉备忘（拍照记停车位） | 完整语音链路 | 视觉备忘需设备支持拍照 |
| 拍照问答（VQA） | 图片理解、拍学机识图 | HTTP 直通 / WebSocket 直通+TTS / 完整链路 | 多模态应用 |
| 图像生成 | 文生图、图生图（生图助手）、涂鸦生图 | HTTP 直通（三种玩法）/ WebSocket 语音直通（仅文生图） | 多模态应用 |
| 视频通话（LiveAI） | 实时视觉理解、导览、模拟面试 | 官方 SDK RTC / 三方 RTC + 图片序列 | **语音应用不支持** |
| 音乐电台 | 随机播放推荐纯音乐（无人声曲库） | SDK 语音/文本指令 | 语音应用与多模态应用返回结构不同 |
| 听悟智能纪要 | 实时转写、离线录音总结、翻译、发言人分离 | WebSocket / RTC（实时转写仅 duplex） | 需先开通通义听悟后付费 |
| 物理世界感知 | IPC 视频摘要、结构化标注、自然语言视频检索 | HTTP（`vector_mode` 区分入库/检索） | 多模态应用 |
| 百炼/三方 Agent | 透传至自建智能体、工作流、智能体编排、A2A Agent | 直连 Agent | **语音应用暂不支持** |

### 1.2 三种链路形态

- **完整链路**：ASR → 意图识别 → Agent/文本模型 → TTS。适合"帮我看看这是什么"这类语音触发场景。
- **直通链路（Pass-through）**：跳过 ASR / 意图识别 / TTS，请求直达 Agent。适合摄像头识图、AI 打印机、IPC 后端服务等无语音入口的场景，参见 [通过HTTP协议接入拍照问答Agent](../../raw/_short/vqa-agent-through-the-http-protocol-3a15a2a67c124417.md)。
- **半直通**：跳过 ASR/意图识别但保留 TTS（WebSocket），或跳过意图识别但保留 ASR（语音直通生图）。

> **注意**：直通链路虽然"不经过"意图识别与文本模型，但控制台里这两个开关**必须保持开启**，否则链路不通。多篇文档明确说明按此配置使用拍照问答/图像生成**不产生**意图识别与文本模型费用。唯一例外是"直连 Agent"模式，需要**关闭文本模型**、开启意图识别与直连 Agent 开关，详见 [百炼及三方Agent直连调用](../../raw/_short/agent-direct-call-a883fe19e8f8ef22.md)。两类配置不要混用。

## 2. 控制台配置基线（直通链路）

以 HTTP 直通类 Agent（VQA / 生图 / 物理世界感知）为例，配置步骤高度一致：

1. 创建**多模态交互应用**，模板选 **全能版**（不要选视觉版）。
2. 关闭**语音交互**（若需 TTS 回传则只关语音识别、保留语音合成）。
3. 保持**意图识别**、**文本模型**开启。
4. 关闭**对话承接语**、**知识库**、**联网搜索**、**长期记忆**。
5. 清空**技能 / 指令 / 插件 / MCP 服务**，Agent 列表只保留目标 Agent。
6. 目标 Agent 的**启动指令置空**（避免意图路由），按需选择模型与提示词。
7. **点击右上角发布**——未发布无法测试。

模型选择建议：

| 场景 | 推荐模型档位 |
| --- | --- |
| 拍照问答 | 视觉理解均衡版 |
| 图像生成（HTTP） | 文本模型选"多模态交互专有模型-高速版"；涂鸦生图可选图生图高级/均衡/轻量版 |
| 自建百炼智能体 | 通义千问-Turbo-La[test 1](test-1.md)M，**关闭思考模式** |

> **注意**：[通过HTTP协议接入图像生成Agent](../../raw/_short/image-agent-6d22b966bdaa5a7b.md) 要求把"携带上下文轮数"设为 `5`，但同一文档的请求参数说明又指出"生图玩法不考虑上下文，`dialog_id` 不填即可"。实际实现中单次生图请求无需维护 `dialog_id`，上下文轮数配置主要影响控制台调试体验。

## 3. 关键参数

### 3.1 HTTP 直通请求

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `model` | string | 是 | 固定 `multimodal-dialog` |
| `input.directive` | string | 是 | `Request` |
| `input.app_id` | string | 是 | 多模态应用 ID（控制台"我的应用"查看） |
| `input.dialog_id` | string | 否 | 36 字符；不填为新对话，服务端下发后可回传续聊 |
| `input.text` | string | — | 文本 query |

物理世界感知在同一 HTTP 接口上用 `vector_mode` 区分行为：`store` 生成摘要并入库，`retrieve` 检索历史视频（支持相似度阈值或 Top-K），见 [IPC视频摘要&视频检索](../../raw/_short/ipc-video-summary-and-retrieval-de7b35b0d8ef4d1c.md)。

### 3.2 WebSocket 建联（run-task）

```json
{
  "header": { "action": "run-task", "streaming": "duplex", "task_id": "..." },
  "payload": {
    "task_group": "aigc", "task": "multimodal-generation",
    "function": "generation", "model": "multimodal-dialog",
    "input": { "workspace_id": "...", "app_id": "...", "directive": "Start" },
    "parameters": {
      "upstream":   { "sample_rate": 16000, "type": "AudioAndVideo", "mode": "tap2talk", "audio_format": "pcm" },
      "downstream": { "voice": "longanhuan", "sample_rate": 16000, "audio_format": "mp3", "volume": 50 },
      "biz_params": {
        "user_prompt_params": { "name": "阿云", "skill": "唱歌" },
        "user_defined_params": { "children_story": { "speaker_1_voice": "longxiaochun_v2" } }
      }
    }
  }
}
```

### 3.3 参数透传给自建 Agent

两种写法，取决于目标应用类型：

**智能体应用**（prompt 变量）——`biz_params.user_defined_params.<百炼应用id>.user_prompt_params`：

```json
{ "biz_params": { "user_defined_params": {
    "84***acc": { "user_prompt_params": { "user_name": "大米" } }
} } }
```

**工作流应用**（开始节点变量）——`bizParams.user_defined_params.<agentId>` 直接放 KV：

```json
{ "user_defined_params": { "2009506107285893120": { "name": "小熊食堂" } } }
```

对话过程中可通过 `UpdateInfo` 更新同名参数，**下一次请求 Agent 时生效并持续携带**。工作流如需增量返回，需同时打开工作流侧的流式输出开关。参见 [接入百炼智能体应用](../../raw/_short/multimodal-call-app-d2c20dc3e66f7d6c.md) 与 [接入百炼工作流应用](../../raw/_short/multimodal-call-workflow-77e10f2139d72e8b.md)。

### 3.4 直连 Agent 建联指令

```json
[{ "name": "agent_command",
   "exec_params": { "app_id": "tpa_2009506107285893120",
                    "intent": "open_tpa_2009506107285893120" } }]
```

置于 `parameters.bizParams.commands[]`。`intent` 固定为 `"open_" + agentId`。三方 Agent 需先完成 A2A 服务部署并在控制台注册 AgentCard。

> **注意**：关闭文本模型进入直连模式后，**只下发意图识别结果**，欢迎语、提示词、对话承接语、知识库、长期记忆全部失效；重新开启文本模型即恢复。

### 3.5 视频通话切换

`requestToRespond` 提交 `parameters.biz_params.videos`（List）：

```json
{ "videos": [ { "action": "connect", "type": "voicechat_video_channel" } ] }
```

`action` 取 `connect` / `exit`；上行需设 `upstream.type = AudioAndVideo`、`ChainMode = RTC`。也可用语音"进入/退出视频通话"。三方 RTC 方案改为服务端按 **500ms/张** 推送 base64 图片帧，见 [三方RTC接入视频通话](../../raw/_short/third-party-rtc-invoke-liveai-91801368bca43dc3.md)。

## 4. 音视频与图像约束

| 项 | 约束 |
| --- | --- |
| 上行音频格式 | `pcm`（16bit 单声道）、`raw-opus`（定长发送）；采样率默认 16000 Hz |
| 下行音频格式 | `pcm` / `opus`（OGG 封装） / `raw-opus` / `mp3` |
| 下行采样率 | 8000 / 16000 / 24000 / 48000 Hz，**默认 24000** |
| 下行帧长 | 10/20/40/60/100/120 ms，默认 60，仅 opus / raw-opus 生效 |
| 单张图片 | base64 编码，**≤ 180 KB** |
| 图像尺寸 | 宽高均 > 10 px，宽高比不超过 200:1 或 1:200 |
| 视频帧率 | 建议 fps = 2（约 500ms/张） |

格式换算与排查方法（`file input.wav`、Windows 属性页、重采样）见 [音频采集和播放说明](../../raw/_short/audio-capture-and-playback-instructions-73592f9927f41ea9.md)。

> **注意**：协议默认下行采样率为 24000 Hz，但角色配置与 C SDK 示例日志中普遍使用 16000 Hz。设备端播放缓冲区按实际下发值初始化，不要硬编码默认值。

## 5. 自定义扩展实践

### 5.1 自定义指令

指令由云端下发给终端，用于硬件控制、媒体播放、应用跳转。定义规范（[自定义指令实践](../../raw/_short/custom-directive-dcbb03bf90592430.md)）：

- 描述精确到操作粒度："查询指定日期的天气情况" 优于 "查看天气"。
- 参数无歧义，取值范围写进 description；开放输入给详细描述。
- 精简但完整，不堆砌示例。
- 合并同族操作：`play_media` + `pause_media` → `control_playback(action)`。

> **注意**：该文档正文说明"目前暂未开放枚举值定义，请在描述中定义"，但示例 JSON 中仍写出了 `"enum": ["play","pause","stop"]`。以正文为准——**枚举约束应写进参数说明文本**，示例中的 `enum` 字段仅作语义示意。

闹钟场景优先使用预置的多模态备忘录 Agent（下发 `set_reminder` / `update_reminder` / `delete_reminder`）。确需自定义时，参考 [通过自定义指令实现闹钟](../../raw/_short/custom-alarm-clock-f298fbb413eccb55.md) 的固定参数名 `time_create` / `date_create` / `content` / `loop`，其中两条硬规则值得注意：跨日边界表述（"晚上12点"）**原样提取不做归一化**，日期字段**必填且缺省填"今天"**，进位判断交由下游处理。

### 5.2 动作与情绪控制

通过提示词让 LLM 一次推理同时产出动作指令与回复，避免二次调用带来的时延与语义不一致。两种输出格式：

- **JSON 格式**：`{"action_query": [{"action":"举右","value":"2"}], "response": "好的"}`，字段名与含义均可在提示词中自定义，解析稳定。
- **自然语言格式**：`["抓取",2], ["举右",1]。好的，我将执行这些命令。`，冗余字段少、时延更低，按特殊符号解析。

详见 [动作情绪控制实践](../../raw/_short/action-emotion-control-practice-92906cfe946ce822.md)。

### 5.3 多角色与音色

角色 = 提示词变量 + 音色。`payload.parameters.downstream.voice` 与 `biz_params.user_prompt_params` 均为**连接级参数**，必须在首帧 `run-task` 传入。

> **注意**：[设备端C SDK提示词变量设置](../../raw/_short/rtos-license-prompt-params-49b25f5c9ab8c935.md) 提到"不切换 App Id 即可切换角色"，而 [自定义对话角色实践](../../raw/_short/custom-role-c4d9828202bd1b6a.md) 强调"不支持同一连接内热切换"。两者并不冲突：**不切 App ID ≠ 不重连**。切换角色/音色仍需重建 WebSocket 连接，客户端需自行维护 user → role 映射并在重连时注入新参数。

声音复刻只需 10~20 秒样本，声音设计仅需自然语言描述。支持模型与计费：

| 能力 | CosyVoice 系列 | Qwen 系列 |
| --- | --- | --- |
| 声音复刻 | v3.5-Plus/Flash、v3-Plus/Flash、v2，**创建免费** | 千问3-TTS-声音复刻，0.01 元/个 |
| 声音设计 | v3.5-Plus、v3.5-Flash，**创建免费** | 千问3-TTS-声音设计，0.2 元/个 |

创建失败不计费；控制台需先选中上述模型之一才能执行复刻/设计操作，音色列表需先创建并通过 Prefix 同步。

### 5.4 听悟智能纪要要点

- 需先开通通义听悟后付费并**发布一个智能纪要应用**，再在多模态应用中绑定。
- 实时转写**仅支持 duplex 全双工模式**；开启后服务端不再回复语音，改为持续下发转写/翻译结果。
- 服务端下发 `meeting_state_change` 端指令携带 `dataId`，**有效期 24 小时**，恢复转写需在 `Start` 指令中回传；过期返回"重启失败，录音已过期"。
- 退出/暂停需"唤醒词 + 命令"（默认唤醒词"小云"），建议把唤醒词加入听悟热词。
- 离线纪要与内置录音技能存在意图冲突：**首选关闭录音技能**，次选把启动指令语料区分开（如"开启离线纪要"）。
- 语音指令可携带翻译语种、发言人数槽位，覆盖听悟应用侧配置。

详见 [实时转写能力集成](../../raw/_short/realtime-tingwu-meeting-agent-integration-13caf4635d7f9e89.md)。

## 6. 设备端 C SDK 集成

### 6.1 基础聊天链路

按芯片型号下载 `qwen_sdk_<PLATFORM>_<SDK_VERSION>.tar.gz`，链接库有明确取舍：

| 库 | 加载条件 |
| --- | --- |
| `libqwen_sdk.a` | 必须 |
| `libc_license.a` | **仅 license 模式**；后付费模式**不能加载** |
| `libhal_dummy.a` | 仅编译环境验证用，HAL 移植完成后删除 |
| `libqwen_test.a` | 仅自动化测试，生产必须移除 |
| `libtinycrypt.a` / `libcjson.a` | 平台未自带时必须加载 |

HAL 层需自行实现内存、互斥锁、随机数、存储、时间五类接口（`c_utils/hal_util_*.h`），未适配 SDK 无法工作。参见 [基于设备端C SDK实现聊天能力](../../raw/_short/chat-capability-based-on-rtos-sdk-019f5c7ac38b3d0b.md)。

### 6.2 指令模块（以音量为例）

加载 `libc_mmi_cmd.a` + `libc_mmi_cmd_volume.a`，引用 `c_mmi_cmd.h` / `c_mmi_cmd_volume.h`，注册 `c_mmi_cmd_<module>_register`，回调统一为：

```c
typedef int32_t (*c_mmi_cmd_event_callback)(uint32_t event, char *req_id, void *params);
```

音量事件枚举：`INCREASE / DECREASE / SET / MUTE / UNMUTE`；参数 `c_mm_volume_param_t.value` 取值 0–100，映射到实际音量由应用层决定；`value == C_MMI_CMD_VALUE_UNDEFINED` 表示按默认步长调整。`type`（系统/媒体/通话）在多模态链路中通常可忽略。控制台侧指令配置的关键字段不可改名，否则模块无法解析。

### 6.3 视觉模块

加载 `libc_visual.a` + `c_visual.h`，初始化示例：

```c
c_visual_config_t config = {
    .visual_mode  = C_VISUAL_MODE_VQA | C_VISUAL_MODE_LIVE_AI | C_VISUAL_MODE_OMNI,
    .data_type    = C_VISUAL_DATA_BASE64,   // 必选
    .image_size   = 180 * 1024,             // 云端单张上限 180KB
    .fps          = 2,
    .event_callback = _visual_callback
};
```

`visual_mode` 支持按位或组合；`C_VISUAL_MODE_NONE` **不能**作为取值（配置会被拒绝）。路由规则：未进入视频通话/极速视频通话时，"我前面有什么"走 VQA、带翻译意图的走拍照翻译；一旦进入视频通话，所有图片问答由视频通话接管。详见 [设备端C SDK视觉模块接入](../../raw/_short/rtos-sdk-license-mode-vision-module-4064c7e2aac67ce6.md)。

### 6.4 提示词变量

```c
c_mmi_prompt_pram_t prompt[] = { {"name","阿云"}, {"skill","唱歌"} };
c_mmi_sdk_init();
c_mmi_data_set_prompt_param(prompt, ARRAY_SIZE(prompt));
```

变量在 `run-task` 的 `biz_params.user_prompt_params` 中下发，KV 需与控制台自定义变量一致。也可把整段提示词作为一个变量，由设备端整体重写。

## 7. 限制与常见坑

- **应用类型**：视频通话、直连 Agent 仅多模态应用支持；创建直通类应用一律选**全能版**而非视觉版。
- **必须发布**：所有控制台配置改动后需点击右上角发布，否则测试与线上均不生效。
- **语音直通生图的 `query` 变量**：必须在提示词中自定义 `${query}` 变量（只定义、不赋值），系统才会把 ASR 结果注入生图 prompt；漏定义则语音内容完全丢失。同时该模式**只支持文生图**，涂鸦生图与生图助手需走 HTTP。
- **音乐电台返回结构分叉**：语音应用解析 `payload.output.extra_info.tool_calls`（`id = music_radio`，`function.name = play_music`，`arguments.music_info` 为 JSON 字符串）；多模态应用结构不同，需按应用类型分支处理。
- **启动指令冲突**：直通链路把 Agent 启动指令置空；离线纪要与录音技能需二选一或语料区分。
- **dataId / dialog_id 生命周期**：听悟 `dataId` 24 小时过期；生图场景无需维护 `dialog_id`。
- **图片规格**：base64 且 ≤180KB 是云端硬限制，超限时应在端侧压缩或降分辨率，而非提高 fps。

## 来源文档

- [最佳实践](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-best-practices)
- [接入多模态备忘录Agent](../../raw/_short/multimodal-memo-agent-243b387c1001b198.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-memo-agent)
- [接入百炼及三方Agent](../../raw/_short/bailian-and-tripartite-agent-0becda1ff551a69e.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-and-tripartite-agent)
- [百炼及三方Agent直连调用](../../raw/_short/agent-direct-call-a883fe19e8f8ef22.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-direct-call)
- [接入百炼智能体应用](../../raw/_short/multimodal-call-app-d2c20dc3e66f7d6c.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-call-app)
- [通过HTTP协议接入拍照问答Agent](../../raw/_short/vqa-agent-through-the-http-protocol-3a15a2a67c124417.md) · [官网](https://help.aliyun.com/zh/model-studio/vqa-agent-through-the-http-protocol)
- [通过WebSocket协议接入拍照问答Agent和语音合成](../../raw/_short/vqa-agent-via-websocket-protocol-2584339c4c55bad5.md) · [官网](https://help.aliyun.com/zh/model-studio/vqa-agent-via-websocket-protocol)
- [接入图像生成Agent](../../raw/_short/generateimgagent-8151394c7801d463.md) · [官网](https://help.aliyun.com/zh/model-studio/generateimgagent)
- [通过HTTP协议接入图像生成Agent](../../raw/_short/image-agent-6d22b966bdaa5a7b.md) · [官网](https://help.aliyun.com/zh/model-studio/image-agent)
- [语音请求直通图像生成Agent(websocket)](../../raw/_short/audio-to-generateimgagent-3a58223be82e0fc1.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-to-generateimgagent)
- [接入拍照问答Agent](../../raw/_short/vqa-agent-1cc7bd7c417f3824.md) · [官网](https://help.aliyun.com/zh/model-studio/vqa-agent)
- [接入视频通话Agent](../../raw/_short/live-api-integration-c17bacbcc3a0f42e.md) · [官网](https://help.aliyun.com/zh/model-studio/live-api-integration)
- [接入音乐电台Agent](../../raw/_short/music-agent-a9913e80d6436ddd.md) · [官网](https://help.aliyun.com/zh/model-studio/music-agent)
- [接入百炼工作流应用](../../raw/_short/multimodal-call-workflow-77e10f2139d72e8b.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-call-workflow)
- [三方RTC接入视频通话](../../raw/_short/third-party-rtc-invoke-liveai-91801368bca43dc3.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-rtc-invoke-liveai)
- [录音纪要Agent使用教程](../../raw/_short/recording-summary-agent-tutorial-8033b70ab47a9a8f.md) · [官网](https://help.aliyun.com/zh/model-studio/recording-summary-agent-tutorial)
- [接入听悟智能纪要Agent](../../raw/_short/fast-integrate-tingwu-meeting-agent-fc40c58a52f8b60f.md) · [官网](https://help.aliyun.com/zh/model-studio/fast-integrate-tingwu-meeting-agent)
- [快速集成智能纪要Agent](../../raw/_short/fast-integrate-offline-tingwu-meeting-agent-c9061ca43c1cff3c.md) · [官网](https://help.aliyun.com/zh/model-studio/fast-integrate-offline-tingwu-meeting-agent)
- [接入物理世界感知Agent](../../raw/_short/physical-world-perception-agent-c74e53bcc88301f5.md) · [官网](https://help.aliyun.com/zh/model-studio/physical-world-perception-agent)
- [实时转写能力集成](../../raw/_short/realtime-tingwu-meeting-agent-integration-13caf4635d7f9e89.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tingwu-meeting-agent-integration)
- [IPC视频摘要&视频检索](../../raw/_short/ipc-video-summary-and-retrieval-de7b35b0d8ef4d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/ipc-video-summary-and-retrieval)
- [动作情绪控制实践](../../raw/_short/action-emotion-control-practice-92906cfe946ce822.md) · [官网](https://help.aliyun.com/zh/model-studio/action-emotion-control-practice)
- [自定义对话角色实践](../../raw/_short/custom-role-c4d9828202bd1b6a.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-role)
- [自定义指令实践](../../raw/_short/custom-directive-dcbb03bf90592430.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-directive)
- [声音复刻及声音设计实践](../../raw/_short/voice-cloning-and-voice-design-98fea69baef9443c.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-cloning-and-voice-design)
- [通过自定义指令实现闹钟](../../raw/_short/custom-alarm-clock-f298fbb413eccb55.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-alarm-clock)
- [音频采集和播放说明](../../raw/_short/audio-capture-and-playback-instructions-73592f9927f41ea9.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-capture-and-playback-instructions)
- [设备端C SDK最佳实践](../../raw/_short/rtos-c-sdk-best-practices-4c1ef3a920a059f8.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-c-sdk-best-practices)
- [基于设备端C SDK实现聊天能力](../../raw/_short/chat-capability-based-on-rtos-sdk-019f5c7ac38b3d0b.md) · [官网](https://help.aliyun.com/zh/model-studio/chat-capability-based-on-rtos-sdk)
- [实现硬件设备控制能力](../../raw/_short/device-control-158eb5b11f02efcf.md) · [官网](https://help.aliyun.com/zh/model-studio/device-control)
- [设备端C SDK提示词变量设置](../../raw/_short/rtos-license-prompt-params-49b25f5c9ab8c935.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-license-prompt-params)
- [设备端C SDK实现音量控制](../../raw/_short/rtos-sdk-license-117175d09e8c35ef.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-sdk-license)
- [设备端C SDK视觉模块接入](../../raw/_short/rtos-sdk-license-mode-vision-module-4064c7e2aac67ce6.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-sdk-license-mode-vision-module)


