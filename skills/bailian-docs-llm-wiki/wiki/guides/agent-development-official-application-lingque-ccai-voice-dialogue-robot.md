# agent development official application lingque ccai voice dialogue robot

伶鹊 CCAI-语音对话机器人（文档中亦称"通义晓蜜 CCAI-语音对话机器人"）是百炼应用广场提供的官方应用，通过 Prompt 构建模式定义机器人人设与话术，结合大模型对话、ASR 语音转写与 TTS 语音播报，实现实时语音交互。开发者可在控制台完成配置与拨测，也可通过 `BailianVoiceBot/2025-01-01` OpenAPI 管理应用、版本、变量、热词、克隆音色与三方语音配置，并集成到自有呼叫/软电话链路。

## 能力与支持的模型

### 对话模型（NLU）

- 构建模式：Prompt（`NluEngine = PROMPTS`），通过结构化文本定义人设、角色、技能、约束。
- 控制台可选模型：通义千问-Plus、通义千问-Max、通义千问-Turbo，详见 [语音对话机器人操作指南](../../raw/_short/operation-guide-341a932f019348c8.md)。
- 程序化获取：`ListNluModels` 返回 `Id`（如 `qwen-plus`）与 `Name`（如"通义千问-Plus"），建议以该接口返回值为准而非硬编码。
- 内置指令模板：通用场景、服务满意度调研、家电上门安装预约、游戏福利推送介绍，支持自定义。

### 语音引擎与音色（ASR / TTS）

| 维度 | 取值 | 说明 |
| --- | --- | --- |
| `NlsEngine`（TTS） | `BAILIAN`、`VOLC`（豆包）、`IFLYTEK`（科大讯飞） | 见 `ListVoices` 枚举 |
| `NlsEngine`（ASR） | 示例值 `ALIYUN` | 见 `CreateApplicationVersion.TranscriberConfig` |
| `NlsAccessType` | `MANAGED`（平台托管）、`PROVIDED`（自带三方配置） | TTS/ASR 通用 |
| `Model`（TTS） | 如 `Qwen` | `PreviewVoice` 可选参数 |
| `Voice` | 如 `Cherry`、龙小夏 / 龙小夏 V2 | 通过 `ListVoices` 获取 |

- 三方语音接入：`CreateVoiceAccessProfile` / `UpdateVoiceAccessProfile` 写入引擎凭证，`ListVoiceEngines` 返回引擎及其 `ConfigSchema`（字段名、最大长度等），可据此动态渲染配置表单。
  - 豆包（VOLC）：`AppKey`、`AccessKey`
  - 科大讯飞（IFLYTEK）：`AppId`、`ApiKey`、`ApiSecret`
  - 百炼（BAILIAN）：`ApiKey`
  - `AsrAppKey`、`TtsApiKey` 标注为"暂无使用"，不要依赖。
- 背景音：`ListBackgroundMusics` 返回 `Id` / `Name`（如"办公氛围"）。

### 克隆音色

- `CreateCloneVoice`：入参 `FileKey`（上传文件路径，如 `voice_clone/xxx.wav`）+ `Model`，枚举 `CosyVoice`、`QwenVc`。
- `ListCloneVoiceModels`：返回可用克隆模型（如 `CosyVoice`，描述"口音还原相似度高、韵律流畅"）。
- `ListCloneVoice` 支持按 `Status` 过滤：`Draft` / `Published`；`UpdateCloneVoice` 改名，`DeleteCloneVoice` 删除。
- 文件上传路径由 `GenerateFileUploadParams` 获取上传参数后生成，参见 [CreateCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-createclonevoice-7b39a48a8f79b3b1.md)。

## 关键参数

### 语音合成参数（控制台与 `PreviewVoice` 一致）

| 参数 | API 字段 | 取值范围 | 语义 |
| --- | --- | --- | --- |
| 音量 | `Params.Volume` (integer) | 0～100 | 越大越响亮 |
| 语速 | `Params.SpeechRate` (float) | -500～500 | 越大越快 |
| 音调 | `Params.PitchRate` (float) | -500～500 | 越大越高昂 |

`PreviewVoice` 必填：`BusinessUnitId`、`NlsEngine`、`NlsAccessType`、`Voice`、`Text`；`Model`、`Params` 可选。可用于配置前的 TTS 试听，详见 [PreviewVoice - TTS合成试听](../../raw/_short/api-bailianvoicebot-2025-01-01-previewvoice-3dde56b04f55b657.md)。

### 机器人行为配置

- **变量**：指令中以 `${xxx}` 占位；变量通过 `CreateVariable`（`Name`、`DisplayName`、`Description`）创建，返回 `VariableId`（UUID）；`ListVariable` 支持 `SearchPattern` 按名称/显示名模糊检索并分页。
- **特殊指令**：话术中以 `#[...]` 表示，目前仅支持挂机指令 `#[HangUp]`；若参考话术含特殊指令，需让模型在回复中原样输出。
- **静默超时**：1～60 秒，用户静默超过该时长后播报静默话术。
- **并发**：应用级 `Concurrency`（integer，示例 10），在 `CreateApplication` / `UpdateApplication` 中设置。

### 应用与版本

- `CreateApplication`：必填 `BusinessUnitId`、`Name`；可选 `Description`、`Concurrency`、`NluAccessType`（`MANAGED`）。
- `UpdateApplication`：必填 `BusinessUnitId`、`ApplicationId`、`Name`（改名以外字段也需带上 `Name`）。
- 版本链路：`CreateApplicationVersion`（可传 `SourceVersionId` 复制已发布版本，含 `TranscriberConfig` 等 ASR/TTS 配置）→ `UpdateApplicationVersion` → `PublishApplicationVersion`；`GetApplication` / `ListApplications` 查询。
- 分页：`ListApplications` 的 `PageNumber`、`PageSize` 为必填；`ListVoices` 的 `PageSize` 固定 1000 且不可修改。

> **注意**：`ListVoices` 明确 `PageSize` 固定为 1000，而 `ListApplications` 请求示例为 10、返回示例却为 1000，分页语义在不同接口间不统一；集成时以各接口文档的"必填/固定值"说明为准，并做返回 `PageSize` 与 `TotalCount` 的兜底校验。

## 使用方式

### 控制台流程

1. 应用广场 → 全部应用 → 通义晓蜜 CCAI-语音对话机器人 → 立即开通（仅开通不使用不计费）。
2. 我的应用 → 创建应用，填写应用名称与描述，进入调试窗口。
3. 配置模型、指令信息（模板或自定义）、变量、语音配置（音色/音量/语速/音调）、高级配置（静默超时）。
4. 点击"拨打"进行软电话拨测，右侧查看对话预览。
5. 点击"发布"，提示"发布成功"后生效。
6. 我的应用 → 调用量：当天按小时聚合，日期区间按天聚合，折线含总 Token / 总输入 Token / 总输出 Token。

> **注意**：控制台测试呼叫**不支持变量传入**，含 `${xxx}` 的话术需通过 API 侧变量注入后验证；产品概述与操作指南中的"调用数据报表"以 Token 计量展示，而计费按通话时长统计，两者口径不同，不能直接互相换算。

### OpenAPI 接入

- 产品/版本：`BailianVoiceBot/2025-01-01`，RPC 签名风格，提供多语言预置 SDK；可在 OpenAPI Explorer 直接调试并生成 SDK 示例。
- 鉴权：准备 AccessKey；建议创建仅具 API 权限的 RAM 用户并按最小权限原则授权。RamCode 为 `bailianvoicebot`，**授权粒度为操作级**，所有 Action 的资源类型均为"全部资源 `*`"，无法按应用/业务空间做资源级隔离。
- Action 命名规则：`bailianvoicebot:<ApiName>`，如 `bailianvoicebot:CreateApplication`、`bailianvoicebot:BridgeWebCall`。策略结构见 [授权信息](../../raw/_short/api-bailianvoicebot-2025-01-01-ram-4713103d26ee7c45.md)。
- 几乎所有接口以 `BusinessUnitId`（百炼业务空间 ID，形如 `llm-xxxxxxxx`）为租户维度入参。
- 自签名对接复杂度高（官方估计约 5 个工作日），建议优先用 SDK，或通过服务钉钉群（147535001692）获取指导，见 [API概览](../../raw/_short/api-bailianvoicebot-2025-01-01-overview-77158f70e4ded133.md)。

### API 分组速查

| 分组 | 主要接口 |
| --- | --- |
| 通话与通道 | `BridgeWebCall`（软电话测试通话）、`GetDataChannelCredential`（数据通道凭证）、`GenerateFileUploadParams`（文件上传参数） |
| 应用管理 | `CreateApplication`、`UpdateApplication`、`DeleteApplication`、`GetApplication`、`ListApplications`、`CreateApplicationVersion`、`UpdateApplicationVersion`、`PublishApplicationVersion`、`ListNluModels`、`ListVoices`、`ListBackgroundMusics`、`PreviewVoice` |
| 变量管理 | `CreateVariable`、`UpdateVariable`、`DeleteVariable`、`ListVariable` |
| 热词管理 | `CreateVocabulary`、`UpdateVocabulary`、`GetVocabulary`、`ListVocabulary`、`DeleteVocabulary`、`ImportVocabulary`、`ExportVocabulary` |
| 克隆音管理 | `CreateCloneVoice`、`UpdateCloneVoice`、`DeleteCloneVoice`、`ListCloneVoice`、`ListCloneVoiceModels` |
| 三方语音配置 | `CreateVoiceAccessProfile`、`UpdateVoiceAccessProfile`、`DeleteVoiceAccessProfile`、`ListVoiceAccessProfile`、`ListVoiceEngines` |
| MQ 订阅 | `UpdateSubscription`、`GetSubscription`、`DisableSubscription` |

热词 `Words` 为词到权重的映射，例如 `{"苹果":"2","香蕉":"3"}`；`ImportVocabulary` 接收 `FileKey`（如 `vocabulary/xxx.zip`）并返回热词 ID 列表，`ExportVocabulary` 接收 `VocabularyIds` 数组。

### 通话事件订阅（MQ）

`UpdateSubscription` 关键参数：

- `BusinessUnitId`（必填）、`MqType`（必填，如 `ROCKET_MQ_4` / `ROCKET_MQ_5`）、`EventSubscriptions`（必填数组）。
- 事件枚举：`Established`（接通）、`Released`（通话结束）、`RecordingReady`（录音就绪）、`CdrReady`（话单生成）、`LabelReady`（标签生成）。
- RocketMQ 4：必填 `Endpoint`、`Topic`、`ProducerId`；RocketMQ 5：必填 `Endpoint`、`Topic`、`UserName`、`Password`、`MqInstanceId`。
- `GetSubscription` 返回 `Disabled`（0-启用，1-禁用）及上述配置；`DisableSubscription` 关闭订阅。

字段与条件必填规则详见 [UpdateSubscription - 更新订阅信息](../../raw/_short/api-bailianvoicebot-2025-01-01-updatesubscriptio-60509edb5ab772d9.md)。

### 统一响应结构

多数接口返回 `RequestId`、`HttpStatusCode`、`Code`（成功为 `OK`）、`Message`、`Data`、`Params`（动态错误参数列表）。写操作的 `Data` 通常为受影响对象 ID（应用 ID / 变量 ID / 热词 ID / 克隆音 ID / 配置 ID）。

> **注意**：多篇 API 文档的"正常返回示例"中 `Code` 为 `OK` 但 `Message` 却是 `Instance llm-xxx does not exist.`，这是文档示例占位错误，不代表成功响应会携带该错误信息；判断成功请以 `Code`/`HttpStatusCode` 为准。

## 计费

- 开通免费，仅开通不使用不产生费用。
- 按**实际通话时长**后付费：通话时长 **0.1 元/分钟**。
- 账单在阿里云费用与成本中查询，规则见 [伶鹊CCAI-语音对话机器人产品计费说明](../../raw/_short/billing-information-lingque-ccai-voice-dialogue--3055defccb38d6ed.md)。

## 限制与注意事项

- **命名不一致**：入口页与计费文档使用"伶鹊 CCAI"，产品概述与控制台路径使用"通义晓蜜 CCAI"，指同一产品；检索控制台时按"通义晓蜜CCAI-语音对话机器人"查找。

> **注意**：多篇 API 文档的标题/摘要与实际语义不符——`CreateVoiceAccessProfile` 写作"创建实例"、`CreateVocabulary` 写作"创建实例"、`ListVocabulary`/`GetVocabulary`/`ListCloneVoice` 写作"获取实例详情"、`DeleteVocabulary`/`DeleteCloneVoice` 写作"删除场景"、`UpdateCloneVoice` 写作"更新实例"。请以接口名与请求/返回参数判断实际功能。

> **注意**：`BusinessUnitId` 的必填性在同类接口间不一致（如 `CreateVariable`、`DeleteVariable`、`CreateCloneVoice` 标"否"，而 `UpdateVariable`、`UpdateVocabulary`、`CreateApplication`、`DeleteApplication` 标"是"）。由于该字段是业务空间隔离维度，实践中应始终显式传入，避免落到默认空间。

- 特殊指令当前仅 `#[HangUp]` 一种，不要自行扩展 `#[...]` 指令。
- 静默超时上限 60 秒、下限 1 秒；音量/语速/音调需严格落在 0～100、-500～500、-500～500 区间，越界会触发 `Parameter.*` 类 400 错误（如 `Parameter.Enumeration`、`Parameter.Blank`）。
- RAM 仅支持操作级授权，无法按应用做资源级最小权限；多团队共用同一阿里云账号时需通过业务空间与流程约束隔离。
- `AsrAppKey`、`TtsApiKey`、部分接口的 `Data` 字段标注"暂无使用"，属预留字段，可能随版本变化，勿在生产逻辑中依赖。
- 应用配置变更需经"版本创建 → 更新 → 发布"流程生效，直接改应用元信息（`UpdateApplication`）不会更新话术与语音配置。
- 更多产品能力与优势描述见 [语音对话机器人产品概述](../../raw/_short/product-0verview-904083736bb27a58.md)。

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
- [DisableSubscription](../../raw/_short/api-bailianvoicebot-2025-01-01-disablesubscripti-f22896c4b14c0b95.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-disablesubscription)
- [GetSubscription](../../raw/_short/api-bailianvoicebot-2025-01-01-getsubscription-bc2d89609963ed9f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getsubscription)
- [DeleteVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevariable-7c5271aa15639a44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevariable)
- [变量管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-variable-mana-af8af34f5ca75e40.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-variable-management)
- [ListVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-listvariable-462f64578d59af69.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvariable)
- [UpdateVariable - 更新变量](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevariable-b80bd228277646f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevariable)
- [CreateVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-createvariable-d1308d6ebe89c76f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvariable)
- [三方语音配置](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-three-way-voi-178337299da7c814.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-three-way-voice-configuration)
- [UpdateVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevoiceaccess-275b3f4aa3b62c8f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevoiceaccessprofile)
- [ListVoiceEngines - 获取三方语音引擎列表](../../raw/_short/api-bailianvoicebot-2025-01-01-listvoiceengines-98d143cebd47d7e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvoiceengines)
- [ListVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-listvoiceaccesspr-b2d8f87a2cf31303.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvoiceaccessprofile)
- [DeleteVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevoiceaccess-0720f5024c08aaff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevoiceaccessprofile)
- [CreateVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-createvoiceaccess-15fc791559669311.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvoiceaccessprofile)
- [热词管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-hot-word-mana-01409403a2eca9db.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-hot-word-management)
- [UpdateVocabulary - 更新热词](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevocabulary-87dfb4e4e91641d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevocabulary)
- [ListVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-listvocabulary-01d0a1445904e554.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvocabulary)
- [ImportVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-importvocabulary-3077594317ee2467.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-importvocabulary)
- [GetVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-getvocabulary-fe02b4db6537645d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getvocabulary)
- [ExportVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-exportvocabulary-b749fae412983446.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-exportvocabulary)
- [CreateVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-createvocabulary-3e19496a7be85c91.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvocabulary)
- [DeleteVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevocabulary-997e231c7b3790ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevocabulary)
- [克隆音管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-clone-tone-ma-15c36b38ca385ad1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-clone-tone-management)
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
- [ListApplications](../../raw/_short/api-bailianvoicebot-2025-01-01-listapplications-4a71f51cfc7fc8ed.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listapplications)
- [CreateApplicationVersion](../../raw/_short/api-bailianvoicebot-2025-01-01-createapplication-0010e1d19b940395.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createapplicationversion)
- [UpdateApplication - 修改语音机器人应用](../../raw/_short/api-bailianvoicebot-2025-01-01-updateapplication-b5590f3e1b8177a1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updateapplication)
- [CreateApplication](../../raw/_short/api-bailianvoicebot-2025-01-01-createapplication-accebf2655f77566.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createapplication)
- [GetApplication](../../raw/_short/api-bailianvoicebot-2025-01-01-getapplication-ed15e755cb168597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getapplication)
- [UpdateApplicationVersion](../../raw/_short/api-bailianvoicebot-2025-01-01-updateapplication-396d3974205b9979.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updateapplicationversion)
- [PublishApplicationVersion](../../raw/_short/api-bailianvoicebot-2025-01-01-publishapplicatio-5650857b5047bf77.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-publishapplicationversion)
- [BridgeWebCall](../../raw/_short/api-bailianvoicebot-2025-01-01-bridgewebcall-bf1bdc82d4be852a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-bridgewebcall)
- [GetDataChannelCredential](../../raw/_short/api-bailianvoicebot-2025-01-01-getdatachannelcre-c91633cfe2d6898e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getdatachannelcredential)
- [GenerateFileUploadParams](../../raw/_short/api-bailianvoicebot-2025-01-01-generatefileuploa-7b5767898dfce792.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-generatefileuploadparams)
- [版本说明](../../raw/_short/api-bailianvoicebot-2025-01-01-changeset-68ad8693f0eaddf5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-changeset)


