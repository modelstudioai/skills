# agent development multimodal products

多模态交互开发套件是百炼「官方应用」下面向硬件与端侧场景的实时交互产品，把 ASR、意图识别、大模型对话、TTS 组合成一条可配置的全流式链路，支持语音、视觉（视频/拍照）与文本输入。开发者可通过可视化控制台无代码配置模型、提示词、知识库、Agent、插件与设备指令，再用 SDK（Android / iOS / Linux / RTOS）或 API 接入设备。本页汇总能力范围、关键参数、接入方式与计费/限制要点，详细分册见 [官方应用-多模态交互开发套件](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products.md)。

## 适用场景与能力

面向 AI/AR 眼镜、智能耳机、桌面机器人、AI 玩具、儿童故事机/学习机、智能屏与音箱、手机 App 等设备形态。核心能力（见 [产品概述](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-overview.md)）：

- **实时对话**：端到端全流式，支持全双工与随时打断；低延迟语音/视频对话。
- **多模态理解**：文物讲解、地标识别、药品说明、食物热量建议、绘本朗读、拍照问答/拍照翻译等。
- **语音能力**：多音色 TTS、一句话声音复刻；语音翻译、双路同声传译。
- **端侧算法**：语音唤醒、端侧 VAD、AEC 回声消除、定向识音，降低时延与功耗。
- **扩展性**：按需替换百炼平台模型，自定义 Agent / 插件接入，兼容三方通信协议；预置内容服务、儿童场景、实用工具类 Agent 与设备控制指令。

### 可选模型规格

链路各环节均可选型，价格随规格倍率变化（详见 [产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md)）：

| 环节 | 1x 基准规格 | 高倍率规格（倍率） |
| --- | --- | --- |
| ASR | Qwen-Audio-3.1-ASR-Flash-Streaming、Paraformer 实时语音识别、多模态交互轻量版语音识别 | Fun-ASR 实时语音识别（含 2026-02-28）、Qwen-Audio-3.0-ASR-Flash-Streaming（3x） |
| TTS | CosyVoice-v3-Flash、CosyVoice-v2、Sambert 实时语音合成 | CosyVoice-v3.5-Flash / v3.5-Plus / v3-Plus、Qwen-Audio-3.0-TTS-Plus / 3.0-TTS-Flash / 3.1-TTS-Flash（3x） |
| 对话 LLM | 多模态交互专有模型（含高速版、风格化版）、Qwen3.7-Flash、Qwen3.8-Flash、Qwen-MT-Flash / Lite、Qwen-Flash-Character | Qwen3.7-Plus、Qwen-MT-Plus（2x）；DeepSeek-V4.1-Flash(-1017)、GLM-5.3-Prime、Kimi-K3.1-Pro（4x）；qwen3.6-max、Qwen4-Max（6x）；Qwen3.8-Max、Qwen3.7-Max（8x） |
| 知识库问答 | 跟随所选 LLM 规格 | 3.7 元/千次 × 对应 LLM 倍率 |

> **注意**：标准价格表中「多模态交互轻量版语音识别」为 0.05 元/千次，但模型倍率表把它列在 ASR 基准 0.75 元/千次的 1x 行内。两处口径不一致，实际结算请以控制台购买页/账单为准。

## 关键参数

| 参数 / 概念 | 说明 |
| --- | --- |
| `upstream` 模式 | `Push2Talk`：按住录音、松开停止；`Tap2Talk`：点击开始、再次点击结束；`Duplex`：全双工，边听边说 |
| `task_id` | 会话标识，**每开启新会话必须换新值**，否则可能影响配置与状态判断；SDK 调用时自动生成，无需关心 |
| `workspaceId` | 仅支持**主工作空间**，必须使用主空间 ID 接入 |
| 输入音频格式 | 建议 16 kHz、16 bit、单声道（mono）无压缩 WAV |
| 尾点静音 | Tap2Talk / Duplex 依赖**云端 VAD** 判停，用音频文件调用时文件末尾需保留 **800–1000 ms 静音**，否则不返回最终结果 |
| 提示词自定义变量 | 通过「自定义变量」把业务上下文拼接进提示词一起下发给模型 |
| 端侧算法开关 | 语音唤醒、端侧 VAD、AEC、定向识音，在应用配置中启用 |

以上参数与排查要点来自 [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md)。

## 使用方式

1. **无代码跑通 Demo**：在控制台创建多模态应用，选择场景模板，配置模型 / 提示词 / 知识库 / Agent / 插件 / 设备指令，在线实时调试。
2. **端侧集成**：按目标系统选择 SDK（Android、iOS、Linux、RTOS），SDK 负责摄像头/麦克风采集与链路对接，并自动管理 `task_id`。
3. **API 集成**：直接调用交互 API，自行管理会话标识与音频推流；开源示例见 [alibabacloud-bailian-speech-demo / multimodal_dialog](https://github.com/aliyun/alibabacloud-bailian-speech-demo/tree/master/samples/conversation/multimodal_dialog)。
4. **视觉类 Agent 的提示词**：「理解与生成」模块的提示词**不直接对 Agent 生效**，需在「视频通话」「拍照问答」Agent 内单独设置（支持一键导入理解与生成模块的提示词及变量配置）。

## 计费要点

四大计费项按每轮实际使用的组件分别计费，未使用不计费：ASR、意图识别、大模型对话、TTS。

| 计费项 | 标准价格（元/千次） |
| --- | --- |
| 轻量版 ASR / 标准 ASR | 0.05 / 0.75 |
| 轻量版 TTS / 标准 TTS | 0.09 / 1.70 |
| 意图识别（可选） | 0.80 |
| 闲聊（含内置插件、指令、基础版联网搜索等） | 2.20 |
| 知识库问答 | 3.70（仅大模型推理费） |
| 联网搜索高速版 / 高级版·均衡版 | 8.00 / 60.00 |
| 视频对话 / 拍照翻译 / 拍照问答-高级版 | 12.00 |
| 语音翻译 | 5.70（每次启动 Agent 计一次） |
| 新闻电台 / 儿童故事 | 0.02（每次启动计一次，播报按句另计 TTS） |
| 双路同声传译 | 24.00 元/句 |
| 图像生成（文生图轻量/均衡，图生图轻量/高级等） | 12 / 120 / 156 / 228 |
| 主动导览 | 1.20（主动图片分析也计一次交互） |
| 海外加速服务 | 0.50 |
| 录音纪要 | 按通义听悟结算 |

典型组合：标准语音闲聊 ≈ 5.45、轻量语音闲聊 ≈ 2.3、纯文本对话 ≈ 3.0、知识库检索 ≈ 6.25、实时视频对话 ≈ 14.55（元/千次）。

**计费模式**：
- 后付费（按量付费）：新用户可领一次 10 元免费额度，有效期 3 个月。
- 节省计划：承诺消费额换折扣，抵扣所有按量付费项，降幅 10%~50%（20~100 元档有效期 3 个月，100 元以上为 1 年，到期未用不返还）。
- 预付费设备订阅（License）：按台/年，体验版 2 元、基础版 5 元、标准版 10 元；**100 台起购**，统一资源池，可叠加购买、可绑定 Workspace 共享；License 需在 1 年内激活，使用期从激活日起算；**购买后不支持退款**。

> **注意**：[产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md) 将节省计划归为后付费的一种，而 FAQ 仅表述为「后付费与 License 模式」；同时 License 模式当前仅适用于 RTOS / Linux / Android / iOS SDK，纯 API 接入场景请按后付费规划。

## 限制与注意事项

- **工作空间**：仅支持主工作空间，子空间 workspaceId 不可用。
- **意图识别与功能联动**：不启用意图识别时（如轻量语音闲聊链路），**无法开启插件、指令、联网搜索与 Agent**。
- **知识库双重计费**：3.7 元/千次只是大模型推理费（检索片段注入 Prompt 带来的 Token 增量），知识库的规格费与模型调用费由百炼知识库单独结算。
- **高级模型倍率**：后付费下选用更贵的模型会按 2x~8x 折算计费次数，成本估算需乘倍率。
- **持续播报类 Agent**：新闻电台/儿童故事每播报一句触发一次 TTS 计费，长内容场景费用随句数线性增长。
- **长期记忆**：当前为限时免费功能，后续可能收费。
- **海外**：支持海外接入，但**不支持海外服务节点部署**；计费表中的「海外加速服务」为加速选项，低延迟方案需咨询商务。
- **TTS 读出多余内容**：模型会把 Markdown 等特殊格式念出来，需约束模型不输出 Markdown 或对文本做字符过滤。
- **识别无结果**：优先核对音频格式（16 kHz / 16 bit / mono WAV）与尾点静音长度。
- **Agent 计次口径**：语音翻译从启动到退出算一次；实时视频通话一问一答算一次。

## 来源文档

- [官方应用-多模态交互开发套件](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products)
- [产品概述](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products-overview)
- [产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/product-billing)
- [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products-faq)


