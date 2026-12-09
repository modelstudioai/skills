# agent development multimodal products

通义多模态交互开发套件是百炼平台面向 AI/AR 眼镜、学习机、智能机器人等硬件设备的官方应用，提供语音识别、意图识别、大模型对话、语音合成的全链路实时交互能力，并支持视觉理解与图像生成。开发者可通过可视化配置无代码跑通 Demo，再通过 SDK/API 集成到端侧设备。本文汇总其支持的模型与功能、关键参数、接入方式及计费与限制要点，详细目录见 [官方应用-多模态交互开发套件](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products.md)。

## 核心能力与支持模型

交互链路由四个可独立开关的组件构成：**ASR（语音识别）→ 意图识别 → 大模型对话 → TTS（语音合成）**，未使用的组件不参与链路也不计费。

### 语音识别（ASR）

| 规格 | 可选模型 |
| --- | --- |
| 轻量版 | 多模态交互轻量版语音识别 |
| 标准 | Qwen-Audio-3.1-ASR-Flash-Streaming、Paraformer 实时语音识别 |
| 高倍率（3x） | Fun-ASR 实时语音识别、Fun-ASR 实时语音识别-2026-02-28、Qwen-Audio-3.0-ASR-Flash-Streaming |

### 语音合成（TTS）

| 规格 | 可选模型 |
| --- | --- |
| 轻量版 | 多模态交互轻量版语音合成 |
| 标准 | CosyVoice-v3-Flash、CosyVoice-v2、Sambert-实时语音合成 |
| 高倍率（3x） | CosyVoice-v3.5-Flash / v3.5-Plus / v3-Plus、Qwen-Audio-3.0-TTS-Plus / Flash、Qwen-Audio-3.1-TTS-Flash |

音色列表按模型分别查阅：CosyVoice-V2 与 Sambert 见「实时语音合成-CosyVoice/Sambert」文档中的对应音色列表；通义千问-TTS 音色见实时语音合成用户指南。支持一句话声音复刻。

### 大模型对话

闲聊场景可选模型及计费倍率（基准为闲聊 2.2 元/千次）：

- **1x**：多模态交互专有模型（含高速版、风格化版）、Qwen3.7-Flash、Qwen3.8-Flash、Qwen-MT-Flash / Lite、Qwen-Flash-Character
- **2x**：Qwen3.7-Plus、Qwen-MT-Plus
- **4x**：DeepSeek-V4.1-Flash（含 1017）、GLM-5.3-Prime、Kimi-K3.1-Pro
- **6x**：qwen3.6-max、Qwen4-Max
- **8x**：Qwen3.8-Max、Qwen3.7-Max

知识库问答跟随所选 LLM 的倍率换算（3.7 × LLM 倍率）。模型支持按需调用与自定义替换，也可接入自定义 Agent/插件。

### 预置 Agent 与扩展功能

闲聊内置插件、设备指令、基础版联网搜索、音乐电台、多模态备忘录、地图出行；独立 Agent 包括语音翻译、新闻电台/儿童故事、视频对话、拍照翻译、拍照问答、双路同声传译、主动导览、录音纪要（按通义听悟结算）、图像生成（文生图/图生图，分轻量/均衡/高级版）、联网搜索高速版与高级/均衡版。长期记忆当前为限时免费功能。

### 端侧算法

SDK 内置语音唤醒、端侧 VAD、AEC 回声消除、定向识音，用于降低时延与能耗。详见 [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md)。

## 关键参数与配置

### upstream 交互模式

| 模式 | 行为 |
| --- | --- |
| Push2Talk | 按住按钮开始录音，松开停止 |
| Tap2Talk | 点击一次开始录音，再次点击结束 |
| Duplex | 全双工，边听边说，支持随时打断 |

Tap2Talk/Duplex 依赖**云端 VAD** 检测尾点：用音频文件调试时，文件末尾必须保留 **800–1000ms 静音**，否则不会返回最终识别结果。

### 其他关键项

- **task_id**：会话标识，每次开启新会话必须使用新的 task_id；SDK 调用时自动生成，无需手动管理。
- **音频格式**：推荐 16kHz、16bit、单声道（mono）无压缩 WAV。识别不到结果时优先排查采样率与声道数。
- **workspaceId**：目前仅支持**主工作空间**，需使用主空间的 workspaceId 接入。
- **提示词自定义变量**：通过「自定义变量」把业务逻辑拼接进 Prompt 一起下发给大模型。
- **意图识别开关**：关闭意图识别后，无法启用插件、指令、联网搜索和 Agent。

## 使用方式

1. **可视化配置**：在控制台无代码配置模型、提示词、知识库、Agent、插件、设备指令，使用硬件场景模板快速跑通 Demo 并实时调试。
2. **SDK 集成**：支持 Android、iOS、Linux、RTOS，端侧直连摄像头/麦克风输入。
3. **API 接入**：标准化 API 对接全部能力，兼容三方通信协议。
4. **开源示例**：[alibabacloud-bailian-speech-demo / multimodal_dialog](https://github.com/aliyun/alibabacloud-bailian-speech-demo/tree/master/samples/conversation/multimodal_dialog)。

产品定位与场景说明参见 [产品概述](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-overview.md)。

## 计费要点

支持**后付费（按量付费 + 节省计划）**与**预付费（设备订阅/License）**。新用户可领取一次 10 元免费试用额度（后付费模式，有效期 3 个月）。

### 按量付费基准价（元/千次）

| 环节 | 价格 |
| --- | --- |
| 轻量版 ASR / 标准 ASR | 0.05 / 0.75 |
| 轻量版 TTS / 标准 TTS | 0.09 / 1.70 |
| 意图识别 | 0.80 |
| 闲聊（含插件、指令、基础联网搜索等） | 2.20 |
| 知识库问答 | 3.70 |
| 联网搜索高速版 / 高级·均衡版 | 8.00 / 60.00 |
| 视频对话·拍照翻译·拍照问答（高级版） | 12.00 |
| 语音翻译 | 5.70（每次启动计一次） |
| 新闻电台 / 儿童故事 | 0.02（每次启动计一次） |
| 双路同声传译 | 24.00 元/**句** |
| 图像生成（文生图轻量 → 图生图高级） | 12 / 120 / 156 / 228 |
| 主动导览 | 1.20（主动图片分析也计一次） |
| 海外加速服务 | 0.50 |

典型组合：标准语音闲聊 ≈ 5.45、轻量语音闲聊 ≈ 2.30、纯文本对话 ≈ 3.00、知识库检索 ≈ 6.25、实时视频对话 ≈ 14.55（元/千次）。

> **注意**：知识库问答的 3.7 元/千次仅为**大模型推理费**（知识片段注入 Prompt 带来的 Token 增量），知识库的规格费用与模型调用费用由百炼知识库服务单独结算，不包含在该价格内。同理，调用百炼 Agent/插件的费用由百炼平台直接结算。

### 特殊计数规则

- **新闻电台/儿童故事**：启动计一次，但播报过程中**每句都会触发一次 TTS 计费**，长内容场景成本主要来自 TTS。
- **语音翻译**：从启动到退出算一次调用，与翻译长度无关。
- **实时视频通话**：一问一答算一次调用。
- 选用高倍率模型时，单次交互的计费次数会大于 1（见上文倍率表）。

### 设备订阅（License）

| 档位 | 价格（元/台/年） |
| --- | --- |
| 体验版 | 2 |
| 基础版 | 5 |
| 标准版 | 10 |

100 台起购；购买后获得统一资源池，实际可用交互次数取决于功能使用分布（购买页提供用量计算器）；支持叠加购买、额度合并，可绑定 Workspace 供多应用共享。License 需在**购买后 1 年内激活**，使用时长自激活日起算 1 年。**购买后不支持退款**。

### 节省计划

承诺消费金额换取折扣，抵扣所有按量付费项：20–100 元区间 0.95 折（有效期 3 个月），100 元及以上有效期 1 年，折扣随金额递减至 0.50（40 万–50 万元区间）。一次性预付，到期未用不返还。完整价格与购买入口见 [产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md)。

## 限制与注意事项

- **工作空间**：仅支持主工作空间，子工作空间 workspaceId 无法接入。
- **海外部署**：可在海外接入使用，但**不支持海外服务节点部署**；需要降低跨境网络延迟时，可评估「海外加速服务」计费项或联系商务。
- **视觉类 Agent 提示词**：「理解与生成」模块的提示词**不直接对 Agent 生效**，需在「视频通话」「拍照问答」Agent 内单独设置（支持一键导入理解与生成模块的提示词及变量）。
- **TTS 读出多余内容**：TTS 会朗读 Markdown 等特殊格式字符，需在提示词中约束模型不输出 Markdown，或对输出文本做字符过滤。
- **无意图识别的能力裁剪**：轻量链路（不含意图识别）不支持插件、指令、联网搜索与 Agent。
- **音频尾点**：非 Push2Talk 模式下务必补足末尾静音，否则会话无法正常结束。

> **注意**：计费文档中列出的部分模型版本号（如 Fun-ASR 实时语音识别-2026-02-28、Qwen3.8-Max、DeepSeek-V4.1-Flash 等）与设备订阅示例日期带有未来时间标记，实际可选模型清单以控制台配置页与最新官方计费页为准；本页价格与倍率仅作预估参考。

## 来源文档

- [官方应用-多模态交互开发套件](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products)
- [产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/product-billing)
- [产品概述](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products-overview)
- [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products-faq)


