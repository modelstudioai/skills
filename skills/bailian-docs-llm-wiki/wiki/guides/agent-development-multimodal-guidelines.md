# agent development multimodal guidelines

多模态交互开发套件（Agent Studio for Hardware）面向 AI 眼镜、耳机、玩具、学习机等软硬件，提供实时"视频+语音"或纯语音对话能力。开发者在控制台创建应用、组合 ASR/TTS/文本模型与技能，发布后通过 API Key + 应用 ID 由 SDK/API 接入端侧。本文汇总应用类型、模型选型、关键参数、接入方式与限制，完整目录见 [使用指南](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-guidelines.md)。

## 应用类型与创建

在 Agent Studio for Hardware 的**快速开始 → 新建项目**中按场景选择类型（详见 [应用创建](../../raw/_short/multimodal-app-creation-ef194a004f7549d5.md)）：

| 类型 | 版本 | 能力 | 典型设备 |
| --- | --- | --- | --- |
| 多模态交互 | 全能版 | 语音与实时视频随时切换，支持插件、Agent | AI 眼镜、视频对话 APP |
| 多模态交互 | 视觉版 | 摄像头常开、默认进入视频通话；无语音对话；支持指令/插件/Agent；**不支持知识库** | 常开摄像头设备 |
| 语音交互 | 全能版 | 意图识别、工具调用、联网搜索、多场景 Agent | AI 耳机、玩具 |
| 语音交互 | 轻量版 | 低价快速闲聊；不支持意图识别、工具调用、Agent | 低成本语音设备 |

- 视觉版可选视觉理解均衡版/高级版，或 Qwen3.6-plus、Qwen3.5-plus、Qwen3.5-flash 等多模态模型；也可从**场景模板**（如 AI 眼镜）起步。
- **我的项目**页支持复制、删除、查看 API 接入/SDK 文档。删除后线上服务立即失效且不可恢复。
- 数据看板统计对话次数、平均延迟、license 激活/消耗。单轮延迟口径：ASR 识别结束 → TTS 首字输出；未接语音模型时为文本输入 → 文本首字输出。

## 支持的模型

### 语音识别（ASR）

- Fun-ASR 实时语音识别（含 2026-02-28 快照，中英自由切换、方言覆盖）
- 通义千问 3-ASR-Flash-Realtime：高精度，支持中英日韩德法俄意西葡阿及方言
- Paraformer 实时语音识别
- 多模态交互轻量版语音识别：超低价

热词：除千问 3-ASR-Flash-Realtime 外均支持。最多 50 个热词库 × 每库 500 词，在**系统设置 → 热词库**配置；也可通过管理热词 API 按用户传入。**API 传入热词后控制台热词不再生效**。另有 ASR 结果即时纠错接口可实时干预识别结果。

### 语音合成（TTS）

CosyVoice-v3-Flash / v3-Plus / v3.5-Plus / v3.5-Flash / v2、Qwen-Audio-3.0-TTS-Plus / Flash、通义千问 3-TTS-Flash-Realtime（含 instruct、声音设计、声音复刻）、Sambert、轻量版 TTS、推荐 TTS；支持接入三方语音模型。选型要点见 [音色列表](../../raw/_short/multimodal-timbre-list-e2334ea138f5640e.md)：

| 模型 | 特点 | 声音复刻 | 采样率 |
| --- | --- | --- | --- |
| CosyVoice-v3-Flash | 情感表达最佳，专属音色（龙火火、龙汪汪、龙川叔等） | 支持 | 8k–48kHz |
| CosyVoice-v3-Plus | 独家音色、性价比高 | 支持 | 8k–48kHz |
| CosyVoice-v3.5-Plus / Flash | 声音设计/复刻最佳 / 性价比高 | 支持 | — |
| CosyVoice-v2 | 70+ 音色，一句话复刻 | 支持 | 8k–48kHz |
| Qwen-Audio-3.0-TTS-Flash | 首包 <200ms，适合低延迟交互 | 支持 | 8k–48kHz |
| 千问 3-TTS-Flash-Realtime | 17 种拟人音色，多外语与方言 | 不支持 | 16k/24k/48kHz |
| 千问-TTS | 中英双语 | 不支持 | 仅 24kHz pcm |

音频格式一般为 pcm/wav/mp3/opus（Sambert、轻量版无 opus）。开启**播报过滤**并配置符号对（如 `[]`）可避免 TTS 读出 `[smile]` 等标记。

> **注意**：[应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md) 已列出 CosyVoice-v3.5 系列与千问 3-TTS 声音设计/复刻，但音色列表文档尚未收录这些模型，选型时以控制台实际可选项为准。

### 文本模型

- 专有模型三档：**高速版**（响应快，闲聊陪伴）、**标准版**（指令遵循强，工作学习）、**风格化版**（角色扮演）。
- 百炼模型：Qwen3.7 / Qwen3.6 系列、DeepSeek 等，可选快照版本（如 Qwen3.6-Plus-2026-04-02）；多模态应用还支持"我的模型"。
- 关闭文本模型开关：仅输出意图识别结果，不调用大模型生成回复。
- 关闭意图识别：仅闲聊，不触发工具、Agent、联网搜索、承接语。

## 关键参数

| 参数 | 说明 | 约束 |
| --- | --- | --- |
| 提示词 | `##` 分段组织角色/风格；变量 `${变量名}`；支持 Prompt 模板与自动优化 | 上限 8000 字 |
| 自定义变量 | 变量名/描述/默认值三字段，经入参表单或 `biz_params` 传值 | 未传值的变量不输入模型 |
| 对话变量 | 注入天气、人脸、位置等语音之外信息（如 `currentWeather=36`） | 按轮传入 |
| 携带上下文轮数 | 控制参考历史轮数，1 = 不参考历史 | 1~30 |
| 欢迎语 | 进入对话主动发起话题 | ≤50 字符；语音交互应用暂不支持控制台设置 |
| 知识库 | 关联百炼知识库，提示词中输入 `/` 插入 `${documents}` | 视觉版不支持 |
| 长期记忆 | 自动挖掘偏好形成记忆库并召回；可经 API 自定义策略 | 应用间隔离；同应用按 userid 隔离 |
| 打断方式 | 任意语音打断（全双工）/ 点击打断 / 长按对话（半双工） | 长按仅移动端 |
| 语义判停与拒识 | 减少误打断、误唤醒，全双工下效果显著 | 开启可能增加延迟 |
| 对话承接语 | 搜索、拍照等高延迟场景自动生成过渡语 | 依赖意图识别开启 |

端侧算法：语音唤醒（默认"小云"）、端侧 VAD、AEC 回声消除在 Android/iOS 开箱可用；定向拾音依赖麦克风阵列，其他芯片平台需联系商务定制或使用云端 VAD。

## 使用方式

### 控制台体验与发布

配置完成后点击**立即运行**体验（建议佩戴耳机、安静环境；首次需授权摄像头/麦克风）。页面显示端到端首包延迟（ASR 末字 → TTS 首字）。确认后**发布**并填写版本描述，即可用应用唯一 ID 开发；发布后继续修改不影响线上，详见 [应用体验与发布](../../raw/_short/multimodal-app-experience-and-publishing-c00810a5d3fe2b51.md)。

### 指令下发

系统指令覆盖亮度、音量（`for`=系统/媒体/通话）、设备控制、屏幕、多媒体、应用开关等，勾选即在对话中生效；支持自定义指令。回复模式二选一：**根据执行情况回复**（默认，等端侧返回成功/失败后生成回复）或**自动回复**（下发同时输出）。完整清单见 [指令列表](../../raw/_short/instruction-list-b092b14e53d39ced.md)。

### 百炼应用与三方 Agent

- 百炼应用：控制台"百炼应用 → 添加应用 → 应用模板"跳转应用广场（推荐 AI 硬件方案专区），复制模板后回到"我的应用"勾选，配置触发/退出指令。典型模板：拍照搜题、英语口语练习搭子、食物卡路里等，见 [百炼应用推荐模板](../../raw/_short/agent-template-0a908b95e324ab84.md)。
- 三方 Agent：基于 Google A2A 0.2.5 协议，先配置 AgentCard（`url` 为 HTTPS 基础地址，流式自动追加 `/stream`；`defaultInputModes/OutputModes` 当前仅 `text/plain`；安全策略支持 apiKey，请求携带 `X-API-KEY` 头），再以 JSON-RPC 2.0 调用 `message/send` 或 `message/stream`（SSE），详见 [三方Agent接入](../../raw/_short/multimodal-integration-a2a-9862d72fb0298480.md)。
- 协议扩展：在 `capabilities.extensions` 声明 URI 启用。[Protocol扩展](../../raw/_short/multimodal-integration-a2a-protocol-cc7032270d8398c9.md) 通过 `message.metadata` 注入 user/device/location/userDefinedParams/images/chatId/commandResults，并在最后一个 Artifact 的 `metadata.commands` 下发端指令；[Intent扩展](../../raw/_short/multimodal-integration-a2a-intent-c31b4ac77d266ee3.md) 为技能声明 `inputSchema`（结构同 MCP Tools），由套件完成意图路由并注入 `intentInfos`（intent + slots）。

### 全球加速接入

将默认域名 `dashscope.aliyuncs.com` 替换为 `multimodal-dialog-esa.aliyuncs.com`，降低海外网络延迟与失败率：

- WebSocket：`wss://multimodal-dialog-esa.aliyuncs.com/api-ws/v1/inference`
- HTTP：`https://multimodal-dialog-esa.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`

各端设置方式（[全球加速服务使用说明](../../raw/_short/global-acceleration-service-feefc827a3784c11.md)）：

```java
// Java
Constants.baseWebsocketApiUrl = "wss://multimodal-dialog-esa.aliyuncs.com/api-ws/v1/inference";
```

```python
# Python：全局设置需在初始化 SDK 前；或在 MultiModalDialog(...) 中传 url 仅对本次生效
dashscope.base_websocket_api_url = "wss://multimodal-dialog-esa.aliyuncs.com/api-ws/v1/inference"
```

Android/iOS 在构造 `MultiModalDialog` 时传入 `url`；RTOS 需 SDK ≥1.1.0，调用 `c_mmi_get_wss_host_global()` 等接口获取连接参数。

### 对话日志

全量日志经事件总线 EventBridge 投递（免费，北京地域 default 总线）：事件源 `acs.multimodal`，事件类型 `multimodal:Dialogue:ChatLogPush`，目标支持 RocketMQ、SLS、数据库、飞书/企业微信等。事件 ID 即日志 `requestId`；`data` 含 `sessionId`、`input`/`output`（JSON 字符串）、`code`/`message`。步骤见 [对话日志接入](../../raw/_short/multimodal-chatlog-b3587e3ffa47b6c4.md)。

## 限制和注意事项

- **多语言**：仅支持单一语种对话（中英混说除外）。同一设备多语言需每语种建一个应用，通过系统设置切换应用 ID。中文全功能；英语支持联网搜索、知识库、语义判停等；其他语种暂不支持联网搜索且 ASR 不支持热词；越南语、菲律宾语、阿拉伯语等 TTS 需接入三方模型。各语种 ASR/TTS 推荐组合见 [多语言对话](../../raw/_short/multi-language-dialogue-eeb6b14d37c9422b.md)。
- **版本能力差异**：视觉版无语音对话、不支持知识库；轻量版无意图识别/工具/Agent；语音交互应用不支持实时视频与控制台欢迎语。
- **计费边界**：套件计费不含百炼自建应用费用（与百炼另行结算），三方服务费用由第三方决定；全球加速单独计费。
- **运维风险**：删除应用不可恢复且线上服务立即中断；未发布的配置修改不影响线上。
- **延迟权衡**：语义判停/拒识、知识库检索、联网搜索均可能增加延迟，可配合对话承接语优化体感。

> **注意**：应用配置文档称"如需多语言自由对话能力，选择默认的中文即可"，而多语言对话文档明确"仅支持单一语种对话，不支持多语种混合对话（中英混说除外）"。两处口径不一致，非中英语种混合场景请按单语种单应用方案设计。

## 来源文档

- [使用指南](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-guidelines.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-guidelines)
- [应用创建](../../raw/_short/multimodal-app-creation-ef194a004f7549d5.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-creation)
- [应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-configuration)
- [应用体验与发布](../../raw/_short/multimodal-app-experience-and-publishing-c00810a5d3fe2b51.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-experience-and-publishing)
- [指令列表](../../raw/_short/instruction-list-b092b14e53d39ced.md) · [官网](https://help.aliyun.com/zh/model-studio/instruction-list)
- [百炼应用推荐模板](../../raw/_short/agent-template-0a908b95e324ab84.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-template)
- [音色列表](../../raw/_short/multimodal-timbre-list-e2334ea138f5640e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-timbre-list)
- [多语言对话](../../raw/_short/multi-language-dialogue-eeb6b14d37c9422b.md) · [官网](https://help.aliyun.com/zh/model-studio/multi-language-dialogue)
- [对话日志接入](../../raw/_short/multimodal-chatlog-b3587e3ffa47b6c4.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-chatlog)
- [三方Agent接入](../../raw/_short/multimodal-integration-a2a-9862d72fb0298480.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a)
- [Protocol扩展](../../raw/_short/multimodal-integration-a2a-protocol-cc7032270d8398c9.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a-protocol)
- [全球加速服务使用说明](../../raw/_short/global-acceleration-service-feefc827a3784c11.md) · [官网](https://help.aliyun.com/zh/model-studio/global-acceleration-service)
- [Intent扩展](../../raw/_short/multimodal-integration-a2a-intent-c31b4ac77d266ee3.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a-intent)


