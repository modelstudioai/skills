# agent development multimodal guidelines

多模态交互开发套件（Agent Studio for Hardware）用于构建面向智能硬件的实时「视频 + 语音」或纯语音对话应用，开发者在控制台组合 ASR、TTS、文本/视觉模型、指令、插件与 Agent，发布后通过应用 ID 由 SDK/API 调用。本页汇总应用类型与模型选择、关键参数与配额、配置到发布的完整流程、三方 Agent（A2A）接入协议，以及各类能力边界与已知文档差异。

## 1. 应用类型与能力边界

创建入口：[Agent Studio for Hardware](https://agent.console.aliyun.com/agent-for-hardware/multimodal#/ads) → **快速开始** → **新建项目**，详见 [应用创建](../../raw/_short/multimodal-app-creation-ef194a004f7549d5.md)。

| 应用类型 | 版本 | 核心能力 | 主要限制 |
| --- | --- | --- | --- |
| 多模态交互 | 全能版 | 语音对话与实时视频对话随时切换，支持插件、Agent | — |
| 多模态交互 | 视觉版 | 摄像头常开、默认进入视频通话；指令/插件/Agent 可用 | 无语音对话能力；**不支持知识库** |
| 语音交互 | 全能版 | 意图识别、工具调用、联网搜索、多场景 Agent | 不支持实时视频对话 |
| 语音交互 | 轻量版 | 低价、低延迟语音闲聊 | 不支持意图识别、工具调用、Agent |

也可在**快速开始 → 场景模板**中选择设备模板（如 AI 眼镜）快速起步。应用管理在**我的项目**页按「多模态交互 / 语音交互」页签查看，支持复制、删除；**删除后线上服务立即不可用且无法恢复**。

## 2. 支持的模型

### 2.1 语音识别（ASR）

- Fun-ASR 实时语音识别：多语言灵活度高，复杂环境适应性好；`2026-02-28` 版本支持中英自由切换与多地区方言。
- 通义千问 3-ASR-Flash-Realtime：高精度，覆盖中英日韩德法俄意西葡阿及多种方言。
- Paraformer 实时语音识别：非自回归端到端模型。
- 多模态交互轻量版语音识别：价格最低。

热词：**除千问 3-ASR-Flash-Realtime 外**均支持定制热词。控制台入口为应用概览页顶部 **系统设置 → 热词库**；也可通过 API 按用户下发热词（见「管理热词」接口），**接口传入后控制台热词不再生效**。另可通过「ASR 结果即时纠错」接口上传词表实时干预识别结果。

### 2.2 语音合成（TTS）

| 模型 | 特点 | 声音复刻 |
| --- | --- | --- |
| CosyVoice-v3-Plus | 独家音色、性价比高 | 支持 |
| CosyVoice-v3-Flash | 情感表达最佳 | 支持 |
| CosyVoice-v3.5-Plus / v3.5-Flash | 声音设计/复刻效果最佳 / 性价比高 | 支持 |
| CosyVoice-v2 | 音色丰富（70+），部分音色支持日语、粤语 | 支持 |
| Qwen-Audio-3.0-TTS-Plus / Flash | 细节表现最佳 / 首包 <200ms | 支持 |
| 千问 3-TTS-Flash-Realtime、instruct-Flash-Realtime | 17 种拟人音色，多外语与方言 | 该 Realtime 模型不支持复刻，需改用「千问 3-TTS-声音复刻/声音设计」 |
| Sambert、多模态交互轻量版 TTS、推荐 TTS | 速度快 / 低价 | 不支持 |

音频输出一般为 pcm、wav、mp3、opus，采样率 8k~48kHz；轻量版与 Sambert 仅 pcm/wav/mp3、16k/48kHz；`千问-TTS` 仅 24kHz pcm。音色取值（`voice`）如 `longhuohuo_v3`（龙火火）、`longwangwang_v3`（龙汪汪）、`longchuanshu_v3`（龙川叔）等套件专属音色，完整清单见 [音色列表](../../raw/_short/multimodal-timbre-list-e2334ea138f5640e.md)。支持接入三方语音模型。

> **注意**：[应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md) 已列出 CosyVoice-v3.5-Plus / v3.5-Flash 与 Qwen-Audio-TTS 系列，而音色列表页尚未收录 v3.5 系列的音色与参数。选型时以控制台实际下拉项为准。

### 2.3 文本与视觉理解模型

- 推荐模型（多模态交互专有模型）：
  - **高速版**：响应快，适合闲聊陪伴（儿童玩具、陪伴机器人）。
  - **标准版**：指令遵循强，适合穿戴设备、学习机。
  - **风格化版**：角色扮演能力强。
- 百炼模型：Qwen3.7 / Qwen3.6 系列等；多模态交互应用还可选择「我的模型」。选择模型对话框左侧为模型系列，右侧可选快照版本（如 `Qwen3.6-Plus-2026-04-02`）。
- 视觉版视觉理解模型：推荐「视觉理解均衡版 / 高级版」；更多模型含 Qwen3.6-plus、Qwen3.5-plus、Qwen3.5-flash。

关闭**文本模型**开关时仅输出意图识别结果，不调用大模型生成回复；关闭**意图识别**时仅支持闲聊，工具、Agent、联网搜索、承接语均不触发。

## 3. 关键参数与配额

| 参数 | 取值 / 上限 | 说明 |
| --- | --- | --- |
| 热词库 | 最多 50 个库，每库 500 词 | 手动添加或文件批量导入 |
| 欢迎语 | ≤ 50 字符 | 未设置则需用户先开口；语音交互应用暂不支持控制台设置 |
| 提示词 | ≤ 8000 字 | 支持 `##` 分段、`${变量名}` 变量、Prompt 模板与自动优化 |
| 自定义变量 | 变量名 / 描述 / 默认值 | 通过入参表单或 `biz_params` 传值 |
| 携带上下文轮数 | 1~30 | 设为 1 表示不参考历史对话 |
| 知识库引用变量 | `${documents}` | 开启后在提示词中输入 `/` 插入 |
| 对话打断 | 任意语音（全双工）/ 点击（半双工）/ 长按（半双工，仅移动端） | — |

其他要点：

- **对话变量**：每轮可注入天气、人脸识别结果、时间、位置等；本轮未传值的变量不会输入模型。
- **语义判停与拒识**：降低误打断/误唤醒，全双工收益更明显，但可能增加延迟。
- **对话承接语**：联网搜索、拍照问答等高延迟场景自动生成过渡话术。
- **长期记忆**：按应用隔离，应用内按 `userid` 维度隔离；可通过长期记忆开放接口自定义策略。
- **语音合成播报过滤**：配置符号对（如 `[]`）过滤 `[smile]` 等非播报内容。
- **端侧算法**：语音唤醒（默认唤醒词「小云」）、端侧 VAD、AEC、定向拾音；Android/iOS 开箱可用，其他芯片平台需云端方案或商务定制。

## 4. 使用方式

### 4.1 配置 → 体验 → 发布

1. 创建应用后在配置页组合「语音交互 / 理解与生成 / 技能 / Agent」四部分能力。
2. 点击**立即运行**体验：首次需授权摄像头与麦克风；未授权账号需先授权再创建 API Key。开启语音交互可体验实时语音，关闭则仅文本；多模态应用选择实时视频对话 Agent 后可体验视频对话。建议佩戴耳机在安静环境测试。
3. 控制台展示**端到端首包延迟**（ASR 识别出最后一个字 → TTS 播报第一个字）。
4. 点击**发布**并填写版本描述后配置生效，使用应用唯一 ID 开发；发布后继续修改的草稿不影响线上服务。

流程细节见 [应用体验与发布](../../raw/_short/multimodal-app-experience-and-publishing-c00810a5d3fe2b51.md)。

### 4.2 指令下发（端侧控制）

在技能配置中勾选系统指令即可在对话中自动下发，覆盖亮度（`set_brightness`）、音量（`increase_volume`、`mute`）、设备控制（`shutdown`、`quit`、`check_battery`）、屏幕（`screen_shot`、`screen_recording`）、多媒体（`play`、`next`）、应用开关（`open_app` 携带 `app_name`）等，参数以 `number`、`to`、`for`、`index` 等形式返回。回复模式二选一：

- **根据执行情况回复（默认）**：等待端侧成功/失败结果后生成回复。
- **自动回复**：下发指令的同时输出回复。

自定义指令（如「打开小云电台」）可配置下发名称，默认与指令名一致。完整清单见 [指令列表](../../raw/_short/instruction-list-b092b14e53d39ced.md)。

### 4.3 接入百炼应用（Agent / 工作流）

控制台 **百炼应用 → 添加应用 → 应用模板** 跳转百炼应用广场（推荐「AI 硬件方案专区」）→ 复制模板并发布 → 回到套件 **我的应用** 勾选添加 → 配置应用名称、描述、触发/退出指令 → 运行体验。典型模板包括拍照搜题、英语口语练习搭子、小初语文/英语/历史助教、食物卡路里、身体指标分析等，详见 [百炼应用推荐模板](../../raw/_short/agent-template-0a908b95e324ab84.md)。

> **注意**：套件计费不包含在百炼上自建业务应用产生的费用，该部分与百炼平台另行结算；涉及第三方服务的费用由第三方决定。

### 4.4 三方 Agent 接入（A2A）

基于 Google A2A 0.2.5 规范集成，流程为「配置 AgentCard → 调用 Agent」：

- **AgentCard 必填**：`name`、`description`、`url`（HTTPS，支持流式时自动追加 `/stream`）、`version`、`protocolVersion`、`capabilities`、`defaultInputModes`/`defaultOutputModes`（当前仅 `text/plain`）、`skills`（≥1）。
- **鉴权**：`security` 目前支持 apiKey，配置后请求携带 `X-API-KEY: <value>`。
- **调用**：JSON-RPC 2.0，`method` 为 `message/stream`（SSE 流式）或 `message/send`；`params.message` 含 `kind=message`、`role`、`parts`、`messageId`。

两个可选扩展通过 `capabilities.extensions[].uri` 声明：

| 扩展 | URI 后缀 | 作用 |
| --- | --- | --- |
| Protocol 扩展 | `.../multimodal-integration-a2a-protocol` | 请求 `message.metadata` 注入 `user`、`device`、`location`、`userDefinedParams`、`commandResults`、`images`、`chatId`；响应在**最后一个 Artifact** 的 `metadata.commands` 中下发端指令（`name`/`params`/`commandRequestId`） |
| Intent 扩展 | `.../multimodal-integration-a2a-intent` | 在 `params.skills[].inputSchema`（结构同 MCP Tools）声明技能参数，由套件完成意图识别并通过 `metadata.intentInfos[].intent/slots` 注入路由结果与归一化参数 |

协议字段与示例见 [三方Agent接入](../../raw/_short/multimodal-integration-a2a-9862d72fb0298480.md) 及其 Protocol / Intent 扩展子文档。

### 4.5 全球加速接入

将默认域名 `dashscope.aliyuncs.com` 替换为 `multimodal-dialog-esa.aliyuncs.com`，可降低网络延迟与 API 失败率：

- WebSocket：`wss://multimodal-dialog-esa.aliyuncs.com/api-ws/v1/inference`
- HTTP：`https://multimodal-dialog-esa.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`

SDK 侧：Java 设置 `Constants.baseWebsocketApiUrl`；Python 设置 `dashscope.base_websocket_api_url` 或在 `MultiModalDialog(...)` 传 `url`；Android/iOS 在构造 `MultiModalDialog` 时传 `url`；RTOS 需升级至 **1.1.0+** 并调用 `c_mmi_get_wss_host_global()` 等接口获取连接参数。详见 [全球加速服务使用说明](../../raw/_short/global-acceleration-service-feefc827a3784c11.md)。

## 5. 多语言支持

- 中文（普通话）：全部功能可用；英语：支持联网搜索、语义拒识判停、承接语、知识库、指令、插件、MCP、Agent（含视频通话/拍照问答/拍照翻译）。
- 法德西意俄葡韩日泰印尼马来、粤语：支持 ASR/TTS，但**不支持热词、暂不支持联网搜索**；指令、插件、MCP、Agent 可用。
- 越南语、菲律宾语、阿拉伯语、印地语、土耳其语等：ASR 支持（无热词），**TTS 需接入三方模型**。
- **仅支持单一语种对话，不支持多语种混合（中英混说除外）**。同一硬件多语言需为每种语言各建一个应用，通过系统设置切换应用 ID。非中英语种计费与中文一致。

各语种推荐/可用 ASR、TTS 组合见 [多语言对话](../../raw/_short/multi-language-dialogue-eeb6b14d37c9422b.md)。例如中文/英语推荐 Fun-ASR 或千问 3-ASR-Flash-Realtime + CosyVoice-v3-Flash（龙安欢）；日韩法德等推荐千问 3-TTS-Flash-Realtime（芊悦）。

> **注意**：热词限制存在两层约束——模型层面千问 3-ASR-Flash-Realtime 不支持热词，语种层面非中英语种也不支持热词。若业务强依赖热词，需同时选择「支持热词的 ASR 模型 + 中文/英语应用」。

## 6. 日志、数据与可观测

- **数据看板**：查看单应用对话次数、平均对话延迟、license 激活与消耗，支持时间范围、类型、应用 ID 筛选。单轮延迟口径为「语音识别结束 → 语音合成首字输出」；未接入语音模型时为「文本输入 → 文本首字输出」。
- **全量对话日志**：通过阿里云事件总线 EventBridge 投递。在配置页 **存储地址 → 事件总线** 开通并授权，在 `default` 总线创建事件规则，事件源 `acs.multimodal`、事件类型 `multimodal:Dialogue:ChatLogPush`，目标可选 RocketMQ、SLS/日志服务、数据库、飞书、企业微信、短信等（同一事件可配多个目标）。
- **日志结构**：`data` 内含 `requestId`、`sessionId`、`input`/`output`（JSON 字符串）、`code`/`message`（成功为空）。事件 ID 与 `requestId` 一致，可在「事件追踪」按时间或事件 ID 排查。

> **注意**：[对话日志接入](../../raw/_short/multimodal-chatlog-b3587e3ffa47b6c4.md) 正文说明「地域：北京」，但同页日志示例中的 `aliyunregionid` 与 `subject` 为 `cn-hangzhou`。实际接入时请以控制台跳转的事件总线地域为准，避免在错误地域创建事件规则导致收不到日志。

## 7. 限制与注意事项汇总

1. 视觉版不支持知识库、不提供语音对话；语音交互应用不支持实时视频对话；轻量版不支持意图识别、工具调用与 Agent。
2. 语音交互应用暂不支持在控制台设置欢迎语。
3. 关闭文本模型开关只返回意图识别结果；关闭意图识别只保留闲聊。
4. 开启语义判停与拒识可能增加对话延迟，需与体验指标权衡。
5. API 传入热词会覆盖控制台热词配置；长期记忆按应用 + `userid` 隔离，跨应用不共享。
6. A2A 当前输入/输出媒体类型仅 `text/plain`，图片等端侧信息需通过 Protocol 扩展的 `metadata.images` 传递；端指令必须放在最后一个 Artifact 的 `metadata` 中。
7. 删除应用不可恢复且会中断线上服务；未发布的草稿配置不影响线上。
8. 端侧算法在非 Android/iOS 芯片平台（唤醒、VAD、AEC、定向拾音）多数需定制，定向拾音还依赖麦克风阵列硬件布局。

## 来源文档

- [使用指南](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-guidelines.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-guidelines)
- [应用创建](../../raw/_short/multimodal-app-creation-ef194a004f7549d5.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-creation)
- [应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-configuration)
- [应用体验与发布](../../raw/_short/multimodal-app-experience-and-publishing-c00810a5d3fe2b51.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-experience-and-publishing)
- [指令列表](../../raw/_short/instruction-list-b092b14e53d39ced.md) · [官网](https://help.aliyun.com/zh/model-studio/instruction-list)
- [百炼应用推荐模板](../../raw/_short/agent-template-0a908b95e324ab84.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-template)
- [音色列表](../../raw/_short/multimodal-timbre-list-e2334ea138f5640e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-timbre-list)
- [多语言对话](../../raw/_short/multi-language-dialogue-eeb6b14d37c9422b.md) · [官网](https://help.aliyun.com/zh/model-studio/multi-language-dialogue)
- [三方Agent接入](../../raw/_short/multimodal-integration-a2a-9862d72fb0298480.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a)
- [对话日志接入](../../raw/_short/multimodal-chatlog-b3587e3ffa47b6c4.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-chatlog)
- [Protocol扩展](../../raw/_short/multimodal-integration-a2a-protocol-cc7032270d8398c9.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a-protocol)
- [Intent扩展](../../raw/_short/multimodal-integration-a2a-intent-c31b4ac77d266ee3.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a-intent)
- [全球加速服务使用说明](../../raw/_short/global-acceleration-service-feefc827a3784c11.md) · [官网](https://help.aliyun.com/zh/model-studio/global-acceleration-service)


