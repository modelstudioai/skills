# agent development multimodal products

通义[多模态交互](../concepts/multimodal-interaction.md)开发套件旨在为 AI/AR 眼镜、智能机器人、学习机等硬件设备提供“听懂、看懂、会思考”的实时交互能力。该套件通过端到端全流式系统支持自然对话与多模态感知，覆盖从语音识别、意图理解到大模型推理及语音合成的完整链路，帮助开发者快速构建具备情感陪伴、视觉问答及场景化服务的智能应用。

## 核心功能与应用场景

该套件基于通义系列大模型，主要提供以下核心能力：

*   **实时多模态理解**：结合视觉、语音和文本理解能力，支持文物讲解、地标识别、花束搭配建议、药品介绍、食物热量分析及绘本朗读等场景。
*   **拟人化语音交互**：提供超低延迟响应和全双工对话能力（支持用户随时打断），内置多种高拟真音色并支持仅需一句话即可完成的音色复刻。
*   **端侧算法增强**：SDK 集成语音唤醒、VAD（语音活动检测）、AEC（回声消除）及定向识音算法，显著降低时延与能耗。
*   **灵活扩展生态**：支持自定义 Agent、插件接入及三方通信协议兼容，允许按需调用或替换阿里云百炼平台的大模型。

详细的产品优势及典型应用场景描述可参考 [产品概述](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-overview.md)。

## 计费模式与关键参数

[多模态交互](../concepts/multimodal-interaction.md)开发套件支持后付费（按量/节省计划）和预付费（设备订阅/License）两种主要计费模式。计费粒度以“轮次”或“启动次数”为主，具体取决于使用的组件。

### 1. 后付费（按量计费）
交互链路包含四大独立计费项：**语音识别 (ASR)**、**意图识别**、**大模型对话**、**语音合成 (TTS)**。未使用的组件不计费。

*   **基础价格示例**：
    *   轻量版 ASR/TTS：约 0.05 - 0.09 元/千次。
    *   标准版 ASR/TTS：约 0.75 - 1.70 元/千次。
    *   闲聊/基础对话：2.20 元/千次。
    *   知识库问答：3.70 元/千次（注：此费用仅含大模型推理增量，知识库服务本身的费用需单独结算）。
    *   高级视觉/翻译类 Agent：如视频对话/拍照问答为 12.00 元/千次，语音翻译为 5.70 元/次。

*   **模型倍率影响**：选择更高规格的模型（如 Qwen-Max 系列或特定高精度 ASR/TTS 模型）会导致单次交互的计费次数增加（例如 3x, 4x, 8x 等），实际单价相应上浮。

> **注意**：知识库问答涉及两项独立费用。3.7元/千次付给的是大模型（因 Prompt 注入导致 Token 增加），而知识库运行、向量化及检索的服务成本由知识库服务单独计费，不包含在上述 3.7 元中。

### 2. 预付费（设备订阅/License）
适用于 RTOS、Linux、Android 及 iOS SDK。按每台/每年订阅 AI 交互资源包，档位包括体验版（2元/台/年）、基础版（5元/台/年）和标准版（10元/台/年）。
*   **起购门槛**：100 台起购。
*   **有效期**：License 激活有效期为 1 年，使用时长从设备激活之日开始计算。
*   **退款政策**：购买后不支持退款。

完整的计费规则、特殊 Agent 统计方式及节省计划折扣详情，请参见 [产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md)。

## 开发与集成指南

### 接入方式
*   **SDK/API**：支持 Android、iOS、Linux、RTOS 等主流操作系统。通过标准化 SDK/API 对接摄像头/麦克风输入与大模型。
*   **可视化配置**：提供无代码配置界面，支持管理模型、提示词、知识库、Agent 及设备指令。
*   **开源 Demo**：官方提供 Github 示例代码供快速跑通 Demo。

### 关键配置与限制
*   **工作空间限制**：目前仅支持主工作空间，必须使用主空间的 `workspaceId` 进行接入。
*   **会话标识**：每次开启新会话时需生成新的 `task_id`。若使用 SDK 调用，SDK 会自动处理；若直接调用 API，需手动确保唯一性以避免状态混淆。
*   **音频格式要求**：语音识别输入建议转换为 16kHz、16 bit 采样位数、单声道（mono）无压缩的 WAV 文件。
*   **VAD 尾点检测**：在 Tap2Talk 或 Duplex 模式下，若使用音频文件测试，需确保音频末尾包含至少 800-1000ms 的静音，否则云端 VAD 无法判定结束，导致无最终结果返回。
*   **海外部署**：支持海外接入，但暂不支持海外服务节点部署。海外低延迟方案需咨询商务。

更多常见问题排查（如 TTS 播报异常、语种支持列表、端侧算法细节）可查阅 [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md)。

## 来源文档

- [官方应用-多模态交互开发套件](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products)
- [产品概述](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products-overview)
- [产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/product-billing)
- [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products-faq)


