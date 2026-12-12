# agent development multimodal products

多模态交互开发套件是百炼「官方应用」下面向硬件与端侧场景的实时交互产品，把 ASR、意图识别、大模型对话、TTS 串成一条端到端全流式链路，为 AI/AR 眼镜、学习机、机器人、智能屏等设备提供"听懂、看懂、会思考"的能力。开发方式分为控制台可视化无代码配置 + SDK/API 集成两条路径，支持全双工打断、端侧 VAD/AEC/唤醒、视觉理解与各类预置 Agent。本文汇总其能力范围、可选模型与计费倍率、关键接入参数以及已知限制，便于开发者做技术选型与成本估算。

## 产品定位与文档结构

套件面向可穿戴设备、情感陪伴（桌面机器人/AI 玩具）、儿童场景（故事机/学习机）、智能家居（智能屏/音箱）以及手机 App 等场景，典型能力包括文物讲解、地标识别、药品介绍、热量建议、绘本朗读等实时多模态理解。完整文档树见 [官方应用-多模态交互开发套件](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products.md)，包含产品概述、产品计费、使用指南、SDK 集成、API 参考、最佳实践与常见问题七个部分。

核心特性（详见 [产品概述](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-overview.md)）：

- **全双工低延迟对话**：端到端全流式，用户可随时打断，系统即时调整策略。
- **端云一体**：端侧 SDK 直连摄像头/麦克风，内置端侧算法降低时延与能耗。
- **可视化配置**：无代码配置模型、提示词、知识库、Agent、插件、设备指令，提供硬件场景模板与实时调试。
- **可扩展**：按需替换百炼平台大模型，支持自定义 Agent/插件接入，兼容三方通信协议。
- **系统适配**：Android、iOS、Linux、RTOS。

## 支持的能力与模型

### 链路四大计费组件

| 组件 | 说明 | 是否必选 |
| --- | --- | --- |
| 语音识别（ASR） | 两种规格：轻量版 / 标准 | 可选，未使用不计费 |
| 意图识别 | 意图分类并分发到下游模块 | 可选，但关闭后不支持插件、指令、联网搜索、Agent |
| 大模型对话 | 闲聊 / 知识库问答 / 各类 Agent，每轮选其一 | 必选 |
| 语音合成（TTS） | 两种规格：轻量版 / 标准 | 可选，纯文本输出时不计费 |

### 可选模型与计费倍率

后付费下，选用更高成本的模型会按倍率放大计费次数（基准价 × 倍率）：

| 组件 | 基准价（元/千次） | 1x 模型 | 更高倍率 |
| --- | --- | --- | --- |
| ASR | 0.75 | Qwen-Audio-3.1-ASR-Flash-Streaming、Paraformer 实时语音识别、多模态交互轻量版语音识别 | 3x：Fun-ASR 实时语音识别（含 2026-02-28）、Qwen-Audio-3.0-ASR-Flash-Streaming |
| TTS | 1.70 | CosyVoice-v3-Flash、CosyVoice-v2、Sambert 实时语音合成 | 3x：CosyVoice-v3.5-Flash / v3.5-Plus / v3-Plus、Qwen-Audio-3.0-TTS-Plus / Flash、Qwen-Audio-3.1-TTS-Flash |
| 大模型对话 | 2.20 | 多模态交互专有模型（含高速版、风格化版）、Qwen3.7-Flash、Qwen3.8-Flash、Qwen-MT-Flash / Lite、Qwen-Flash-Character | 2x：Qwen3.7-Plus、Qwen-MT-Plus；4x：DeepSeek-V4.1-Flash（含 1017）、GLM-5.3-Prime、Kimi-K3.1-Pro；6x：qwen3.6-max、Qwen4-Max；8x：Qwen3.8-Max、Qwen3.7-Max |
| 知识库问答 | 3.70 | 跟随所选 LLM 规格 | 3.7 × 对应 LLM 倍率 |

> **注意**：[产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md) 的「标准价格」表中，多模态交互轻量版语音识别为 **0.05 元/千次**，但同文档的「模型倍率」表把该模型列在 ASR 基准 0.75 的 1x 行（换算价 0.75）。两处口径不一致，成本估算时建议以标准价格表 + 购买页用量计算器为准，并向商务确认。

### 预置 Agent 与扩展功能价格（元/千次）

| 能力 | 价格 | 计量口径 |
| --- | --- | --- |
| 闲聊（含内置插件、指令、基础版联网搜索、音乐电台、多模态备忘录、地图出行） | 2.20 | 每轮一次 |
| 知识库问答 | 3.70 | 每轮一次（仅大模型推理费） |
| 联网搜索高速版 / 高级版·均衡版 | 8.00 / 60.00 | 每轮一次 |
| 视频对话 / 拍照翻译 / 拍照问答-高级版 | 12.00 | 每轮一次 |
| 语音翻译 | 5.70 | 每次启动 Agent 一次，与翻译长度无关 |
| 新闻电台 / 儿童故事 | 0.02 | 每次启动一次，播报按句额外计 TTS |
| 双路同声传译 | 24.00 | **元/句**，开启后按句收费 |
| 图像生成（文生图/图生图 高级·均衡） | 228 / 120 | 每轮一次 |
| 图像生成（图生图轻量 / 文生图轻量） | 156 / 12 | 每轮一次 |
| 主动导览 | 1.20 | 每轮一次，主动图片分析也各计一次 |
| 录音纪要 | 按通义听悟结算 | 独立产品计费 |
| 海外加速服务 | 0.50 | 每轮一次 |

> **注意**：双路同声传译的单位是「元/句」，与表中其他项的「元/千次」不同，不要直接横向比较。长期记忆目前为限时免费功能，后续可能转为收费。

## 关键参数与接入约定

以下约定来自 [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md)，是联调阶段最容易踩坑的部分。

### 会话与鉴权

- **`task_id`**：会话标识，每开启一个新会话必须使用新的 `task_id`，复用会影响配置与状态判断。使用 SDK 时无需手动管理，SDK 自动生成。
- **`workspaceId`**：**仅支持主工作空间**，必须使用主空间的 workspaceId 接入，子空间不可用。

### upstream 交互模式

| 模式 | 行为 | VAD 位置 |
| --- | --- | --- |
| Push2Talk | 按住录音、松开停止 | 由按键控制端点 |
| Tap2Talk | 点击开始、再次点击结束 | 云端 VAD 检测尾点 |
| Duplex | 全双工，边听边说、可随时打断 | 云端 VAD 检测尾点 |

Tap2Talk / Duplex 用音频文件调试时，**文件末尾必须保留至少 800–1000 ms 静音**，否则云端 VAD 无法判定尾点，不会返回最终识别结果。

### 音频格式

- 输入建议为 **16 kHz、16 bit、单声道（mono）、无压缩 WAV**；格式不符是"官网示例正常、自测音频无识别结果"的首要原因。
- 采集与播放的完整要求参见最佳实践中的《音频采集和播放说明》。

### 端侧算法

端侧 SDK 内置：语音唤醒、端侧 VAD、AEC 回声消除、定向识音。这些算法用于降低时延与功耗，配置入口在使用指南的应用配置章节。

### 提示词

- 业务逻辑通过提示词的**自定义变量**注入，随请求一起传给大模型。
- **"理解与生成"模块的提示词不直接对 Agent 生效**：视频通话、拍照问答等视觉类 Agent 需在各自配置页单独设置提示词，可用"一键导入"复用理解与生成模块的提示词及变量配置。

## 使用方式

1. **无代码跑通 Demo**：在百炼控制台创建多模态应用，选择硬件场景模板，配置模型/音色/提示词/知识库/Agent/插件/设备指令，在页面实时测试调试。
2. **开源示例**：参考 [alibabacloud-bailian-speech-demo 的 multimodal_dialog 示例](https://github.com/aliyun/alibabacloud-bailian-speech-demo/tree/master/samples/conversation/multimodal_dialog)。
3. **端侧集成**：按目标系统选择 Android / iOS / Linux / RTOS SDK，接入摄像头与麦克风；需要精细控制协议时改用 API 参考中的接口自行实现会话管理。
4. **能力扩展**：接入自定义 Agent/插件，或替换链路中的百炼模型（注意替换会改变计费倍率）。

## 计费模式与成本估算

### 三种模式

| 模式 | 说明 |
| --- | --- |
| 后付费（按量付费） | 按实际交互轮次、按组件分别计费，未使用的组件不计费；需保持账户余额充足 |
| 预付费（设备订阅 / License） | 按「台/年」订阅 AI 交互资源包，当前适用于 RTOS / Linux / Android / iOS SDK |
| 节省计划 | 承诺消费金额换折扣，抵扣所有后付费项，降幅 10%~50% |

新用户可领取一次 **10 元免费试用额度**（用于后付费），领取后有效期 3 个月。

### 设备订阅要点

- 档位：体验版 2 元、基础版 5 元、标准版 10 元（元/台/年）；**100 台起购**。
- 资源池机制：购买后获得统一资源池，覆盖全链路及扩展功能；实际可用交互次数取决于功能使用分布，购买页用量计算器仅供参考。
- 支持同一应用或工作空间**叠加购买**，额度合并共享；可绑定 Workspace 让多应用共享资源池。
- 激活有效期 1 年内，使用时长从**设备激活之日**起算（如 2026-07-01 下单、2026-10-01 激活，则到期 2027-10-01）。
- **购买后不支持退款**。

### 典型场景费用（元/千次）

| 场景 | 预估费用 | 构成 |
| --- | --- | --- |
| 标准语音闲聊 | 5.45 | 0.75 ASR + 0.8 意图 + 1.7 TTS + 2.2 闲聊 |
| 轻量语音闲聊 | 2.3 | 0.05 ASR + 0.09 TTS + 2.2 闲聊（无意图识别） |
| 纯文本对话 | 3.0 | 0.8 意图 + 2.2 闲聊 |
| 知识库检索 | 6.25 | 0.05 ASR + 0.8 意图 + 1.7 TTS + 3.7 知识库 |
| 语音翻译 | 8.25 | 0.05 + 0.8 + 1.7 + 5.7（每次开启计一次） |
| 实时视频对话 / 拍照问答 | 14.55 | 0.05 + 0.8 + 1.7 + 12 |
| 新闻电台 / 儿童故事 | 按句计算 | 0.05 + 0.8 + 1.7 × n（播放句数）+ 0.02 |

**知识库双重计费**：3.7 元/千次是付给大模型的推理费（检索片段拼进 Prompt 增加了 Token），知识库的规格费与模型调用费由百炼知识库服务单独结算，不包含在这 3.7 元内。调用百炼平台的 Agent 或插件由百炼直接结算，套件侧无额外收费。

## 限制与注意事项

- **工作空间**：仅支持主工作空间 workspaceId。
- **意图识别的连带影响**：不启用意图识别时，无法开启插件、设备指令、联网搜索和 Agent，只能做纯闲聊/知识库路径。
- **海外**：可在海外接入使用，但**尚不支持海外服务节点部署**；降低跨境网络延迟的方案需咨询商务。
  > **注意**：计费表中存在「海外加速服务 0.5 元/千次」计费项，与 FAQ 中"不支持海外服务节点部署"并不矛盾——前者是链路加速能力，后者指服务节点落地，评估海外方案时需区分这两件事。
- **TTS 会朗读 Markdown**：模型输出中的 Markdown 标记会被念出来，需在提示词中约束模型不输出 Markdown，或对送入 TTS 的文本做特殊字符过滤。
- **视觉 Agent 指令不生效**：多因提示词配置在"理解与生成"模块而非 Agent 内部，参见上文提示词说明。
- **持续播报类 Agent 成本不可按轮估算**：新闻电台/儿童故事启动费极低（0.02 元/千次），但每播报一句都会触发一次 TTS 计费，长内容场景成本主要由 TTS 决定。
- **主动导览的隐式计费**：每次主动图片分析也计为一次交互，静默运行时同样产生费用。
- **音色列表分散**：CosyVoice-V2 / Sambert 音色见「实时语音合成-CosyVoice/Sambert」文档，通义千问-TTS 音色见「实时语音合成」文档，选型时需按所选 TTS 模型分别查阅。
- **语音翻译语种**：以 API 参考中「官方 Agent - 语音翻译」章节的语种列表为准，概述文档未穷举。

## 来源文档

- [官方应用-多模态交互开发套件](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products)
- [产品概述](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products-overview)
- [产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/product-billing)
- [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products-faq)


