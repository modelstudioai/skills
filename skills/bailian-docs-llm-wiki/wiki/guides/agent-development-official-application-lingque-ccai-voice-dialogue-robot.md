# agent development official application lingque ccai voice dialogue robot

伶鹊CCAI-语音对话机器人（文档中亦称"通义晓蜜CCAI-语音对话机器人"）是百炼应用广场提供的官方应用，用于快速搭建支持大模型对话、语音播报（TTS）、语音转写（ASR）的实时语音交互机器人。开发者通过 Prompt 构建模式定义机器人人设与话术，配置音色后即可在控制台调试或通过 OpenAPI（`BailianVoiceBot/2025-01-01`）集成到自有业务系统。本文汇总产品能力、关键配置参数、API 使用方式及计费与限制事项。

## 产品能力概述

根据 [语音对话机器人产品概述](../../raw/_short/product-0verview-904083736bb27a58.md)，核心能力包括：

- **Prompt 构建模式**：通过结构化文本自定义机器人的人设、角色、技能、约束；内置官方指令模板，也支持完全自定义。
- **语音配置**：选择大模型音色模板，调节音量、语速、音调。
- **实时语音交互**：支持语音大模型实时对话，多端快速集成。
- **数据报表**：提供按时、按日的调用数据报表；账单需前往阿里云费用中心查询。

> **注意**：产品名称在不同文档中不一致——入口页与计费文档使用"伶鹊CCAI"，产品概述与操作指南使用"通义晓蜜CCAI"，两者指向同一应用，以控制台实际展示为准。

## 支持的模型与音色

### 对话模型（NLU）

[语音对话机器人操作指南](../../raw/_short/operation-guide-341a932f019348c8.md) 列出可选模型：**通义千问-Plus、通义千问-Max、通义千问-Turbo**。可通过 `ListNluModels` API 获取当前可用列表（返回示例中模型 ID 为 `qwen-plus`）。

### 语音引擎（ASR/TTS）

`ListVoices` / `PreviewVoice` 等 API 中的 `NlsEngine` 枚举值：

| 引擎标识 | 说明 |
| --- | --- |
| `BAILIAN` | 百炼自有语音引擎 |
| `VOLC` | 豆包（火山引擎），三方接入 |
| `IFLYTEK` | 科大讯飞，三方接入 |

`NlsAccessType` 区分调用方式：`MANAGED`（平台托管）与 `PROVIDED`（自带三方凭证）。三方接入需通过 `CreateVoiceAccessProfile` 配置凭证，详见 [三方语音配置](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-three-way-voi-178337299da7c814.md)：

- 豆包：必填 `AppKey`、`AccessKey`
- 科大讯飞：必填 `AppId`、`ApiKey`、`ApiSecret`
- 百炼：必填 `ApiKey`

### 音色与克隆音

- 预置大模型音色如"龙小夏V2（温柔女声）"、"龙小夏"等，通过 `ListVoices` 获取完整列表（`PageSize` 固定为 1000，不可修改）。
- 支持音色克隆：`CreateCloneVoice` 上传音频文件（`FileKey`，如 `voice_clone/xxx.wav`），克隆模型枚举值为 `CosyVoice`、`QwenVc`。克隆音有 `Draft` / `Published` 两种状态。
- 支持背景音配置（`ListBackgroundMusics`，如"办公氛围"）。

## 关键配置参数

机器人配置项及取值范围（来自操作指南与 `PreviewVoice` API，两处一致）：

| 参数 | 取值范围 | 说明 |
| --- | --- | --- |
| 音量（Volume） | 0～100 | 值越大声音越响亮 |
| 语速（SpeechRate） | -500～500 | 值越大语速越快 |
| 音调（PitchRate） | -500～500 | 值越大音调越高昂 |
| 静默超时 | 1～60 秒 | 用户超过该时长未回复时播报静默话术 |
| 并发数（Concurrency） | 整数 | 应用级并发设置，示例值 10 |

其他配置要点：

- **变量插入**：指令信息中用 `${xxx}` 语法引用变量；变量通过 `CreateVariable` / `UpdateVariable` / `ListVariable` / `DeleteVariable` 管理。
- **特殊指令**：话术中支持 `#[...]` 格式指令，目前仅支持挂机指令 `#[HangUp]`，需在 Prompt 中要求模型在回复中输出该指令。
- **热词管理**：支持创建/导入/导出热词表以提升 ASR 识别准确率，热词格式为词到权重的映射，如 `{"苹果":"2","香蕉":"3"}`（见 [CreateVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-createvocabulary-3e19496a7be85c91.md)）。

## 使用方式

### 控制台流程

1. **开通**：应用广场 → 全部应用 → 通义晓蜜CCAI-语音对话机器人 → 立即开通。
2. **创建应用**：我的应用 → 创建应用，填写应用名称与描述。
3. **配置机器人**：选择模型、指令模板（预置通用场景、服务满意度调研、家电上门安装预约、游戏福利推送四种）、语音与高级配置。
4. **测试**：点击"拨打"按钮发起软电话测试。
5. **发布**：点击"发布"，提示"发布成功"即生效。

> **注意**：控制台测试呼叫**不支持变量传入**，含 `${xxx}` 变量的话术需通过 API 通话链路验证。

### API 集成

OpenAPI 产品代号为 `BailianVoiceBot/2025-01-01`，采用 RPC 签名风格，提供多语言预置 SDK。据 [API概览](../../raw/_short/api-bailianvoicebot-2025-01-01-overview-77158f70e4ded133.md)，建议直接使用官方 SDK；自签名对接复杂度高（约需 5 个工作日），官方建议通过钉钉群（147535001692）获取指导。

主要 API 分组（完整清单见 [API目录](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-a3e0aaebf3254205.md)）：

| 分组 | 代表接口 | 用途 |
| --- | --- | --- |
| 通话 | `BridgeWebCall`、`GetDataChannelCredential` | 创建软电话测试通话、获取数据通道凭证 |
| 应用管理 | `CreateApplication`、`CreateApplicationVersion`、`PublishApplicationVersion`、`UpdateApplication`、`ListApplications`、`DeleteApplication` | 应用与版本的全生命周期管理 |
| 语音资源 | `ListVoices`、`PreviewVoice`、`ListBackgroundMusics`、`ListNluModels` | 查询音色/背景音/模型，TTS 试听 |
| 克隆音管理 | `CreateCloneVoice`、`ListCloneVoiceModels` 等 | 音色克隆 CRUD |
| 三方语音配置 | `CreateVoiceAccessProfile`、`ListVoiceEngines` 等 | 接入豆包/讯飞等三方引擎 |
| 变量管理 | `CreateVariable` 等 | 话术变量 CRUD |
| 热词管理 | `CreateVocabulary`、`ImportVocabulary`、`ExportVocabulary` 等 | 热词表 CRUD 与批量导入导出 |
| MQ 消息订阅 | `UpdateSubscription`、`GetSubscription`、`DisableSubscription` | 通话事件回调推送 |
| 文件上传 | `GenerateFileUploadParams` | 获取克隆音频/热词文件的上传参数 |

典型集成路径：`CreateApplication` → `CreateApplicationVersion`（配置 ASR/TTS/NLU）→ `PublishApplicationVersion` → `BridgeWebCall` 发起通话 → 通过 MQ 订阅接收事件。

**MQ 事件订阅**（[UpdateSubscription](../../raw/_short/api-bailianvoicebot-2025-01-01-updatesubscriptio-60509edb5ab772d9.md)）支持的事件类型：

- `Established`（接通）、`Released`（通话结束）、`RecordingReady`（录音就绪）、`CdrReady`（话单生成）、`LabelReady`（标签生成）
- `MqType` 支持 `ROCKET_MQ_4` / `ROCKET_MQ_5`；MQ4 必填 `Endpoint`、`Topic`、`ProducerId`，MQ5 额外必填 `UserName`、`Password`、`MqInstanceId`。

**鉴权**：RAM 代码为 `bailianvoicebot`，授权粒度为操作级（所有 Action 的资源类型均为"全部资源 `*`"，不支持资源级授权）。建议使用最小权限的 RAM 用户 AccessKey，避免使用主账号密钥。多数接口以 `BusinessUnitId`（百炼业务空间 ID，形如 `llm-xxxx`）作为必填或作用域参数。

## 计费

据 [伶鹊CCAI-语音对话机器人产品计费说明](../../raw/_short/billing-information-lingque-ccai-voice-dialogue--3055defccb38d6ed.md)：

- 免费开通，仅开通不使用不产生费用。
- **按实际通话时长按量付费：0.1 元/分钟**。
- 账单明细在阿里云费用与成本中心查询。

## 限制与注意事项

- 控制台调试不支持变量传入；变量功能需走 API 通话链路。
- 特殊指令目前仅支持 `#[HangUp]` 挂机指令。
- `ListVoices` 分页大小固定 1000，不可修改。
- RAM 授权仅支持操作级，无法按应用/资源实例做细粒度隔离。
- 调用量统计按小时上报：查当天显示小时曲线，查日期区间显示按天曲线（含总 Token / 输入 Token / 输出 Token）。

> **注意**：部分 API 文档存在描述与实际语义不符的情况，例如 `ListVocabulary`、`GetVocabulary`、`ListCloneVoice` 的简介写作"获取实例详情"，`DeleteVocabulary`、`DeleteCloneVoice` 写作"删除场景"，`CreateVocabulary`、`CreateVoiceAccessProfile` 写作"创建实例"。请以接口名与请求/返回参数为准，这些应为文档模板复用导致的笔误。

> **注意**：`CreateApplication` 文档中 `NluAccessType` 的说明列出枚举 `Managed`，但示例值为大写 `MANAGED`；其他接口（如 `ListVoices`）均使用大写枚举。建议统一传大写 `MANAGED`，如遇 `Parameter.Enumeration` 错误再核对最新文档。

## 来源文档

- [官方应用-伶鹊CCAI-语音对话机器人](../../raw/_short/official-application-lingque-ccai-voice-dialogue-87d810de69596730.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-lingque-ccai-voice-dialogue-robot)
- [语音对话机器人产品概述](../../raw/_short/product-0verview-904083736bb27a58.md) · [官网](https://help.aliyun.com/zh/model-studio/product-0verview)
- [伶鹊CCAI-语音对话机器人产品计费说明](../../raw/_short/billing-information-lingque-ccai-voice-dialogue--3055defccb38d6ed.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-information-lingque-ccai-voice-dialogue-robot)
- [语音对话机器人操作指南](../../raw/_short/operation-guide-341a932f019348c8.md) · [官网](https://help.aliyun.com/zh/model-studio/operation-guide)
- [API参考](../../raw/_short/api-reference-chat6-710599d481f3e291.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-chat6)
- [API概览](../../raw/_short/api-bailianvoicebot-2025-01-01-overview-77158f70e4ded133.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-overview)
- [授权信息](../../raw/_short/api-bailianvoicebot-2025-01-01-ram-4713103d26ee7c45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-ram)
- [API目录](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-a3e0aaebf3254205.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir)
- [MQ消息订阅配置](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-mq-message-su-7a9c10d5b3f73d74.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-mq-message-subscription-configuration)
- [UpdateSubscription - 更新订阅信息](../../raw/_short/api-bailianvoicebot-2025-01-01-updatesubscriptio-60509edb5ab772d9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatesubscription)
- [GetSubscription](../../raw/_short/api-bailianvoicebot-2025-01-01-getsubscription-bc2d89609963ed9f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getsubscription)
- [DisableSubscription](../../raw/_short/api-bailianvoicebot-2025-01-01-disablesubscripti-f22896c4b14c0b95.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-disablesubscription)
- [变量管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-variable-mana-af8af34f5ca75e40.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-variable-management)
- [ListVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-listvariable-462f64578d59af69.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvariable)
- [DeleteVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevariable-7c5271aa15639a44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevariable)
- [UpdateVariable - 更新变量](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevariable-b80bd228277646f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevariable)
- [CreateVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-createvariable-d1308d6ebe89c76f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvariable)
- [三方语音配置](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-three-way-voi-178337299da7c814.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-three-way-voice-configuration)
- [UpdateVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevoiceaccess-275b3f4aa3b62c8f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevoiceaccessprofile)
- [ListVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-listvoiceaccesspr-b2d8f87a2cf31303.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvoiceaccessprofile)
- [DeleteVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevoiceaccess-0720f5024c08aaff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevoiceaccessprofile)
- [CreateVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-createvoiceaccess-15fc791559669311.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvoiceaccessprofile)
- [热词管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-hot-word-mana-01409403a2eca9db.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-hot-word-management)
- [UpdateVocabulary - 更新热词](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevocabulary-87dfb4e4e91641d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevocabulary)
- [ListVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-listvocabulary-01d0a1445904e554.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvocabulary)
- [ImportVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-importvocabulary-3077594317ee2467.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-importvocabulary)
- [GetVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-getvocabulary-fe02b4db6537645d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getvocabulary)
- [ExportVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-exportvocabulary-b749fae412983446.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-exportvocabulary)
- [DeleteVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevocabulary-997e231c7b3790ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevocabulary)
- [CreateVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-createvocabulary-3e19496a7be85c91.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvocabulary)
- [克隆音管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-clone-tone-ma-15c36b38ca385ad1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-clone-tone-management)
- [ListCloneVoiceModels](../../raw/_short/api-bailianvoicebot-2025-01-01-listclonevoicemod-266c15dd2f6bef8e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listclonevoicemodels)
- [ListVoiceEngines - 获取三方语音引擎列表](../../raw/_short/api-bailianvoicebot-2025-01-01-listvoiceengines-98d143cebd47d7e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvoiceengines)
- [DeleteCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-deleteclonevoice-727cffde29a328a2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deleteclonevoice)
- [UpdateCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-updateclonevoice-0e5b3e30598f9fba.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updateclonevoice)
- [ListCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-listclonevoice-b52c319e14d63ca5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listclonevoice)
- [CreateCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-createclonevoice-7b39a48a8f79b3b1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createclonevoice)
- [ListNluModels](../../raw/_short/api-bailianvoicebot-2025-01-01-listnlumodels-3666b64a51e391c7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listnlumodels)
- [应用管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-application-m-dd31dc5a4da4f315.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-application-management)
- [DeleteApplication](../../raw/_short/api-bailianvoicebot-2025-01-01-deleteapplication-9b84e9b87fd151d3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deleteapplication)
- [ListBackgroundMusics](../../raw/_short/api-bailianvoicebot-2025-01-01-listbackgroundmus-fe993b4c2242eae6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listbackgroundmusics)
- [PreviewVoice - TTS合成试听](../../raw/_short/api-bailianvoicebot-2025-01-01-previewvoice-3dde56b04f55b657.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-previewvoice)
- [CreateApplicationVersion](../../raw/_short/api-bailianvoicebot-2025-01-01-createapplication-0010e1d19b940395.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createapplicationversion)
- [ListVoices](../../raw/_short/api-bailianvoicebot-2025-01-01-listvoices-e1924082f3684eeb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvoices)
- [ListApplications](../../raw/_short/api-bailianvoicebot-2025-01-01-listapplications-4a71f51cfc7fc8ed.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listapplications)
- [CreateApplication](../../raw/_short/api-bailianvoicebot-2025-01-01-createapplication-accebf2655f77566.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createapplication)
- [UpdateApplication - 修改语音机器人应用](../../raw/_short/api-bailianvoicebot-2025-01-01-updateapplication-b5590f3e1b8177a1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updateapplication)
- [UpdateApplicationVersion](../../raw/_short/api-bailianvoicebot-2025-01-01-updateapplication-396d3974205b9979.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updateapplicationversion)
- [GetApplication](../../raw/_short/api-bailianvoicebot-2025-01-01-getapplication-ed15e755cb168597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getapplication)
- [PublishApplicationVersion](../../raw/_short/api-bailianvoicebot-2025-01-01-publishapplicatio-5650857b5047bf77.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-publishapplicationversion)
- [BridgeWebCall](../../raw/_short/api-bailianvoicebot-2025-01-01-bridgewebcall-bf1bdc82d4be852a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-bridgewebcall)
- [GetDataChannelCredential](../../raw/_short/api-bailianvoicebot-2025-01-01-getdatachannelcre-c91633cfe2d6898e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getdatachannelcredential)
- [GenerateFileUploadParams](../../raw/_short/api-bailianvoicebot-2025-01-01-generatefileuploa-7b5767898dfce792.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-generatefileuploadparams)
- [版本说明](../../raw/_short/api-bailianvoicebot-2025-01-01-changeset-68ad8693f0eaddf5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-changeset)


