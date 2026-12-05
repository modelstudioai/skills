# agent development multimodal products

通义多模态交互开发套件是百炼平台面向 AI/AR 眼镜、学习机、智能机器人等硬件设备的实时多模态交互解决方案，提供语音识别、视觉理解、大模型对话、语音合成的端到端全流式链路。开发者可通过可视化无代码配置快速跑通 Demo，也可通过 SDK/API 深度集成到 Android、iOS、Linux、RTOS 等系统。本文汇总其能力范围、关键参数、接入方式与计费限制，便于开发选型与排障。

## 一、能力概览

完整文档入口见 [官方应用-多模态交互开发套件](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products.md)，包含产品概述、计费、使用指南、SDK 集成、API 参考、最佳实践与 FAQ 七个部分。

### 1.1 交互链路组件

| 环节 | 说明 |
| --- | --- |
| 语音识别（ASR） | 两种规格：轻量版 / 标准版；可选 Fun-ASR、qwen3-asr-flash、Qwen-Audio-3.0-ASR-Flash-Streaming |
| 意图识别 | 对用户意图分类并分发至下游模块；**关闭后不支持插件、指令、联网搜索、Agent** |
| 大模型对话 | 闲聊、知识库问答、各类 Agent，每轮选其一 |
| 语音合成（TTS） | 轻量版 / 标准版；CosyVoice-V2、Sambert、通义千问-TTS 音色体系 |

### 1.2 内置 Agent 与扩展能力

- **视觉类**：视频对话、拍照问答（均衡版/高级版）、拍照翻译、主动导览
- **内容类**：新闻电台、儿童故事、音乐电台、多模态备忘录、地图出行
- **工具类**：语音翻译、双路同声传译、录音纪要（按通义听悟结算）、联网搜索（基础/高速/高级/均衡版）
- **生成类**：文生图、图生图（轻量/均衡/高级版）
- **扩展**：自定义 Agent / 插件接入，兼容三方通信协议；支持按需替换百炼平台大模型；长期记忆当前限时免费

### 1.3 端侧算法

SDK 内置语音唤醒、端侧 VAD、AEC 回声消除、定向识音，用于降低时延与能耗。详见 [产品概述](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-overview.md) 中"高效低耗交互"章节。

## 二、关键参数与配置

### 2.1 upstream 交互模式

| 模式 | 行为 | 尾点检测 |
| --- | --- | --- |
| Push2Talk | 按住录音，松开停止 | 客户端控制 |
| Tap2Talk | 点击开始，再次点击结束 | 云端 VAD |
| Duplex | 全双工，可随时打断 | 云端 VAD |

> **注意**：Tap2Talk / Duplex 依赖云端 VAD 判定音频尾点。用音频文件调试时，文件末尾必须保留 **800–1000ms 静音**，否则不会返回最终识别结果。

### 2.2 音频格式

推荐输入：**16kHz、16bit、单声道（mono）、无压缩 WAV**。自有音频识别不出结果时优先排查采样率与声道数。

### 2.3 会话标识 task_id

每次开启新会话必须使用新的 `task_id`，它会影响配置与状态判断。使用 SDK 调用时无需手动管理，SDK 自动生成。

### 2.4 提示词与变量

- 通过"自定义变量"将业务逻辑拼接进提示词传给大模型。
- **"理解与生成"模块的提示词不直接对 Agent 生效**。视频通话、拍照问答需在各自 Agent 内单独设置提示词，可用一键导入功能同步"理解与生成"的提示词及变量配置。

### 2.5 图像分辨率约束

拍照问答-均衡版仅在**直连模式**下有效，图片尺寸不得超过 **640×480**；大分辨率场景须改用拍照问答-高级版。

## 三、使用方式

1. **无代码验证**：在控制台完成模型、提示词、知识库、Agent、插件、设备指令的可视化配置，使用预置场景模板实时调试。
2. **开源 Demo**：参考 [GitHub 示例代码](https://github.com/aliyun/alibabacloud-bailian-speech-demo/tree/master/samples/conversation/multimodal_dialog) 快速跑通多模态对话。
3. **SDK 集成**：Android / iOS / Linux / RTOS，端侧 SDK 直连摄像头与麦克风输入。
4. **API 接入**：标准化 API 对接全部能力，适合自研链路或非标硬件。

工作空间限制：**目前仅支持主工作空间**，接入时必须使用主空间的 `workspaceId`。

## 四、计费要点

详细规则见 [产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md)。

### 4.1 三种模式

| 模式 | 机制 | 适用 |
| --- | --- | --- |
| 后付费（按量） | 按实际交互轮次，未使用的组件不计费 | 验证期、流量不确定 |
| 节省计划 | 承诺消费金额换折扣，抵扣全部后付费项，降幅 10%~50% | 稳定放量 |
| 预付费（设备订阅/License） | 元/台/年，统一资源池 | RTOS / Linux / Android / iOS SDK 量产设备 |

新用户可领取一次 **10 元免费试用额度**（后付费模式，有效期 3 个月）。

### 4.2 基准单价（元/千次）

- 轻量版 ASR 0.05 / 标准 ASR 0.75
- 轻量版 TTS 0.09 / 标准 TTS 1.70
- 意图识别 0.80
- 闲聊（含内置插件、指令、基础版联网搜索）2.20
- 知识库问答 3.70
- 视频对话 / 拍照翻译 / 拍照问答-高级版 12.00
- 联网搜索高速版 8.00，高级版/均衡版 60.00
- 双路同声传译 24.00 **元/句**
- 海外加速服务 0.50

典型组合：标准语音闲聊 ≈ 5.45、轻量语音闲聊 ≈ 2.30、纯文本对话 ≈ 3.00、实时视频对话 ≈ 14.55（元/千次）。

### 4.3 高级模型的倍率计费

选用更贵的模型会提高**计费次数倍率**，而非改变基准单价：

| 组件 | 模型示例 | 倍率 |
| --- | --- | --- |
| ASR | Fun-ASR、qwen3-asr-flash | 3x |
| TTS | cosyvoice-v3.5-plus/flash、qwen3-tts 系列 | 3x |
| 闲聊 | qwen3.7-plus、qwen-max、Qwen3-Coder-Plus | 2x |
| 闲聊 | deepseek（除 v4-pro）、glm-5/5.1、kimi、MiniMax | 4x |
| 闲聊 | qwen3.8-Max、deepseek-v4-pro、qvq-72b-preview | 8x |
| 闲聊 | qwen-deep-research | 32x |

知识库问答倍率跟随所选 LLM。

### 4.4 计费口径差异（易踩坑）

- **语音翻译**：每次进入 Agent 计一次，与翻译时长无关。
- **新闻电台/儿童故事**：启动计 0.02 元/千次，但播报过程中**每句触发一次 TTS 计费**，长内容成本主要来自 TTS。
- **实时视频通话**：一问一答算一次调用。
- **主动导览**：每次主动图片分析也计为一次交互。
- **知识库问答**：3.7 元/千次仅为大模型推理费（含检索片段注入 Prompt 的 Token 增量），知识库的规格费用与模型调用费用由百炼知识库**另行结算**。
- 调用百炼平台 Agent / 插件的费用由百炼直接结算，套件侧无额外收费。

### 4.5 设备订阅约束

- 档位：体验版 2、基础版 5、标准版 10（元/台/年）
- **100 台起购**，支持叠加购买、资源池合并
- 可绑定 Workspace，同空间多应用共享资源池
- License 需在 **1 年内激活**，使用时长从激活日起算
- **购买后不支持退款**

## 五、限制与注意事项

> **注意**：海外场景存在文档口径差异。[多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md) 明确"可在海外接入使用，但尚不支持海外服务节点部署"，而计费文档中列有"海外加速服务 0.5 元/千次"计费项。二者并不等价——加速服务不等于本地节点部署，跨境延迟方案需咨询商务确认。

其他已知限制：

- **TTS 会朗读 Markdown**：模型输出含 `#`、`*` 等标记时会被念出。需在提示词中约束模型不输出 Markdown，或对送入 TTS 的文本做特殊字符过滤。
- **意图识别是能力开关的前置条件**：为省成本关闭意图识别（如轻量语音闲聊 2.3 元/千次方案）后，插件、指令、联网搜索、Agent 全部不可用。
- **节省计划到期不退**：20~100 元区间有效期 3 个月，100 元及以上为 1 年，到期未消耗额度不返还。
- **设备订阅资源池非固定次数**：不同功能 AI 消耗不同，购买页用量计算器仅供参考，实际可用次数取决于功能使用分布。
- 后付费需保持账户余额充足，欠费将中断业务。

## 来源文档

- [官方应用-多模态交互开发套件](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products)
- [产品概述](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products-overview)
- [产品计费](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/product-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/product-billing)
- [多模态交互开发套件常见问题](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-products-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-products-faq)


