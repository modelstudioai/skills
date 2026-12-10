# agent development multimodal products

多模态交互开发套件（通义多模态交互）是百炼官方应用中面向 AI/AR 眼镜、学习机、机器人、智能音箱等设备的实时交互链路，把 ASR、意图识别、大模型对话、TTS 组合成一条可配置的全流式会话管线。开发者可通过控制台无代码配置模型、提示词、知识库、Agent 与设备指令，再用 Android / iOS / Linux / RTOS SDK 或 API 接入端侧。本文汇总其支持的模型与能力、关键接入参数、计费口径与已知限制，细节以 [官方应用-多模态交互开发套件](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products.md) 下的各子文档为准。

## 交互链路与支持的能力

一轮交互由四个可选计费组件串联，未使用的组件不计费：

| 环节 | 作用 | 说明 |
| --- | --- | --- |
| 语音识别（ASR） | 音频转文本 | 轻量版 / 标准版两档规格 |
| 意图识别 | 意图分类并分发到下游模块 | 关闭后不支持插件、指令、联网搜索、Agent |
| 大模型对话 | 闲聊 / 知识库问答 / 各类 Agent | 每轮**选其一** |
| 语音合成（TTS） | 文本转音频 | 轻量版 / 标准版两档规格 |

端侧 SDK 内置语音唤醒、端侧 VAD、AEC 回声消除、定向识音算法，用于降低时延与功耗；链路支持全双工打断、声音复刻（一句话复刻音色）。能力清单与场景说明见 [产品概述](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-overview.md)。

### 可选模型与计费倍率

后付费下，基准规格为 1x，选择更贵的模型会按倍率放大计费次数（详见 [产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md)）：

| 组件 | 模型 | 倍率 |
| --- | --- | --- |
| ASR（基准 0.75 元/千次） | Qwen-Audio-3.1-ASR-Flash-Streaming、Paraformer 实时语音识别、多模态交互轻量版语音识别 | 1x |
| ASR | Fun-ASR 实时语音识别（含 2026-02-28 版）、Qwen-Audio-3.0-ASR-Flash-Streaming | 3x |
| TTS（基准 1.7 元/千次） | CosyVoice-v3-Flash、CosyVoice-v2、Sambert 实时语音合成 | 1x |
| TTS | CosyVoice-v3.5-Flash / v3.5-Plus / v3-Plus、Qwen-Audio-3.0-TTS-Plus / Flash、Qwen-Audio-3.1-TTS-Flash | 3x |
| LLM（基准 2.2 元/千次） | 多模态交互专有模型（含高速版、风格化版）、Qwen3.7-Flash、Qwen3.8-Flash、Qwen-MT-Flash / Lite、Qwen-Flash-Character | 1x |
| LLM | Qwen3.7-Plus、Qwen-MT-Plus | 2x |
| LLM | DeepSeek-V4.1-Flash（含 1017）、GLM-5.3-Prime、Kimi-K3.1-Pro | 4x |
| LLM | qwen3.6-max、Qwen4-Max | 6x |
| LLM | Qwen3.8-Max、Qwen3.7-Max | 8x |

知识库问答跟随所选 LLM 的倍率，即 `3.7 × LLM 倍率` 元/千次。

> **注意**：标准价格表中「多模态交互轻量版语音识别」为 0.05 元/千次，但倍率表把同一模型列在 0.75 元基准的 1x 行（换算 0.75）。两处口径不一致，估算轻量链路成本时以标准价格表与场景示例（0.05）为准，实际账单请以控制台用量为准。

### 预置 Agent 与扩展能力

大模型对话环节每轮只能命中一项，主要单价（元/千次，除注明外）：

- 闲聊 2.20（含内置插件、指令、基础版联网搜索、音乐电台、多模态备忘录、地图出行）
- 知识库问答 3.70（仅大模型推理费，知识库规格费与模型调用费另计）
- 联网搜索：高速版 8.00；高级版/均衡版 60.00
- 视觉类：视频对话 / 拍照翻译 / 拍照问答-高级版 12.00；主动导览 1.20（每次主动图片分析也算一次交互）
- 语音翻译 5.70（**每次启动 Agent 计一次**，与翻译长度无关）；双路同声传译 24.00（按句）
- 新闻电台 / 儿童故事 0.02（每次启动计一次，但播报的每句话各计一次 TTS）
- 图像生成：文生图轻量版 12 / 均衡版 120 / 高级版及图生图高级、均衡版 228 / 图生图轻量版 156
- 录音纪要：按通义听悟结算；海外加速服务 0.50；长期记忆限时免费

支持自定义 Agent / 插件接入、兼容三方通信协议，也可替换为百炼平台上的其他大模型；调用百炼 Agent 或插件的费用由百炼直接结算，套件侧不额外收费。

> **注意**：双路同声传译在「标准价格（元/千次）」列中标注为「24.00（元/句）」，单位与列头不一致，按句计费的具体口径建议以购买页/账单确认。

## 关键参数与配置

| 参数 / 配置项 | 取值与说明 |
| --- | --- |
| `upstream` 模式 | `push2talk`（按住录音、松开停止）、`tap2talk`（点击开始、再点结束）、`duplex`（全双工，可边听边说、随时打断） |
| `task_id` | 会话标识，**每次开启新会话必须重新生成**；使用 SDK 时由 SDK 自动生成，无需手动维护 |
| `workspaceId` | 目前**仅支持主工作空间**，必须使用主空间 ID 接入 |
| 输入音频格式 | 建议 16 kHz、16 bit、单声道（mono）、无压缩 WAV |
| 音频尾部静音 | `tap2talk` / `duplex` 依赖云端 VAD 判停，用音频文件调用时末尾需保留 **800–1000 ms 静音**，否则不会返回最终结果 |
| 提示词自定义变量 | 通过「自定义变量」把业务上下文拼接进提示词下发给大模型 |
| 端侧算法 | 语音唤醒、端侧 VAD、AEC 回声消除、定向识音，可在应用配置中开启 |

上述参数与排查细节见 [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md)。

## 使用方式

1. **控制台建应用**：在百炼「官方应用 → 多模态交互开发套件」中可视化配置模型、提示词、知识库、Agent、插件与设备指令，使用硬件场景模板实时调试，无需写代码即可跑通 Demo。
2. **端侧集成**：按目标系统选择 Android / iOS / Linux / RTOS SDK，SDK 负责摄像头/麦克风采集、端侧算法与会话管理；也可直连 API 自行实现链路。
3. **参考实现**：开源示例见 GitHub `alibabacloud-bailian-speech-demo` 仓库的 `samples/conversation/multimodal_dialog`。
4. **开通计费**：后付费需保证账户余额充足；新用户可领取一次 10 元免费试用额度（有效期 3 个月，仅用于后付费）。

> **注意**：免费试用额度在计费文档中表述为「新用户」，FAQ 中表述为「每个账号」，两者判定口径可能不同，以购买页实际可领取状态为准。

## 计费模式选择

| 模式 | 适用场景 | 要点 |
| --- | --- | --- |
| 后付费（按量） | 用量不确定、快速验证 | 按交互轮次 × 组件单价 × 模型倍率 |
| 节省计划 | 稳定按量消费 | 承诺金额换 0.95~0.50 折扣，抵扣**所有**后付费项；20~100 元档有效期 3 个月，100 元以上 1 年，到期未用不返还 |
| 预付费（设备订阅 / License） | 出货型硬件 | 体验版 2 / 基础版 5 / 标准版 10 元每台每年，**100 台起购**，统一资源池，可叠加购买、可绑定 Workspace 共享 |

License 关键规则：激活有效期为购买后 1 年内，使用时长自**设备激活日**起算（如 2026-07-01 下单、2026-10-01 激活，则到期 2027-10-01）；**购买后不支持退款**。当前 License 模式适用于 RTOS / Linux / Android / iOS SDK。

典型链路成本参考（元/千次）：标准语音闲聊 5.45、轻量语音闲聊 2.3、纯文本对话 3.0、知识库检索 6.25、语音翻译 8.25、实时视频对话/拍照问答 14.55。

## 限制与注意事项

- **工作空间**：仅支持主工作空间，子空间 workspaceId 无法接入。
- **意图识别依赖**：关闭意图识别的轻量链路不支持插件、指令、联网搜索与 Agent。
- **提示词不跨模块生效**：「理解与生成」模块的提示词**不直接对 Agent 生效**，需在「视频通话」「拍照问答」等 Agent 内单独设置（支持一键导入理解与生成模块的提示词及变量）。
- **TTS 会朗读 Markdown**：需在提示词中约束模型不输出 Markdown，或对输出文本做特殊字符过滤。
- **海外部署**：支持海外接入，但**不支持海外服务节点部署**；降延迟方案需咨询商务，或评估计费项中的「海外加速服务」。
- **知识库双重计费**：3.7 元/千次只是大模型推理费（检索片段注入 Prompt 带来的 Token 增量），知识库规格费与模型调用费由知识库服务单独结算。
- **持续播报类 Agent**：新闻电台/儿童故事启动费极低，但 TTS 按播报句数累计，长时播放成本主要由 TTS 决定。
- **识别不出结果**：优先核对音频是否为 16 kHz/16 bit/单声道 WAV，以及 `tap2talk`/`duplex` 下是否补足尾部静音。

## 来源文档

- [官方应用-多模态交互开发套件](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products)
- [产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/product-billing)
- [产品概述](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products-overview)
- [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products-faq)


