# agent development multimodal best practices

百炼[多模态交互](../concepts/multimodal-interaction.md)开发套件提供了丰富的预置 Agent 能力与灵活的自定义接入机制，支持语音、视觉、文本等多模态数据的实时处理。开发者可通过 HTTP 或 WebSocket 协议快速集成备忘录、拍照问答、图像生成、视频通话等场景化功能，并实现设备端硬件控制与个性化角色配置。本文档汇总了核心最佳实践，涵盖模型选型、参数透传、链路优化及常见限制注意事项。

## 1. 支持的模型与核心功能

[多模态交互](../concepts/multimodal-interaction.md)套件基于 `multimodal-dialog` 模型提供统一的对话入口，针对不同业务场景推荐特定的子模型或配置策略：

*   **视觉理解（VQA）**：推荐选择“视觉理解均衡版”模型，适用于智能眼镜、学习机等带摄像头设备的图片识别与描述 [通过HTTP协议接入拍照问答Agent](../../raw/_short/vqa-agent-through-the-http-protocol-3a15a2a67c124417.md)。
*   **图像生成**：支持文生图、图生图及涂鸦生图。在直通链路中，可根据性能需求选择“图生图高级版”、“均衡版”或“轻量版” [通过HTTP协议接入图像生成Agent](../../raw/_short/image-agent-6d22b966bdaa5a7b.md)。
*   **语音合成（TTS）与复刻**：支持 CosyVoice 系列和 Qwen 系列模型。其中 CosyVoice-v3.5-Plus/Flash 等模型支持免费创建音色，而 Qwen 系列声音复刻按量计费 [声音复刻及声音设计实践](../../raw/_short/voice-cloning-and-voice-design-98fea69baef9443c.md)。
*   **智能纪要**：集成通义听悟服务，支持实时转写、离线录音总结及多语言翻译，需单独开通听悟后付费服务 [接入听悟智能纪要Agent](../../raw/_short/fast-integrate-tingwu-meeting-agent-fc40c58a52f8b60f.md)。

## 2. 关键参数与配置规范

### 2.1 音频格式要求
为确保 ASR 和 TTS 链路的稳定性，必须严格遵循以下音频参数规范 [音频采集和播放说明](../../raw/_short/audio-capture-and-playback-instructions-73592f9927f41ea9.md)：

| 类型 | 输入/输出格式 | 采样率 | 位深/声道 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| **语音识别 (ASR)** | PCM, Raw-Opus | 默认 16000 Hz | 16bit, Mono | 建议上传前进行格式转换校验 |
| **语音合成 (TTS)** | PCM, Opus, MP3 | 8k/16k/24k/48k Hz | 16bit, Mono | 默认 24000 Hz；Opus 帧长可选 10-120ms |

### 2.2 直通链路配置
对于无需意图识别或希望降低延迟的场景（如纯图片理解），可开启“直通链路”。
*   **控制台设置**：关闭语音交互（ASR/TTS），但**必须保持意图识别和文本模型开关开启**，否则无法产生路由结果 [通过WebSocket协议接入拍照问答Agent和语音合成](../../raw/_short/vqa-agent-via-websocket-protocol-2584339c4c55bad5.md)。
*   **费用提示**：在特定配置下（如仅使用 VQA 直通），虽然开启了意图识别开关，但系统不会针对该请求收取意图识别和文本模型的费用。

### 2.3 变量透传与角色切换
在多轮对话中动态更新用户信息或切换角色时，需注意连接级参数的限制：
*   **建联阶段传参**：音色 (`downstream.voice`) 和提示词变量 (`biz_params.user_prompt_params`) 必须在建立 WebSocket 连接的 `run-task` 指令中传入 [自定义对话角色实践](../../raw/_short/custom-role-c4d9828202bd1b6a.md)。
*   **热切换限制**：**不支持**在同一网络连接内动态热切换音色或角色。如需切换，必须断开当前连接并重新建立 WebSocket 连接。
*   **运行时更新**：若仅需更新非连接级参数（如工作流中的自定义变量），可通过 `UpdateInfo` 指令在下一次请求前透传新值 [接入百炼智能体应用](../../raw/_short/multimodal-call-app-d2c20dc3e66f7d6c.md)。

## 3. 典型场景接入方式

### 3.1 备忘录 Agent
支持闹钟、日程和记录三种场景。解析后的指令通过 `commands[].name` 返回，设备端需根据 `set_reminder`、`update_reminder` 等字段执行本地逻辑。对于循环提醒，需解析 `daysOfWeek`、`monthsOfYear` 等数组字段 [接入多模态备忘录Agent](../../raw/_short/multimodal-memo-agent-243b387c1001b198.md)。

### 3.2 视频通话 (LiveAI)
*   **官方 SDK**：Android/iOS SDK 内置 RTC 协议，设置 `ChainMode` 为 `RTC` 且 `upstream.type` 为 `AudioAndVideo` 即可原生支持 [接入视频通话Agent](../../raw/_short/live-api-integration-c17bacbcc3a0f42e.md)。
*   **三方 RTC**：若使用第三方 RTC 服务，服务端需将视频帧以 **500ms/张** 的频率发送给多模交互 SDK，且单张图片 Base64 编码后大小不得超过 **180KB** [三方RTC接入视频通话](../../raw/_short/third-party-rtc-invoke-liveai-91801368bca43dc3.md)。

### 3.3 设备端 C SDK (RTOS/Linux)
*   **HAL 适配**：开发者必须实现内存、互斥锁、随机数、存储和时间等底层 HAL 接口，否则 SDK 无法运行 [基于设备端C SDK实现聊天能力](../../raw/_short/chat-capability-based-on-rtos-sdk-019f5c7ac38b3d0b.md)。
*   **视觉模块**：启用 VQA 或 LiveAI 时需加载 `libc_visual.a`，并在初始化时指定 `visual_mode`。注意云端对单张图片的大小限制同样适用 [设备端C SDK视觉模块接入](../../raw/_short/rtos-sdk-license-mode-vision-module-4064c7e2aac67ce6.md)。

## 4. 限制与注意事项

> **注意**：
> 1. **应用发布强制要求**：所有在管控台完成的配置（包括 Agent 添加、提示词修改、技能开关）必须点击右上角“发布”按钮后才能生效，未发布的应用无法通过 API 调用测试 [通过HTTP协议接入拍照问答Agent](../../raw/_short/vqa-agent-through-the-http-protocol-3a15a2a67c124417.md)。
> 2. **模板选择陷阱**：创建多模态应用时，若需使用 VQA、图像生成或直连 Agent 功能，请选择“全能版本”，**不要选择“视觉版”**，除非明确仅需要视觉能力且不需要复杂的 Agent 编排 [通过HTTP协议接入拍照问答Agent](../../raw/_short/vqa-agent-through-the-http-protocol-3a15a2a67c124417.md)。
> 3. **语音直通生图限制**：通过 WebSocket 语音请求直通图像生成 Agent 时，目前**仅支持文生图模式**，不支持涂鸦生图和图生图助手。此外，必须在提示词中定义 `${query}` 变量，否则 ASR 结果无法注入 Prompt [语音请求直通图像生成Agent(websocket)](../../raw/_short/audio-to-generateimgagent-3a58223be82e0fc1.md)。
> 4. **实时转写状态保存**：听悟智能纪要的实时转写暂停后，数据仅保留 **24小时**。超过此期限恢复转写将失败，需重新开始会话 [实时转写能力集成](../../raw/_short/realtime-tingwu-meeting-agent-integration-13caf4635d7f9e89.md)。

## 来源文档

- [最佳实践](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-best-practices)
- [接入多模态备忘录Agent](../../raw/_short/multimodal-memo-agent-243b387c1001b198.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-memo-agent)
- [接入百炼及三方Agent](../../raw/_short/bailian-and-tripartite-agent-0becda1ff551a69e.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-and-tripartite-agent)
- [接入百炼智能体应用](../../raw/_short/multimodal-call-app-d2c20dc3e66f7d6c.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-call-app)
- [接入百炼工作流应用](../../raw/_short/multimodal-call-workflow-77e10f2139d72e8b.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-call-workflow)
- [接入拍照问答Agent](../../raw/_short/vqa-agent-1cc7bd7c417f3824.md) · [官网](https://help.aliyun.com/zh/model-studio/vqa-agent)
- [通过HTTP协议接入拍照问答Agent](../../raw/_short/vqa-agent-through-the-http-protocol-3a15a2a67c124417.md) · [官网](https://help.aliyun.com/zh/model-studio/vqa-agent-through-the-http-protocol)
- [接入图像生成Agent](../../raw/_short/generateimgagent-8151394c7801d463.md) · [官网](https://help.aliyun.com/zh/model-studio/generateimgagent)
- [通过WebSocket协议接入拍照问答Agent和语音合成](../../raw/_short/vqa-agent-via-websocket-protocol-2584339c4c55bad5.md) · [官网](https://help.aliyun.com/zh/model-studio/vqa-agent-via-websocket-protocol)
- [通过HTTP协议接入图像生成Agent](../../raw/_short/image-agent-6d22b966bdaa5a7b.md) · [官网](https://help.aliyun.com/zh/model-studio/image-agent)
- [语音请求直通图像生成Agent(websocket)](../../raw/_short/audio-to-generateimgagent-3a58223be82e0fc1.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-to-generateimgagent)
- [接入音乐电台Agent](../../raw/_short/music-agent-a9913e80d6436ddd.md) · [官网](https://help.aliyun.com/zh/model-studio/music-agent)
- [三方RTC接入视频通话](../../raw/_short/third-party-rtc-invoke-liveai-91801368bca43dc3.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-rtc-invoke-liveai)
- [接入听悟智能纪要Agent](../../raw/_short/fast-integrate-tingwu-meeting-agent-fc40c58a52f8b60f.md) · [官网](https://help.aliyun.com/zh/model-studio/fast-integrate-tingwu-meeting-agent)
- [录音纪要Agent使用教程](../../raw/_short/recording-summary-agent-tutorial-8033b70ab47a9a8f.md) · [官网](https://help.aliyun.com/zh/model-studio/recording-summary-agent-tutorial)
- [百炼及三方Agent直连调用](../../raw/_short/agent-direct-call-a883fe19e8f8ef22.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-direct-call)
- [接入视频通话Agent](../../raw/_short/live-api-integration-c17bacbcc3a0f42e.md) · [官网](https://help.aliyun.com/zh/model-studio/live-api-integration)
- [接入物理世界感知Agent](../../raw/_short/physical-world-perception-agent-c74e53bcc88301f5.md) · [官网](https://help.aliyun.com/zh/model-studio/physical-world-perception-agent)
- [实时转写能力集成](../../raw/_short/realtime-tingwu-meeting-agent-integration-13caf4635d7f9e89.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tingwu-meeting-agent-integration)
- [动作情绪控制实践](../../raw/_short/action-emotion-control-practice-92906cfe946ce822.md) · [官网](https://help.aliyun.com/zh/model-studio/action-emotion-control-practice)
- [自定义对话角色实践](../../raw/_short/custom-role-c4d9828202bd1b6a.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-role)
- [自定义指令实践](../../raw/_short/custom-directive-dcbb03bf90592430.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-directive)
- [通过自定义指令实现闹钟](../../raw/_short/custom-alarm-clock-f298fbb413eccb55.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-alarm-clock)
- [声音复刻及声音设计实践](../../raw/_short/voice-cloning-and-voice-design-98fea69baef9443c.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-cloning-and-voice-design)
- [音频采集和播放说明](../../raw/_short/audio-capture-and-playback-instructions-73592f9927f41ea9.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-capture-and-playback-instructions)
- [IPC视频摘要&视频检索](../../raw/_short/ipc-video-summary-and-retrieval-de7b35b0d8ef4d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/ipc-video-summary-and-retrieval)
- [基于设备端C SDK实现聊天能力](../../raw/_short/chat-capability-based-on-rtos-sdk-019f5c7ac38b3d0b.md) · [官网](https://help.aliyun.com/zh/model-studio/chat-capability-based-on-rtos-sdk)
- [设备端C SDK视觉模块接入](../../raw/_short/rtos-sdk-license-mode-vision-module-4064c7e2aac67ce6.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-sdk-license-mode-vision-module)
- [设备端C SDK提示词变量设置](../../raw/_short/rtos-license-prompt-params-49b25f5c9ab8c935.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-license-prompt-params)
- [设备端C SDK最佳实践](../../raw/_short/rtos-c-sdk-best-practices-4c1ef3a920a059f8.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-c-sdk-best-practices)
- [设备端C SDK实现音量控制](../../raw/_short/rtos-sdk-license-117175d09e8c35ef.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-sdk-license)
- [实现硬件设备控制能力](../../raw/_short/device-control-158eb5b11f02efcf.md) · [官网](https://help.aliyun.com/zh/model-studio/device-control)
- [快速集成智能纪要Agent](../../raw/_short/fast-integrate-offline-tingwu-meeting-agent-c9061ca43c1cff3c.md) · [官网](https://help.aliyun.com/zh/model-studio/fast-integrate-offline-tingwu-meeting-agent)


