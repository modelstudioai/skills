# agent development multimodal guidelines

百炼多模态交互开发套件（Agent Studio for Hardware）面向 AI 眼镜、耳机、学习机、玩具等软硬件，提供实时"视频+语音"或纯语音对话能力。开发者在控制台创建应用后，可自由组合 ASR/TTS 模型、文本大模型、知识库、指令、插件与 Agent，发布后通过唯一应用 ID 经 API/SDK 接入线上服务。本文汇总应用类型、关键配置参数、接入方式与已知限制，完整目录见 [使用指南](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-guidelines.md)。

## 一、应用类型与支持的模型

### 1.1 应用类型

| 类型 | 版本 | 能力范围 |
| --- | --- | --- |
| 多模态交互 | 全能版 | 语音 + 实时视频对话随时切换，支持插件、Agent |
| 多模态交互 | 视觉版 | 摄像头常开、默认进入视频通话；**不提供语音对话**，可用指令/插件/Agent；**不支持知识库** |
| 语音交互 | 全能版 | 意图识别、工具调用、联网搜索、多场景 Agent |
| 语音交互 | 轻量版 | 低价快速闲聊，**不支持意图识别、工具调用、Agent** |

创建入口与管理操作见 [应用创建](../../raw/_short/multimodal-app-creation-ef194a004f7549d5.md)。删除应用不可恢复，且会导致对应线上服务失效。

### 1.2 语音识别（ASR）

- Fun-ASR 实时语音识别：多语言灵活度高，适应复杂环境；`2026-02-28` 快照支持中英自由切换与多地区方言。
- 通义千问 3-ASR-Flash-Realtime：高精度，覆盖中英日韩德法俄意西葡阿及多种方言。
- Paraformer 实时语音识别：非自回归端到端模型。
- 多模态交互轻量版语音识别：超低价格。

除千问 3-ASR-Flash-Realtime 外均支持定制热词。

### 1.3 语音合成（TTS）

CosyVoice 系列（v2 / v3-Flash / v3-Plus / v3.5-Flash / v3.5-Plus）、Qwen-Audio-3.0-TTS-Plus/Flash、千问 3-TTS-Flash-Realtime 及其 instruct / 声音设计 / 声音复刻变体、Sambert、多模态交互轻量版 TTS。也可接入三方语音模型。各模型的语种、采样率、音频格式与是否支持复刻见 [音色列表](../../raw/_short/multimodal-timbre-list-e2334ea138f5640e.md)。

> **注意**：[应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md) 已列出 CosyVoice-v3.5-Plus / v3.5-Flash 与 Qwen-Audio-TTS 系列，但音色列表文档尚未收录 v3.5 系列的音色明细，两处模型清单不完全一致。以控制台实际可选项为准。

### 1.4 理解与生成模型

- 推荐模型：多模态交互专有模型-**高速版**（响应快，闲聊陪伴）、**标准版**（指令遵循强，工作学习）、**风格化版**（角色扮演）。
- 百炼模型：Qwen3.7 / Qwen3.6 等系列，可选择快照版本（如 `Qwen3.6-Plus-2026-04-02`）；多模态交互应用还支持"我的模型"。
- 视觉版可选视觉理解均衡版/高级版，更多模型含 Qwen3.6-plus、Qwen3.5-plus、Qwen3.5-flash。

关闭文本模型开关时仅输出意图识别结果，不调用大模型生成回复；关闭意图识别则退化为纯闲聊。

## 二、关键参数

| 参数 | 取值/约束 |
| --- | --- |
| 提示词长度 | ≤ 8000 字，支持 `##` 分段与 `${变量名}` 变量 |
| 欢迎语 | ≤ 50 字符；语音交互应用暂不支持控制台设置 |
| 携带上下文轮数 | 1~30，设为 1 表示不参考历史对话 |
| 热词库 | 最多 50 个库，每库 ≤ 500 词 |
| 打断方式 | 任意语音打断（全双工）／点击打断（半双工）／长按对话（半双工，仅移动端） |
| 语义判停与拒识 | 可开关；全双工下收益明显，但会增加延迟 |
| 知识库引用变量 | `${documents}`，在提示词中输入 `/` 插入 |
| 对话变量 | 通过入参表单或 `biz_params` 传入；未传值的变量不进入模型 |
| 长期记忆 | 按应用隔离，同应用内按 `userid` 隔离 |
| 播报过滤 | 配置符号对（如 `[]`）过滤 TTS 中的表情/参数标记 |

热词优先级：**通过 API 传入热词后，控制台配置的热词不再生效**。另可通过接口上传词表做 ASR 结果即时纠错。

端侧算法：语音唤醒（默认唤醒词"小云"）、端侧 VAD、AEC 回声消除在 Android/iOS 可直接使用；定向拾音依赖麦克风阵列布局，其他芯片平台需联系商务定制或使用云端 VAD。

## 三、使用方式

### 3.1 控制台流程

1. 新建项目 → 选择应用类型与版本（也可从场景模板如"AI 眼镜"起步）。
2. 配置语音交互、理解与生成、技能、Agent 四部分。
3. 点击**立即运行**体验（需授权摄像头/麦克风，建议佩戴耳机）；页面展示端到端首包延迟。
4. 填写版本描述后**发布**，用应用唯一 ID 接入。发布后仍可改配置，未发布版本不影响线上。

详见 [应用体验与发布](../../raw/_short/multimodal-app-experience-and-publishing-c00810a5d3fe2b51.md)。

> **注意**：延迟口径在不同文档中表述不一致——数据看板定义为"语音识别结束 → 语音合成首字输出"（未接语音模型时为文本输入→文本首字），体验页描述为"ASR 识别出最后一个字 → TTS 播报第一个字"。二者语义接近但边界定义不同，做性能对比时需统一口径。

### 3.2 指令下发

系统指令覆盖亮度、音量、设备控制、屏幕、多媒体、应用开关等，勾选即生效；也支持自定义指令。回复模式二选一：

- **根据执行情况回复**（默认）：等待端侧返回成功/失败后生成回复。
- **自动回复**：下发指令的同时输出回复。

指令名与参数（如 `set_volume` 的 `number`/`to`/`for`）见 [指令列表](../../raw/_short/instruction-list-b092b14e53d39ced.md)。

### 3.3 接入百炼应用与三方 Agent

- 百炼应用：控制台"百炼应用 → 添加应用 → 应用模板/我的应用"，从应用广场（推荐 AI 硬件方案专区）复制模板后勾选接入，可配置触发/退出指令。参见 [百炼应用推荐模板](../../raw/_short/agent-template-0a908b95e324ab84.md)。
- 三方 Agent：基于 Google A2A 0.2.5 协议，先配置 AgentCard（`name`/`url`/`protocolVersion`/`capabilities`/`skills` 必填，输入输出当前仅 `text/plain`），再按 JSON-RPC 2.0 调用 `message/send` 或 `message/stream`（SSE）。安全策略目前支持 apiKey，通过 `X-API-KEY` Header 传递。详见 [三方Agent接入](../../raw/_short/multimodal-integration-a2a-9862d72fb0298480.md)。

两个可选协议扩展需在 `capabilities.extensions` 中声明 URI：

- **Protocol 扩展**：请求 `message.metadata` 携带 `user`/`device`/`location`/`userDefinedParams`/`commandResults`/`images`/`chatId`；返回可在最后一个 Artifact 的 `metadata.commands` 中下发端指令。见 [Protocol扩展](../../raw/_short/multimodal-integration-a2a-protocol-cc7032270d8398c9.md)。
- **Intent 扩展**：在扩展 `params.skills[].inputSchema`（结构同 MCP Tools）声明技能参数，由套件完成意图路由，请求中以 `metadata.intentInfos`（`intent` + `slots`）注入。见 [Intent扩展](../../raw/_short/multimodal-integration-a2a-intent-c31b4ac77d266ee3.md)。

### 3.4 全球加速

将默认域名 `dashscope.aliyuncs.com` 替换为 `multimodal-dialog-esa.aliyuncs.com`：

- WebSocket：`wss://multimodal-dialog-esa.aliyuncs.com/api-ws/v1/inference`
- HTTP：`https://multimodal-dialog-esa.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`

Java 设 `Constants.baseWebsocketApiUrl`；Python 设 `dashscope.base_websocket_api_url` 或在 `MultiModalDialog(url=...)` 单次指定；Android/iOS 在构造 `MultiModalDialog` 时传 `url`；RTOS 需 SDK ≥ 1.1.0，调用 `c_mmi_get_wss_host_global()` 等接口取连接参数。完整示例见 [全球加速服务使用说明](../../raw/_short/global-acceleration-service-feefc827a3784c11.md)。

### 3.5 对话日志

全量日志需开通阿里云事件总线（免费），地域北京，默认投递到 `default` 总线。事件源 `acs.multimodal`，事件类型 `multimodal:Dialogue:ChatLogPush`，目标可选 RocketMQ、SLS、日志服务、数据库、飞书、企业微信等。事件 `id` 与日志 `requestId` 一致，可用于追踪；`data` 含 `input`/`output`（JSON 字符串）、`sessionId`、`code`/`message`。配置步骤见 [对话日志接入](../../raw/_short/multimodal-chatlog-b3587e3ffa47b6c4.md)。

## 四、限制与注意事项

**多语言**（详见 [多语言对话](../../raw/_short/multi-language-dialogue-eeb6b14d37c9422b.md)）：

- 仅支持单一语种对话，**不支持多语种混合**（中英混说除外）。需要多语言的设备须为每种语言单独建应用，通过系统设置切换应用 ID。
- 中文全功能可用；英语支持联网搜索、知识库、语义拒识判停、承接语等；法德西意俄葡韩日泰印尼马来及粤语**暂不支持联网搜索**，且这些语种 ASR **不支持热词**。
- 越南语、菲律宾语、阿拉伯语、印地语、土耳其语等语种 TTS 需接入三方模型；语音交互应用仅支持中文与英语。
- 多语言计费逻辑与中文一致。

**其他约束**：

- 视觉版不支持知识库；语音交互轻量版不支持意图识别/工具调用/Agent；语音交互应用不支持实时视频对话。
- 关闭意图识别后，工具、Agent、联网搜索、承接语等语义能力全部失效。
- 开启语义判停与拒识会增加对话延迟，需权衡。
- 百炼自建业务应用的费用不含在多模态套件计费内，需与百炼平台另行结算；涉及第三方服务的费用由第三方决定。
- 数据看板可查看对话次数、平均延迟、license 激活与消耗，支持按时间范围与应用 ID 筛选。

## 来源文档

- [使用指南](../../raw/application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-guidelines.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-guidelines)
- [应用创建](../../raw/_short/multimodal-app-creation-ef194a004f7549d5.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-creation)
- [应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-configuration)
- [应用体验与发布](../../raw/_short/multimodal-app-experience-and-publishing-c00810a5d3fe2b51.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-app-experience-and-publishing)
- [指令列表](../../raw/_short/instruction-list-b092b14e53d39ced.md) · [官网](https://help.aliyun.com/zh/model-studio/instruction-list)
- [多语言对话](../../raw/_short/multi-language-dialogue-eeb6b14d37c9422b.md) · [官网](https://help.aliyun.com/zh/model-studio/multi-language-dialogue)
- [对话日志接入](../../raw/_short/multimodal-chatlog-b3587e3ffa47b6c4.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-chatlog)
- [三方Agent接入](../../raw/_short/multimodal-integration-a2a-9862d72fb0298480.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a)
- [Protocol扩展](../../raw/_short/multimodal-integration-a2a-protocol-cc7032270d8398c9.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a-protocol)
- [Intent扩展](../../raw/_short/multimodal-integration-a2a-intent-c31b4ac77d266ee3.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-integration-a2a-intent)
- [全球加速服务使用说明](../../raw/_short/global-acceleration-service-feefc827a3784c11.md) · [官网](https://help.aliyun.com/zh/model-studio/global-acceleration-service)
- [百炼应用推荐模板](../../raw/_short/agent-template-0a908b95e324ab84.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-template)
- [音色列表](../../raw/_short/multimodal-timbre-list-e2334ea138f5640e.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-timbre-list)


