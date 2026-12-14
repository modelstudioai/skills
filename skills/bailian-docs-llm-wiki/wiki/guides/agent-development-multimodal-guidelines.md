# agent development multimodal guidelines

百炼[多模态交互](../concepts/multimodal-interaction.md)开发套件为智能硬件提供实时“视频+语音”及纯语音对话能力，支持通过控制台快速创建、配置并发布应用。开发者可灵活组合 ASR/TTS 模型、大语言模型、指令系统及第三方 Agent，以满足 AI 眼镜、学习机、可穿戴设备等场景的差异化需求。

## 1. 应用类型与核心功能

根据硬件形态和业务需求，平台主要提供两类应用模板，并支持接入百炼生态或第三方 Agent。

### 1.1 多模态交互应用
适用于带摄像头和麦克风的设备（如 AI 眼镜、视频对话 APP），支持实时视频与语音切换。
*   **全能版**：提供语音及实时视频对话，支持插件、Agent、知识库等完整能力。
*   **视觉版**：针对摄像头常开场景，默认进入视频通话模式，不提供语音对话功能。**注意**：视觉版目前不支持知识库功能 [应用创建](../../raw/_short/multimodal-app-creation-ef194a004f7549d5.md)。

### 1.2 语音交互应用
适用于仅带麦克风的设备（如 AI 耳机、儿童玩具）。
*   **全能版**：支持意图识别、工具调用、联网搜索及多场景 Agent。
*   **轻量版**：主打低延迟和高性价比闲聊，**不支持**意图识别、工具调用和 Agent 能力 [应用创建](../../raw/_short/multimodal-app-creation-ef194a004f7549d5.md)。

### 1.3 扩展能力
*   **百炼应用模板**：可通过控制台直接复制百炼应用广场中的模板（如英语口语练习、拍照搜题等），快速构建垂直场景 Agent [百炼应用推荐模板](../../raw/_short/agent-template-0a908b95e324ab84.md)。
*   **三方 Agent 接入**：基于 Google A2A 协议标准，允许开发者接入自研 Agent。需配置 `AgentCard` 声明技能，并通过 `capabilities.extensions` 字段启用 Protocol 或 Intent 扩展以获取设备上下文或实现意图路由 [三方Agent接入](../../raw/_short/multimodal-integration-a2a-9862d72fb0298480.md)。

## 2. 关键参数配置

在应用配置页面，开发者需重点关注以下模块的参数设置：

### 2.1 语音交互 (ASR & TTS)
*   **语音识别 (ASR)**：支持 Fun-ASR、千问3-ASR-Flash-Realtime、Paraformer 等模型。除千问3-ASR-Flash-Realtime 外，其他模型均支持定制热词（最多 50 个库，每库 500 词）[应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md)。
*   **语音合成 (TTS)**：支持 CosyVoice 系列、Qwen-Audio-TTS 及 Sambert 等。CosyVoice-v3-Plus 效果最佳，CosyVoice-v3-Flash 首包延时低于 200ms，适合实时交互 [音色列表](../../raw/_short/multimodal-timbre-list-e2334ea138f5640e.md)。
*   **打断方式**：支持任意语音打断（全双工）、点击打断（半双工）及长按对话（移动端专用）。开启语义判停可减少误打断，但可能增加延迟 [应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md)。

### 2.2 理解与生成 (LLM)
*   **文本模型**：可选择多模态专有模型（高速版/风格化版）或百炼通用模型（如 Qwen3.6/3.7 系列）。关闭文本模型开关时，仅输出意图识别结果 [应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md)。
*   **提示词 (Prompt)**：支持自定义人设和风格，上限 8000 字。支持插入变量 `${variable}` 和分段标题 `##` [应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md)。
*   **上下文轮数**：控制模型参考历史对话的范围，可设置为 1~30 轮 [应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md)。

### 2.3 指令系统
内置亮度、音量、设备控制、屏幕控制等系统指令，也支持自定义指令下发至终端执行。回复模式可选“根据执行情况回复”或“自动回复” [指令列表](../../raw/_short/instruction-list-b092b14e53d39ced.md)。

## 3. 使用方式与集成

### 3.1 开发与调试
1.  **创建应用**：在 Agent Studio for Hardware 控制台新建项目，选择对应类型。
2.  **配置能力**：组合模型、指令、Agent 及知识库。
3.  **体验测试**：佩戴耳机在安静环境下测试，控制台显示端到端首包延迟（ASR 结束到 TTS 首字输出）[应用体验与发布](../../raw/_short/multimodal-app-experience-and-publishing-c00810a5d3fe2b51.md)。
4.  **发布上线**：填写版本描述后发布，未发布的草稿不影响线上服务。

### 3.2 API/SDK 接入
*   **全球加速**：若需降低网络延迟，可将默认域名替换为 `multimodal-dialog-esa.aliyuncs.com`。Java/Python SDK 需修改 Base URL，Android/iOS SDK 需在初始化时传入加速地址 [全球加速服务使用说明](../../raw/_short/global-acceleration-service-feefc827a3784c11.md)。
*   **日志接入**：通过阿里云事件总线（EventBridge）订阅 `multimodal:Dialogue:ChatLogPush` 事件，可实现全量对话日志的持久化存储与分析 [对话日志接入](../../raw/_short/multimodal-chatlog-b3587e3ffa47b6c4.md)。

## 4. 限制与注意事项

> **注意**：
> *   **多语言限制**：当前仅支持单一语种对话（中英混说除外）。若需在同一设备上支持多种语言，必须为每种语言单独创建应用，并通过系统设置切换 App ID [多语言对话](../../raw/_short/multi-language-dialogue-eeb6b14d37c9422b.md)。
> *   **视觉版功能缺失**：创建“多模态应用-视觉版”时，请注意该版本暂不支持知识库检索功能 [应用创建](../../raw/_short/multimodal-app-creation-ef194a004f7549d5.md)。
> *   **删除风险**：在控制台删除应用后，对应的线上服务将立即不可用且无法恢复，请谨慎操作 [应用创建](../../raw/_short/multimodal-app-creation-ef194a004f7549d5.md)。
> *   **计费隔离**：多模态套件的计费不包含您在百炼上自主搭建业务应用产生的费用，后者需另行结算 [百炼应用推荐模板](../../raw/_short/agent-template-0a908b95e324ab84.md)。

## 来源文档

- [使用指南](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-guidelines.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-guidelines)
- [应用创建](../../raw/_short/multimodal-app-creation-ef194a004f7549d5.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-creation)
- [应用体验与发布](../../raw/_short/multimodal-app-experience-and-publishing-c00810a5d3fe2b51.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-experience-and-publishing)
- [百炼应用推荐模板](../../raw/_short/agent-template-0a908b95e324ab84.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-template)
- [指令列表](../../raw/_short/instruction-list-b092b14e53d39ced.md) · [官网](https://help.aliyun.com/zh/model-studio/instruction-list)
- [多语言对话](../../raw/_short/multi-language-dialogue-eeb6b14d37c9422b.md) · [官网](https://help.aliyun.com/zh/model-studio/multi-language-dialogue)
- [音色列表](../../raw/_short/multimodal-timbre-list-e2334ea138f5640e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-timbre-list)
- [三方Agent接入](../../raw/_short/multimodal-integration-a2a-9862d72fb0298480.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a)
- [对话日志接入](../../raw/_short/multimodal-chatlog-b3587e3ffa47b6c4.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-chatlog)
- [Protocol扩展](../../raw/_short/multimodal-integration-a2a-protocol-cc7032270d8398c9.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a-protocol)
- [Intent扩展](../../raw/_short/multimodal-integration-a2a-intent-c31b4ac77d266ee3.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a-intent)
- [全球加速服务使用说明](../../raw/_short/global-acceleration-service-feefc827a3784c11.md) · [官网](https://help.aliyun.com/zh/model-studio/global-acceleration-service)
- [应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-configuration)


