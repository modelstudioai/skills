# agent development multimodal products

通义多模态交互开发套件是百炼平台面向 AI/AR 眼镜、学习机、智能机器人等硬件设备的官方应用，提供语音识别、意图识别、大模型对话、语音合成的端到端全流式链路，支持全双工打断与实时视觉理解。开发者可通过可视化无代码配置快速跑通 Demo，再通过 SDK（Android/iOS/Linux/RTOS）或 API 集成到设备端。本文汇总其能力范围、关键参数、接入方式、计费结构与已知限制。

## 能力与支持的模型

完整文档入口见 [官方应用-多模态交互开发套件](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products.md)，包含产品概述、计费、使用指南、SDK 集成、API 参考、最佳实践与 FAQ 七个部分。

### 交互链路四大组件

| 组件 | 说明 | 可选规格 |
| --- | --- | --- |
| 语音识别（ASR） | 实时流式识别 | 轻量版 / 标准版；可替换为 Qwen-Audio ASR、Paraformer、Fun-ASR 系列 |
| 意图识别 | 对用户意图分类并分发到下游模块 | 单一规格，可关闭 |
| 大模型对话 | 闲聊、知识库问答、各类 Agent | 多模态交互专有模型、Qwen 系列、DeepSeek/GLM/Kimi 等三方模型 |
| 语音合成（TTS） | 流式播报 | CosyVoice-V2/V3/V3.5、Sambert、通义千问-TTS（Qwen-Audio TTS） |

未使用的组件不计费。音色列表按所选 TTS 模型分别查阅对应的实时语音合成文档，详见 [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md)。

### 内置 Agent 与扩展能力

- **视觉类**：视频对话、拍照问答、拍照翻译、主动导览（文物讲解、地标识别、药品介绍、热量建议等场景）。
- **内容类**：新闻电台、儿童故事、绘本朗读、音乐电台。
- **工具类**：语音翻译、双路同声传译、联网搜索（基础/高速/高级/均衡版）、地图出行、多模态备忘录、录音纪要（按通义听悟结算）。
- **图像生成**：文生图与图生图，各分轻量/均衡/高级版。
- **可扩展**：自定义 Agent、插件、设备控制指令，兼容三方通信协议；模型可按需调用或自定义替换百炼平台模型。长期记忆当前为限时免费功能。

### 端侧算法

端侧 SDK 内置语音唤醒、VAD（语音活动检测）、AEC 回声消除、定向识音，用于降低时延与能耗。云端 VAD 则用于 Tap2Talk/Duplex 模式的尾点检测。

## 关键参数

### upstream 上行模式

| 模式 | 行为 |
| --- | --- |
| `push2talk` | 按住按钮开始录音，松开停止 |
| `tap2talk` | 点击一次开始录音，再次点击结束 |
| `duplex` | 全双工，边听边说，可随时打断 |

### 音频格式

输入音频建议为 **16 kHz、16 bit、单声道（mono）、无压缩 WAV**。自有测试音频识别失败时优先核对采样率与声道数。

### task_id

`task_id` 是会话标识，**每次开启新会话必须使用新的 task_id**，否则可能影响配置加载与状态判断。使用 SDK 调用时由 SDK 自动生成，无需手动管理。

### 提示词与自定义变量

业务逻辑通过"自定义变量"拼接进提示词后传给大模型。注意提示词作用域：

> **注意**："理解与生成"模块的提示词**不直接对 Agent 生效**。视频通话、拍照问答等视觉类 Agent 需在各自配置页单独设置提示词，可使用一键导入功能同步"理解与生成"模块的提示词及变量配置。若出现 Agent 不遵循指令的现象，先检查这一点。

## 使用方式

1. **无代码验证**：在控制台可视化配置模型、提示词、知识库、Agent、插件、设备指令，选用主流硬件场景模板，实时测试调试。步骤参见 [产品概述](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-overview.md) 中的"快速使用"章节及《使用指南》。
2. **开源 Demo**：[alibabacloud-bailian-speech-demo / multimodal_dialog](https://github.com/aliyun/alibabacloud-bailian-speech-demo/tree/master/samples/conversation/multimodal_dialog)。
3. **SDK 集成**：支持 Android、iOS、Linux、RTOS，端侧直连摄像头/麦克风输入。
4. **API 接入**：标准化 API 对接全部能力，适合自研链路或非上述系统的设备。

工作空间要求：**目前仅支持主工作空间**，接入时必须使用主空间的 `workspaceId`。

## 计费

三种模式并存，详见 [产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md)。

### 后付费（按量付费）

按实际交互轮次、按所用组件分别计费。主要单价（元/千次）：

| 项目 | 价格 | 计数口径 |
| --- | --- | --- |
| 轻量版 ASR / 标准 ASR | 0.05 / 0.75 | 每轮一次 |
| 轻量版 TTS / 标准 TTS | 0.09 / 1.70 | 每轮一次 |
| 意图识别 | 0.80 | 每轮一次 |
| 闲聊（含内置插件、指令、基础版联网搜索等） | 2.20 | 每轮一次 |
| 知识库问答 | 3.70 | 每轮一次 |
| 联网搜索高速版 / 高级版·均衡版 | 8.00 / 60.00 | 每轮一次 |
| 视频对话·拍照翻译·拍照问答高级版 | 12.00 | 每轮一次 |
| 语音翻译 | 5.70 | 每次启动 Agent 一次 |
| 新闻电台 / 儿童故事 | 0.02 | 每次启动 Agent 一次 |
| 双路同声传译 | 24.00 元/**句** | 按句 |
| 图像生成（文生图轻量 → 图生图高级） | 12 ~ 228 | 每轮一次 |
| 主动导览 | 1.20 | 每轮一次，主动图片分析也计一次 |
| 海外加速服务 | 0.50 | 每轮一次 |

**模型倍率**：选择更高成本的模型会放大计费次数，而非改变基准单价。例如标准 ASR 基准 0.75，选用 Fun-ASR 实时语音识别或 Qwen-Audio-3.0-ASR-Flash-Streaming 为 3x（实际 2.25）；TTS 选用 CosyVoice-v3.5 系列或 Qwen-Audio TTS 为 3x（实际 5.1）；对话侧 Qwen3.7-Plus 为 2x、qwen3.6-max/Qwen4-Max 为 6x、Qwen3.8-Max/Qwen3.7-Max 为 8x。知识库问答倍率跟随所选 LLM。

**典型场景预估**（元/千次）：标准语音闲聊 5.45、轻量语音闲聊 2.30、纯文本对话 3.00、知识库检索 6.25、语音翻译 8.25、实时视频对话 14.55。

> **注意**：轻量语音闲聊（2.30）不含意图识别，而**不开启意图识别时无法使用插件、指令、联网搜索和 Agent**。做低成本方案时需确认功能取舍。

> **注意**：知识库问答存在两笔独立费用——3.7 元/千次是多模态套件收取的大模型推理费（知识片段注入 Prompt 带来的 Token 增量），知识库的规格费与模型调用费由百炼知识库服务单独结算，不包含在该单价内。

> **注意**：新闻电台/儿童故事的 0.02 元/千次仅为**启动费**，播报过程中每句都会触发一次 TTS 计费，实际成本约为 `ASR + 意图识别 + 0.02 + TTS × 句数`。语音翻译则相反，一次启动到退出计一次，与翻译长度无关。

### 预付费（设备订阅 / License）

按台按年订阅统一资源池，覆盖全链路能力与扩展功能。适用于 RTOS / Linux / Android / iOS SDK。

- 档位：体验版 2 元、基础版 5 元、标准版 10 元（元/台/年）。
- **100 台起购**；支持叠加购买，额度合并共享；可绑定 Workspace，同空间多应用共享资源池。
- 激活有效期为下单后 1 年内，使用时长从**设备激活日**起算。
- **购买后不支持退款。**

### 节省计划与免费额度

承诺消费金额享折扣，可抵扣所有按量付费项：20~100 元区间 0.95 折（有效期 3 个月），100 元及以上 0.90 起，最高 40 万~50 万区间 0.50（有效期 1 年，到期未用不返还）。新用户可领取一次 10 元免费试用额度，用于后付费模式，有效期 3 个月。

## 限制与排查要点

- **Markdown 会被念出来**：TTS 目前会朗读 Markdown 标记。需在提示词中约束模型不输出 Markdown，或对输出文本做特殊字符过滤。
- **Tap2Talk/Duplex 无最终结果**：这两种模式依赖云端 VAD 判定尾点。用音频文件调用时，文件末尾必须保留 **800–1000 ms 静音**，否则识别不会结束。
- **海外部署**：可在海外接入使用，但**尚不支持海外服务节点部署**。降低跨境网络延迟的方案需咨询商务，或启用海外加速服务（0.5 元/千次）。
- **工作空间**：仅主工作空间可用，子空间 workspaceId 无法接入。
- **Agent 提示词隔离**：见上文提示词作用域说明。

## 来源文档

- [官方应用-多模态交互开发套件](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products)
- [产品概述](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products-overview)
- [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products-faq)
- [产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/product-billing)


