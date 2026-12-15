# agent development multimodal best practices

百炼多模态交互开发套件提供了丰富的预置 Agent 能力（如备忘录、拍照问答、图像生成等）及灵活的自定义接入机制，支持通过 HTTP、WebSocket 或 RTC 协议实现语音、视觉与文本的多模态融合交互。开发者可根据业务场景选择直通链路以降低时延，或通过意图识别路由至特定 Agent，同时需严格遵循音频格式、图片大小及连接参数等规范以确保服务稳定性。

## 支持的模型与核心功能

多模态交互套件集成了多种官方预置 Agent 和第三方应用接入能力，覆盖从基础对话到复杂物理世界感知的场景：

*   **基础交互与工具类**：
    *   **多模态备忘录 Agent**：支持闹钟、日程、记录三类场景，可结合视觉理解设备下发拍照指令提取信息 [接入多模态备忘录Agent](../../raw/_short/multimodal-memo-agent-243b387c1001b198.md)。
    *   **音乐电台 Agent**：提供纯音乐随机播放能力，返回包含 MP3 链接的结构化数据。
    *   **听悟智能纪要 Agent**：集成通义听悟能力，支持实时转写、离线录音总结及翻译，需在全双工模式下使用 [接入听悟智能纪要Agent](../../raw/_short/fast-integrate-tingwu-meeting-agent-fc40c58a52f8b60f.md)。
*   **视觉感知与生成类**：
    *   **拍照问答 (VQA) Agent**：适用于带摄像头产品，支持将图片直接送入 Agent 进行识别，无需经过 ASR/TTS 链路 [通过HTTP协议接入拍照问答Agent](../../raw/_short/vqa-agent-through-the-http-protocol-3a15a2a67c124417.md)。
    *   **图像生成 Agent**：支持文生图、图生图及涂鸦生图。语音请求直通生图时，需在提示词中定义 `${query}` 变量以注入 ASR 结果 [语音请求直通图像生成Agent(websocket)](../../raw/_short/audio-to-generateimgagent-3a58223be82e0fc1.md)。
    *   **视频通话 Agent**：赋予 AI 感知周围环境的能力，支持通过官方 SDK 或三方 RTC 接入，推荐视频帧发送频率为 500ms/张 [接入视频通话Agent](../../raw/_short/live-api-integration-c17bacbcc3a0f42e.md)。
    *   **物理世界感知 Agent**：面向 IPC 摄像头场景，提供视频摘要、结构化标注及自然语言视频检索功能 [IPC视频摘要&视频检索](../../raw/_short/ipc-video-summary-and-retrieval-de7b35b0d8ef4d1c.md)。
*   **扩展与控制类**：
    *   **百炼及三方 Agent 直连**：支持关闭文本模型，开启“直连 Agent”开关，将请求透传至百炼平台创建的应用或符合 A2A 协议的第三方 Agent [百炼及三方Agent直连调用](../../raw/_short/agent-direct-call-a883fe19e8f8ef22.md)。
    *   **动作情绪控制**：通过提示词让大模型输出 JSON 格式的动作指令与自然语言回复，实现机器狗等设备端的同步动作执行 [动作情绪控制实践](../../raw/_short/action-emotion-control-practice-92906cfe946ce822.md)。

## 关键参数配置

### 1. 建联与透传参数
在建立 WebSocket 连接或发起 HTTP 请求时，以下参数对功能生效至关重要：

*   **直连 Agent 配置**：
    在 `parameters.bizParams.commands[]` 中设置 `name` 为 `agent_command`，并在 `exec_params` 中指定 `app_id` 和 `intent`（格式通常为 `open_` + `agentId`）。
*   **用户自定义参数透传**：
    若需向 Agent 传递动态变量（如用户名、角色设定），需在 `biz_params.user_defined_params` 中以 `agentId` 为 Key 构建对象。例如，在【西游记大全】应用中透传 `${user_name}`：
    ```json
    {
        "biz_params": {
            "user_defined_params": {
                "84***********************acc": {
                    "user_prompt_params": {
                        "user_name": "大米"
                    }
                }
            }
        }
    }
    ```
*   **音色与角色切换**：
    `voice`（音色）与 `user_prompt_params` 属于连接级参数，必须在首帧 `run-task` 指令中传入。**注意**：系统不支持在同一网络连接内动态热切换角色或音色，切换时需重建 WebSocket 连接 [自定义对话角色实践](../../raw/_short/custom-role-c4d9828202bd1b6a.md)。

### 2. 音频格式规范
*   **输入（ASR）**：支持 `pcm`（16bit, 单通道, 默认 16000Hz）或 `raw-opus`。
*   **输出（TTS）**：支持 `pcm`, `opus`, `raw-opus`, `mp3`。默认采样率为 24000Hz，OPUS 格式下帧长度默认为 60ms [音频采集和播放说明](../../raw/_short/audio-capture-and-playback-instructions-73592f9927f41ea9.md)。

### 3. 视觉模块限制
*   **图片大小**：LiveAI 视频通话及 VQA 场景中，单张图片 Base64 编码后大小建议控制在 **180KB** 以下。
*   **分辨率**：实际传入图像的宽度和高度均应大于 10 像素，宽高比不应超过 200:1 或 1:200 [设备端C SDK视觉模块接入](../../raw/_short/rtos-sdk-license-mode-vision-module-4064c7e2aac67ce6.md)。

## 使用方式与最佳实践

### 1. 直通链路 vs 标准链路
*   **直通链路（Direct Link）**：不经过 ASR、意图识别、TTS 节点，直接将请求送入 Agent。适用于对时延敏感的场景，如拍照识图、文生图。
    *   *配置要点*：在管控台关闭语音交互（部分场景保留 TTS），清空技能配置，仅保留目标 Agent。
    *   *注意*：对于语音请求直通图像生成，必须保持“意图识别”和“文本模型”开启，但不会产生相应费用；若关闭文本模型，则欢迎语、知识库等功能不可用 [百炼及三方Agent直连调用](../../raw/_short/agent-direct-call-a883fe19e8f8ef22.md)。
*   **标准链路**：经过完整的 ASR -> 意图识别 -> Agent/LLM -> TTS 流程。适用于需要上下文记忆、知识库检索或多轮对话承接的复杂场景。

### 2. 自定义指令设计
当预置 Agent 无法满足需求时，可通过自定义指令实现设备控制（如闹钟、音量）：
*   **描述清晰**：工具描述应避免模糊，如使用“查询指定日期的天气情况”而非“查看天气”。
*   **参数无歧义**：尽量使用枚举值限制参数选项，对于时间参数，建议提取人类可读的自然语言表述（如“明天早上6点”）而非强制转换为标准格式，由下游逻辑处理日期进位 [自定义指令实践](../../raw/_short/custom-directive-dcbb03bf90592430.md)。
*   **避免冲突**：若集成离线智能纪要 Agent，建议关闭系统自带的录音技能，或在启动指令语料上加以区分（如“开启离线纪要”），以防意图识别混淆 [快速集成智能纪要Agent](../../raw/_short/fast-integrate-offline-tingwu-meeting-agent-c9061ca43c1cff3c.md)。

### 3. 设备端 C SDK 适配
针对 RTOS/Linux 嵌入式设备，使用 C SDK 需注意：
*   **HAL 层移植**：必须根据芯片平台实现内存、互斥锁、随机数、存储和时间等 HAL 接口，否则 SDK 无法正常工作 [基于设备端C SDK实现聊天能力](../../raw/_short/chat-capability-based-on-rtos-sdk-019f5c7ac38b3d0b.md)。
*   **库文件加载**：启用特定功能需加载对应静态库，如音量控制需加载 `libc_mmi_cmd_volume.a`，视觉模块需加载 `libc_visual.a`。License 模式与后付费模式对应的库文件不同，需严格区分 [实现硬件设备控制能力](../../raw/_short/device-control-158eb5b11f02efcf.md)。

## 限制和注意事项

> **注意**：
> 1. **应用类型限制**：“直连 Agent”功能目前仅多模态应用支持，语音应用暂不支持。
> 2. **计费与状态**：关闭文本模型后，虽然只下发意图识别结果，但知识库、长期记忆、对话承接语等功能将暂时不可用，重新开启后即可恢复。
> 3. **实时转写约束**：听悟智能纪要的实时转写能力仅支持全双工（duplex）模式，且暂停后的转写结果保存期限为 24 小时，超时后 dataId 失效 [实时转写能力集成](../../raw/_short/realtime-tingwu-meeting-agent-integration-13caf4635d7f9e89.md)。
> 4. **声音复刻成本**：CosyVoice 系列模型创建音色免费，而 Qwen 系列模型按 0.01 元/个（声音复刻）或 0.2 元/个（声音设计）计费，创建失败不计费 [声音复刻及声音设计实践](../../raw/_short/voice-cloning-and-voice-design-98fea69baef9443c.md)。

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
- [语音请求直通图像生成Agent(websocket)](../../raw/_short/audio-to-generateimgagent-3a58223be82e0fc1.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-to-generateimgagent)
- [通过HTTP协议接入图像生成Agent](../../raw/_short/image-agent-6d22b966bdaa5a7b.md) · [官网](https://help.aliyun.com/zh/model-studio/image-agent)
- [接入音乐电台Agent](../../raw/_short/music-agent-a9913e80d6436ddd.md) · [官网](https://help.aliyun.com/zh/model-studio/music-agent)
- [接入视频通话Agent](../../raw/_short/live-api-integration-c17bacbcc3a0f42e.md) · [官网](https://help.aliyun.com/zh/model-studio/live-api-integration)
- [三方RTC接入视频通话](../../raw/_short/third-party-rtc-invoke-liveai-91801368bca43dc3.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-rtc-invoke-liveai)
- [接入听悟智能纪要Agent](../../raw/_short/fast-integrate-tingwu-meeting-agent-fc40c58a52f8b60f.md) · [官网](https://help.aliyun.com/zh/model-studio/fast-integrate-tingwu-meeting-agent)
- [录音纪要Agent使用教程](../../raw/_short/recording-summary-agent-tutorial-8033b70ab47a9a8f.md) · [官网](https://help.aliyun.com/zh/model-studio/recording-summary-agent-tutorial)
- [实时转写能力集成](../../raw/_short/realtime-tingwu-meeting-agent-integration-13caf4635d7f9e89.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tingwu-meeting-agent-integration)
- [快速集成智能纪要Agent](../../raw/_short/fast-integrate-offline-tingwu-meeting-agent-c9061ca43c1cff3c.md) · [官网](https://help.aliyun.com/zh/model-studio/fast-integrate-offline-tingwu-meeting-agent)
- [接入物理世界感知Agent](../../raw/_short/physical-world-perception-agent-c74e53bcc88301f5.md) · [官网](https://help.aliyun.com/zh/model-studio/physical-world-perception-agent)
- [IPC视频摘要&视频检索](../../raw/_short/ipc-video-summary-and-retrieval-de7b35b0d8ef4d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/ipc-video-summary-and-retrieval)
- [动作情绪控制实践](../../raw/_short/action-emotion-control-practice-92906cfe946ce822.md) · [官网](https://help.aliyun.com/zh/model-studio/action-emotion-control-practice)
- [自定义指令实践](../../raw/_short/custom-directive-dcbb03bf90592430.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-directive)
- [自定义对话角色实践](../../raw/_short/custom-role-c4d9828202bd1b6a.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-role)
- [通过自定义指令实现闹钟](../../raw/_short/custom-alarm-clock-f298fbb413eccb55.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-alarm-clock)
- [声音复刻及声音设计实践](../../raw/_short/voice-cloning-and-voice-design-98fea69baef9443c.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-cloning-and-voice-design)
- [音频采集和播放说明](../../raw/_short/audio-capture-and-playback-instructions-73592f9927f41ea9.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-capture-and-playback-instructions)
- [设备端C SDK最佳实践](../../raw/_short/rtos-c-sdk-best-practices-4c1ef3a920a059f8.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-c-sdk-best-practices)
- [基于设备端C SDK实现聊天能力](../../raw/_short/chat-capability-based-on-rtos-sdk-019f5c7ac38b3d0b.md) · [官网](https://help.aliyun.com/zh/model-studio/chat-capability-based-on-rtos-sdk)
- [设备端C SDK提示词变量设置](../../raw/_short/rtos-license-prompt-params-49b25f5c9ab8c935.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-license-prompt-params)
- [实现硬件设备控制能力](../../raw/_short/device-control-158eb5b11f02efcf.md) · [官网](https://help.aliyun.com/zh/model-studio/device-control)
- [设备端C SDK实现音量控制](../../raw/_short/rtos-sdk-license-117175d09e8c35ef.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-sdk-license)
- [设备端C SDK视觉模块接入](../../raw/_short/rtos-sdk-license-mode-vision-module-4064c7e2aac67ce6.md) · [官网](https://help.aliyun.com/zh/model-studio/rtos-sdk-license-mode-vision-module)


