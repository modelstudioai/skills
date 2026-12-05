# agent development multimodal products

通义多模态交互开发套件是百炼平台面向硬件与移动端场景的官方应用，为 AI/AR 眼镜、学习机、机器人、智能音箱等设备提供语音识别、视觉理解、大模型对话与语音合成的端到端实时链路。开发者可通过可视化配置无代码跑通 Demo，再用 SDK/API 集成到 Android、iOS、Linux、RTOS 等系统。本文汇总其能力构成、关键参数、接入方式与计费/使用限制。

## 能力构成与支持的模型

完整文档入口见 [官方应用-多模态交互开发套件](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products.md)，包含产品概述、计费、使用指南、SDK 集成、API 参考、最佳实践与 FAQ。

交互链路由四个可独立开关的组件组成：**ASR（语音识别）→ 意图识别 → 大模型对话 → TTS（语音合成）**。未启用的组件不参与处理，也不计费。

| 环节 | 可选规格 / 模型 |
| --- | --- |
| 语音识别 | 多模态交互轻量版、标准版；高级模型 Fun-ASR、qwen3-asr-flash、Qwen-Audio-3.0-ASR-Flash-Streaming |
| 语音合成 | 轻量版、标准版；CosyVoice-V2、Sambert、通义千问-TTS；高级模型 cosyvoice-v3.5-plus/flash、cosyvoice-v3-plus、qwen3-tts 系列、qwen-audio-3.0-tts |
| 意图识别 | 对用户意图分类并分发到下游模块（插件、指令、联网搜索、Agent 依赖此环节） |
| 大模型对话 | 闲聊（含内置插件/指令/基础版联网搜索）、知识库问答、各类 Agent；支持按需替换百炼平台模型 |

预置 Agent 覆盖：拍照问答（均衡版/高级版）、视频对话、拍照翻译、语音翻译、双路同声传译、新闻电台/儿童故事、主动导览、录音纪要（按通义听悟结算）、图像生成（文生图/图生图的轻量、均衡、高级版）、联网搜索高速版/高级版/均衡版、海外加速服务。长期记忆当前为限时免费功能。

端侧 SDK 内置**语音唤醒、端侧 VAD、AEC 回声消除、定向识音**算法，用于降低时延与功耗。音色列表与端侧算法细节参见 [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md)。

> **注意**：FAQ 中音色说明仍以 CosyVoice-V2 / Sambert / 通义千问-TTS 为准，而计费文档已列出 cosyvoice-v3.5、qwen3-tts 等更新型号。选型时以控制台实际可选模型列表为准。

## 关键参数

### upstream 交互模式

| 模式 | 行为 | 尾点检测 |
| --- | --- | --- |
| Push2Talk | 按住开始录音，松开停止 | 由按键控制 |
| Tap2Talk | 点击开始，再次点击结束 | 云端 VAD |
| Duplex | 全双工，边听边说，可随时打断 | 云端 VAD |

Tap2Talk / Duplex 使用音频文件调用时，**文件末尾需保留至少 800–1000 ms 静音**，否则云端 VAD 无法判定结束，不会返回最终结果。

### 其他约束参数

- **task_id**：会话标识，每次开启新会话必须使用新的 task_id；SDK 调用时自动生成，无需手动管理。
- **音频格式**：推荐 16 kHz、16 bit、单声道（mono）无压缩 WAV。识别无结果时优先排查采样率与声道数。
- **workspaceId**：目前仅支持**主工作空间**，子工作空间 ID 不可用于接入。
- **图片分辨率**：拍照问答-均衡版仅在直连模式下有效，图片不得超过 640×480；更大分辨率需使用高级版。
- **提示词注入**：通过配置中的「自定义变量」把业务上下文拼接进 Prompt。

## 使用方式

1. **可视化配置**：在控制台选择场景模板，配置模型、提示词、知识库、Agent、插件与设备控制指令，实时测试调试。详见 [产品概述](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-overview.md) 的快速使用章节。
2. **Demo 验证**：开源示例见 [alibabacloud-bailian-speech-demo / multimodal_dialog](https://github.com/aliyun/alibabacloud-bailian-speech-demo/tree/master/samples/conversation/multimodal_dialog)。
3. **SDK / API 集成**：标准化 SDK 支持 Android、iOS、Linux、RTOS，直接对接摄像头与麦克风输入；也可用 API 自建链路。
4. **能力扩展**：支持自定义 Agent / 插件接入，兼容三方通信协议；调用百炼平台的 Agent 或插件时，费用由百炼平台直接结算，套件不额外收费。

> **注意**：「理解与生成」模块的提示词**不会**直接对视觉类 Agent 生效。需在「视频通话」「拍照问答」Agent 内单独设置提示词（支持一键导入理解与生成模块的提示词及变量配置）。

## 计费要点

三种模式：**后付费（按量付费）**、**节省计划**、**预付费（设备订阅 / License）**。新用户可领取一次 10 元免费试用额度，用于后付费，有效期 3 个月。

### 按量付费基准价（元/千次）

| 项目 | 价格 |
| --- | --- |
| 轻量版 ASR / 标准 ASR | 0.05 / 0.75 |
| 轻量版 TTS / 标准 TTS | 0.09 / 1.70 |
| 意图识别 | 0.80 |
| 闲聊（含插件、指令、基础联网搜索） | 2.20 |
| 知识库问答 | 3.70 |
| 联网搜索高速版 / 高级版·均衡版 | 8.00 / 60.00 |
| 拍照问答-均衡版 | 0.18 |
| 视频对话 / 拍照翻译 / 拍照问答-高级版 | 12.00 |
| 语音翻译 | 5.70（每次启动计一次） |
| 新闻电台 / 儿童故事 | 0.02（每次启动计一次） |
| 双路同声传译 | 24.00 元/**句** |
| 图像生成（文生图轻量 → 图生图高级） | 12 / 120 / 156 / 228 |
| 主动导览 | 1.20（主动图片分析也计一次） |
| 海外加速服务 | 0.50 |

**高级模型倍率**：选用更贵的模型会按倍数放大计费次数，而非改变单价。例如标准 ASR 选 Fun-ASR/qwen3-asr-flash 为 3×（实付 2.25）；标准 TTS 选 cosyvoice-v3.5 系列为 3×（实付 5.1）；闲聊选 qwen-max 等为 2×、deepseek（除 v4-pro）/glm-5/kimi/MiniMax 等为 4×、qwen3.6-max 为 6×、qwen3.8-Max/deepseek-v4-pro 等为 8×、qwen-deep-research 为 32×（实付 70.4）。知识库问答倍率跟随所选 LLM。

典型场景预估：标准语音闲聊 5.45、轻量语音闲聊 2.30、纯文本对话 3.00、知识库检索 6.25、实时视频对话 14.55（元/千次）。完整表格与购买链接见 [产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md)。

### 设备订阅与节省计划

- 档位：体验版 2 元、基础版 5 元、标准版 10 元（元/台/年），**100 台起购**，适用于 RTOS / Linux / Android / iOS SDK。
- 资源池统一覆盖全链路能力，实际可用次数取决于功能使用分布；支持叠加购买、绑定 Workspace 共享。**购买后不支持退款**。
- License 需在下单后 1 年内激活，使用时长从**激活日**起算一年。
- 节省计划按承诺消费金额享 0.95~0.50 折扣，可抵扣所有按量付费项；20–100 元区间有效期 3 个月，100 元及以上为 1 年，到期未用不返还。

> **注意**：知识库问答存在两笔独立费用——3.7 元/千次是套件收取的大模型推理费（知识片段拼入 Prompt 带来的 Token 增量），知识库的规格费与模型调用费由百炼知识库服务另行结算，不包含在该价格内。

## 限制与排查清单

- **部署地域**：可在海外接入使用，但**不支持海外服务节点部署**；降低跨境网络延迟的方案需咨询商务，或启用海外加速服务（0.5 元/千次）。
- **轻量链路的能力缺失**：不启用意图识别时，无法开启插件、指令、联网搜索和 Agent。
- **TTS 念出多余内容**：模型会朗读 Markdown 等特殊格式字符，需在提示词中约束输出纯文本或对输出做字符过滤。
- **持续播报类 Agent 计费**：新闻电台/儿童故事启动费仅 0.02 元/千次，但每播报一句都会触发一次 TTS 计费，成本主要由句数决定。
- **语音翻译计费口径**：从启动到退出算一次调用，与翻译长度无关；实时视频通话则是一问一答算一次。
- **音频无识别结果**：先核对格式（16 kHz / 16 bit / mono WAV），再检查 Tap2Talk/Duplex 下的尾部静音长度。

## 来源文档

- [官方应用-多模态交互开发套件](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products)
- [产品概述](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products-overview)
- [产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/product-billing)
- [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products-faq)


