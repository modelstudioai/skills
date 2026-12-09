# agent development multimodal products

多模态交互开发套件是百炼平台面向硬件与终端应用的实时交互产品，将语音识别、意图识别、大模型对话、语音合成串成一条可配置的端到端链路，并支持视觉理解与设备指令下发。开发者可通过可视化配置 + SDK/API 接入的方式，在眼镜、机器人、学习机、音箱、手机 App 等设备上实现全双工语音与视频交互。本文汇总其能力构成、关键参数、接入方式与计费/使用限制。

## 能力构成与支持的模型

完整文档入口见 [官方应用-多模态交互开发套件](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products.md)，包含产品概述、计费、使用指南、SDK 集成、API 参考、最佳实践与 FAQ。

### 交互链路四大组件

| 组件 | 可选规格 | 说明 |
| --- | --- | --- |
| 语音识别（ASR） | 轻量版 / 标准版 | 未使用不计费；标准档可替换为 Qwen-Audio ASR、Paraformer、Fun-ASR 等模型 |
| 意图识别 | 可选 | 对用户意图分类并分发到下游模块；关闭后不支持插件、指令、联网搜索、Agent |
| 大模型对话 | 闲聊 / 知识库问答 / 各类 Agent | 每轮选其一 |
| 语音合成（TTS） | 轻量版 / 标准版 | 支持 CosyVoice、Sambert、通义千问-TTS 系列音色，支持一句话声音复刻 |

### 内置 Agent 与扩展能力

- 视觉类：视频对话、拍照问答、拍照翻译、主动导览
- 内容类：新闻电台、儿童故事、音乐电台、绘本朗读
- 工具类：语音翻译、双路同声传译、录音纪要（按通义听悟结算）、多模态备忘录、地图出行
- 生成类：文生图 / 图生图（轻量、均衡、高级多档）
- 联网搜索：基础版（含在闲聊内）、高速版、高级版/均衡版
- 支持自定义 Agent / 插件接入，兼容三方通信协议；长期记忆当前限时免费

模型可按需替换为百炼平台上的其他大模型（如 Qwen 系列 Flash/Plus/Max、DeepSeek、GLM、Kimi 等），不同模型的计费倍率不同，详见下文。场景与产品定位说明参见 [产品概述](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-overview.md)。

## 关键参数与配置项

### upstream 交互模式

| 模式 | 行为 | 尾点检测 |
| --- | --- | --- |
| Push2Talk | 按住录音、松开停止 | 由按键控制 |
| Tap2Talk | 点击开始、再次点击结束 | 云端 VAD |
| Duplex | 全双工，可随时打断 | 云端 VAD |

> **注意**：Tap2Talk / Duplex 依赖云端 VAD 判定语音结束。用音频文件调试时，文件末尾必须保留 **800–1000ms 静音**，否则不会返回最终识别结果。

### 音频格式

输入建议为 **16kHz、16bit、单声道（mono）无压缩 WAV**。自有音频识别不出结果时，优先排查采样率与声道数。

### 会话标识 task_id

每次开启新会话必须使用新的 `task_id`，它会影响配置与状态判断；使用 SDK 调用时由 SDK 自动生成，无需手动管理。

### 提示词与变量

- 通过「自定义变量」把业务逻辑拼接进提示词一起传给大模型。
- 「理解与生成」模块的提示词**不直接对 Agent 生效**，需在「视频通话」「拍照问答」等 Agent 内单独设置，可一键导入主模块的提示词与变量配置。

### 端侧算法

SDK 内置语音唤醒、端侧 VAD、AEC 回声消除、定向识音，用于降低时延与功耗。

## 使用方式

1. **可视化配置**：在控制台无代码配置模型、提示词、知识库、Agent、插件、设备控制指令，使用场景模板快速跑通 Demo 并实时调试。
2. **SDK 集成**：支持 Android、iOS、Linux、RTOS，端侧直连摄像头/麦克风。
3. **API 调用**：标准化接口对接全部能力，适合自建链路或非标硬件。
4. **开源示例**：[alibabacloud-bailian-speech-demo / multimodal_dialog](https://github.com/aliyun/alibabacloud-bailian-speech-demo/tree/master/samples/conversation/multimodal_dialog)。

> **注意**：目前仅支持**主工作空间**，接入时必须使用主空间的 `workspaceId`，子工作空间不可用。

## 计费要点

三种模式：后付费（按量）、节省计划、预付费设备订阅（License）。新用户可领取一次 10 元免费试用额度，有效期 3 个月，仅用于后付费。

### 按量计费基准价（元/千次）

| 项目 | 价格 |
| --- | --- |
| 轻量版 ASR / 标准 ASR | 0.05 / 0.75 |
| 轻量版 TTS / 标准 TTS | 0.09 / 1.70 |
| 意图识别 | 0.80 |
| 闲聊（含内置插件、指令、基础联网搜索等） | 2.20 |
| 知识库问答 | 3.70 |
| 联网搜索高速版 / 高级版·均衡版 | 8.00 / 60.00 |
| 视频对话·拍照翻译·拍照问答（高级版） | 12.00 |
| 语音翻译 | 5.70（每次启动计一次） |
| 新闻电台 / 儿童故事 | 0.02（每次启动计一次） |
| 双路同声传译 | 24.00 元/**句** |
| 图像生成（文生图轻量 → 图生图高级） | 12 ~ 228 |
| 主动导览 | 1.20（主动图片分析也计一次） |
| 海外加速服务 | 0.50 |

典型组合：标准语音闲聊约 5.45、轻量语音闲聊约 2.3、纯文本对话约 3.0、实时视频对话约 14.55（元/千次）。

### 模型倍率

选用更贵的模型会提高**计费次数**而非单价：ASR/TTS 部分高级模型为 3x；对话侧 Qwen Plus 系为 2x，DeepSeek/GLM/Kimi 等为 4x，qwen3.6-max/Qwen4-Max 为 6x，Qwen3.8-Max/Qwen3.7-Max 为 8x。知识库问答倍率跟随所选 LLM。

> **注意**：知识库问答存在**两笔独立费用**——3.7 元/千次是多模态套件收取的大模型推理费（检索片段注入 Prompt 带来的 Token 增量），知识库的规格费与模型调用费由百炼知识库单独结算，不包含在该价格内。

### 设备订阅（License）

体验版 2 元、基础版 5 元、标准版 10 元（元/台/年），**100 台起购**，购买后形成统一资源池，可叠加购买、可绑定 Workspace 供多应用共享。License 需在 1 年内激活，使用期从**激活日**起算；**购买后不支持退款**。当前适用于 RTOS / Linux / Android / iOS SDK。

### 节省计划

承诺消费金额换折扣，抵扣所有按量付费项，折扣区间 0.95 ~ 0.50。20 ≤ 金额 < 100 元有效期 3 个月，100 元及以上为 1 年，到期未用不返还。完整档位与购买链接见 [产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md)。

## 限制与注意事项

- **意图识别关闭的代价**：轻量链路（不含意图识别）无法启用插件、设备指令、联网搜索和 Agent，只能做纯闲聊。
- **持续播报类 Agent 的 TTS 放大**：新闻电台/儿童故事启动费仅 0.02 元/千次，但每播报一句都会触发一次语音合成计费，实际成本主要由句数决定。
- **语音翻译计费口径**：从启动到退出算一次调用，与翻译时长/长度无关。
- **TTS 会念出 Markdown**：需在提示词中约束模型不输出 Markdown，或对输出文本做特殊字符过滤。
- **海外部署**：支持海外接入，但**不支持海外服务节点部署**；计费表中的「海外加速服务」（0.5 元/千次）为接入加速项，不等同于海外节点。降延迟方案需咨询商务。
- **音频格式不符是最常见的识别失败原因**，先转 16kHz/16bit/mono WAV 再排查链路。

更多排查项（音色列表、语种支持、音频采集播放规范等）见 [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md)。

## 来源文档

- [官方应用-多模态交互开发套件](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products)
- [产品概述](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products-overview)
- [产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/product-billing)
- [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products-faq)


