# agent development official application lingque ccai voice dialogue robot

伶鹊CCAI-语音对话机器人（通义晓蜜CCAI）是百炼平台应用广场中的官方应用，支持通过 Prompt 构建模式快速搭建具备大模型对话、语音播报（TTS）、语音转写（ASR）能力的实时语音交互机器人。开发者可通过控制台或 OpenAPI（`BailianVoiceBot/2025-01-01`）完成应用创建、配置、发布和通话集成，按实际通话时长计费。

## 支持的模型与功能

### 对话模型（NLU）

通过 [ListNluModels](../../raw/_short/api-bailianvoicebot-2025-01-01-listnlumodels-3666b64a51e391c7.md) 接口可获取当前可用模型列表：

| 模型 ID | 名称 |
|---------|------|
| `qwen-plus` | 通义千问-Plus |
| `qwen-max` | 通义千问-Max |
| `qwen-turbo` | 通义千问-Turbo |

### TTS 引擎与音色

支持三种 TTS 引擎（`NlsEngine`）：

- **BAILIAN** — 百炼内置引擎，提供龙小夏V2、Cherry 等预置音色
- **VOLC** — 豆包（火山引擎），需配置 AppKey + AccessKey
- **IFLYTEK** — 科大讯飞，需配置 AppId + ApiKey + ApiSecret

调用方式（`NlsAccessType`）分为 `MANAGED`（平台托管）和 `PROVIDED`（三方自带）。

### 克隆音色

支持基于音频文件创建自定义音色，可用克隆模型：

- **CosyVoice** — 口音还原相似度高、韵律流畅
- **QwenVc**

通过 [CreateCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-createclonevoice-7b39a48a8f79b3b1.md) 上传 `.wav` 文件并指定模型即可创建。

### 其他能力

- **热词管理**：提升 ASR 对专业术语的识别率，支持 CRUD 及批量导入/导出
- **变量管理**：在 Prompt 中通过 `${xxx}` 插入动态变量，运行时传入实际值
- **MQ 消息订阅**：支持 RocketMQ 4/5，可订阅接通、通话结束、录音就绪、话单生成、标签生成等事件
- **背景音**：通过 ListBackgroundMusics 获取可用背景音列表
- **特殊指令**：Prompt 中支持 `#[HangUp]` 挂机指令

## 关键参数

### 语音配置参数

| 参数 | 范围 | 说明 |
|------|------|------|
| Volume（音量） | 0 ~ 100 | 值越大声音越响亮 |
| SpeechRate（语速） | -500 ~ 500 | 值越大语速越快 |
| PitchRate（音调） | -500 ~ 500 | 值越大音调越高昂 |
| 静默超时 | 1 ~ 60 秒 | 用户无回复超过该时长后播报静默话术 |

### 应用核心字段

| 字段 | 说明 |
|------|------|
| `BusinessUnitId` | 百炼业务空间 ID，格式如 `llm-xxxxx`，几乎所有 API 必传 |
| `ApplicationId` | 应用唯一标识（UUID） |
| `Concurrency` | 并发数量设置 |
| `NluAccessType` | NLU 访问方式，当前仅支持 `MANAGED` |

### MQ 订阅事件类型

| 事件 | 含义 |
|------|------|
| `Established` | 通话接通 |
| `Released` | 通话结束 |
| `RecordingReady` | 录音就绪 |
| `CdrReady` | 话单生成 |
| `LabelReady` | 标签生成 |

## 使用方式

### 控制台操作流程

1. **开通服务**：进入[应用广场](https://bailian.console.aliyun.com/#/app-market) → 全部应用 → 通义晓蜜CCAI-语音对话机器人 → 立即开通
2. **创建应用**：我的应用 → 创建应用 → 填写名称和描述
3. **配置机器人**：选择模型、编写/选择指令模板、配置语音参数和高级选项
4. **测试**：点击"拨打"按钮发起软电话测试
5. **发布**：点击发布按钮，提示"发布成功"后即可通过 API 调用

详细步骤参见[语音对话机器人操作指南](../../raw/_short/operation-guide-341a932f019348c8.md)。

### API 集成

产品 OpenAPI 版本为 `BailianVoiceBot/2025-01-01`，采用 RPC 签名风格。推荐使用阿里云预置 SDK 调用，也可通过 [OpenAPI Explorer](https://api.aliyun.com/api/BailianVoiceBot/2025-01-01/) 在线调试。

核心 API 分组：

| 分组 | 主要接口 |
|------|----------|
| 应用管理 | CreateApplication、UpdateApplication、DeleteApplication、ListApplications、CreateApplicationVersion、PublishApplicationVersion |
| 通话 | BridgeWebCall（软电话测试）、GetDataChannelCredential（数据通道凭证） |
| 变量管理 | CreateVariable、UpdateVariable、DeleteVariable、ListVariable |
| 热词管理 | CreateVocabulary、UpdateVocabulary、ImportVocabulary、ExportVocabulary |
| 克隆音管理 | CreateCloneVoice、UpdateCloneVoice、DeleteCloneVoice、ListCloneVoice |
| 三方语音配置 | CreateVoiceAccessProfile、UpdateVoiceAccessProfile、ListVoiceEngines |
| MQ 订阅 | UpdateSubscription、GetSubscription、DisableSubscription |
| 辅助 | PreviewVoice（TTS试听）、ListVoices、ListNluModels、ListBackgroundMusics、GenerateFileUploadParams |

完整接口列表参见 [API概览](../../raw/_short/api-bailianvoicebot-2025-01-01-overview-77158f70e4ded133.md)。

### 典型 API 调用示例

**创建应用：**

```json
// POST BailianVoiceBot/2025-01-01/CreateApplication
{
  "BusinessUnitId": "llm-c11iig67g863rih8",
  "Name": "客服外呼机器人",
  "Description": "家电安装预约确认",
  "Concurrency": 10,
  "NluAccessType": "MANAGED"
}
```

**TTS 试听：**

```json
// POST BailianVoiceBot/2025-01-01/PreviewVoice
{
  "BusinessUnitId": "llm-c11iig67g863rih8",
  "NlsEngine": "BAILIAN",
  "NlsAccessType": "MANAGED",
  "Voice": "Cherry",
  "Text": "你好，很高兴认识你",
  "Params": {
    "SpeechRate": 0,
    "Volume": 50,
    "PitchRate": 0
  }
}
```

## 计费说明

- 免费开通，不使用不产生费用
- **按实际通话时长计费：0.1 元/分钟**
- 账单详情前往[费用与成本](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)查询

详见[伶鹊CCAI-语音对话机器人产品计费说明](../../raw/_short/billing-information-lingque-ccai-voice-dialogue--3055defccb38d6ed.md)。

## 限制和注意事项

> **注意**：控制台测试时不支持变量传入，变量仅在 API 调用时生效。

- RAM 授权粒度为**操作级**，所有操作的资源类型均为"全部资源"（`*`），不支持资源级细粒度授权。RamCode 为 `bailianvoicebot`。
- 自签名对接复杂度高（约 5 个工作日），建议优先使用 SDK 或联系技术支持（钉钉群：147535001692）。
- 三方语音引擎（VOLC/IFLYTEK）需自行准备对应平台的密钥，通过 VoiceAccessProfile 接口配置后方可使用。
- `ListVoices` 接口的 PageSize 固定为 1000，不可修改。
- 克隆音状态分为 `Draft` 和 `Published`，需发布后才能在应用中使用。
- 指令模板当前预置四种场景：通用场景、服务满意度调研、家电上门安装预约、游戏福利推送介绍。

> **注意**：产品概述文档中使用"通义晓蜜CCAI"名称，而计费及 API 文档使用"伶鹊CCAI"名称，两者指同一产品，属于品牌名称迭代，功能无差异。

## 来源文档

- [官方应用-伶鹊CCAI-语音对话机器人](../../raw/_short/official-application-lingque-ccai-voice-dialogue-87d810de69596730.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-lingque-ccai-voice-dialogue-robot)
- [语音对话机器人产品概述](../../raw/_short/product-0verview-904083736bb27a58.md) · [官网](https://help.aliyun.com/zh/model-studio/product-0verview)
- [伶鹊CCAI-语音对话机器人产品计费说明](../../raw/_short/billing-information-lingque-ccai-voice-dialogue--3055defccb38d6ed.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-information-lingque-ccai-voice-dialogue-robot)
- [语音对话机器人操作指南](../../raw/_short/operation-guide-341a932f019348c8.md) · [官网](https://help.aliyun.com/zh/model-studio/operation-guide)
- [API参考](../../raw/_short/api-reference-chat6-710599d481f3e291.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-chat6)
- [API概览](../../raw/_short/api-bailianvoicebot-2025-01-01-overview-77158f70e4ded133.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-overview)
- [MQ消息订阅配置](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-mq-message-su-7a9c10d5b3f73d74.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-mq-message-subscription-configuration)
- [授权信息](../../raw/_short/api-bailianvoicebot-2025-01-01-ram-4713103d26ee7c45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-ram)
- [API目录](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-a3e0aaebf3254205.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir)
- [UpdateSubscription - 更新订阅信息](../../raw/_short/api-bailianvoicebot-2025-01-01-updatesubscriptio-60509edb5ab772d9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatesubscription)
- [GetSubscription](../../raw/_short/api-bailianvoicebot-2025-01-01-getsubscription-bc2d89609963ed9f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getsubscription)
- [DisableSubscription](../../raw/_short/api-bailianvoicebot-2025-01-01-disablesubscripti-f22896c4b14c0b95.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-disablesubscription)
- [变量管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-variable-mana-af8af34f5ca75e40.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-variable-management)
- [ListVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-listvariable-462f64578d59af69.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvariable)
- [DeleteVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevariable-7c5271aa15639a44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevariable)
- [UpdateVariable - 更新变量](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevariable-b80bd228277646f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevariable)
- [CreateVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-createvariable-d1308d6ebe89c76f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvariable)
- [ListVoiceEngines - 获取三方语音引擎列表](../../raw/_short/api-bailianvoicebot-2025-01-01-listvoiceengines-98d143cebd47d7e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvoiceengines)
- [三方语音配置](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-three-way-voi-178337299da7c814.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-three-way-voice-configuration)
- [DeleteVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevoiceaccess-0720f5024c08aaff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevoiceaccessprofile)
- [ListVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-listvoiceaccesspr-b2d8f87a2cf31303.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvoiceaccessprofile)
- [UpdateVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevoiceaccess-275b3f4aa3b62c8f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevoiceaccessprofile)
- [热词管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-hot-word-mana-01409403a2eca9db.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-hot-word-management)
- [CreateVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-createvoiceaccess-15fc791559669311.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvoiceaccessprofile)
- [UpdateVocabulary - 更新热词](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevocabulary-87dfb4e4e91641d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevocabulary)
- [ImportVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-importvocabulary-3077594317ee2467.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-importvocabulary)
- [ListVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-listvocabulary-01d0a1445904e554.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvocabulary)
- [GetVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-getvocabulary-fe02b4db6537645d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getvocabulary)
- [ExportVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-exportvocabulary-b749fae412983446.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-exportvocabulary)
- [CreateVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-createvocabulary-3e19496a7be85c91.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvocabulary)
- [克隆音管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-clone-tone-ma-15c36b38ca385ad1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-clone-tone-management)
- [DeleteVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevocabulary-997e231c7b3790ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevocabulary)
- [ListCloneVoiceModels](../../raw/_short/api-bailianvoicebot-2025-01-01-listclonevoicemod-266c15dd2f6bef8e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listclonevoicemodels)
- [ListCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-listclonevoice-b52c319e14d63ca5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listclonevoice)
- [DeleteCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-deleteclonevoice-727cffde29a328a2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deleteclonevoice)
- [CreateCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-createclonevoice-7b39a48a8f79b3b1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createclonevoice)
- [UpdateCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-updateclonevoice-0e5b3e30598f9fba.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updateclonevoice)
- [应用管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-application-m-dd31dc5a4da4f315.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-application-management)
- [DeleteApplication](../../raw/_short/api-bailianvoicebot-2025-01-01-deleteapplication-9b84e9b87fd151d3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deleteapplication)
- [ListNluModels](../../raw/_short/api-bailianvoicebot-2025-01-01-listnlumodels-3666b64a51e391c7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listnlumodels)
- [PreviewVoice - TTS合成试听](../../raw/_short/api-bailianvoicebot-2025-01-01-previewvoice-3dde56b04f55b657.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-previewvoice)
- [ListVoices](../../raw/_short/api-bailianvoicebot-2025-01-01-listvoices-e1924082f3684eeb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvoices)
- [ListBackgroundMusics](../../raw/_short/api-bailianvoicebot-2025-01-01-listbackgroundmus-fe993b4c2242eae6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listbackgroundmusics)
- [CreateApplicationVersion](../../raw/_short/api-bailianvoicebot-2025-01-01-createapplication-0010e1d19b940395.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createapplicationversion)
- [ListApplications](../../raw/_short/api-bailianvoicebot-2025-01-01-listapplications-4a71f51cfc7fc8ed.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listapplications)
- [UpdateApplication - 修改语音机器人应用](../../raw/_short/api-bailianvoicebot-2025-01-01-updateapplication-b5590f3e1b8177a1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updateapplication)
- [CreateApplication](../../raw/_short/api-bailianvoicebot-2025-01-01-createapplication-accebf2655f77566.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createapplication)
- [UpdateApplicationVersion](../../raw/_short/api-bailianvoicebot-2025-01-01-updateapplication-396d3974205b9979.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updateapplicationversion)
- [GetApplication](../../raw/_short/api-bailianvoicebot-2025-01-01-getapplication-ed15e755cb168597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getapplication)
- [PublishApplicationVersion](../../raw/_short/api-bailianvoicebot-2025-01-01-publishapplicatio-5650857b5047bf77.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-publishapplicationversion)
- [GenerateFileUploadParams](../../raw/_short/api-bailianvoicebot-2025-01-01-generatefileuploa-7b5767898dfce792.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-generatefileuploadparams)
- [BridgeWebCall](../../raw/_short/api-bailianvoicebot-2025-01-01-bridgewebcall-bf1bdc82d4be852a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-bridgewebcall)
- [GetDataChannelCredential](../../raw/_short/api-bailianvoicebot-2025-01-01-getdatachannelcre-c91633cfe2d6898e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getdatachannelcredential)
- [版本说明](../../raw/_short/api-bailianvoicebot-2025-01-01-changeset-68ad8693f0eaddf5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-changeset)


