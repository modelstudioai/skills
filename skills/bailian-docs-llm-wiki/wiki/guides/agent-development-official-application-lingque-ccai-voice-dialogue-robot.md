# agent development official application lingque ccai voice dialogue robot

伶鹊 CCAI-语音对话机器人是百炼应用广场中的官方应用，通过 Prompt 构建模式定义机器人人设与话术，结合大模型对话、ASR 语音转写与 TTS 语音播报，实现可实时交互的外呼/呼入语音机器人。控制台提供配置、拨打测试与发布流程，OpenAPI（产品代号 `BailianVoiceBot/2025-01-01`）提供应用与版本管理、变量、热词、克隆音、三方语音配置及 MQ 事件订阅等能力。本文汇总模型与功能、关键参数、调用方式与已知限制。

## 1. 能力与支持的模型

### 1.1 对话模型（NLU）

控制台「模型选择」提供：通义千问-Plus、通义千问-Max、通义千问-Turbo。API 侧通过 `ListNluModels` 获取可用列表，返回结构为 `Id`（如 `qwen-plus`）+ `Name`（如 通义千问-Plus）。应用的 NLU 引擎标识为 `NluEngine=PROMPTS`，`NluAccessType=MANAGED`。

### 1.2 语音引擎与音色

| 维度 | 取值 | 说明 |
| --- | --- | --- |
| `NlsEngine`（TTS） | `BAILIAN`、`VOLC`（豆包）、`IFLYTEK`（科大讯飞） | 见 `ListVoices` 枚举 |
| `NlsAccessType` | `MANAGED`（平台托管）、`PROVIDED`（自带三方账号） | 三方账号通过 VoiceAccessProfile 配置 |
| 预置音色 | 龙小夏、龙小夏 V2、Cherry 等 | 通过 `ListVoices` 获取 |
| 克隆音模型 | `CosyVoice`、`QwenVc` | 通过 `ListCloneVoiceModels` 获取 |
| 背景音 | 如「办公氛围」 | 通过 `ListBackgroundMusics` 获取 |

> **注意**：`CreateApplicationVersion` 中 ASR 的 `NlsEngine` 示例值为 `ALIYUN`，而 `ListVoices`（TTS）枚举仅有 `BAILIAN`/`VOLC`/`IFLYTEK`。ASR 与 TTS 的引擎枚举并不一致，不要混用；以对应接口文档为准。

### 1.3 功能模块

- **Prompt 构建**：官方预置模板（通用场景、服务满意度调研、家电上门安装预约、游戏福利推送介绍）或自定义指令。
- **变量**：指令中以 `${xxx}` 插入，API 侧由变量管理接口维护。
- **特殊指令**：回复中输出 `#[HangUp]` 触发挂机（目前仅支持该指令）。
- **热词**：提升 ASR 对专业术语的识别率，支持单条创建与 zip 批量导入。
- **克隆音**：上传音频文件生成自定义音色，状态分 `Draft` / `Published`。
- **事件订阅**：通过 RocketMQ 推送通话事件。
- **数据报表**：控制台提供按时/按日调用量与 Token 统计曲线。

## 2. 关键参数

### 2.1 语音合成参数

控制台与 [PreviewVoice - TTS合成试听](../../raw/_short/api-bailianvoicebot-2025-01-01-previewvoice-3dde56b04f55b657.md) 的取值范围一致：

| 参数 | 类型 | 范围 | 说明 |
| --- | --- | --- | --- |
| `Volume`（音量） | integer | 0～100 | 值越大越响亮 |
| `SpeechRate`（语速） | float | -500～500 | 值越大越快 |
| `PitchRate`（音调） | float | -500～500 | 值越大越高昂 |
| `Voice` | string | 必填 | 发音人，如 `Cherry` |
| `Text` | string | 必填 | 试听文本 |
| `Model` | string | 可选 | TTS 模型，如 `Qwen` |

### 2.2 应用与交互参数

| 参数 | 说明 |
| --- | --- |
| `BusinessUnitId` | 百炼业务空间 ID，形如 `llm-xxxxxxxx`，几乎所有接口的作用域参数 |
| `ApplicationId` / `VersionId` | 应用 ID 与版本 ID（UUID） |
| `Concurrency` | 并发数量，示例值 10 |
| 静默超时 | 1～60 秒；用户超过该时长未回复则播报静默话术 |
| `Words`（热词） | Map 结构，键为热词、值为权重，如 `{"苹果":"2","香蕉":"3"}` |
| `FileKey` | 上传文件路径，热词导入为 `.zip`，克隆音为 `.wav` |

### 2.3 MQ 订阅参数

见 [UpdateSubscription - 更新订阅信息](../../raw/_short/api-bailianvoicebot-2025-01-01-updatesubscriptio-60509edb5ab772d9.md)：

- `MqType`：`ROCKET_MQ_4` / `ROCKET_MQ_5`。
- `EventSubscriptions`：`Established`（接通）、`Released`（通话结束）、`RecordingReady`（录音就绪）、`CdrReady`（话单生成）、`LabelReady`（标签生成）。
- 条件必填：`Endpoint`、`Topic` 在 4/5 均必填；`ProducerId` 仅 `ROCKET_MQ_4` 必填；`UserName`、`Password`、`MqInstanceId` 仅 `ROCKET_MQ_5` 必填。
- 配套接口：`GetSubscription`（查询）、`DisableSubscription`（禁用）。

## 3. 使用方式

### 3.1 控制台流程

1. 应用广场 → 全部应用 → 通义晓蜜 CCAI-语音对话机器人 → 立即开通（仅开通不使用不计费）。
2. 我的应用 → 创建应用，填写应用名称与描述，进入调试窗口。
3. 配置模型、指令信息（模板或自定义）、变量、语音配置、高级配置（静默超时）。
4. 点击「拨打」进行语音测试，确认效果后点击「发布」，提示"发布成功"即生效。
5. 在「我的应用」查看调用量报表、修改或删除应用。

详细步骤见 [语音对话机器人操作指南](../../raw/_short/operation-guide-341a932f019348c8.md)。

### 3.2 OpenAPI 接入

- 产品：`BailianVoiceBot/2025-01-01`，**RPC 签名风格**，请求方式 `POST`。
- 优先使用官方多语言 SDK 或 OpenAPI Explorer 在线调试并生成示例代码；自签名对接复杂度高（官方估计约 5 个工作日），建议先咨询技术支持。
- 凭证：准备 AccessKey，建议使用仅具备 API 访问权限的 RAM 用户并按最小权限原则授权。
- RAM：RamCode 为 `bailianvoicebot`，**授权粒度为操作级**，所有 Action 的资源类型均为「全部资源 `*`」，不支持资源级授权。策略示例：

```json
{
  "Version": "1",
  "Statement": [
    { "Effect": "Allow", "Action": ["bailianvoicebot:ListApplications", "bailianvoicebot:GetApplication"], "Resource": "*" }
  ]
}
```

接入准备与接口清单见 [API概览](../../raw/_short/api-bailianvoicebot-2025-01-01-overview-77158f70e4ded133.md)。

### 3.3 接口分组速查

| 分组 | 主要接口 |
| --- | --- |
| 通话与通道 | `BridgeWebCall`（软电话测试通话）、`GetDataChannelCredential`、`GenerateFileUploadParams` |
| 应用管理 | `CreateApplication`、`GetApplication`、`ListApplications`、`UpdateApplication`、`DeleteApplication` |
| 版本管理 | `CreateApplicationVersion`、`UpdateApplicationVersion`、`PublishApplicationVersion` |
| 资源查询 | `ListNluModels`、`ListVoices`、`ListBackgroundMusics`、`PreviewVoice` |
| 变量管理 | `CreateVariable`、`ListVariable`、`UpdateVariable`、`DeleteVariable` |
| 热词管理 | `CreateVocabulary`、`GetVocabulary`、`ListVocabulary`、`UpdateVocabulary`、`DeleteVocabulary`、`ImportVocabulary`、`ExportVocabulary` |
| 克隆音管理 | `CreateCloneVoice`、`ListCloneVoice`、`ListCloneVoiceModels`、`UpdateCloneVoice`、`DeleteCloneVoice` |
| 三方语音配置 | `ListVoiceEngines`、`CreateVoiceAccessProfile`、`ListVoiceAccessProfile`、`UpdateVoiceAccessProfile`、`DeleteVoiceAccessProfile` |
| MQ 订阅 | `UpdateSubscription`、`GetSubscription`、`DisableSubscription` |

典型编程式发布链路：`CreateApplication` → `CreateApplicationVersion`（可传 `SourceVersionId` 基于已有版本复制，并配置 `TranscriberConfig` 等 ASR/TTS 参数）→ `UpdateApplicationVersion` → `PublishApplicationVersion`。文件类操作（热词导入、克隆音）需先调用 `GenerateFileUploadParams` 获取上传信息，再以返回的 `FileKey` 调用业务接口，参考 [CreateCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-createclonevoice-7b39a48a8f79b3b1.md)。

### 3.4 三方语音账号配置

`CreateVoiceAccessProfile` / `UpdateVoiceAccessProfile` 的 `Profile` 字段按引擎条件必填：

| 引擎 | 必填字段 |
| --- | --- |
| 百炼（BAILIAN） | `ApiKey` |
| 豆包（VOLC） | `AppKey`、`AccessKey` |
| 科大讯飞（IFLYTEK） | `AppId`、`ApiKey`、`ApiSecret` |

`AsrAppKey`、`TtsApiKey` 当前标注为「暂无使用」。可先调用 `ListVoiceEngines` 获取引擎的 `ConfigSchema` 动态渲染配置项。

### 3.5 通用返回结构

所有接口返回 `RequestId`、`Code`（成功为 `OK`）、`HttpStatusCode`、`Message`，业务结果在 `Data` 中；分页接口 `Data` 含 `PageNumber`、`PageSize`、`TotalCount` 与对象列表。常见错误码如 `Parameter.Enumeration`、`Parameter.Blank`（HTTP 400）。

> **注意**：多数接口文档的"正常返回示例"中 `Message` 仍为 `Instance llm-xxx does not exist.` 等错误文案，这是文档示例数据问题，实际判断成功请以 `Code == "OK"` 且 `HttpStatusCode == 200` 为准。

## 4. 计费

按**实际通话时长**后付费，通话时长 **0.1 元/分钟**；仅开通不使用不产生费用。账单在阿里云「费用与成本」查询。规则见 [伶鹊CCAI-语音对话机器人产品计费说明](../../raw/_short/billing-information-lingque-ccai-voice-dialogue--3055defccb38d6ed.md)。

## 5. 限制与注意事项

- **控制台测试不支持变量传入**：`${xxx}` 变量只能通过 API 调用链路传值，控制台拨打测试无法验证变量替换效果。
- **特殊指令仅支持 `#[HangUp]`**：若话术流程需要挂机，必须让模型在回复中输出该标记。
- **静默超时上限 60 秒**，最小 1 秒；文档示例中的 1 秒为极端值，生产环境建议按业务话术长度设置。
- **分页参数不统一**：`ListVoices` 的 `PageSize` 为固定值 1000 且不可修改；`ListApplications` 的 `PageNumber`/`PageSize` 为必填，而多数 List 接口为可选。调用前请逐接口确认。
- **必填标注不一致**：同类接口中 `BusinessUnitId` 在 Create 类接口多标为「否」、在 Update/Delete 类多标为「是」（如 `CreateVariable` vs `UpdateVariable`、`CreateVocabulary` vs `UpdateVocabulary`）。实践中建议**始终传入 `BusinessUnitId`**，避免落到默认业务空间。
- **枚举大小写不一致**：`CreateApplication` 的 `NluAccessType` 描述写作 `Managed`，示例值为 `MANAGED`；请以示例值（全大写）为准。
- **命名不统一**：产品概述与操作指南使用「通义晓蜜 CCAI-语音对话机器人」，计费与 API 文档使用「伶鹊 CCAI」，二者指同一应用。
- **部分接口标题为模板残留**：如 `ListVocabulary`/`GetVocabulary`/`ListCloneVoice` 描述为"获取实例详情"、`DeleteVocabulary`/`DeleteCloneVoice` 为"删除场景"、`CreateVocabulary`/`CreateVoiceAccessProfile` 为"创建实例"，实际语义以接口名与参数为准。
- **克隆音需发布**：`ListCloneVoice` 的 `Status` 区分 `Draft`/`Published`，草稿态音色不可直接用于线上呼叫。
- **RAM 无资源级隔离**：所有 Action 仅支持 `Resource: "*"`，无法按应用 ID 做细粒度授权，需在业务层自行做租户隔离。
- **MQ 5.x 与 4.x 凭证字段不同**，切换 `MqType` 时必须同步补齐/清理对应字段，否则订阅配置不生效。

## 来源文档

- [官方应用-伶鹊CCAI-语音对话机器人](../../raw/_short/official-application-lingque-ccai-voice-dialogue-87d810de69596730.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-lingque-ccai-voice-dialogue-robot)
- [语音对话机器人产品概述](../../raw/_short/product-0verview-904083736bb27a58.md) · [官网](https://help.aliyun.com/zh/model-studio/product-0verview)
- [伶鹊CCAI-语音对话机器人产品计费说明](../../raw/_short/billing-information-lingque-ccai-voice-dialogue--3055defccb38d6ed.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-information-lingque-ccai-voice-dialogue-robot)
- [语音对话机器人操作指南](../../raw/_short/operation-guide-341a932f019348c8.md) · [官网](https://help.aliyun.com/zh/model-studio/operation-guide)
- [API参考](../../raw/_short/api-reference-chat6-710599d481f3e291.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-chat6)
- [API概览](../../raw/_short/api-bailianvoicebot-2025-01-01-overview-77158f70e4ded133.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-overview)
- [API目录](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-a3e0aaebf3254205.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir)
- [授权信息](../../raw/_short/api-bailianvoicebot-2025-01-01-ram-4713103d26ee7c45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-ram)
- [MQ消息订阅配置](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-mq-message-su-7a9c10d5b3f73d74.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-mq-message-subscription-configuration)
- [UpdateSubscription - 更新订阅信息](../../raw/_short/api-bailianvoicebot-2025-01-01-updatesubscriptio-60509edb5ab772d9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatesubscription)
- [GetSubscription](../../raw/_short/api-bailianvoicebot-2025-01-01-getsubscription-bc2d89609963ed9f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getsubscription)
- [DisableSubscription](../../raw/_short/api-bailianvoicebot-2025-01-01-disablesubscripti-f22896c4b14c0b95.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-disablesubscription)
- [DeleteVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevariable-7c5271aa15639a44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevariable)
- [变量管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-variable-mana-af8af34f5ca75e40.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-variable-management)
- [UpdateVariable - 更新变量](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevariable-b80bd228277646f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevariable)
- [ListVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-listvariable-462f64578d59af69.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvariable)
- [三方语音配置](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-three-way-voi-178337299da7c814.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-three-way-voice-configuration)
- [CreateVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-createvariable-d1308d6ebe89c76f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvariable)
- [UpdateVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevoiceaccess-275b3f4aa3b62c8f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevoiceaccessprofile)
- [ListVoiceEngines - 获取三方语音引擎列表](../../raw/_short/api-bailianvoicebot-2025-01-01-listvoiceengines-98d143cebd47d7e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvoiceengines)
- [DeleteVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevoiceaccess-0720f5024c08aaff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevoiceaccessprofile)
- [ListVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-listvoiceaccesspr-b2d8f87a2cf31303.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvoiceaccessprofile)
- [CreateVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-createvoiceaccess-15fc791559669311.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvoiceaccessprofile)
- [热词管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-hot-word-mana-01409403a2eca9db.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-hot-word-management)
- [ListVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-listvocabulary-01d0a1445904e554.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvocabulary)
- [UpdateVocabulary - 更新热词](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevocabulary-87dfb4e4e91641d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevocabulary)
- [ImportVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-importvocabulary-3077594317ee2467.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-importvocabulary)
- [GetVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-getvocabulary-fe02b4db6537645d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getvocabulary)
- [DeleteVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevocabulary-997e231c7b3790ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevocabulary)
- [CreateVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-createvocabulary-3e19496a7be85c91.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvocabulary)
- [ListCloneVoiceModels](../../raw/_short/api-bailianvoicebot-2025-01-01-listclonevoicemod-266c15dd2f6bef8e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listclonevoicemodels)
- [克隆音管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-clone-tone-ma-15c36b38ca385ad1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-clone-tone-management)
- [DeleteCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-deleteclonevoice-727cffde29a328a2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deleteclonevoice)
- [ListCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-listclonevoice-b52c319e14d63ca5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listclonevoice)
- [UpdateCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-updateclonevoice-0e5b3e30598f9fba.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updateclonevoice)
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
- [ExportVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-exportvocabulary-b749fae412983446.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-exportvocabulary)


