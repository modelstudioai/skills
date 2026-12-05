# agent development multimodal best practices

百炼多模态交互开发套件提供了一系列预置 Agent 和自定义扩展能力，支持开发者在智能硬件、移动应用等场景中快速构建语音+视觉+文本的多模态交互体验。本文汇总了官方 Agent 接入、自定义指令与角色配置、设备端 SDK 集成等核心最佳实践，帮助开发者选择适合的接入方式并规避常见陷阱。

## 支持的 Agent 与功能概览

平台预置了多种官方 Agent，覆盖以下典型场景：

| Agent | 核心能力 | 接入协议 |
|-------|---------|---------|
| 拍照问答（VQA） | 图片理解、拍照识图 | HTTP / WebSocket |
| 图像生成 | 文生图、图生图、涂鸦生图 | HTTP / WebSocket |
| 视频通话（LiveAI） | 实时视觉理解、环境感知 | RTC / WebSocket（图片序列） |
| 备忘录 | 闹钟、日程、记录的语音管理 | SDK 指令 |
| 音乐电台 | 随机播放推荐纯音乐 | SDK 指令 |
| 听悟智能纪要 | 实时转写、离线录音总结 | WebSocket / RTC |
| 物理世界感知 | IPC 视频摘要与语义检索 | HTTP |

此外，开发者可通过**直连 Agent** 机制接入自建的百炼智能体应用、工作流应用或第三方 A2A Agent，详见 [百炼及三方Agent直连调用](../../raw/_short/agent-direct-call-a883fe19e8f8ef22.md)。

## 关键参数与接入方式

### 直通链路 vs 完整链路

- **直通链路**：跳过 ASR、意图识别、TTS 等节点，请求直接送入 Agent 并返回结果。适用于拍照问答 HTTP 模式、图像生成 HTTP 模式等无需语音交互的场景。
- **完整链路**：经过语音识别 → 意图路由 → Agent 处理 → TTS 合成的标准流程。适用于智能眼镜、语音助手等需要自然对话的场景。

> **注意**：直通链路配置时，虽然关闭了语音交互，但**意图识别和文本模型开关必须保持开启**。按直通方式使用时不会产生这两项的费用，但关闭会导致链路异常。参见 [通过HTTP协议接入拍照问答Agent](../../raw/_short/vqa-agent-through-the-http-protocol-3a15a2a67c124417.md) 和 [通过WebSocket协议接入拍照问答Agent和语音合成](../../raw/_short/vqa-agent-via-websocket-protocol-2584339c4c55bad5.md)。

### 核心请求参数

所有多模态请求的 `model` 字段固定为 `"multimodal-dialog"`。关键业务参数通过 `parameters.biz_params` 传递：

```json
{
  "biz_params": {
    "commands": [{
      "name": "agent_command",
      "exec_params": {
        "app_id": "<your_agent_id>",
        "intent": "open_<your_agent_id>"
      }
    }],
    "user_defined_params": {
      "<agent_id>": {
        "user_prompt_params": { "user_name": "大米" }
      }
    }
  }
}
```

- `commands[]`：建联时指定直连 Agent 通道。
- `user_defined_params`：向 Agent 透传自定义变量，支持通过 `UpdateInfo` 指令动态更新。

### 音频格式要求

| 方向 | 支持格式 | 默认采样率 |
|------|---------|-----------|
| 上行（ASR） | pcm, raw-opus | 16000 Hz |
| 下行（TTS） | pcm, opus, raw-opus, mp3 | 24000 Hz |

输入必须为 16bit 单声道。详细格式说明参见 [音频采集和播放说明](../../raw/_short/audio-capture-and-playback-instructions-73592f9927f41ea9.md)。

### 视觉模块限制

- 单张图片大小上限 **180KB**（base64 编码后）。
- LiveAI 视频帧推荐发送频率：**500ms/张**（即 2fps）。
- 图片宽高均需大于 10px，宽高比不超过 200:1。

## 自定义扩展实践

### 自定义指令

通过管控台配置指令的名称、描述和参数 schema，意图模型会将用户语音映射为结构化指令下发到设备端。设计要点：

1. **描述清晰准确**：避免模糊语言，如用"查询指定日期的天气情况"而非"查看天气"。
2. **参数无歧义**：尽量用枚举约束取值范围，在 description 中给出示例。
3. **合理合并**：将 play/pause/stop 合并为一个 `control_playback` 工具加 `action` 参数。

详见 [自定义指令实践](../../raw/_short/custom-directive-dcbb03bf90592430.md)。

### 自定义角色与提示词变量

在提示词中使用 `${variable_name}` 占位符，客户端建联时通过 `biz_params.user_prompt_params` 传入实际值，可实现同一应用内多角色切换。

> **注意**：`voice`（音色）和 `user_prompt_params` 属于**连接级参数**，必须在首帧 `run-task` 中传入。切换角色或音色需要**重新建立 WebSocket 连接**，不支持同一连接内热切换。参见 [自定义对话角色实践](../../raw/_short/custom-role-c4d9828202bd1b6a.md)。

### 动作情绪控制

通过提示词约束 LLM 输出结构化 JSON（含 `action_query` 和 `response` 字段），设备端解析后同步执行动作与语音回复，适用于机器狗、机器人等场景。支持标准 JSON 和自然语言两种输出格式，后者可减少 token 开销降低延时。

### 声音复刻与设计

- **声音复刻**：提供 10~20 秒音频样本即可生成定制音色，支持 CosyVoice 系列（免费）和千问3-TTS（0.01 元/个）。
- **声音设计**：仅通过自然语言描述创建音色，支持 CosyVoice-v3.5 系列（免费）和千问3-TTS（0.2 元/个）。

## 设备端 C SDK 集成

面向 RTOS/Linux 嵌入式设备，SDK 提供模块化架构：

1. **基础聊天**：加载 `libqwen_sdk.a`，完成 HAL 层适配（内存、互斥锁、存储、时间、随机数）。
2. **视觉模块**：额外加载 `libc_visual.a`，通过 `c_visual_config_t` 配置 VQA/LiveAI 模式。
3. **指令模块**：按需加载 `libc_mmi_cmd_<module>.a`（如音量控制），注册事件回调处理云端下发的指令。
4. **提示词变量**：调用 `c_mmi_data_set_prompt_param()` 在建联前设置自定义变量。

> **注意**：License 模式需加载 `libc_license.a`；后付费模式**不能**加载该库，否则会导致鉴权冲突。生产环境务必移除 `libqwen_test.a` 和 `libhal_dummy.a`。

## 限制与注意事项

- **直连 Agent 仅多模态应用支持**，语音应用暂不支持。关闭文本模型后，欢迎语、知识库、长期记忆等功能不可用。
- **语音直通图像生成 Agent 仅支持文生图**，不支持涂鸦生图和生图助手模式。且必须在提示词中定义 `${query}` 变量，否则 ASR 结果无法注入 prompt。
- **实时转写仅限全双工（duplex）模式**使用，转写 dataId 有效期 24 小时，过期后结果丢失。
- **IPC 物理世界感知**的存储（`vector_mode=store`）和检索（`vector_mode=retrieve`）共用同一 HTTP 接口，通过参数区分，不要混淆调用逻辑。
- 应用配置修改后**必须点击发布**才能生效，未发布状态下测试和线上调用均使用旧配置。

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


