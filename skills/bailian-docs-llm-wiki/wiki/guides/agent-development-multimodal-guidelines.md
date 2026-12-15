# agent development multimodal guidelines

百炼多模态交互开发套件为智能硬件提供实时语音、视频及文本对话能力，支持通过控制台快速创建应用并集成多种模型与Agent。开发者可灵活配置ASR/TTS模型、系统指令及三方Agent接入协议，实现从儿童陪伴到专业助手的多样化场景落地。

## 1. 应用类型与核心功能

根据硬件形态和业务需求，平台主要提供两类应用模板：

*   **多模态交互应用**：适用于带摄像头和麦克风的设备（如AI眼镜、视频对话APP）。
    *   **全能版**：支持语音与实时视频对话随时切换，兼容插件、Agent及知识库。
    *   **视觉版**：针对摄像头常开场景，纯视频通话模式，不支持语音对话和知识库，但支持指令、插件等能力 [应用创建](../../raw/_short/multimodal-app-creation-ef194a004f7549d5.md)。
*   **语音交互应用**：适用于仅带麦克风的设备（如AI耳机、儿童玩具）。
    *   **全能版**：支持意图识别、工具调用、联网搜索及多场景Agent。
    *   **轻量版**：主打低延迟、低成本闲聊，不支持复杂语义理解功能。

> **注意**：视觉版应用目前明确不支持知识库功能，若业务强依赖RAG检索，请选择全能版或多模态其他版本。

## 2. 关键参数配置

在应用配置页面，开发者需重点关注以下模块的参数设置：

### 语音交互 (ASR & TTS)
*   **语音识别 (ASR)**：推荐 `Fun-ASR`（多语言适应性强）或 `千问3-ASR-Flash-Realtime`（高精度）。除千问3系列外，多数模型支持定制热词（最多50个库，每库500词），可通过控制台或API传入 [应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md)。
*   **语音合成 (TTS)**：支持 CosyVoice v2/v3/v3.5 系列及 Qwen-Audio-TTS。CosyVoice-v3-Plus 效果最佳且支持声音复刻；Qwen-Audio-3.0-TTS-Flash 首包延时控制在200ms以内，适合实时交互 [音色列表](../../raw/_short/multimodal-timbre-list-e2334ea138f5640e.md)。
*   **打断方式**：支持全双工（任意语音打断）、半双工（点击/长按打断）。开启“语义判停”可减少误打断，但可能增加延迟。

### 理解与生成
*   **文本模型**：可选择多模态专有模型（高速版/风格化版）或百炼通用大模型（如 Qwen3.6/3.7 系列）。关闭文本模型开关时，仅输出意图识别结果。
*   **上下文轮数**：控制模型参考历史对话的轮数，范围 1~30。设为1表示不参考历史。
*   **提示词变量**：支持 `${变量名}` 格式插入自定义变量（如位置、时间），用于动态调整Prompt。

### 技能与指令
*   **系统指令**：内置亮度、音量、设备控制、屏幕操作等标准指令。例如 `set_volume` 支持指定媒体/系统/通话音量类别 [指令列表](../../raw/_short/instruction-list-b092b14e53d39ced.md)。
*   **回复模式**：可配置为“根据执行情况回复”（等待端侧返回成功/失败后生成回复）或“自动回复”（下发指令同时输出回复）。

## 3. Agent 接入与扩展

除了内置能力，开发者可通过以下方式扩展 Agent 逻辑：

### 百炼应用模板
直接引用阿里云百炼应用广场中的预置模板（如英语口语练习、拍照搜题等），通过“复制此应用”并在多模态控制台关联即可使用。需注意，百炼应用产生的费用需单独结算 [百炼应用推荐模板](../../raw/_short/agent-template-0a908b95e324ab84.md)。

### 三方 Agent 接入 (A2A 协议)
基于 Google A2A 0.2.5 规范进行集成。
1.  **基础配置**：定义 `AgentCard`，包含名称、URL、技能列表 (`skills`) 及输入输出媒体类型。当前仅支持 `text/plain` [三方Agent接入](../../raw/_short/multimodal-integration-a2a-9862d72fb0298480.md)。
2.  **Protocol 扩展**：通过在 `capabilities.extensions` 中声明特定 URI，可在 Message 的 `metadata` 中获取用户ID、设备信息、位置信息及图片数据，或在返回 Artifact 中下发终端指令 [Protocol扩展](../../raw/_short/multimodal-integration-a2a-protocol-cc7032270d8398c9.md)。
3.  **Intent 扩展**：若需由多模态套件自动路由意图至特定技能，需在 Extension 中定义技能的 `inputSchema`，系统将解析用户话语并填充 Slot 参数 [Intent扩展](../../raw/_short/multimodal-integration-a2a-intent-c31b4ac77d266ee3.md)。

## 4. 限制与注意事项

*   **多语言支持**：仅支持单一语种对话（中英混说除外）。若需在同一设备支持多语言，需为每种语言创建独立应用，并通过切换 App ID 实现 [多语言对话](../../raw/_short/multi-language-dialogue-eeb6b14d37c9422b.md)。
*   **全球加速**：默认域名 `dashscope.aliyuncs.com` 可替换为 `multimodal-dialog-esa.aliyuncs.com` 以降低网络延迟。SDK 接入时需显式修改 WebSocket URL [全球加速服务使用说明](../../raw/_short/global-acceleration-service-feefc827a3784c11.md)。
*   **日志接入**：全量对话日志需通过阿里云事件总线 (EventBridge) 推送，事件类型为 `multimodal:Dialogue:ChatLogPush`，建议对接 RocketMQ 或 SLS 进行消费 [对话日志接入](../../raw/_short/multimodal-chatlog-b3587e3ffa47b6c4.md)。
*   **删除风险**：控制台删除应用后，线上服务将立即不可用且无法恢复，请谨慎操作。

## 来源文档

- [使用指南](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-guidelines.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-guidelines)
- [应用创建](../../raw/_short/multimodal-app-creation-ef194a004f7549d5.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-creation)
- [应用体验与发布](../../raw/_short/multimodal-app-experience-and-publishing-c00810a5d3fe2b51.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-experience-and-publishing)
- [百炼应用推荐模板](../../raw/_short/agent-template-0a908b95e324ab84.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-template)
- [指令列表](../../raw/_short/instruction-list-b092b14e53d39ced.md) · [官网](https://help.aliyun.com/zh/model-studio/instruction-list)
- [音色列表](../../raw/_short/multimodal-timbre-list-e2334ea138f5640e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-timbre-list)
- [多语言对话](../../raw/_short/multi-language-dialogue-eeb6b14d37c9422b.md) · [官网](https://help.aliyun.com/zh/model-studio/multi-language-dialogue)
- [对话日志接入](../../raw/_short/multimodal-chatlog-b3587e3ffa47b6c4.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-chatlog)
- [三方Agent接入](../../raw/_short/multimodal-integration-a2a-9862d72fb0298480.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a)
- [Protocol扩展](../../raw/_short/multimodal-integration-a2a-protocol-cc7032270d8398c9.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a-protocol)
- [Intent扩展](../../raw/_short/multimodal-integration-a2a-intent-c31b4ac77d266ee3.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a-intent)
- [全球加速服务使用说明](../../raw/_short/global-acceleration-service-feefc827a3784c11.md) · [官网](https://help.aliyun.com/zh/model-studio/global-acceleration-service)
- [应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-configuration)


