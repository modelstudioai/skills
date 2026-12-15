# agent development multimodal products

通义多模态交互开发套件旨在为 AI/AR 眼镜、智能机器人、学习机等设备提供“听懂、看懂、会思考”的能力，支持自然对话、实时多模态感知及全双工交互。该套件通过标准化 SDK/API 适配 Android、iOS、Linux 及 RTOS 等主流系统，结合端侧算法增强与云端大模型能力，实现低延迟、高拟人的智能化体验。

## 核心功能与支持场景

该套件主要覆盖可穿戴设备、情感陪伴、儿童教育、智能家居及手机应用五大场景。其核心优势在于端到端的全流式系统设计，支持用户随时打断的**全双工流畅对话**，以及基于通义系列大模型的实时视觉与语音理解能力（如文物讲解、地标识别、花束搭配等）。

在技术实现上，套件集成了丰富的端侧算法以提升交互效率并降低能耗：
*   **端侧增强**：内置 VAD（语音活动检测）、AEC（回声消除）、语音唤醒及定向识音算法 [产品概述](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-overview.md)。
*   **语音合成**：支持 CosyVoice-V2、Sambert 及通义千问-TTS 等多种音色，并提供仅需一句话即可复刻用户音色的声音克隆功能。
*   **交互模式**：支持 Push2Talk（按键通话）、Tap2Talk（点击通话）和 Duplex（全双工）三种上行音频模式，开发者可根据硬件特性选择 [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md)。

## 关键参数与配置说明

开发者在集成时需关注以下技术参数与配置逻辑：

1.  **音频格式要求**：语音识别输入建议转换为 16kHz、16 bit 采样位数、单声道（mono）无压缩的 WAV 文件。若使用 Tap2Talk 或 Duplex 模式调用云端 VAD，需确保音频文件末尾包含至少 800-1000ms 静音，否则无法触发最终结果返回 [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md)。
2.  **会话标识管理**：每次开启新会话时，必须生成新的 `task_id` 作为会话标识，以避免状态判断错误。若通过 SDK 方式调用，SDK 会自动处理此逻辑。
3.  **提示词定制**：支持通过“自定义变量”将特殊业务逻辑拼接进提示词传给大模型。需注意，“理解与生成”模块的通用提示词不直接对视频通话或拍照问答 Agent 生效，需在对应 Agent 中单独设置或一键导入 [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md)。
4.  **工作空间限制**：目前仅支持主工作空间接入，开发者需使用主空间的 `workspaceId`。

## 计费模式与成本估算

多模态交互开发套件支持后付费（按量付费/节省计划）和预付费（设备订阅/License）两种模式。计费链路包含语音识别（ASR）、意图识别、大模型对话、语音合成（TTS）四大项，未使用的组件不计费。

> **注意**：知识库问答涉及两项独立费用。3.7元/千次仅为大模型推理费（因片段注入 Prompt 增加 Token），知识库服务本身的运行、向量化及检索费用需单独参考百炼知识库计费文档，不包含在上述单价中 [产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md)。

常见场景的费用预估如下：
*   **标准语音闲聊**：约 5.45 元/千次（含标准 ASR、意图识别、标准 TTS 及闲聊模型）。
*   **轻量语音闲聊**：约 2.3 元/千次（使用轻量版 ASR/TTS，但不支持插件、指令及联网搜索）。
*   **实时视频对话/拍照问答**：约 14.55 元/千次（含视觉理解高级版费用）。

对于大规模部署，可选择设备订阅模式（License），起购门槛为 100 台，价格从 2 元/台/年（体验版）到 10 元/台/年（标准版）不等，资源池可在同一工作空间下的多个应用间共享 [产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md)。

## 限制与注意事项

*   **海外部署限制**：套件支持海外接入，但尚不支持海外服务节点部署。若需降低海外网络延迟，需咨询商务获取特定方案 [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md)。
*   **TTS 文本过滤**：TTS 模型目前会将 Markdown 等特殊格式字符念出。开发者需在输出前对文本进行特殊字符过滤，或约束模型不输出 Markdown 格式内容。
*   **Agent 计费特殊性**：
    *   **新闻电台/儿童故事**：启动后持续播报，每播放一句话即触发一次 TTS 计费，费用随句数线性增长。
    *   **语音翻译**：每次启动 Agent 计为一次，费用与翻译长度无关。
    *   **长期记忆**：当前为限时免费功能。

## 来源文档

- [产品概述](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products-overview)
- [产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/product-billing)
- [官方应用-多模态交互开发套件](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products)
- [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products-faq)


