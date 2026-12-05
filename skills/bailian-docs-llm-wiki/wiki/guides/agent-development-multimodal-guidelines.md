# agent development multimodal guidelines

多模态交互开发套件（Agent Studio for Hardware）面向 AI 眼镜、耳机、学习机、玩具等软硬件设备，提供实时"视频+语音"或纯语音对话能力。开发者在控制台创建应用、自由组合 ASR/TTS/文本模型与技能（指令、插件、MCP、知识库、Agent），发布后通过唯一应用 ID 配合 SDK/API 接入端侧。本文汇总应用类型、模型选型、关键参数、接入方式与已知限制，完整目录见 [使用指南](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-guidelines.md)。

## 应用类型与创建

在 Agent Studio for Hardware 的**快速开始**页新建项目，按硬件形态选择类型（详见 [应用创建](../../raw/_short/multimodal-app-creation-ef194a004f7549d5.md)）：

| 类型 | 版本 | 能力 | 典型场景 |
| --- | --- | --- | --- |
| 多模态交互 | 全能版 | 语音 + 实时视频随时切换，支持插件、Agent | AI 眼镜、视频对话 App |
| 多模态交互 | 视觉版 | 摄像头常开、默认进入视频通话；可用指令/插件/Agent，**无语音对话、不支持知识库** | 实时视频互动硬件 |
| 语音交互 | 全能版 | 意图识别、工具调用、联网搜索、多场景 Agent | AI 耳机、穿戴设备 |
| 语音交互 | 轻量版 | 仅语音闲聊，**不支持意图识别、工具调用、Agent** | 低成本儿童玩具 |

视觉版可选视觉理解均衡版/高级版，或 Qwen3.6-plus、Qwen3.5-plus、Qwen3.5-flash 等多模态模型；也可直接使用**场景模板**（如 AI 眼镜）。

应用管理在**我的项目**页，支持复制、删除。**删除后线上服务立即失效且不可恢复**。数据看板可查看对话次数、平均延迟、license 激活/消耗；单轮延迟口径为「ASR 识别结束 → TTS 首字输出」，未接语音模型时为「文本输入 → 文本首字输出」。

## 支持的模型

### 语音识别（ASR）

- **Fun-ASR 实时语音识别**：多语言灵活度高，适应复杂环境；`2026-02-28` 快照支持中英自由切换与多地区方言。
- **通义千问 3-ASR-Flash-Realtime**：高精度，覆盖中英日韩德法俄意西葡阿及多种方言。
- **Paraformer 实时语音识别**：非自回归端到端模型。
- **多模态交互轻量版语音识别**：超低价格。

热词：最多 50 个热词库 × 每库 500 词，支持手动/文件批量导入，在**系统设置 → 热词库**配置后于应用中下拉选择并发布生效。也可通过 API 按用户下发热词，**接口传入后控制台热词不再生效**；另有 ASR 结果即时纠错接口可实时干预识别结果。

> **注意**：[应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md) 称"除千问3-ASR-Flash-Realtime 外均支持定制热词"，但 [多语言对话](../../raw/_short/multi-language-dialogue-eeb6b14d37c9422b.md) 明确非中英语种（含粤语）**均不支持热词**。热词能力实际以「中文/英文 + 非千问3-ASR 模型」为准。

### 语音合成（TTS）

| 模型 | 特点 | 声音复刻 | 采样率 |
| --- | --- | --- | --- |
| CosyVoice-v3-Plus | 独家音色、性价比高 | 支持 | 8k~48kHz |
| CosyVoice-v3-Flash | 情感表达最佳 | 支持 | 8k~48kHz |
| CosyVoice-v3.5-Plus / v3.5-Flash | 声音设计/复刻最佳 / 性价比高 | 支持 | — |
| CosyVoice-v2 | 70+ 音色，一句话复刻 | 支持 | 8k~48kHz |
| Qwen-Audio-3.0-TTS-Plus / Flash | 细节表现最佳 / 首包 <200ms | 支持 | 8k~48kHz |
| 千问3-TTS-Flash-Realtime | 17 种拟人音色，多外语与方言 | 不支持 | 16k/24k/48kHz |
| Sambert、轻量版语音合成 | 速度快 / 超低价 | 不支持 | 16k/48kHz |

音频格式普遍支持 pcm、wav、mp3、opus（Sambert 与轻量版无 opus）。套件专属音色如 `longhuohuo_v3`（男童）、`longwangwang_v3`、`longchuanshu_v3`（方言）适配儿童陪伴与情感闲聊，标杆音色 `longanhuan`（龙安欢）为中英文推荐音色。完整 voice 取值见 [音色列表](../../raw/_short/multimodal-timbre-list-e2334ea138f5640e.md)。

> **注意**：音色列表文档的模型清单未包含应用配置中已上线的 CosyVoice-v3.5-Plus/Flash、千问3-TTS-instruct-Flash-Realtime、千问3-TTS-声音设计/声音复刻，且仍列有"千问-TTS（仅 24k pcm）"。选型时以控制台实际下拉项为准。

三方语音模型可通过「调用三方语音模型」接口接入，越南语、菲律宾语、阿拉伯语等语种当前**必须**依赖三方 TTS。

### 文本模型

- **多模态交互专有模型-高速版**：响应快，适合闲聊陪伴（玩具、陪伴机器人）。
- **多模态交互专有模型**：指令遵循强，适合工作学习（穿戴、学习机）。
- **多模态交互专有模型-风格化版**：角色扮演能力强。
- **百炼模型**：Qwen3.7 / Qwen3.6 系列、DeepSeek 等，可选快照版本（如 `Qwen3.6-Plus-2026-04-02`）；多模态应用还支持"我的模型"。

关闭文本模型开关时仅输出意图识别结果，不调用大模型生成回复；关闭意图识别则退化为纯闲聊，工具/Agent/联网搜索/承接语全部失效。

## 关键参数

| 参数 | 取值/约束 | 说明 |
| --- | --- | --- |
| 提示词 | ≤ 8000 字 | 支持 `##` 分段、`${变量名}` 插值、Prompt 模板与自动优化 |
| 自定义变量 | 变量名/描述/默认值 | 通过入参表单或 `biz_params` 传值；未传值的变量不进入模型 |
| 欢迎语 | ≤ 50 字符 | 语音交互应用暂不支持控制台设置 |
| 携带上下文轮数 | 1~30 | 设为 1 表示不参考历史对话 |
| 知识库引用 | `${documents}` | 开启后在提示词中输入 `/` 插入 |
| 打断方式 | 任意语音（全双工）/点击/长按（半双工） | 长按仅移动端 |
| 语义判停与拒识 | 开关 | 减少误打断/误唤醒，开启可能增加延迟 |
| 播报过滤 | 符号对，如 `[]` | 过滤 `[smile]` 等标记，避免读出参数 |
| 长期记忆 | 开关 | 按应用隔离，同应用内按 `userid` 隔离 |
| 端侧算法 | 唤醒词/VAD/AEC/定向拾音 | Android、iOS 开箱可用；其他芯片平台需云端方案或商务定制 |

对话变量用于注入语音之外的信息（天气、人脸识别结果、位置、动作等），例如 `currentWeather=36`、`currentPerson=Lily`。

## 使用方式

### 体验与发布

配置完成后点击**立即运行**在右侧体验区调试，首次需授权摄像头/麦克风并创建 API Key（未授权需先完成授权）。页面展示端到端首包延迟（ASR 末字 → TTS 首字）。确认后点击**发布**并填写版本描述，配置即刻生效；发布后仍可继续修改，未发布的草稿不影响线上。流程见 [应用体验与发布](../../raw/_short/multimodal-app-experience-and-publishing-c00810a5d3fe2b51.md)。

### 指令下发

系统指令覆盖亮度、音量、设备控制、屏幕、多媒体、应用开关等，勾选即在对话中自动生效并下发到端侧，例如 `set_volume|number=50|for=媒体`、`open_app|app_name=微信`。回复模式二选一：

- **根据执行情况回复**（默认）：等待端侧返回成功/失败后生成回复。
- **自动回复**：下发指令的同时输出回复。

自定义指令可单独配置下发名称（默认与指令名一致）。完整清单见 [指令列表](../../raw/_short/instruction-list-b092b14e53d39ced.md)。

### 接入百炼应用与三方 Agent

百炼 Agent/工作流可通过「百炼应用 → 添加应用 → 应用模板/我的应用」挂载，推荐从应用广场 **AI 硬件方案专区**复制模板（拍照搜题、英语口语练习搭子、食物卡路里等），再配置触发/退出指令，参见 [百炼应用推荐模板](../../raw/_short/agent-template-0a908b95e324ab84.md)。

> **注意**：多模态套件计费**不含**百炼自建应用的调用费用，该部分与百炼平台另行结算，涉及第三方服务的费用由第三方决定。

自研 Agent 基于 **Google A2A 0.2.5** 协议接入：先提供 AgentCard（`name`/`url`/`protocolVersion`/`capabilities`/`skills` 必填，输入输出媒体类型当前仅 `text/plain`），再以 JSON-RPC 调用 `message/send` 或 `message/stream`（SSE）。安全策略目前支持 apiKey，请求头为 `X-API-KEY`。详见 [三方Agent接入](../../raw/_short/multimodal-integration-a2a-9862d72fb0298480.md)。两个可选扩展需在 `capabilities.extensions` 中声明对应 URI：

- **Protocol 扩展**：请求 `message.metadata` 携带 `user`、`device`、`location`、`userDefinedParams`、`commandResults`、`images`、`chatId`；响应在最后一个 Artifact 的 `metadata.commands` 中下发端指令（`name`/`params`/`commandRequestId`）。见 [Protocol扩展](../../raw/_short/multimodal-integration-a2a-protocol-cc7032270d8398c9.md)。
- **Intent 扩展**：在扩展 `params.skills[].inputSchema`（结构同 MCP Tools）中声明技能参数，由套件完成意图路由，请求 `metadata.intentInfos` 注入 `intent` 与 `slots`。见 [Intent扩展](../../raw/_short/multimodal-integration-a2a-intent-c31b4ac77d266ee3.md)。

### 全球加速

将默认域名 `dashscope.aliyuncs.com` 替换为 `multimodal-dialog-esa.aliyuncs.com`，可降低跨境网络延迟与失败率：

- WebSocket：`wss://multimodal-dialog-esa.aliyuncs.com/api-ws/v1/inference`
- HTTP：`https://multimodal-dialog-esa.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`

Java 设置 `Constants.baseWebsocketApiUrl`，Python 设置 `dashscope.base_websocket_api_url` 或在 `MultiModalDialog(url=...)` 中单次指定，Android/iOS 在构造 `MultiModalDialog` 时传入 url，RTOS 需升级至 **1.1.0+** 并调用 `c_mmi_get_wss_host_global()`。代码示例见 [全球加速服务使用说明](../../raw/_short/global-acceleration-service-feefc827a3784c11.md)。

### 对话日志

全量日志需开通阿里云事件总线（免费），在配置页**存储地址 → 事件总线**跳转授权，创建事件规则：事件源 `acs.multimodal`，事件类型 `multimodal:Dialogue:ChatLogPush`，目标可选 RocketMQ、SLS、日志服务、数据库、飞书、企业微信等。日志 `data` 含 `requestId`、`sessionId`、`input`、`output`、`code`、`message`，事件 ID 与 `requestId` 一致，可用于事件追踪。步骤与报文示例见 [对话日志接入](../../raw/_short/multimodal-chatlog-b3587e3ffa47b6c4.md)。

> **注意**：文档正文称日志默认发送到**北京**地域的 default 总线，但示例报文中 `aliyunregionid` 为 `cn-hangzhou`。跨地域消费前请以控制台实际总线地域为准。

## 限制与注意事项

- **多语言**：仅支持单一语种对话，不支持混合（中英混说除外）。同一硬件需为每种语言各建一个应用，通过系统设置切换应用 ID。中文功能最全；英语支持联网搜索、知识库、语义判停等；其余语种暂不支持联网搜索，部分语种 TTS 需接三方模型。
- **视觉版**不提供语音对话，且不支持知识库；**语音交互应用**不支持实时视频对话，也不支持控制台配置欢迎语。
- **轻量版**（语音）与关闭意图识别的应用不具备工具调用、Agent、联网搜索能力，不要在其上规划技能链路。
- 热词与 API 下发互斥；长期记忆按应用 + userid 隔离，跨应用不共享。
- 端侧唤醒、AEC、定向拾音在非 Android/iOS 芯片平台需定制，定向拾音依赖麦克风阵列硬件布局。
- 删除应用不可恢复且会中断线上服务；未发布的配置变更不影响线上，务必发布后再联调端侧。

## 来源文档

- [应用创建](../../raw/_short/multimodal-app-creation-ef194a004f7549d5.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-creation)
- [使用指南](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-guidelines.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-guidelines)
- [应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-configuration)
- [应用体验与发布](../../raw/_short/multimodal-app-experience-and-publishing-c00810a5d3fe2b51.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-experience-and-publishing)
- [指令列表](../../raw/_short/instruction-list-b092b14e53d39ced.md) · [官网](https://help.aliyun.com/zh/model-studio/instruction-list)
- [百炼应用推荐模板](../../raw/_short/agent-template-0a908b95e324ab84.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-template)
- [多语言对话](../../raw/_short/multi-language-dialogue-eeb6b14d37c9422b.md) · [官网](https://help.aliyun.com/zh/model-studio/multi-language-dialogue)
- [音色列表](../../raw/_short/multimodal-timbre-list-e2334ea138f5640e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-timbre-list)
- [对话日志接入](../../raw/_short/multimodal-chatlog-b3587e3ffa47b6c4.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-chatlog)
- [Protocol扩展](../../raw/_short/multimodal-integration-a2a-protocol-cc7032270d8398c9.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a-protocol)
- [三方Agent接入](../../raw/_short/multimodal-integration-a2a-9862d72fb0298480.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a)
- [Intent扩展](../../raw/_short/multimodal-integration-a2a-intent-c31b4ac77d266ee3.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a-intent)
- [全球加速服务使用说明](../../raw/_short/global-acceleration-service-feefc827a3784c11.md) · [官网](https://help.aliyun.com/zh/model-studio/global-acceleration-service)


