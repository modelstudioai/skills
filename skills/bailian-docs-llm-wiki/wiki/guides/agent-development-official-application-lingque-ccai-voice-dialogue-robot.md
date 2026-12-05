# agent development official application lingque ccai voice dialogue robot

伶鹊 CCAI-语音对话机器人（文档中亦称"通义晓蜜 CCAI-语音对话机器人"）是百炼应用广场提供的官方应用，通过 Prompt 构建模式快速搭建具备大模型对话、语音播报（TTS）、语音转写（ASR）能力的实时语音交互机器人。开发者可在控制台完成配置与拨打测试，也可通过 `BailianVoiceBot/2025-01-01` OpenAPI 管理应用、变量、热词、克隆音及三方语音引擎，并借助 MQ 订阅接收通话事件。本文汇总其支持能力、关键参数、接入方式与限制。

## 产品能力与支持的模型

### 对话模型（NLU）

Prompt 构建模式下可选的对话模型为 **通义千问-Plus、通义千问-Max、通义千问-Turbo**（见 [语音对话机器人操作指南](../../raw/_short/operation-guide-341a932f019348c8.md)）。程序化获取可用模型列表使用 `ListNluModels`，返回结构为 `{Id, Name}`，例如 `qwen-plus` / 通义千问-Plus。应用的 NLU 引擎标识为 `PROMPTS`。

> **注意**：[语音对话机器人产品概述](../../raw/_short/product-0verview-904083736bb27a58.md) 仅笼统描述"支持多种模型选择"，未列出具体型号；实际可选范围以操作指南和 `ListNluModels` 接口返回为准。

### 语音引擎与音色

| 维度 | 取值 | 说明 |
| --- | --- | --- |
| TTS 引擎 `NlsEngine` | `BAILIAN`、`VOLC`（豆包）、`IFLYTEK`（科大讯飞） | 见 `ListVoices` 枚举 |
| ASR 引擎 `NlsEngine` | `ALIYUN` 等 | 见 `CreateApplicationVersion` 的 `TranscriberConfig` |
| 调用方式 `NlsAccessType` | `MANAGED`（平台托管）、`PROVIDED`（自带三方凭证） | 三方凭证通过 VoiceAccessProfile 管理 |
| 内置音色示例 | 龙小夏 V2（温柔女声）、龙小夏、Cherry | `ListVoices` 分页查询，`PageSize` 固定 1000 |
| 克隆音模型 | `CosyVoice`（口音还原相似度高、韵律流畅）、`QwenVc` | `ListCloneVoiceModels` / `CreateCloneVoice` |

其他辅助能力：

- **背景音**：`ListBackgroundMusics` 返回预置背景音（如"办公氛围"）。
- **热词**：提升 ASR 对专业术语的识别率，词表格式为 `{"词语":"权重"}`，如 `{"苹果":"2","香蕉":"3"}`。
- **TTS 试听**：`PreviewVoice` 可在不发起通话的情况下合成试听音频。

## 关键参数

### 语音与对话配置

| 参数 | 取值范围 | 说明 |
| --- | --- | --- |
| 音量 `Volume` | 0～100 | 值越大越响亮，默认示例 50 |
| 语速 `SpeechRate` | -500～500 | 值越大语速越快 |
| 音调 `PitchRate` | -500～500 | 值越大音调越高昂 |
| 静默超时 | 1～60 秒 | 用户超过该时长未回复时播报静默话术 |
| 并发 `Concurrency` | integer | 应用级并发设置，通过 `UpdateApplication` 修改 |

### 指令与变量

- **指令模板**：官方预置通用场景、服务满意度调研、家电上门安装预约、游戏福利推送介绍四种模板，支持完全自定义。
- **变量占位符**：在指令中以 `${xxx}` 形式插入，运行时传入实际值；变量本身通过 CreateVariable / ListVariable / UpdateVariable / DeleteVariable 管理（含 `Name`、`DisplayName`、`Description`）。
- **特殊指令**：话术中支持 `#[...]` 形式的控制指令，当前仅支持挂机指令 `#[HangUp]`，需引导模型在回复中原样输出。

### 三方语音凭证（VoiceAccessProfile）

按引擎填写不同字段（见 [CreateVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-createvoiceaccess-15fc791559669311.md)）：

| 引擎 | 必填字段 |
| --- | --- |
| 豆包（VOLC） | `AppKey`、`AccessKey` |
| 科大讯飞（IFLYTEK） | `AppId`、`ApiKey`、`ApiSecret` |
| 百炼（BAILIAN） | `ApiKey` |

`AsrAppKey`、`TtsApiKey` 字段当前标注"暂无使用"，请勿依赖。

## 使用方式

### 控制台流程

1. **开通**：应用广场 → 全部应用 → 通义晓蜜 CCAI-语音对话机器人 → 立即开通。
2. **创建应用**：我的应用 → 创建应用，填写名称与描述后进入调试窗口。
3. **配置**：选择模型、编写/选择指令模板、配置变量、音色与音量语速音调、静默超时。
4. **测试**：点击"拨打"按钮发起软电话测试。
5. **发布**：点击"发布"，提示"发布成功"即生效。
6. **观测**：我的应用中查看调用量报表——当天按小时曲线、日期区间按天曲线，含总 Token / 输入 Token / 输出 Token 三条线。

### OpenAPI 接入

产品代码 `BailianVoiceBot`，版本 `2025-01-01`，RPC 签名风格，请求方式为 POST。建议直接使用[多语言预置 SDK](https://api.aliyun.com/api-tools/sdk/BailianVoiceBot?version=2025-01-01)，或在 OpenAPI Explorer 中在线调试并生成示例代码；自签名对接复杂度高（官方估计约 5 个工作日），建议先联系技术支持（钉钉群 147535001692）。详见 [API概览](../../raw/_short/api-bailianvoicebot-2025-01-01-overview-77158f70e4ded133.md)。

API 按功能分组（完整清单见 [API目录](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-a3e0aaebf3254205.md)）：

| 分组 | 主要接口 |
| --- | --- |
| 通话与数据通道 | `BridgeWebCall`（软电话测试通话）、`GetDataChannelCredential`、`GenerateFileUploadParams`（文件上传参数，用于克隆音音频、热词压缩包） |
| 应用管理 | `CreateApplication` / `GetApplication` / `ListApplications` / `UpdateApplication` / `DeleteApplication`；版本流：`CreateApplicationVersion` → `UpdateApplicationVersion` → `PublishApplicationVersion` |
| 资源查询 | `ListNluModels`、`ListVoices`、`ListBackgroundMusics`、`PreviewVoice` |
| 变量管理 | `CreateVariable` / `ListVariable` / `UpdateVariable` / `DeleteVariable` |
| 热词管理 | `CreateVocabulary` / `GetVocabulary` / `ListVocabulary` / `UpdateVocabulary` / `DeleteVocabulary` / `ImportVocabulary` / `ExportVocabulary` |
| 克隆音管理 | `CreateCloneVoice`（上传 wav + 指定 Model）/ `ListCloneVoice`（可按 `Draft`/`Published` 状态过滤）/ `UpdateCloneVoice` / `DeleteCloneVoice` / `ListCloneVoiceModels` |
| 三方语音配置 | `ListVoiceEngines` / `CreateVoiceAccessProfile` / `ListVoiceAccessProfile` / `UpdateVoiceAccessProfile` / `DeleteVoiceAccessProfile` |
| MQ 消息订阅 | `UpdateSubscription` / `GetSubscription` / `DisableSubscription` |

绝大多数接口以 `BusinessUnitId`（百炼业务空间 ID，形如 `llm-xxxxxxxx`）作为租户隔离参数；分页接口统一使用 `PageNumber` / `PageSize`。

### MQ 事件订阅

通过 `UpdateSubscription` 将通话事件推送到自有 RocketMQ（支持 `ROCKET_MQ_4` / `ROCKET_MQ_5`），可订阅事件：

| 事件 | 含义 |
| --- | --- |
| `Established` | 接通 |
| `Released` | 通话结束 |
| `RecordingReady` | 录音就绪 |
| `CdrReady` | 话单生成 |
| `LabelReady` | 标签生成 |

RocketMQ 4 需提供 `Endpoint`、`Topic`、`ProducerId`；RocketMQ 5 额外需要 `UserName`、`Password`、`MqInstanceId`。参数细节见 [UpdateSubscription - 更新订阅信息](../../raw/_short/api-bailianvoicebot-2025-01-01-updatesubscriptio-60509edb5ab772d9.md)。

### RAM 授权

RamCode 为 `bailianvoicebot`，授权粒度为**操作级**，所有 Action 的资源类型均为"全部资源"（`*`），不支持资源级授权。Action 命名规则为 `bailianvoicebot:<API名>`，例如 `bailianvoicebot:BridgeWebCall`、`bailianvoicebot:CreateApplication`。生产环境应使用仅授予所需 Action 的 RAM 用户 AccessKey，遵循最小权限原则，避免使用主账号密钥。

## 计费

依据 [伶鹊CCAI-语音对话机器人产品计费说明](../../raw/_short/billing-information-lingque-ccai-voice-dialogue--3055defccb38d6ed.md)：

- 免费开通，仅开通不使用不产生费用；
- **按实际通话时长按量付费：0.1 元/分钟**；
- 账单明细前往阿里云"费用与成本"控制台查询。

## 限制与注意事项

- **控制台测试不支持变量传入**：`${xxx}` 变量只能在 API 调用链路中注入，控制台拨打测试无法验证变量替换效果。
- **`ListVoices` 的 `PageSize` 固定为 1000**，不可修改。
- **特殊指令目前仅有 `#[HangUp]`**，其他控制指令暂未开放。
- **克隆音需先上传音频文件**：通过 `GenerateFileUploadParams` 获取上传信息，再以 `FileKey`（如 `voice_clone/xxx.wav`）调用 `CreateCloneVoice`；热词批量导入同理（zip 包）。
- **部分接口文档存在模板残留**：如 `CreateVocabulary`、`CreateVoiceAccessProfile` 标题写作"创建实例"，`DeleteVocabulary`、`DeleteCloneVoice` 写作"删除场景"，`ListVocabulary`、`GetVocabulary`、`ListCloneVoice` 写作"获取实例详情"，实际语义以接口名和参数为准。

> **注意**：多个接口的"正常返回示例"中 `Message` 字段为 `Instance llm-xxx does not exist.` 之类的错误文案，这是文档示例数据问题，并非成功响应的真实内容；判断成功请以 `Code == "OK"` 且 `HttpStatusCode == 200` 为准。

> **注意**：同一批文档中 `BusinessUnitId` 等参数的"必填"标记不一致——例如 `UpdateVariable`、`UpdateVocabulary`、`DeleteApplication` 标为必填，而 `CreateVariable`、`DeleteVariable`、`CreateVocabulary` 等标为可选。从接口语义看该参数用于定位业务空间，建议**始终显式传入**，不要依赖"可选"标记。

> **注意**：产品名称在不同文档中混用"伶鹊 CCAI"与"通义晓蜜 CCAI"（入口页与计费用前者，概述与控制台路径用后者），指向同一产品；检索控制台入口时请以"通义晓蜜CCAI-语音对话机器人"为准。

## 来源文档

- [官方应用-伶鹊CCAI-语音对话机器人](../../raw/_short/official-application-lingque-ccai-voice-dialogue-87d810de69596730.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-lingque-ccai-voice-dialogue-robot)
- [语音对话机器人产品概述](../../raw/_short/product-0verview-904083736bb27a58.md) · [官网](https://help.aliyun.com/zh/model-studio/product-0verview)
- [伶鹊CCAI-语音对话机器人产品计费说明](../../raw/_short/billing-information-lingque-ccai-voice-dialogue--3055defccb38d6ed.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-information-lingque-ccai-voice-dialogue-robot)
- [语音对话机器人操作指南](../../raw/_short/operation-guide-341a932f019348c8.md) · [官网](https://help.aliyun.com/zh/model-studio/operation-guide)
- [API概览](../../raw/_short/api-bailianvoicebot-2025-01-01-overview-77158f70e4ded133.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-overview)
- [API参考](../../raw/_short/api-reference-chat6-710599d481f3e291.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-chat6)
- [授权信息](../../raw/_short/api-bailianvoicebot-2025-01-01-ram-4713103d26ee7c45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-ram)
- [API目录](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-a3e0aaebf3254205.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir)
- [MQ消息订阅配置](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-mq-message-su-7a9c10d5b3f73d74.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-mq-message-subscription-configuration)
- [UpdateSubscription - 更新订阅信息](../../raw/_short/api-bailianvoicebot-2025-01-01-updatesubscriptio-60509edb5ab772d9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatesubscription)
- [GetSubscription](../../raw/_short/api-bailianvoicebot-2025-01-01-getsubscription-bc2d89609963ed9f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getsubscription)
- [变量管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-variable-mana-af8af34f5ca75e40.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-variable-management)
- [DisableSubscription](../../raw/_short/api-bailianvoicebot-2025-01-01-disablesubscripti-f22896c4b14c0b95.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-disablesubscription)
- [DeleteVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevariable-7c5271aa15639a44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevariable)
- [ListVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-listvariable-462f64578d59af69.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvariable)
- [UpdateVariable - 更新变量](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevariable-b80bd228277646f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevariable)
- [CreateVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-createvariable-d1308d6ebe89c76f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvariable)
- [三方语音配置](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-three-way-voi-178337299da7c814.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-three-way-voice-configuration)
- [ListVoiceEngines - 获取三方语音引擎列表](../../raw/_short/api-bailianvoicebot-2025-01-01-listvoiceengines-98d143cebd47d7e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvoiceengines)
- [UpdateVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevoiceaccess-275b3f4aa3b62c8f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevoiceaccessprofile)
- [ListVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-listvoiceaccesspr-b2d8f87a2cf31303.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvoiceaccessprofile)
- [DeleteVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevoiceaccess-0720f5024c08aaff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevoiceaccessprofile)
- [热词管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-hot-word-mana-01409403a2eca9db.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-hot-word-management)
- [CreateVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-createvoiceaccess-15fc791559669311.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvoiceaccessprofile)
- [ImportVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-importvocabulary-3077594317ee2467.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-importvocabulary)
- [ListVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-listvocabulary-01d0a1445904e554.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvocabulary)
- [UpdateVocabulary - 更新热词](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevocabulary-87dfb4e4e91641d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevocabulary)
- [ExportVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-exportvocabulary-b749fae412983446.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-exportvocabulary)
- [GetVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-getvocabulary-fe02b4db6537645d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getvocabulary)
- [DeleteVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevocabulary-997e231c7b3790ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevocabulary)
- [克隆音管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-clone-tone-ma-15c36b38ca385ad1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-clone-tone-management)
- [CreateVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-createvocabulary-3e19496a7be85c91.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvocabulary)
- [ListCloneVoiceModels](../../raw/_short/api-bailianvoicebot-2025-01-01-listclonevoicemod-266c15dd2f6bef8e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listclonevoicemodels)
- [DeleteCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-deleteclonevoice-727cffde29a328a2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deleteclonevoice)
- [UpdateCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-updateclonevoice-0e5b3e30598f9fba.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updateclonevoice)
- [ListCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-listclonevoice-b52c319e14d63ca5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listclonevoice)
- [应用管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-application-m-dd31dc5a4da4f315.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-application-management)
- [CreateCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-createclonevoice-7b39a48a8f79b3b1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createclonevoice)
- [DeleteApplication](../../raw/_short/api-bailianvoicebot-2025-01-01-deleteapplication-9b84e9b87fd151d3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deleteapplication)
- [ListNluModels](../../raw/_short/api-bailianvoicebot-2025-01-01-listnlumodels-3666b64a51e391c7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listnlumodels)
- [PreviewVoice - TTS合成试听](../../raw/_short/api-bailianvoicebot-2025-01-01-previewvoice-3dde56b04f55b657.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-previewvoice)
- [ListBackgroundMusics](../../raw/_short/api-bailianvoicebot-2025-01-01-listbackgroundmus-fe993b4c2242eae6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listbackgroundmusics)
- [ListVoices](../../raw/_short/api-bailianvoicebot-2025-01-01-listvoices-e1924082f3684eeb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvoices)
- [UpdateApplication - 修改语音机器人应用](../../raw/_short/api-bailianvoicebot-2025-01-01-updateapplication-b5590f3e1b8177a1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updateapplication)
- [ListApplications](../../raw/_short/api-bailianvoicebot-2025-01-01-listapplications-4a71f51cfc7fc8ed.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listapplications)
- [CreateApplicationVersion](../../raw/_short/api-bailianvoicebot-2025-01-01-createapplication-0010e1d19b940395.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createapplicationversion)
- [GetApplication](../../raw/_short/api-bailianvoicebot-2025-01-01-getapplication-ed15e755cb168597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getapplication)
- [CreateApplication](../../raw/_short/api-bailianvoicebot-2025-01-01-createapplication-accebf2655f77566.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createapplication)
- [UpdateApplicationVersion](../../raw/_short/api-bailianvoicebot-2025-01-01-updateapplication-396d3974205b9979.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updateapplicationversion)
- [BridgeWebCall](../../raw/_short/api-bailianvoicebot-2025-01-01-bridgewebcall-bf1bdc82d4be852a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-bridgewebcall)
- [PublishApplicationVersion](../../raw/_short/api-bailianvoicebot-2025-01-01-publishapplicatio-5650857b5047bf77.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-publishapplicationversion)
- [GetDataChannelCredential](../../raw/_short/api-bailianvoicebot-2025-01-01-getdatachannelcre-c91633cfe2d6898e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getdatachannelcredential)
- [GenerateFileUploadParams](../../raw/_short/api-bailianvoicebot-2025-01-01-generatefileuploa-7b5767898dfce792.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-generatefileuploadparams)
- [版本说明](../../raw/_short/api-bailianvoicebot-2025-01-01-changeset-68ad8693f0eaddf5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-changeset)


