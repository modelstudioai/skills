# agent development official application lingque ccai voice dialogue robot

伶鹊 CCAI-语音对话机器人（文档中亦称"通义晓蜜 CCAI-语音对话机器人"）是百炼应用广场提供的官方应用，通过 Prompt 构建模式定义机器人人设与话术，结合大模型对话、ASR 语音转写与 TTS 语音播报，实现实时语音外呼/交互。开发者可在控制台完成配置与拨测，也可以通过 `BailianVoiceBot/2025-01-01` OpenAPI 管理应用、版本、变量、热词、克隆音色与三方语音引擎，并订阅通话事件。

## 1. 能力与支持的模型

### 对话模型（NLU）

- 控制台可选：通义千问-Plus、通义千问-Max、通义千问-Turbo。
- API 侧通过 `ListNluModels` 获取可用列表，返回 `Id`（如 `qwen-plus`）与 `Name`（如 `通义千问-Plus`）。
- 应用的 `NluEngine` 为 `PROMPTS`（Prompt 构建模式），`NluAccessType` 为 `MANAGED`（托管调用）。

### 语音能力

| 能力 | 说明 | 相关接口 |
| --- | --- | --- |
| 音色列表 | `NlsEngine` 枚举 `BAILIAN` / `VOLC` / `IFLYTEK`；`NlsAccessType` 枚举 `MANAGED`（托管）/ `PROVIDED`（自带三方配置） | `ListVoices` |
| TTS 试听 | 指定引擎、发音人（如 `Cherry`）、文本与合成参数 | `PreviewVoice` |
| 音色克隆 | `Model` 枚举 `CosyVoice`、`QwenVc`；上传 wav 文件后创建 | `CreateCloneVoice`、`ListCloneVoiceModels` |
| 三方语音接入 | 豆包（VOLC）、科大讯飞（IFLYTEK）、百炼（BAILIAN） | `CreateVoiceAccessProfile` 等 |
| ASR | 应用版本中的 `TranscriberConfig`，示例 `NlsEngine=ALIYUN`、`NlsAccessType=MANAGED` | `CreateApplicationVersion` |
| 背景音 | 返回背景音 `Id`/`Name`（如"办公氛围"） | `ListBackgroundMusics` |

三方语音配置的 `Profile` 字段按引擎区分必填项（见 [CreateVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-createvoiceaccess-15fc791559669311.md)）：

- 豆包：`AppKey`、`AccessKey`
- 科大讯飞：`AppId`、`ApiKey`、`ApiSecret`
- 百炼：`ApiKey`
- `AsrAppKey`、`TtsApiKey`：文档标注"暂无使用"

## 2. 关键参数

### 控制台机器人配置

参见 [语音对话机器人操作指南](../../raw/_short/operation-guide-341a932f019348c8.md)。

| 配置项 | 取值 / 说明 |
| --- | --- |
| 指令信息 | 官方预置模板：通用场景、服务满意度调研、家电上门安装预约、游戏福利推送介绍；支持自定义 |
| 变量 | 在指令中以 `${xxx}` 形式插入 |
| 特殊指令 | 回复中输出 `#[HangUp]` 触发挂机（当前仅支持该指令） |
| 音色模板 | 大模型音色，如龙小夏 V2、龙小夏 |
| 音量 | 0～100，越大越响 |
| 语速 | -500～500，越大越快 |
| 音调 | -500～500，越大越高 |
| 静默超时 | 1～60 秒，用户超时未回复则播报静默话术 |

### API 语音合成参数（PreviewVoice）

`Params` 与控制台滑块一一对应：`SpeechRate`（float，-500~500）、`Volume`（integer，0~100）、`PitchRate`（float，-500~500）。必填项为 `BusinessUnitId`、`NlsEngine`、`NlsAccessType`、`Voice`、`Text`；`Model`（如 `Qwen`）可选。详见 [PreviewVoice - TTS合成试听](../../raw/_short/api-bailianvoicebot-2025-01-01-previewvoice-3dde56b04f55b657.md)。

### 通用请求约定

- `BusinessUnitId`：百炼业务空间 ID，形如 `llm-c11iig67g863rih8`，几乎所有接口都需要。
- 资源 ID（`ApplicationId`、`VariableId`、`VocabularyId`、`CloneVoiceId`、`AccessProfileId`）均为 UUID 字符串。
- 分页参数 `PageNumber` / `PageSize`；列表接口返回 `TotalCount`。
- 统一响应结构：`RequestId`、`Code`（成功为 `OK`）、`HttpStatusCode`、`Message`、`Data`、`Params`。
- 热词 `Words` 为词到权重的映射，例如 `{"苹果":"2","香蕉":"3"}`；`GetVocabulary` 返回 `WordCount`。

> **注意**：多数接口文档把 `BusinessUnitId`、资源 ID 标为"否"（非必填），但 `UpdateVariable`、`UpdateVocabulary`、`ListApplications`、`DeleteApplication` 等同类接口标为"是"。标注不一致，实际调用建议一律传入 `BusinessUnitId` 与目标资源 ID。

## 3. 使用方式

### 3.1 控制台流程

1. 应用广场 → 全部应用 → 通义晓蜜 CCAI-语音对话机器人 → 立即开通。
2. 我的应用 → 创建应用，填写应用名称与描述，进入调试窗口。
3. 配置模型、指令信息、变量、语音配置、静默超时。
4. 点击"拨打"进行软电话测试，右侧查看对话预览。
5. 点击"发布"，提示"发布成功"后生效。
6. 我的应用中查看调用量报表（当天按小时、区间按天），并可修改/删除应用。

> **注意**：控制台测试拨测**不支持变量传入**，`${xxx}` 变量需通过 API 调用链路验证。

### 3.2 OpenAPI 接入

产品代号 `BailianVoiceBot/2025-01-01`，采用 RPC 签名风格，提供多语言预置 SDK；可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。自签名对接复杂度高（官方估计约 5 个工作日），建议优先使用 SDK。详见 [API概览](../../raw/_short/api-bailianvoicebot-2025-01-01-overview-77158f70e4ded133.md)。

典型编排顺序：

```text
CreateApplication            # 创建应用（Name 必填，Concurrency 并发数）
  → CreateApplicationVersion # 配置 ASR/TTS/NLU、Prompt、变量等
  → PublishApplicationVersion# 发布版本（可带 SourceVersionId）
  → BridgeWebCall            # 软电话测试通话
  → GetDataChannelCredential # 获取数据通道凭证（多端实时集成）
```

文件类操作（热词导入、音色克隆）先调用 `GenerateFileUploadParams` 获取上传信息，上传后把路径作为 `FileKey` 传入，例如 `vocabulary/热词导入单元测试.zip`、`voice_clone/音色克隆单元测试.wav`（见 [CreateCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-createclonevoice-7b39a48a8f79b3b1.md)）。

### 3.3 API 分组一览

| 分组 | 接口 |
| --- | --- |
| 应用管理 | `CreateApplication`、`UpdateApplication`、`GetApplication`、`ListApplications`、`DeleteApplication`、`CreateApplicationVersion`、`UpdateApplicationVersion`、`PublishApplicationVersion`、`ListNluModels`、`ListVoices`、`ListBackgroundMusics`、`PreviewVoice` |
| 变量管理 | `CreateVariable`、`UpdateVariable`、`ListVariable`、`DeleteVariable` |
| 热词管理 | `CreateVocabulary`、`UpdateVocabulary`、`GetVocabulary`、`ListVocabulary`、`DeleteVocabulary`、`ImportVocabulary`、`ExportVocabulary` |
| 克隆音管理 | `CreateCloneVoice`、`UpdateCloneVoice`、`ListCloneVoice`、`DeleteCloneVoice`、`ListCloneVoiceModels` |
| 三方语音配置 | `ListVoiceEngines`、`CreateVoiceAccessProfile`、`UpdateVoiceAccessProfile`、`ListVoiceAccessProfile`、`DeleteVoiceAccessProfile` |
| MQ 消息订阅 | `UpdateSubscription`、`GetSubscription`、`DisableSubscription` |
| 通话与通道 | `BridgeWebCall`、`GetDataChannelCredential`、`GenerateFileUploadParams` |

### 3.4 通话事件订阅（MQ）

通过 `UpdateSubscription` 配置 RocketMQ 推送，`EventSubscriptions` 可选事件：

- `Established`：接通
- `Released`：通话结束
- `RecordingReady`：录音就绪
- `CdrReady`：话单生成
- `LabelReady`：标签生成

`MqType` 支持 `ROCKET_MQ_4` / `ROCKET_MQ_5`，条件必填字段：

| 字段 | ROCKET_MQ_4 | ROCKET_MQ_5 |
| --- | --- | --- |
| `Endpoint`、`Topic` | 必填 | 必填 |
| `ProducerId` | 必填 | — |
| `UserName`、`Password`、`MqInstanceId` | — | 必填 |

`GetSubscription` 返回 `Disabled` 状态与完整配置，`DisableSubscription` 用于停用订阅。参数细节见 [UpdateSubscription - 更新订阅信息](../../raw/_short/api-bailianvoicebot-2025-01-01-updatesubscriptio-60509edb5ab772d9.md)。

### 3.5 权限配置

RamCode 为 `bailianvoicebot`，**授权粒度为操作级**，所有 Action 的资源类型均为"全部资源"（`*`），无条件关键字与关联操作。Action 命名规则为 `bailianvoicebot:<ApiName>`，例如 `bailianvoicebot:BridgeWebCall`、`bailianvoicebot:CreateApplication`。建议使用仅具备 API 访问权限的 RAM 用户 AccessKey，按最小权限原则授予所需 Action，避免使用主账号 AK。策略结构见 [授权信息](../../raw/_short/api-bailianvoicebot-2025-01-01-ram-4713103d26ee7c45.md)。

> **注意**：`ListApplications` 的访问级别在文档中标为 `none`，与其他 List 类接口的 `list` 不一致；编写 RAM 策略时按 Action 名称授权即可，不要依赖访问级别字段做批量通配。

## 4. 计费

- 开通免费，仅开通不使用不产生费用。
- 按**实际通话时长**后付费：**0.1 元/分钟**。
- 账单在阿里云"费用与成本"中查询；控制台仅提供调用量报表。

规则见 [伶鹊CCAI-语音对话机器人产品计费说明](../../raw/_short/billing-information-lingque-ccai-voice-dialogue--3055defccb38d6ed.md)。

## 5. 限制与注意事项

- **仅 Prompt 构建模式**：当前机器人配置只支持 Prompt（`NluEngine=PROMPTS`），无可视化流程编排。
- **特殊指令有限**：流程话术中的 `#[...]` 指令目前仅支持 `#[HangUp]`。
- **参数范围硬约束**：音量 0~100、语速/音调 -500~500、静默超时 1~60 秒，超出范围会触发 `Parameter.Enumeration` 等 400 错误。
- **分页固定值**：`ListVoices` 的 `PageSize` 文档标注为固定 1000 且不可修改，与其他列表接口可自由分页的行为不同。
- **克隆音状态**：`ListCloneVoice` 的 `Status` 枚举为 `Draft` / `Published`，未发布的克隆音不可用于线上通话。
- **并发**：应用侧 `Concurrency` 为并发设置（示例 10），需按业务话务量评估。
- **自签名成本高**：优先使用官方 SDK / OpenAPI Explorer；确需自签名可联系官方服务钉钉群 147535001692。

> **注意**：产品命名在不同文档中不统一——入口页与计费文档使用"伶鹊 CCAI"，产品概述与控制台路径使用"通义晓蜜 CCAI"，二者指向同一应用，检索控制台时以"通义晓蜜CCAI-语音对话机器人"为准。

> **注意**：部分接口文档的标题与摘要存在复制错误，例如 `ListVocabulary`、`GetVocabulary`、`ListCloneVoice` 摘要写作"获取实例详情"，`CreateVocabulary`、`CreateVoiceAccessProfile` 写作"创建实例"，`DeleteVocabulary`、`DeleteCloneVoice` 写作"删除场景"。请以接口名与参数表为准。

> **注意**：多数接口的"正常返回示例"中 `Code` 为 `OK`，但 `Message` 却是 `Instance llm-xxx does not exist.` 这类错误文案，属示例数据缺陷。判断成功请以 `Code == "OK"` 且 `HttpStatusCode == 200` 为准，不要匹配 `Message` 文本。

> **注意**：调用量报表描述不一致——正文说明统计"调用次数"（按小时/按天），而配图说明展示的是"总 Token / 总输入 Token / 总输出 Token"曲线。计费口径明确为通话时长，Token 曲线仅作参考，不能用于对账。

## 来源文档

- [官方应用-伶鹊CCAI-语音对话机器人](../../raw/_short/official-application-lingque-ccai-voice-dialogue-87d810de69596730.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-lingque-ccai-voice-dialogue-robot)
- [语音对话机器人产品概述](../../raw/_short/product-0verview-904083736bb27a58.md) · [官网](https://help.aliyun.com/zh/model-studio/product-0verview)
- [伶鹊CCAI-语音对话机器人产品计费说明](../../raw/_short/billing-information-lingque-ccai-voice-dialogue--3055defccb38d6ed.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-information-lingque-ccai-voice-dialogue-robot)
- [语音对话机器人操作指南](../../raw/_short/operation-guide-341a932f019348c8.md) · [官网](https://help.aliyun.com/zh/model-studio/operation-guide)
- [API参考](../../raw/_short/api-reference-chat6-710599d481f3e291.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-chat6)
- [API概览](../../raw/_short/api-bailianvoicebot-2025-01-01-overview-77158f70e4ded133.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-overview)
- [MQ消息订阅配置](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-mq-message-su-7a9c10d5b3f73d74.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-mq-message-subscription-configuration)
- [API目录](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-a3e0aaebf3254205.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir)
- [授权信息](../../raw/_short/api-bailianvoicebot-2025-01-01-ram-4713103d26ee7c45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-ram)
- [UpdateSubscription - 更新订阅信息](../../raw/_short/api-bailianvoicebot-2025-01-01-updatesubscriptio-60509edb5ab772d9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatesubscription)
- [DisableSubscription](../../raw/_short/api-bailianvoicebot-2025-01-01-disablesubscripti-f22896c4b14c0b95.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-disablesubscription)
- [GetSubscription](../../raw/_short/api-bailianvoicebot-2025-01-01-getsubscription-bc2d89609963ed9f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getsubscription)
- [DeleteVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevariable-7c5271aa15639a44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevariable)
- [ListVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-listvariable-462f64578d59af69.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvariable)
- [变量管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-variable-mana-af8af34f5ca75e40.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-variable-management)
- [UpdateVariable - 更新变量](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevariable-b80bd228277646f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevariable)
- [CreateVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-createvariable-d1308d6ebe89c76f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvariable)
- [三方语音配置](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-three-way-voi-178337299da7c814.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-three-way-voice-configuration)
- [ListVoiceEngines - 获取三方语音引擎列表](../../raw/_short/api-bailianvoicebot-2025-01-01-listvoiceengines-98d143cebd47d7e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvoiceengines)
- [UpdateVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevoiceaccess-275b3f4aa3b62c8f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevoiceaccessprofile)
- [ListVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-listvoiceaccesspr-b2d8f87a2cf31303.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvoiceaccessprofile)
- [CreateVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-createvoiceaccess-15fc791559669311.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvoiceaccessprofile)
- [DeleteVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevoiceaccess-0720f5024c08aaff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevoiceaccessprofile)
- [热词管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-hot-word-mana-01409403a2eca9db.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-hot-word-management)
- [ListVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-listvocabulary-01d0a1445904e554.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvocabulary)
- [UpdateVocabulary - 更新热词](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevocabulary-87dfb4e4e91641d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevocabulary)
- [ImportVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-importvocabulary-3077594317ee2467.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-importvocabulary)
- [GetVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-getvocabulary-fe02b4db6537645d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getvocabulary)
- [ExportVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-exportvocabulary-b749fae412983446.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-exportvocabulary)
- [CreateVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-createvocabulary-3e19496a7be85c91.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvocabulary)
- [DeleteVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevocabulary-997e231c7b3790ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevocabulary)
- [克隆音管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-clone-tone-ma-15c36b38ca385ad1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-clone-tone-management)
- [DeleteCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-deleteclonevoice-727cffde29a328a2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deleteclonevoice)
- [ListCloneVoiceModels](../../raw/_short/api-bailianvoicebot-2025-01-01-listclonevoicemod-266c15dd2f6bef8e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listclonevoicemodels)
- [ListCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-listclonevoice-b52c319e14d63ca5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listclonevoice)
- [UpdateCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-updateclonevoice-0e5b3e30598f9fba.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updateclonevoice)
- [CreateCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-createclonevoice-7b39a48a8f79b3b1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createclonevoice)
- [应用管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-application-m-dd31dc5a4da4f315.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-application-management)
- [DeleteApplication](../../raw/_short/api-bailianvoicebot-2025-01-01-deleteapplication-9b84e9b87fd151d3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deleteapplication)
- [ListNluModels](../../raw/_short/api-bailianvoicebot-2025-01-01-listnlumodels-3666b64a51e391c7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listnlumodels)
- [PreviewVoice - TTS合成试听](../../raw/_short/api-bailianvoicebot-2025-01-01-previewvoice-3dde56b04f55b657.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-previewvoice)
- [ListVoices](../../raw/_short/api-bailianvoicebot-2025-01-01-listvoices-e1924082f3684eeb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvoices)
- [ListBackgroundMusics](../../raw/_short/api-bailianvoicebot-2025-01-01-listbackgroundmus-fe993b4c2242eae6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listbackgroundmusics)
- [ListApplications](../../raw/_short/api-bailianvoicebot-2025-01-01-listapplications-4a71f51cfc7fc8ed.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listapplications)
- [UpdateApplication - 修改语音机器人应用](../../raw/_short/api-bailianvoicebot-2025-01-01-updateapplication-b5590f3e1b8177a1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updateapplication)
- [CreateApplicationVersion](../../raw/_short/api-bailianvoicebot-2025-01-01-createapplication-0010e1d19b940395.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createapplicationversion)
- [CreateApplication](../../raw/_short/api-bailianvoicebot-2025-01-01-createapplication-accebf2655f77566.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createapplication)
- [UpdateApplicationVersion](../../raw/_short/api-bailianvoicebot-2025-01-01-updateapplication-396d3974205b9979.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updateapplicationversion)
- [GetApplication](../../raw/_short/api-bailianvoicebot-2025-01-01-getapplication-ed15e755cb168597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getapplication)
- [PublishApplicationVersion](../../raw/_short/api-bailianvoicebot-2025-01-01-publishapplicatio-5650857b5047bf77.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-publishapplicationversion)
- [GetDataChannelCredential](../../raw/_short/api-bailianvoicebot-2025-01-01-getdatachannelcre-c91633cfe2d6898e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getdatachannelcredential)
- [BridgeWebCall](../../raw/_short/api-bailianvoicebot-2025-01-01-bridgewebcall-bf1bdc82d4be852a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-bridgewebcall)
- [GenerateFileUploadParams](../../raw/_short/api-bailianvoicebot-2025-01-01-generatefileuploa-7b5767898dfce792.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-generatefileuploadparams)
- [版本说明](../../raw/_short/api-bailianvoicebot-2025-01-01-changeset-68ad8693f0eaddf5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-changeset)


