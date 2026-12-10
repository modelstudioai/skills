# agent development multimodal guidelines

多模态交互开发套件（Agent Studio for Hardware）用于构建"语音+实时视频"的实时对话应用，面向 AI 眼镜、耳机、玩具、学习机等软硬件场景。开发者在控制台按"语音交互 / 理解与生成 / 技能 / Agent"四部分自由组合模型与能力，调试后发布，再通过 API 或各端 SDK 以应用 ID 接入线上服务。本文汇总模型选型、关键参数、接入方式与限制。

## 应用类型与创建

在控制台**快速开始 → 新建项目**中选择类型（详见 [应用创建](../../raw/_short/multimodal-app-creation-ef194a004f7549d5.md)）：

| 类型 | 版本 | 能力范围 |
| --- | --- | --- |
| 多模态交互 | 全能版 | 语音与实时视频对话随时切换，支持插件、Agent |
| 多模态交互 | 视觉版 | 摄像头常开的纯视频通话，默认进入视频模式；指令/插件/Agent 可用，**不支持知识库、不提供语音对话** |
| 语音交互 | 全能版 | 意图识别、工具调用、联网搜索、多场景 Agent |
| 语音交互 | 轻量版 | 低价快速的语音闲聊，**不支持意图识别、工具调用、Agent** |

视觉版可在配置页选择视觉理解模型（推荐：视觉理解均衡版/高级版；更多模型：Qwen3.6-plus、Qwen3.5-plus、Qwen3.5-flash 等），也可直接使用"AI 眼镜"等场景模板。

应用管理在**我的项目**页，支持复制、删除；删除后线上服务立即不可用且不可恢复。数据看板提供对话次数、平均对话延迟、license 激活/消耗，延迟口径为"ASR 识别结束 → TTS 首字输出"（未接语音模型时为文本输入→文本首字）。

## 支持的模型

### 语音识别（ASR）

- Fun-ASR 实时语音识别（含 2026-02-28 快照，中英自由切换、方言覆盖）
- 通义千问 3-ASR-Flash-Realtime（高精度，多语种与方言）
- Paraformer 实时语音识别
- 多模态交互轻量版语音识别（低价）

除千问 3-ASR-Flash-Realtime 外均支持定制热词。

### 语音合成（TTS）

- CosyVoice 系列：v3-Flash（情感表达最佳）、v3-Plus（性价比高）、v3.5-Plus（声音设计/复刻最佳）、v3.5-Flash（复刻性价比高）、v2（音色丰富）
- Qwen-Audio-3.0-TTS-Plus / Flash（Flash 首包 <200ms）
- 通义千问 3-TTS-Flash-Realtime、instruct-Flash-Realtime、声音设计、声音复刻
- Sambert、多模态交互轻量版语音合成、多模态交互推荐 TTS
- 支持接入三方语音模型

音频输出一般为 pcm/wav/mp3/opus，采样率 8k~48k；千问 3-TTS-Flash-Realtime 仅 16k/24k/48k，千问-TTS 仅 24k pcm。专有音色如 `longhuohuo_v3`、`longwangwang_v3`、`longchuanshu_v3` 适用于儿童陪伴与方言场景，完整 voice 取值见 [音色列表](../../raw/_short/multimodal-timbre-list-e2334ea138f5640e.md)。

> **注意**：[音色列表](../../raw/_short/multimodal-timbre-list-e2334ea138f5640e.md) 尚未收录应用配置中已上线的 CosyVoice-v3.5-Plus / v3.5-Flash，且将"千问 3-TTS-Flash-Realtime"标为不支持声音复刻——复刻需改用独立的"千问 3-TTS-声音复刻"模型。选型时以控制台实际可选项为准。

### 文本/多模态理解模型

- 专有模型：高速版（响应快，闲聊陪伴）、标准版（指令遵循强，工作学习）、风格化版（角色扮演）
- 百炼模型：Qwen3.7 / Qwen3.6 系列、DeepSeek 等，可选快照版本（如 Qwen3.6-Plus-2026-04-02）；多模态应用还支持"我的模型"
- 关闭文本模型开关时，仅输出意图识别结果，不调用大模型生成回复

## 关键参数

| 参数 | 取值/约束 | 说明 |
| --- | --- | --- |
| 热词库 | 最多 50 个库，每库 500 词 | 控制台配置或 API 传入；**API 传入后控制台热词失效** |
| 提示词 | ≤ 8000 字 | 支持 `##` 分段、`${变量名}` 插值 |
| 自定义变量 | 变量名/描述/默认值 | 通过入参表单或 `biz_params` 传值 |
| 欢迎语 | ≤ 50 字符 | 未设置则需用户先开口 |
| 携带上下文轮数 | 1~30 | 设为 1 表示不参考历史 |
| 知识库引用 | `${documents}` | 提示词中输入 `/` 插入 |
| 打断方式 | 任意语音（全双工）/点击/长按（半双工） | 长按仅移动端 |
| TTS 播报过滤 | 符号对，如 `[]` | 过滤 `[smile]` 等非播报内容 |

其他开关：语义判停与拒识（减少误打断/误唤醒，全双工收益更大，但会增加延迟）、对话承接语（长耗时场景自动填充等待话术）、长期记忆（按 `userId` 隔离，应用间也隔离）、联网搜索、端侧算法（唤醒词"小云"、VAD、AEC、定向拾音，移动端开箱可用，其他芯片平台需定制）。

完整配置项参见 [应用配置](../../raw/_short/multimodal-app-configuration-8919f99b339e17da.md)。

> **注意**：语音交互应用暂不支持在控制台设置欢迎语；视觉版应用不支持知识库。

## 使用方式

### 1. 配置 → 体验 → 发布

配置完成后点击**立即运行**在右侧体验区调试（需授权摄像头/麦克风，建议戴耳机在安静环境测试）。控制台显示端到端首包延迟（ASR 末字 → TTS 首字）。确认效果后点击**发布**并填写版本描述，配置才对线上生效；发布后继续修改的草稿不影响线上。流程见 [应用体验与发布](../../raw/_short/multimodal-app-experience-and-publishing-c00810a5d3fe2b51.md)。

### 2. 接入百炼应用与三方 Agent

- **百炼应用**：控制台"百炼应用 → 添加应用"，可从应用广场（推荐 AI 硬件方案专区）复制模板后在"我的应用"中勾选，并配置触发/退出指令。典型模板：拍照搜题、英语口语练习搭子、食物卡路里、身体指标分析等。
- **三方 Agent**：基于 Google A2A 0.2.5 协议，提供 AgentCard（`name`/`url`/`protocolVersion`/`capabilities`/`skills` 等），输入输出当前仅 `text/plain`；`capabilities.streaming=true` 时走 `message/stream`（SSE），否则 `message/send`；安全策略支持 apiKey，请求头为 `X-API-KEY`。详见 [三方Agent接入](../../raw/_short/multimodal-integration-a2a-9862d72fb0298480.md)。

两个可选协议扩展，通过在 `capabilities.extensions` 中声明对应 URI 启用：

- **Protocol 扩展**（URI: `.../multimodal-integration-a2a-protocol`）：请求 `message.metadata` 中注入 `user`、`device`、`location`、`userDefinedParams`、`commandResults`、`images`、`chatId`；返回时在最后一个 Artifact 的 `metadata.commands` 中下发端侧指令（`name`/`params`/`commandRequestId`）。
- **Intent 扩展**（URI: `.../multimodal-integration-a2a-intent`）：在扩展 `params.skills[].inputSchema`（结构同 MCP Tools）声明技能参数，由套件完成意图路由，请求中以 `metadata.intentInfos[].intent/slots` 注入技能 ID 与归一化参数。

### 3. 端侧指令

系统指令覆盖亮度、音量、设备控制、屏幕、多媒体、应用开关等，勾选即生效，例如 `set_volume(number=50, for=媒体)`、`open_app(app_name=微信)`、`check_battery`。回复模式二选一：**根据执行情况回复**（等端侧成功/失败再生成话术）或**自动回复**（下发同时输出）。支持自定义指令与自定义下发名，列表见 [指令列表](../../raw/_short/instruction-list-b092b14e53d39ced.md)。

### 4. 全球加速接入

将默认域名 `dashscope.aliyuncs.com` 替换为 `multimodal-dialog-esa.aliyuncs.com`：

- WebSocket：`wss://multimodal-dialog-esa.aliyuncs.com/api-ws/v1/inference`
- HTTP：`https://multimodal-dialog-esa.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`

```python
# 全局生效（初始化 SDK 前设置）
dashscope.base_websocket_api_url = "wss://multimodal-dialog-esa.aliyuncs.com/api-ws/v1/inference"
```

Java 设置 `Constants.baseWebsocketApiUrl`；Android/iOS 在构造 `MultiModalDialog` 时传入 `url`；RTOS 需 SDK ≥ 1.1.0，调用 `c_mmi_get_wss_host_global()` 等接口获取连接参数。详见 [全球加速服务使用说明](../../raw/_short/global-acceleration-service-feefc827a3784c11.md)。

### 5. 对话日志落库

全量对话日志通过阿里云事件总线 EventBridge 投递：在配置页"存储地址"处开通事件总线（免费，地域北京，默认 `default` 总线），创建事件规则，事件源 `acs.multimodal`、事件类型 `multimodal:Dialogue:ChatLogPush`，目标可选 RocketMQ、SLS、数据库、飞书/企业微信等。日志 `data` 含 `requestId`、`sessionId`、`input`、`output`、`code`、`message`；事件 ID 与 `requestId` 一致，可用于事件追踪。参见 [对话日志接入](../../raw/_short/multimodal-chatlog-b3587e3ffa47b6c4.md)。

## 多语言支持

- 中文（普通话）：全部功能可用。
- 英语：支持联网搜索、知识库、语义拒识判停、承接语、指令/插件/MCP/Agent。
- 日、韩、法、德、西、意、俄、葡、泰、印尼、马来、粤语：支持闲聊与知识问答、指令/插件/MCP/Agent，**暂不支持联网搜索**。
- 越南语、菲律宾语、阿拉伯语、印地语、土耳其语等：ASR 可用，TTS 需接入三方模型。
- 非中英语种的 ASR **不支持热词**。

选型建议：中文/英语优先 Fun-ASR 或千问 3-ASR-Flash-Realtime，TTS 推荐 CosyVoice-v3-Flash（龙安欢）；日韩及欧洲语系推荐千问 3-TTS-Flash-Realtime（芊悦）。完整矩阵见 [多语言对话](../../raw/_short/multi-language-dialogue-eeb6b14d37c9422b.md)。

> **注意**：应用配置页称"如需多语言自由对话能力，选择默认的中文即可"，而多语言文档明确"仅支持单一语种对话，不支持多语种混合（中英混说除外）"。若需在一台设备上提供多语种，应为每种语言单独建应用，通过系统设置切换应用 ID。

## 限制与注意事项

- 轻量版语音应用不支持意图识别、工具调用与 Agent；关闭意图识别后仅闲聊，不触发工具/Agent/搜索/承接语。
- 视觉版不支持知识库与语音对话；语音交互应用不支持实时视频。
- 每轮未传值的对话变量不会输入模型；API 传入热词会覆盖控制台热词配置。
- 开启语义判停与拒识可能增加对话延迟，需权衡体验与响应速度。
- 删除应用不可恢复，且会导致线上服务不可用。
- 多模态套件计费不含在百炼自建应用产生的费用，第三方服务费用由第三方决定；全球加速单独计费。

> **注意**：对话日志文档正文说明事件总线地域为"北京"，但示例日志中的 `aliyunregionid`/`subject` 为 `cn-hangzhou`，接入时请以控制台实际跳转的地域为准。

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


