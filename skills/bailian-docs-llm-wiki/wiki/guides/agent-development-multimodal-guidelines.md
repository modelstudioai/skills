# agent development multimodal guidelines

多模态交互开发套件（Agent Studio for Hardware）面向 AI 眼镜、耳机、学习机、玩具等软硬件设备，提供"实时视频 + 语音"或纯语音的端到端对话能力。开发者在控制台创建应用、组合 ASR/TTS/文本模型与技能（指令、插件、MCP、知识库、Agent），发布后通过应用 ID 配合 API/SDK 接入设备。本文汇总应用类型、可选模型、关键配置参数、接入方式与已知限制。

## 应用类型与能力矩阵

在 [应用创建](../../raw/_short/multimodal-app-creation-ef194a004f7549d5.md) 中定义了两类项目：

| 项目类型 | 版本 | 能力 | 典型设备 |
| --- | --- | --- | --- |
| 多模态交互 | 全能版 | 语音 + 实时视频对话可随时切换，支持插件、Agent | AI 眼镜、视频对话 App |
| 多模态交互 | 视觉版 | 纯视频通话（无语音对话），默认进入视频模式，支持指令/插件/Agent，**不支持知识库** | 摄像头常开的视觉互动产品 |
| 语音交互 | 全能版 | 意图识别、工具调用、联网搜索、多场景 Agent | AI 耳机、玩具 |
| 语音交互 | 轻量版 | 仅语音闲聊，**不支持意图识别、工具调用、Agent** | 低成本语音设备 |

视觉版在配置页可选视觉理解模型：推荐"视觉理解均衡版/高级版"，更多模型含 Qwen3.6-plus、Qwen3.5-plus、Qwen3.5-flash 等。也可在**快速开始 → 场景模板**中直接选择设备模板（如 AI 眼镜）。

## 支持的模型

### 语音识别（ASR）

- Fun-ASR 实时语音识别（多语言、复杂环境适应性强；`2026-02-28` 快照支持中英自由切换与多地区方言）
- 通义千问 3-ASR-Flash-Realtime（高精度，中英日韩德法俄意西葡阿及方言）
- Paraformer 实时语音识别（非自回归端到端）
- 多模态交互轻量版语音识别（低价）

除千问 3-ASR-Flash-Realtime 外均支持热词定制。

### 语音合成（TTS）

- CosyVoice 系列：v3-Flash（情感表达最佳）、v3-Plus（独家音色、性价比高）、v3.5-Plus（声音设计/复刻最佳）、v3.5-Flash（复刻性价比高）、v2（音色丰富）
- Qwen-Audio-TTS：Qwen-Audio-3.0-TTS-Plus / Flash（Flash 首包延迟 <200ms）
- 通义千问 3-实时语音合成：TTS-Flash-Realtime、TTS-instruct-Flash-Realtime、声音设计、声音复刻
- 其他：Sambert、多模态交互轻量版语音合成、多模态交互推荐 TTS
- 支持接入三方语音模型

音频输出一般为 pcm/wav/mp3/opus，采样率 8k~48kHz；千问-TTS 仅支持 24kHz pcm；Sambert 与轻量版仅 pcm/wav/mp3、16k/48kHz。套件专属音色（龙火火 `longhuohuo_v3`、龙汪汪 `longwangwang_v3`、龙川叔 `longchuanshu_v3` 等）见 [音色列表](../../raw/_short/multimodal-timbre-list-e2334ea138f5640e.md)，`voice` 参数直接填表中参考值。

> **注意**：[音色列表](../../raw/_short/multimodal-timbre-list-e2334ea138f5640e.md) 的模型表尚未收录 CosyVoice-v3.5-Plus / v3.5-Flash，而 [应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md) 已列出这两个模型；另外音色表将"千问3-TTS-Flash-Realtime"标为不支持声音复刻，复刻需使用独立的"千问3-TTS-声音复刻"模型。以控制台实际可选项为准。

### 文本/理解模型

- 多模态交互专有模型-高速版：低延迟，适合闲聊陪伴（玩具、陪伴机器人）
- 多模态交互专有模型：指令遵循强，适合工作学习（穿戴、学习机）
- 多模态交互专有模型-风格化版：角色扮演
- 百炼模型：Qwen3.7 / Qwen3.6 系列、DeepSeek 等，可选快照版本（如 `Qwen3.6-Plus-2026-04-02`）；多模态应用还支持"我的模型"

关闭文本模型开关时仅输出意图识别结果，不调用大模型生成回复。

## 关键参数

| 参数 | 取值/约束 | 说明 |
| --- | --- | --- |
| 热词库 | 最多 50 个库，每库 ≤500 词 | 千问3-ASR-Flash-Realtime 不支持；API 传入热词后控制台热词失效 |
| 提示词长度 | ≤8000 字 | 支持 `##` 分段、`${变量名}` 变量 |
| 欢迎语 | ≤50 字符 | 未设置则需用户先开口 |
| 携带上下文轮数 | 1~30 | 设为 1 表示不参考历史对话 |
| 自定义变量 | 变量名/描述/默认值 | 通过入参表单或 `biz_params` 传值；未传值的变量不进入模型输入 |
| 知识库引用 | `${documents}` | 开启后在提示词中输入 `/` 插入 |
| 打断方式 | 任意语音（全双工）/点击（半双工）/长按（半双工，仅移动端） | — |
| 语义判停与拒识 | 开关 | 减少误打断/误唤醒，开启后可能增加延迟 |
| 播报过滤 | 符号对（如 `[]`） | 过滤 `[smile]` 等标记，避免读出参数 |
| 指令回复模式 | 根据执行情况回复（默认）/自动回复 | 前者等待端侧成功/失败回执再生成回复 |

其他能力：长期记忆（按 `userid` 隔离，应用间隔离，可通过开放接口自定义策略）、对话承接语（搜索/拍照等高延迟场景自动生成过渡话术）、端侧算法（语音唤醒默认词"小云"、端侧 VAD、AEC、定向拾音；移动端 Android/iOS 开箱可用，其他芯片平台需联系商务）。

系统指令覆盖亮度、音量、设备控制、屏幕、多媒体、应用开关等，参数以 `名称|参数=值` 形式下发，例如 `set_volume|number=50|for=媒体`、`open_app|app_name=微信`。完整清单见 [指令列表](../../raw/_short/instruction-list-b092b14e53d39ced.md)，也支持自定义指令与自定义下发内容。

## 使用方式

### 1. 控制台配置与发布

1. 在 Agent Studio for Hardware **快速开始 → 新建项目**，选择项目类型与版本。
2. 在配置页组合语音交互、理解与生成、技能、Agent 四部分能力。
3. 点击**立即运行**体验（需授权摄像头/麦克风，建议佩戴耳机在安静环境测试）；页面显示端到端首包延迟（ASR 末字 → TTS 首字）。
4. 点击**发布**并填写版本描述，配置生效；发布后继续修改不影响线上服务。详见 [应用体验与发布](../../raw/_short/multimodal-app-experience-and-publishing-c00810a5d3fe2b51.md)。
5. 在**我的项目**页可 API 接入、下载 SDK、复制/删除应用，并在数据看板查看对话次数、平均延迟、license 消耗。

### 2. 接入百炼应用与三方 Agent

- 百炼应用：控制台 **百炼应用 → 添加应用 → 应用模板/我的应用**，从应用广场（推荐 AI 硬件方案专区）复制模板后勾选接入，可配置触发/退出指令。参考 [百炼应用推荐模板](../../raw/_short/agent-template-0a908b95e324ab84.md)。
- 自研 Agent：基于 Google A2A 0.2.5 协议，提供 AgentCard（`name`/`url`/`protocolVersion`/`capabilities`/`skills` 等），`defaultInputModes`、`defaultOutputModes` 当前仅支持 `text/plain`；`capabilities.streaming=true` 时调用走 `message/stream`（SSE），URL 自动追加 `/stream`；安全策略支持 apiKey，请求头为 `X-API-KEY`。详见 [三方Agent接入](../../raw/_short/multimodal-integration-a2a-9862d72fb0298480.md)。
  - **Protocol 扩展**：在 `capabilities.extensions` 声明 `.../multimodal-integration-a2a-protocol`，即可从 `message.metadata` 读取 `user`、`device`、`location`、`userDefinedParams`、`commandResults`、`images`、`chatId`；并在最后一个 Artifact 的 `metadata.commands` 中下发端指令（`name`/`params`/`commandRequestId`）。
  - **Intent 扩展**：声明 `.../multimodal-integration-a2a-intent`，在 `params.skills[].inputSchema`（结构同 MCP Tools）中描述技能参数，由套件完成意图匹配，并通过 `metadata.intentInfos[].intent/slots` 回传技能 ID 与归一化参数。

### 3. 全球加速接入

将默认域名替换为 `multimodal-dialog-esa.aliyuncs.com`：

- WebSocket：`wss://multimodal-dialog-esa.aliyuncs.com/api-ws/v1/inference`
- HTTP：`https://multimodal-dialog-esa.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`

Java 设置 `Constants.baseWebsocketApiUrl`；Python 设置 `dashscope.base_websocket_api_url` 或在 `MultiModalDialog(url=...)` 中传入；Android/iOS 在构造 `MultiModalDialog` 时传 `url`；RTOS 需 SDK ≥1.1.0，使用 `c_mmi_get_wss_host_global()` 等接口获取连接参数。代码示例见 [全球加速服务使用说明](../../raw/_short/global-acceleration-service-feefc827a3784c11.md)。

### 4. 全量对话日志

通过阿里云事件总线 EventBridge 落库：在配置页**存储地址 → 事件总线**开通并授权，创建事件规则，事件源 `acs.multimodal`、事件类型 `multimodal:Dialogue:ChatLogPush`，目标可选 RocketMQ、SLS、数据库、飞书/企业微信等。日志 `data` 含 `requestId`、`sessionId`、`input`、`output`、`code`、`message`；事件 ID 与 `requestId` 一致，可用于事件追踪。详见 [对话日志接入](../../raw/_short/multimodal-chatlog-b3587e3ffa47b6c4.md)。

> **注意**：文档正文说明日志默认发送到"北京"地域的 default 事件总线，但同文示例报文中 `aliyunregionid` 为 `cn-hangzhou`、`subject` 含 `cn-hangzhou`。实际地域请以控制台事件总线页面为准。

## 限制与注意事项

- **语言**：仅支持单一语种对话（中英混说除外）。同一设备支持多语言需为每种语言各建一个应用，通过系统设置切换应用 ID。中文功能最全；英语支持联网搜索、知识库、语义判停等；其他语种暂不支持联网搜索，且 ASR 不支持热词；越南语、菲律宾语、阿拉伯语、印地语、土耳其语等语种的 TTS 需接入三方模型。详见 [多语言对话](../../raw/_short/multi-language-dialogue-eeb6b14d37c9422b.md)。
- **版本能力差异**：视觉版不支持知识库、不提供语音对话；语音交互应用不支持实时视频；轻量版不支持意图识别、工具调用与 Agent。关闭意图识别后仅能闲聊，工具/Agent/联网搜索/承接语均不触发。
- **欢迎语**：应用配置文档一方面描述可设置欢迎语（≤50 字符），另一方面注明"语音交互应用尚不支持通过控制台设置欢迎语"。

> **注意**：上述欢迎语描述存在前后不一致，语音交互应用请通过 API 侧验证欢迎语是否生效，勿仅依赖控制台配置。

- **热词优先级**：API 传入热词后控制台配置的热词不再生效；非中文/英语语种不支持热词。
- **删除不可恢复**：删除应用后对应线上服务立即不可用。
- **计费边界**：套件计费不含在百炼自建业务应用产生的费用，涉及第三方服务的费用由第三方决定；全球加速单独计费。
- **延迟统计口径**：数据看板单轮延迟为"语音识别结束 → 语音合成首字输出"；未接入语音模型时为"文本输入 → 文本首字输出"，与端到端首包延迟口径一致，跨版本对比时需注意。

## 来源文档

- [使用指南](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-guidelines.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-guidelines)
- [应用创建](../../raw/_short/multimodal-app-creation-ef194a004f7549d5.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-creation)
- [应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-configuration)
- [应用体验与发布](../../raw/_short/multimodal-app-experience-and-publishing-c00810a5d3fe2b51.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-experience-and-publishing)
- [百炼应用推荐模板](../../raw/_short/agent-template-0a908b95e324ab84.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-template)
- [音色列表](../../raw/_short/multimodal-timbre-list-e2334ea138f5640e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-timbre-list)
- [指令列表](../../raw/_short/instruction-list-b092b14e53d39ced.md) · [官网](https://help.aliyun.com/zh/model-studio/instruction-list)
- [多语言对话](../../raw/_short/multi-language-dialogue-eeb6b14d37c9422b.md) · [官网](https://help.aliyun.com/zh/model-studio/multi-language-dialogue)
- [对话日志接入](../../raw/_short/multimodal-chatlog-b3587e3ffa47b6c4.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-chatlog)
- [Protocol扩展](../../raw/_short/multimodal-integration-a2a-protocol-cc7032270d8398c9.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a-protocol)
- [三方Agent接入](../../raw/_short/multimodal-integration-a2a-9862d72fb0298480.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a)
- [Intent扩展](../../raw/_short/multimodal-integration-a2a-intent-c31b4ac77d266ee3.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a-intent)
- [全球加速服务使用说明](../../raw/_short/global-acceleration-service-feefc827a3784c11.md) · [官网](https://help.aliyun.com/zh/model-studio/global-acceleration-service)


