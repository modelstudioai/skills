# agent development multimodal best practices

百炼多模态交互开发套件提供了一套面向智能硬件和实时交互场景的 Agent 开发框架，支持语音、视觉、图像生成等多种模态的组合接入。本文汇总了各类官方 Agent 的接入方式、关键参数配置、自定义扩展能力以及设备端 SDK 集成的核心实践要点，帮助开发者快速完成从控制台配置到端侧联调的全流程。

---

## 支持的 Agent 类型与功能概览

多模态交互套件预置了多种官方 Agent，覆盖以下核心场景：

| Agent | 核心能力 | 典型场景 |
|-------|---------|---------|
| **拍照问答（VQA）** | 图片理解、视觉问答 | 智能眼镜、拍学机、学习机 |
| **图像生成** | 文生图、图生图、涂鸦生图 | AI 打印机、壁纸生成、照片美化 |
| **视频通话（LiveAI）** | 实时视频流理解与对话 | 文物讲解、景点导览、烹饪指导 |
| **多模态备忘录** | 语音创建/查询/修改/删除备忘 | 闹钟、日程管理、时间提醒 |
| **音乐电台** | 随机播放推荐纯音乐 | 背景音乐、氛围营造 |
| **听悟智能纪要** | 实时转写、离线录音总结 | 会议纪要、课堂记录 |
| **物理世界感知** | IPC 视频摘要与语义检索 | 消费级摄像头监控回查 |
| **百炼/三方 Agent** | 透传至自建智能体或工作流 | 自定义业务逻辑扩展 |

完整的 Agent 列表及入口参见 [最佳实践](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-best-practices.md)。

---

## 接入协议与链路选择

### HTTP 直通链路

不经过 ASR、意图识别、TTS 等节点，请求直接送入 Agent 并返回结果。适用于无需语音交互的场景，如拍照识图、文生图。

- 模型名称固定为 `multimodal-dialog`
- 指令名称为 `Request`
- 必须传入 `app_id`（在多模态交互开发套件控制台获取）

详细参数说明参见 [通过HTTP协议接入拍照问答Agent](../../raw/_short/vqa-agent-through-the-http-protocol-3a15a2a67c124417.md) 和 [通过HTTP协议接入图像生成Agent](../../raw/_short/image-agent-6d22b966bdaa5a7b.md)。

### WebSocket 实时链路

支持全双工（duplex）和半双工模式，可组合 ASR → Agent → TTS 的完整语音交互流程，也可跳过部分节点实现直通。

- 建联时通过 `run-task` 指令传入连接级参数（音色、提示词变量等）
- 支持 `Start`、`UpdateInfo`、`RequestToRespond` 等指令
- 视频通话需设置 `upstream.type` 为 `AudioAndVideo`，交互链路为 `RTC`

### 直连 Agent 模式

关闭"文本模型"、开启"直连 Agent"开关后，用户请求直接透传给百炼平台应用或三方 Agent（A2A 协议）。建联时通过 `agent_command` 指定目标应用：

```json
{
  "name": "agent_command",
  "exec_params": {
    "app_id": "xxxxx",
    "intent": "open_xxxxx"
  }
}
```

> **注意**：直连 Agent 功能目前仅多模态应用支持，语音应用暂不支持。关闭文本模型后，欢迎语、提示词、对话承接语、知识库、长期记忆均不可用。详见 [百炼及三方Agent直连调用](../../raw/_short/agent-direct-call-a883fe19e8f8ef22.md)。

---

## 关键参数配置

### 音频格式

| 方向 | 参数路径 | 支持格式 | 默认采样率 |
|------|---------|---------|-----------|
| 上行（ASR） | `upstream.audio_format` | pcm、raw-opus | 16000 Hz |
| 下行（TTS） | `downstream.audio_format` | pcm、opus、raw-opus、mp3 | 24000 Hz |

PCM 要求 16bit 采样深度、单通道。下行帧长度可选 10/20/40/60/100/120 ms（仅 opus/raw-opus 生效）。详见 [音频采集和播放说明](../../raw/_short/audio-capture-and-playback-instructions-73592f9927f41ea9.md)。

### 视觉参数（设备端 C SDK）

- 图片编码：仅支持 base64
- 单张图片大小上限：**180 KB**
- 图片宽高均应大于 10 像素，宽高比不超过 200:1
- 视频通话推荐帧率：**2 fps**（即 500ms/张）
- 视觉模式支持位或组合：`C_VISUAL_MODE_VQA | C_VISUAL_MODE_LIVE_AI | C_VISUAL_MODE_OMNI`

### 提示词变量透传

在控制台提示词中使用 `${variable_name}` 占位符，客户端建联时通过 `biz_params.user_prompt_params` 传入实际值：

```json
{
  "biz_params": {
    "user_prompt_params": {
      "name": "阿云",
      "skill": "唱歌"
    }
  }
}
```

对于导入的百炼应用，需以 `app_id` 为 key 嵌套 `user_prompt_params`。对话过程中可通过 `UpdateInfo` 指令动态更新参数。

> **注意**：`voice`（音色）与 `user_prompt_params` 属于连接级参数，必须在建联首帧 `run-task` 中传入。切换角色或音色需要重新建立 WebSocket 连接，不支持同一连接内热切换。参见 [自定义对话角色实践](../../raw/_short/custom-role-c4d9828202bd1b6a.md)。

---

## 控制台配置通用模式

大多数直通链路 Agent 的控制台配置遵循相同模式：

1. 创建多模态交互应用，选择**全能版**（不要选视觉版）
2. 根据场景开关语音识别/语音合成
3. **保持意图识别和文本模型开启**（直通模式下不产生这两项费用）
4. 关闭对话承接语、知识库、联网搜索、长期记忆
5. 清空技能和 MCP 服务，Agent 仅保留目标功能
6. 配置完成后**必须点击发布**才能测试

> **注意**：图像生成的语音直通模式仅支持文生图，不支持涂鸦生图和生图助手。且必须在提示词中定义 `${query}` 变量，系统会将 ASR 结果注入该变量；未定义则语音内容无法传入生图 [prompt](prompt.md)。参见 [语音请求直通图像生成Agent(websocket)](../../raw/_short/audio-to-generateimgagent-3a58223be82e0fc1.md)。

---

## 自定义扩展能力

### 自定义指令

通过"技能-指令"模块扩展设备控制能力。指令设计要点：

- **描述清晰准确**：避免模糊语言，确保与实际功能一致
- **参数无歧义**：在描述中明确取值范围和约束（枚举值定义暂未开放，需在描述中说明）
- **合理合并相似参数**：如将 play/pause/stop 合并为一个 `action` 参数

预置指令（如音量控制）的核心字段不可修改，否则会导致模块无法解析。自定义指令的参数名称建议遵循最佳实践命名（如闹钟场景的 `time_create`、`date_create`、`content`、`loop`）。

详见 [自定义指令实践](../../raw/_short/custom-directive-dcbb03bf90592430.md) 和 [通过自定义指令实现闹钟](../../raw/_short/custom-alarm-clock-f298fbb413eccb55.md)。

### 动作情绪控制

通过提示词让 LLM 在回复中同时输出动作指令，支持两种格式：

- **JSON 格式**：`{"action_query": [...], "response": "回复"}`，结构清晰但有字段冗余
- **自然语言格式**：`["动作", 次数]。回复文本`，延时更低，端侧按特殊符号解析

动作列表、输出字段名称和格式均可在提示词中自定义。详见 [动作情绪控制实践](../../raw/_short/action-emotion-control-practice-92906cfe946ce822.md)。

### 声音复刻与声音设计

| 能力 | 输入要求 | 支持模型 | 计费 |
|------|---------|---------|------|
| 声音复刻 | 10~20 秒音频样本 | CosyVoice 系列、千问3-TTS-声音复刻 | CosyVoice 免费；Qwen 0.01 元/个 |
| 声音设计 | 自然语言描述 | CosyVoice-v3.5-Plus/Flash、千问3-TTS-声音设计 | CosyVoice 免费；Qwen 0.2 元/个 |

创建失败不计费。生成的音色同步至音色列表后，通过 Prefix 值筛选使用。详见 [声音复刻及声音设计实践](../../raw/_short/voice-cloning-and-voice-design-98fea69baef9443c.md)。

---

## 设备端 C SDK 集成要点

设备端 C SDK 支持 RTOS/Linux 平台，集成流程：

1. **环境准备**：创建应用、购买 License、获取 APP ID 和 AppSecret，下载对应芯片平台 SDK
2. **HAL 层适配**：实现内存、互斥锁、随机数、存储、时间五个模块的平台接口
3. **功能模块加载**：按需链接静态库（如视觉模块 `libc_visual.a`、音量控制 `libc_mmi_cmd_volume.a`）
4. **事件回调注册**：每个指令模块提供独立注册接口，回调类型统一为 `c_mmi_cmd_event_callback`

关键库依赖说明：
- `libqwen_sdk.a`：核心库，必须加载
- `libc_license.a`：License 模式必须加载，后付费模式**不能**加载
- `libhal_dummy.a`：仅用于编译环境检查，HAL 移植完成后应删除
- `libqwen_test.a`：仅测试用，生产环境必须去除

详见 [基于设备端C SDK实现聊天能力](../../raw/_short/chat-capability-based-on-rtos-sdk-019f5c7ac38b3d0b.md) 和 [设备端C SDK视觉模块接入](../../raw/_short/rtos-sdk-license-mode-vision-module-4064c7e2aac67ce6.md)。

---

## 限制与注意事项

1. **应用类型限制**：视频通话、直连 Agent 等功能仅多模态应用支持，语音应用不支持。
2. **图片尺寸硬限制**：云端单张照片上限 180 KB，LiveAI 视频帧同样受此限制。
3. **实时转写模式限制**：听悟实时转写仅支持全双工（duplex）模式；暂停后数据保存期限为 24 小时，超时丢失。
4. **音乐电台曲库**：当前仅包含纯音乐（无人声），不支持点播特定歌曲。
5. **备忘录 vs 自定义闹钟**：闹钟/日程/备忘能力优先使用系统预置的多模态备忘录 Agent；仅在需要深度定制时使用自定义指令方案。
6. **离线纪要与录音技能冲突**：集成离线智能纪要 Agent 时，建议关闭系统录音技能以避免意图识别歧义；若需共存，应在启动指令语料上做明确区分。
7. **发布前置**：所有控制台配置变更必须点击"发布"后才能生效和测试。

## 来源文档

- [最佳实践](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-best-practices)
- [接入多模态备忘录Agent](../../raw/_short/multimodal-memo-agent-243b387c1001b198.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-memo-agent)
- [接入百炼及三方Agent](../../raw/_short/bailian-and-tripartite-agent-0becda1ff551a69e.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-and-tripartite-agent)
- [百炼及三方Agent直连调用](../../raw/_short/agent-direct-call-a883fe19e8f8ef22.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-direct-call)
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
- [接入百炼智能体应用](../../raw/_short/multimodal-call-app-d2c20dc3e66f7d6c.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-call-app)
- [快速集成智能纪要Agent](../../raw/_short/fast-integrate-offline-tingwu-meeting-agent-c9061ca43c1cff3c.md) · [官网](https://help.aliyun.com/zh/model-studio/fast-integrate-offline-tingwu-meeting-agent)
- [接入百炼工作流应用](../../raw/_short/multimodal-call-workflow-77e10f2139d72e8b.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-call-workflow)
- [实时转写能力集成](../../raw/_short/realtime-tingwu-meeting-agent-integration-13caf4635d7f9e89.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tingwu-meeting-agent-integration)
- [接入物理世界感知Agent](../../raw/_short/physical-world-perception-agent-c74e53bcc88301f5.md) · [官网](https://help.aliyun.com/zh/model-studio/physical-world-perception-agent)
- [动作情绪控制实践](../../raw/_short/action-emotion-control-practice-92906cfe946ce822.md) · [官网](https://help.aliyun.com/zh/model-studio/action-emotion-control-practice)
- [IPC视频摘要&视频检索](../../raw/_short/ipc-video-summary-and-retrieval-de7b35b0d8ef4d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/ipc-video-summary-and-retrieval)
- [通过自定义指令实现闹钟](../../raw/_short/custom-alarm-clock-f298fbb413eccb55.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-alarm-clock)
- [自定义对话角色实践](../../raw/_short/custom-role-c4d9828202bd1b6a.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-role)
- [声音复刻及声音设计实践](../../raw/_short/voice-cloning-and-voice-design-98fea69baef9443c.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-cloning-and-voice-design)
- [设备端C SDK最佳实践](../../raw/_short/rtos-c-sdk-best-practices-4c1ef3a920a059f8.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-c-sdk-best-practices)
- [基于设备端C SDK实现聊天能力](../../raw/_short/chat-capability-based-on-rtos-sdk-019f5c7ac38b3d0b.md) · [官网](https://help.aliyun.com/zh/model-studio/chat-capability-based-on-rtos-sdk)
- [设备端C SDK视觉模块接入](../../raw/_short/rtos-sdk-license-mode-vision-module-4064c7e2aac67ce6.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-sdk-license-mode-vision-module)
- [设备端C SDK提示词变量设置](../../raw/_short/rtos-license-prompt-params-49b25f5c9ab8c935.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-license-prompt-params)
- [实现硬件设备控制能力](../../raw/_short/device-control-158eb5b11f02efcf.md) · [官网](https://help.aliyun.com/zh/model-studio/device-control)
- [设备端C SDK实现音量控制](../../raw/_short/rtos-sdk-license-117175d09e8c35ef.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-sdk-license)
- [自定义指令实践](../../raw/_short/custom-directive-dcbb03bf90592430.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-directive)
- [音频采集和播放说明](../../raw/_short/audio-capture-and-playback-instructions-73592f9927f41ea9.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-capture-and-playback-instructions)


