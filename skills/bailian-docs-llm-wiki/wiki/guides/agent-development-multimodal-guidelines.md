# agent development multimodal guidelines

多模态交互开发套件（Agent Studio for Hardware）面向 AI 眼镜、耳机、学习机、玩具等软硬件设备，提供实时"视频+语音"或纯语音对话能力。开发者在控制台创建应用、自由组合 ASR/TTS/文本模型与技能，发布后通过唯一应用 ID 配合 SDK/API 接入终端。本文汇总应用类型、模型选型、关键参数、指令与三方 Agent 集成方式及已知限制。

## 应用类型与创建

在 [Agent Studio for Hardware](https://agent.console.aliyun.com/agent-for-hardware/multimodal#/ads) 的**快速开始**页新建项目，按硬件形态选择类型：

| 类型 | 版本 | 能力范围 |
| --- | --- | --- |
| 多模态交互 | 全能版 | 语音 + 实时视频随时切换，支持插件、Agent |
| 多模态交互 | 视觉版 | 摄像头常开、默认进入视频通话；**不提供语音对话**，可用指令/插件/Agent，**不支持知识库** |
| 语音交互 | 全能版 | 意图识别、工具调用、联网搜索、多场景 Agent |
| 语音交互 | 轻量版 | 低价快速闲聊，**不支持意图识别、工具调用、Agent** |

视觉版可选视觉理解均衡版/高级版，或 Qwen3.6-plus、Qwen3.5-plus、Qwen3.5-flash 等多模态模型；也可直接使用 **AI 眼镜**等设备模板。完整流程见 [应用创建](../../raw/_short/multimodal-app-creation-ef194a004f7549d5.md)。

> **注意**：语音交互应用不支持实时视频对话，也不支持在控制台设置欢迎语；需要主动开场白的场景请使用多模态交互应用或通过接口下发。

应用管理页支持复制、删除、查看 API 接入文档与下载 SDK。**删除后线上服务立即失效且不可恢复**。数据看板可查看对话次数、平均延迟、license 激活消耗；单轮延迟口径为「ASR 识别结束 → TTS 首字输出」，未接语音模型时为「文本输入 → 文本首字输出」。

## 模型选型

### 语音识别（ASR）

- **Fun-ASR 实时语音识别**：多语言灵活度高，复杂环境适应性好；`2026-02-28` 快照支持中英自由切换与多地区方言。
- **通义千问 3-ASR-Flash-Realtime**：高精度，覆盖中英日韩德法俄意西葡阿及多种方言。
- **Paraformer 实时语音识别**：非自回归端到端模型。
- **多模态交互轻量版语音识别**：超低价格。

热词：最多 50 个热词库 × 每库 500 词，支持手动或文件批量导入，在**系统设置 → 热词库**配置后于应用中下拉选择并发布生效。**除千问 3-ASR-Flash-Realtime 外均支持热词**。通过 API 传入热词后，控制台热词不再生效；另可用即时纠错接口对识别结果实时干预。

### 语音合成（TTS）

CosyVoice 系列（v3-Flash / v3-Plus / v3.5-Plus / v3.5-Flash / v2）、Qwen-Audio-3.0-TTS-Plus/Flash、千问 3-TTS-Flash-Realtime 及 instruct 版、Sambert、轻量版 TTS 等。选型要点：

- v3-Plus：独家音色、性价比高；v3-Flash：情感表达最佳；v3.5-Plus/Flash：声音设计与复刻能力强。
- Qwen-Audio-3.0-TTS-Flash：首包延时 < 200ms，适合低延迟交互。
- 千问 3-TTS-Flash-Realtime：17 种拟人音色，多外语与方言，但**不支持声音复刻**。
- 音频格式普遍支持 pcm/wav/mp3/opus，采样率 8k~48kHz；千问-TTS 仅 24kHz pcm。

支持声音复刻/声音设计（CosyVoice 系列、千问 3-TTS），也可接入三方语音模型。开启「语音合成播报过滤」并配置符号对（如 `[]`），可避免播报 `[smile]` 等表情标记。专有音色如 `longhuohuo_v3`、`longwangwang_v3`、`longchuanshu_v3` 适配儿童陪伴与方言场景，详见 [音色列表](../../raw/_short/multimodal-timbre-list-e2334ea138f5640e.md)。

> **注意**：[应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md) 中列出的 CosyVoice-v3.5-Plus/Flash、千问 3-TTS-声音设计/复刻等模型，在音色列表文档中尚未收录对应音色表；以控制台实际可选项为准。

### 文本模型

推荐三类多模态交互专有模型：**高速版**（响应快，闲聊陪伴）、**标准版**（指令遵循强，工作学习）、**风格化版**（角色扮演）。也可选百炼 Qwen3.7/Qwen3.6 系列及 DeepSeek 等，支持指定快照版本（如 `Qwen3.6-Plus-2026-04-02`）；多模态交互应用还可选择「我的模型」。关闭文本模型开关时仅输出意图识别结果，不生成回复。

## 关键配置参数

| 配置项 | 说明与取值 |
| --- | --- |
| 意图识别 | 关闭后仅闲聊，不触发工具/Agent/联网搜索/承接语 |
| 提示词 | 上限 8000 字，支持 `##` 分段与 `${变量名}`；未填写则用通用口语 Prompt |
| 自定义变量 | 需配置变量名、描述、默认值；通过入参表单或 `biz_params` 传值 |
| 对话变量 | 每轮注入天气、人物、位置等外部信息；未传值的变量不进入模型 |
| 携带上下文轮数 | 1~30，设为 1 表示不参考历史 |
| 欢迎语 | 最多 50 字符，仅多模态交互应用可在控制台配置 |
| 知识库 | 关联百炼知识库后，在提示词中输入 `/` 插入 `${documents}` |
| 长期记忆 | 按 userid 维度隔离，应用间记忆互不相通；可用开放接口自定义策略 |
| 对话打断 | 任意语音打断（全双工）、点击打断（半双工）、长按对话（半双工，仅移动端） |
| 语义判停与拒识 | 减少误打断/误唤醒，全双工收益更大，**开启会增加延迟** |
| 对话承接语 | 长耗时场景（联网搜索、拍照问答）自动生成过渡话术 |

端侧算法：语音唤醒（默认唤醒词「小云」）、端侧 VAD、AEC 回声消除在 Android/iOS 可直接使用；定向拾音依赖麦克风阵列布局，其他芯片平台需联系商务定制或使用云端 VAD。

## 指令下发

指令由套件下发、终端执行。勾选系统指令即自动在对话中生效，覆盖亮度（`set_brightness`）、音量（`increase_volume`、`mute`）、设备控制（`shutdown`、`quit`、`check_battery`）、屏幕（`screen_shot`、`screen_recording`）、多媒体（`play`、`next`）、应用开关（`open_app` 带 `app_name`）等类别，参数以 `number`、`to`、`for`、`index` 等形式回传。

回复模式二选一：

- **根据执行情况回复**（默认）：等待端侧返回成功/失败后生成回复，如「已经是最高音量，无法继续调高」。
- **自动回复**：下发指令同时输出回复，延迟更低但可能与实际执行不符。

自定义指令（如「打开小云电台」）可单独配置下发名称，默认与指令名一致。完整清单见 [指令列表](../../raw/_short/instruction-list-b092b14e53d39ced.md)。

## Agent 扩展

### 接入百炼应用

在配置页「百炼应用 → 添加应用 → 应用模板」跳转应用广场，推荐从 **AI 硬件方案专区**复制模板（拍照搜题、英语口语练习搭子、食物卡路里、身体指标分析等），复制发布后回到套件「我的应用」勾选添加，再配置名称、描述、触发/退出指令。步骤详见 [百炼应用推荐模板](../../raw/_short/agent-template-0a908b95e324ab84.md)。

> **注意**：套件计费不含百炼自建应用产生的费用，该部分与百炼平台另行结算；涉及第三方服务的费用由第三方决定。

### 三方 Agent（A2A）

基于 Google A2A 0.2.5 规范集成，流程为「配置 AgentCard → 调用 Agent」。AgentCard 必填 `name`、`description`、`url`（HTTPS，支持流式时自动追加 `/stream`）、`version`、`protocolVersion`、`capabilities`、`defaultInputModes`/`defaultOutputModes`（当前仅 `text/plain`）、`skills`（至少 1 项）。安全策略目前支持 apiKey，配置后请求携带 `X-API-KEY` 头。调用采用 JSON-RPC 2.0，`method` 取 `message/stream`（SSE）或 `message/send`。字段定义见 [三方Agent接入](../../raw/_short/multimodal-integration-a2a-9862d72fb0298480.md)。

两个可选扩展通过在 `capabilities.extensions` 中声明 URI 启用：

- **Protocol 扩展**（URI: `.../multimodal-integration-a2a-protocol`）：请求 `message.metadata` 中获取 `user`、`device`、`location`、`userDefinedParams`、`commandResults`、`images`、`chatId`；在最后一个 Artifact 的 `metadata.commands` 中下发端指令（`name` + `params[name/value/normValue]` + `commandRequestId`）。参见 [Protocol扩展](../../raw/_short/multimodal-integration-a2a-protocol-cc7032270d8398c9.md)。
- **Intent 扩展**（URI: `.../multimodal-integration-a2a-intent`）：在扩展 `params.skills[].inputSchema`（结构同 MCP Tools）中声明技能参数，由套件完成意图路由，请求中以 `metadata.intentInfos[].intent/slots` 注入匹配结果。参见 [Intent扩展](../../raw/_short/multimodal-integration-a2a-intent-c31b4ac77d266ee3.md)。

## 多语言支持

中文（普通话）功能全量可用；英语支持闲聊问答、联网搜索、语义拒识判停、承接语、知识库、指令、插件、MCP、Agent。法德西意俄葡韩日泰印尼马来语及粤语支持 ASR/TTS 与指令、插件、MCP、Agent，但**暂不支持联网搜索且不支持热词**。越南语、菲律宾语、阿拉伯语、印地语等语种 TTS 需接入三方模型。

关键约束：**仅支持单一语种对话，不支持多语种混合（中英混说除外）**。同一硬件提供多语言需为每种语言各建一个应用，通过系统设置切换应用 ID。非中文语种计费逻辑与中文一致。各语种推荐 ASR/TTS 组合见 [多语言对话](../../raw/_short/multi-language-dialogue-eeb6b14d37c9422b.md)。

## 体验、发布与接入

配置完成后点击**立即运行**体验，首次需授权摄像头/麦克风并完成 API Key 授权创建；建议佩戴耳机在安静环境测试。控制台展示端到端首包延迟（ASR 末字 → TTS 首字）。确认效果后**发布**并填写版本描述，配置即刻生效；发布后继续修改的草稿不影响线上服务。流程见 [应用体验与发布](../../raw/_short/multimodal-app-experience-and-publishing-c00810a5d3fe2b51.md)。

### 全球加速

将默认域名 `dashscope.aliyuncs.com` 替换为 `multimodal-dialog-esa.aliyuncs.com`，可降低网络延迟与 API 失败率：

- WebSocket：`wss://multimodal-dialog-esa.aliyuncs.com/api-ws/v1/inference`
- HTTP：`https://multimodal-dialog-esa.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`

Java 设置 `Constants.baseWebsocketApiUrl`；Python 设置 `dashscope.base_websocket_api_url` 或在 `MultiModalDialog(url=...)` 单次指定；Android/iOS 在构造 `MultiModalDialog` 时传入 url；RTOS 需升级至 **1.1.0+** 并调用 `c_mmi_get_wss_host_global()` 等接口获取连接参数。详见 [全球加速服务使用说明](../../raw/_short/global-acceleration-service-feefc827a3784c11.md)。

### 对话日志

全量日志需开通阿里云事件总线（免费，地域北京，默认发送到 `default` 总线）。创建事件规则时事件源选 `acs.multimodal`、事件类型选 `multimodal:Dialogue:ChatLogPush`，目标可选 RocketMQ、SLS、日志服务、数据库、飞书、企业微信等。日志 `data` 含 `requestId`、`sessionId`、`input`、`output`、`code`、`message`；**事件 ID 与 `requestId` 相同**，可用于事件追踪。配置见 [对话日志接入](../../raw/_short/multimodal-chatlog-b3587e3ffa47b6c4.md)。

## 限制速查

- 视觉版无语音对话、无知识库；语音交互轻量版无意图识别/工具调用/Agent。
- 千问 3-ASR-Flash-Realtime 不支持热词；API 传入热词会覆盖控制台配置。
- 非中英语种不支持热词，多数不支持联网搜索；不支持多语种混说（中英除外）。
- 提示词 8000 字、欢迎语 50 字符、上下文 1~30 轮、热词 50 库 × 500 词。
- 语义判停拒识、承接语等增强能力会带来额外延迟，需按时延预算取舍。
- 删除应用不可恢复且中断线上服务；未发布的编辑不影响线上。

## 来源文档

- [使用指南](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-guidelines.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-guidelines)
- [应用创建](../../raw/_short/multimodal-app-creation-ef194a004f7549d5.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-creation)
- [应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-configuration)
- [应用体验与发布](../../raw/_short/multimodal-app-experience-and-publishing-c00810a5d3fe2b51.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-experience-and-publishing)
- [百炼应用推荐模板](../../raw/_short/agent-template-0a908b95e324ab84.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-template)
- [指令列表](../../raw/_short/instruction-list-b092b14e53d39ced.md) · [官网](https://help.aliyun.com/zh/model-studio/instruction-list)
- [音色列表](../../raw/_short/multimodal-timbre-list-e2334ea138f5640e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-timbre-list)
- [多语言对话](../../raw/_short/multi-language-dialogue-eeb6b14d37c9422b.md) · [官网](https://help.aliyun.com/zh/model-studio/multi-language-dialogue)
- [对话日志接入](../../raw/_short/multimodal-chatlog-b3587e3ffa47b6c4.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-chatlog)
- [三方Agent接入](../../raw/_short/multimodal-integration-a2a-9862d72fb0298480.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a)
- [Protocol扩展](../../raw/_short/multimodal-integration-a2a-protocol-cc7032270d8398c9.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a-protocol)
- [Intent扩展](../../raw/_short/multimodal-integration-a2a-intent-c31b4ac77d266ee3.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a-intent)
- [全球加速服务使用说明](../../raw/_short/global-acceleration-service-feefc827a3784c11.md) · [官网](https://help.aliyun.com/zh/model-studio/global-acceleration-service)


