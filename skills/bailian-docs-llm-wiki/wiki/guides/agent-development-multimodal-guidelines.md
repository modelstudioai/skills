# agent development multimodal guidelines

多模态交互开发套件（Agent Studio for Hardware）面向 AI 眼镜、耳机、学习机、玩具等软硬件设备，提供实时"视频+语音"或纯语音对话能力。开发者在控制台创建应用、自由组合 ASR/TTS/文本模型与技能，发布后通过唯一应用 ID 经 API 或 SDK 接入线上服务。本文汇总应用类型、关键配置参数、三方 Agent 集成方式及主要限制。

## 应用类型与创建

在 [Agent Studio for Hardware](https://agent.console.aliyun.com/agent-for-hardware/multimodal#/ads) 的**快速开始**页面新建项目，按业务需求选择类型。详见[应用创建](../../raw/_short/multimodal-app-creation-ef194a004f7549d5.md)。

| 应用类型 | 版本 | 能力范围 |
| --- | --- | --- |
| 多模态交互 | 全能版 | 语音与实时视频对话随时切换，支持插件、Agent |
| 多模态交互 | 视觉版 | 摄像头常开的纯视频通话，默认进入视频模式；支持指令、插件、Agent；**不支持知识库** |
| 语音交互 | 全能版 | 意图识别、工具调用、联网搜索、多场景 Agent；**不支持实时视频** |
| 语音交互 | 轻量版 | 低价快速语音闲聊；**不支持意图识别、工具调用、Agent** |

视觉版可选视觉理解均衡版/高级版，或 Qwen3.6-plus、Qwen3.5-plus、Qwen3.5-flash 等多模态模型。也可直接使用**场景模板**（如 AI 眼镜）。

应用管理在**我的项目**页面完成，支持复制、删除。**删除后不可恢复，且对应线上服务立即失效**。数据看板可查看对话次数、平均延迟、license 激活与消耗；单轮延迟口径为"ASR 识别结束 → TTS 首字输出"，未接语音模型时为"文本输入 → 文本首字输出"。

## 关键配置参数

完整配置项见[应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md)，分为语音交互、理解与生成、技能、Agent 四部分。

### 语音识别（ASR）

可选 Fun-ASR 实时语音识别（含 2026-02-28 快照）、通义千问 3-ASR-Flash-Realtime、Paraformer 实时语音识别、多模态交互轻量版语音识别。

- **热词**：除千问 3-ASR-Flash-Realtime 外均支持。最多 50 个热词库，每库最多 500 词。入口为应用概览页顶部**系统设置 → 热词库**。
- 通过 API 传入热词后，**控制台配置的热词不再生效**。
- 另有 ASR 结果即时纠错接口，可上传词表实时干预识别结果。

### 语音合成（TTS）

CosyVoice 系列（v2 / v3-Flash / v3-Plus / v3.5-Plus / v3.5-Flash）、Qwen-Audio-3.0-TTS-Plus/Flash、千问 3-TTS 系列（Flash-Realtime、instruct-Flash-Realtime、声音设计、声音复刻）、Sambert、轻量版及推荐 TTS。也支持接入三方语音模型。

选型要点参考[音色列表](../../raw/_short/multimodal-timbre-list-e2334ea138f5640e.md)：

- CosyVoice-v3-Flash：情感表达最佳；v3-Plus：独家音色、性价比高；v3.5-Plus：声音设计/复刻最佳；v2：音色丰富（70+）。
- Qwen-Audio-3.0-TTS-Flash：首包延时 < 200ms，适合低延迟交互。
- 采样率差异需注意：CosyVoice/Qwen-Audio 系列支持 8k~48kHz 与 pcm/wav/mp3/opus；千问 3-TTS-Flash-Realtime 仅 16k/24k/48kHz；Sambert 与轻量版仅 16k/48kHz、pcm/wav/mp3；千问-TTS 仅 24kHz + pcm。
- 套件专属音色如 `longhuohuo_v3`（男童）、`longwangwang_v3`、`longchuanshu_v3`（四川方言）、`longanhuan`（标杆女声）等，voice 值直接填入接口。
- **播报过滤**：配置符号对（如 `[]`）可让 TTS 跳过 `[smile]` 一类标记，避免读出参数。

> **注意**：[应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md)中列出的 CosyVoice-v3.5-Plus / v3.5-Flash 未出现在[音色列表](../../raw/_short/multimodal-timbre-list-e2334ea138f5640e.md)的模型表格中，后者可能尚未同步更新。以控制台实际可选项为准。

### 交互控制

- **打断方式**：任意语音打断（全双工）、点击打断（半双工）、长按对话（半双工，仅移动端）。
- **语义判停与拒识**：减少误打断/误唤醒，全双工下效果更明显，但**会增加对话延迟**。
- **端侧算法**：语音唤醒（默认唤醒词"小云"）、端侧 VAD、AEC 回声消除、定向拾音。Android/iOS 已内置，其他芯片平台需云端方案或联系商务定制；定向拾音依赖麦克风阵列布局。

### 理解与生成

- **意图识别**：关闭后仅剩闲聊，不再触发工具、Agent、联网搜索、承接语。
- **文本模型**：推荐专有模型三档——高速版（响应快，陪伴/玩具）、标准版（指令遵循强，穿戴/学习机）、风格化版（角色扮演）。也可选百炼 Qwen3.7 / Qwen3.6 系列及快照版本；多模态应用支持"我的模型"。**关闭文本模型开关则只输出意图识别结果，不生成回复**。
- **提示词**：上限 8000 字，支持 `##` 分段与 `${变量名}` 变量；自定义变量需配置变量名、描述、默认值，可通过入参表单或 `biz_params` 传值。
- **欢迎语**：最多 50 字符。语音交互应用暂不支持在控制台设置。
- **对话变量**：每轮注入天气、人物、位置等语音之外的信息；未传值的变量不会输入模型。
- **携带上下文轮数**：1~30，设为 1 表示不参考历史。
- **知识库**：关联百炼知识库后，在提示词中输入 `/` 插入 `${documents}` 变量。
- **长期记忆**：按 userid 维度生成记忆库，应用间与 userid 间均隔离；可通过长期记忆开放接口自定义策略。
- **对话承接语**：在联网搜索、拍照问答等高延迟场景自动生成过渡话术。

## 指令下发

系统指令由套件下发、端侧执行，勾选即生效，覆盖亮度、音量、设备控制、屏幕、多媒体、应用开关等类别。完整清单见[指令列表](../../raw/_short/instruction-list-b092b14e53d39ced.md)。

典型指令与参数：

- `set_volume`：`number`（音量值）、`to`（到/至/为）、`for`（系统/媒体/通话）
- `increase_brightness` / `decrease_brightness` / `set_brightness`：`number`、`to`；无参版本为 `*_default`
- `open_app` / `quit_app`：`app_name`
- `select`：`index`；`confirm`：`record`
- `next` / `previous` / `change`：`unit`

回复模式二选一：**根据执行情况回复**（默认，等端侧返回成功/失败后生成话术）或**自动回复**（下发指令同时输出）。自定义指令的下发名称默认与指令名一致，可手动修改。

## 使用方式

### 体验与发布

配置完成后点击**立即运行**体验，首次需授权摄像头/麦克风并创建 API Key（未授权需先授权）。开启语音交互可体验实时语音，关闭则为文本对话；多模态应用选择实时视频 Agent 后可体验视频对话。页面显示端到端首包延迟（ASR 末字 → TTS 首字）。确认效果后**发布**并填写版本描述，即可用应用唯一 ID 开发；发布后继续修改配置不影响线上服务。流程见[应用体验与发布](../../raw/_short/multimodal-app-experience-and-publishing-c00810a5d3fe2b51.md)。

### 接入百炼应用与模板

在配置页**百炼应用 → 添加应用 → 应用模板**跳转百炼应用广场（推荐 AI 硬件方案专区），复制模板后回到套件控制台从"我的应用"勾选添加，再配置名称、描述、触发/退出指令。典型模板包括拍照搜题、英语口语练习搭子、小初各科助教、食物卡路里、身体指标分析等，详见[百炼应用推荐模板](../../raw/_short/agent-template-0a908b95e324ab84.md)。

> **注意**：套件计费**不包含**您在百炼上自建业务应用产生的费用，该部分与百炼平台另行结算；涉及第三方服务的费用由第三方决定。

### 三方 Agent（A2A）

基于 Google A2A 0.2.5 规范集成，流程为配置 AgentCard → 调用 Agent，字段定义见[三方Agent接入](../../raw/_short/multimodal-integration-a2a-9862d72fb0298480.md)。

- AgentCard 必填 `name`、`description`、`url`（HTTPS，支持流式时自动追加 `/stream`）、`version`、`protocolVersion`、`capabilities`、`defaultInputModes`/`defaultOutputModes`（当前仅 `text/plain`）、`skills`（至少 1 项）。
- 鉴权目前支持 apiKey，请求头为 `X-API-KEY: <value>`。
- 调用方法：`message/stream`（SSE 流式）或 `message/send`（非流式），`jsonrpc` 固定 `"2.0"`。

两个可选扩展需在 `capabilities.extensions` 中声明对应 URI：

| 扩展 | URI 后缀 | 作用 |
| --- | --- | --- |
| Protocol | `multimodal-integration-a2a-protocol` | 请求 `message.metadata` 注入 user/device/location/userDefinedParams/commandResults/images/chatId；返回最后一个 Artifact 的 `metadata.commands` 下发端指令（`name`、`params[name/value/normValue]`、`commandRequestId`） |
| Intent | `multimodal-integration-a2a-intent` | 在 `params.skills[].inputSchema`（结构同 MCP Tools）声明技能参数，由套件做意图匹配，请求中注入 `metadata.intentInfos`（`intent` + `slots`） |

### 全球加速

将默认域名 `dashscope.aliyuncs.com` 替换为 `multimodal-dialog-esa.aliyuncs.com`，可降低网络延迟与 API 失败率：

- WebSocket：`wss://multimodal-dialog-esa.aliyuncs.com/api-ws/v1/inference`
- HTTP：`https://multimodal-dialog-esa.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`

各端写法（Java 设 `Constants.baseWebsocketApiUrl`；Python 设 `dashscope.base_websocket_api_url` 或构造 `MultiModalDialog` 时传 `url`；Android/iOS 构造时传 `url`；RTOS 需 SDK ≥ 1.1.0 并调用 `c_mmi_get_wss_host_global()`）见[全球加速服务使用说明](../../raw/_short/global-acceleration-service-feefc827a3784c11.md)。

### 对话日志

全量对话日志需借助阿里云事件总线 EventBridge（免费，地域北京，默认发送到 `default` 总线）。创建事件规则时事件源选 `acs.multimodal`、事件类型选 `multimodal:Dialogue:ChatLogPush`，目标可为 RocketMQ、SLS、数据库、飞书、企业微信等。日志 `data` 含 `requestId`、`sessionId`、`input`、`output`、`code`、`message`；**事件 ID 与 `requestId` 相同**，可用于事件追踪。详见[对话日志接入](../../raw/_short/multimodal-chatlog-b3587e3ffa47b6c4.md)。

## 多语言支持

语种能力矩阵与 ASR/TTS 选型建议见[多语言对话](../../raw/_short/multi-language-dialogue-eeb6b14d37c9422b.md)。

- **中文**：全部功能可用，多模态与语音应用均支持。
- **英语**：多模态与语音应用均支持，含联网搜索、语义拒识判停、承接语、知识库、指令、插件、MCP、Agent。
- **法德西意俄葡韩日泰印尼马来、粤语**：仅多模态应用；支持闲聊问答、指令、插件、MCP、Agent，**暂不支持联网搜索**，ASR **不支持热词**。
- **越南语、菲律宾语、阿拉伯语、印地语、土耳其语等**：ASR 可用（无热词），TTS 需接入三方模型。

关键约束：

- **仅支持单一语种对话，不支持多语种混合（中英混说除外）**。同一硬件要提供多语言，需为每种语言单独建应用，通过系统设置切换应用 ID。
- 上述语言计费逻辑与中文一致。
- 日韩及欧洲语种推荐千问 3-TTS-Flash-Realtime（音色芊悦）；中英推荐 CosyVoice-v3-Flash（龙安欢）。

> **注意**：[应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md)提到"如需多语言自由对话能力，选择默认的中文即可"，而[多语言对话](../../raw/_short/multi-language-dialogue-eeb6b14d37c9422b.md)明确"仅支持单一语种、不支持多语种混合（中英混说除外）"。两处表述口径不一致，实际多语种能力请以语言列表为准并在体验区验证。

## 限制与注意事项汇总

- 视觉版不支持知识库；语音交互应用不支持实时视频；轻量版不支持意图识别、工具调用与 Agent。
- 语音交互应用无法在控制台设置欢迎语。
- 提示词 8000 字、欢迎语 50 字符、上下文 1~30 轮、热词 50 库 × 500 词为硬上限。
- API 传入热词会覆盖控制台热词配置。
- 开启语义判停/拒识会增加延迟；高延迟场景建议配合对话承接语。
- 长期记忆按应用 + userid 隔离，跨应用不共享。
- 删除应用不可恢复且线上服务立即中断。
- 未发布的配置变更不影响线上；发布需填写版本描述。
- 测试建议佩戴耳机并在安静环境进行，以获得准确的延迟与打断体感。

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


