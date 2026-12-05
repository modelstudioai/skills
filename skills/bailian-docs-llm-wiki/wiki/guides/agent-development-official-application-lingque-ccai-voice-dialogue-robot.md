# agent development official application lingque ccai voice dialogue robot

伶鹊CCAI-语音对话机器人（通义晓蜜CCAI）是百炼平台提供的官方应用，支持通过 Prompt 构建模式快速搭建具备大模型对话、语音播报和语音转写能力的实时语音交互机器人。开发者可通过控制台可视化配置或 OpenAPI（`BailianVoiceBot/2025-01-01`）进行应用管理、音色克隆、热词管理及三方语音引擎集成，按实际通话时长计费（0.1元/分钟）。

## 支持的模型与核心功能

### 对话模型

根据[语音对话机器人操作指南](../../raw/_short/operation-guide-341a932f019348c8.md)，当前支持以下 NLU 模型：

| 模型 ID | 名称 |
|---------|------|
| `qwen-plus` | 通义千问-Plus |
| `qwen-max` | 通义千问-Max |
| `qwen-turbo` | 通义千问-Turbo |

可通过 [ListNluModels](../../raw/_short/api-bailianvoicebot-2025-01-01-listnlumodels-3666b64a51e391c7.md) API 获取最新可用模型列表。

### TTS 语音引擎

支持三种引擎接入方式：

| 引擎标识 | 说明 | 调用方式 |
|----------|------|----------|
| `BAILIAN` | 百炼内置引擎 | MANAGED / PROVIDED |
| `VOLC` | 豆包（火山引擎） | PROVIDED |
| `IFLYTEK` | 科大讯飞 | PROVIDED |

### 音色克隆模型

通过 [CreateCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-createclonevoice-7b39a48a8f79b3b1.md) API 创建自定义音色，支持模型：

- **CosyVoice** — 口音还原相似度高、韵律流畅
- **QwenVc** — 通义语音克隆

### 其他能力

- **热词管理**：提升 ASR 对专业术语的识别率，支持 CRUD 及批量导入导出
- **变量管理**：在 Prompt 中通过 `${xxx}` 插入动态变量
- **MQ 消息订阅**：支持 RocketMQ 4/5，可订阅接通、通话结束、录音就绪、话单生成、标签生成等事件
- **背景音**：提供预置背景音（如"办公氛围"），通过 ListBackgroundMusics 获取
- **指令控制**：支持 `#[HangUp]` 挂机指令

## 关键参数

### 语音配置参数

| 参数 | 范围 | 说明 |
|------|------|------|
| Volume（音量） | 0 ~ 100 | 值越大声音越响亮 |
| SpeechRate（语速） | -500 ~ 500 | 值越大语速越快 |
| PitchRate（音调） | -500 ~ 500 | 值越大音调越高昂 |
| 静默超时 | 1 ~ 60 秒 | 用户无回复超过该时长后播报静默话术 |

### 三方语音引擎凭证

根据 [UpdateVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevoiceaccess-275b3f4aa3b62c8f.md)：

| 引擎 | 必填字段 |
|------|----------|
| 豆包 (VOLC) | AppKey, AccessKey |
| 科大讯飞 (IFLYTEK) | AppId, ApiKey, ApiSecret |
| 百炼 (BAILIAN) | ApiKey |

### MQ 订阅事件类型

| 事件 | 含义 |
|------|------|
| `Established` | 通话接通 |
| `Released` | 通话结束 |
| `RecordingReady` | 录音就绪 |
| `CdrReady` | 话单生成 |
| `LabelReady` | 标签生成 |

## 使用方式

### 控制台操作

1. 进入 **应用广场 → 全部应用 → 通义晓蜜CCAI-语音对话机器人 → 立即开通**
2. 点击 **我的应用 → 创建应用**，填写名称和描述
3. 配置机器人：选择模型、编写/选择指令模板、设置语音参数
4. 点击"拨打"按钮进行测试
5. 测试通过后点击"发布"

> **注意**：控制台测试时不支持变量传入，需通过 API 调用时传参。

### API 接入

产品代码为 `BailianVoiceBot`，API 版本 `2025-01-01`，采用 RPC 签名风格。详见 [API概览](../../raw/_short/api-bailianvoicebot-2025-01-01-overview-77158f70e4ded133.md)。

**核心 API 分组：**

| 分组 | 主要接口 |
|------|----------|
| 应用管理 | CreateApplication, UpdateApplication, GetApplication, ListApplications, DeleteApplication |
| 版本管理 | CreateApplicationVersion, UpdateApplicationVersion, PublishApplicationVersion |
| 通话测试 | BridgeWebCall（软电话测试）, GetDataChannelCredential |
| 变量管理 | CreateVariable, UpdateVariable, ListVariable, DeleteVariable |
| 热词管理 | CreateVocabulary, UpdateVocabulary, ImportVocabulary, ExportVocabulary |
| 克隆音管理 | CreateCloneVoice, UpdateCloneVoice, ListCloneVoice, DeleteCloneVoice |
| 三方语音配置 | CreateVoiceAccessProfile, UpdateVoiceAccessProfile, ListVoiceEngines |
| MQ 订阅 | UpdateSubscription, GetSubscription, DisableSubscription |
| 辅助 | PreviewVoice（TTS试听）, ListVoices, ListBackgroundMusics, GenerateFileUploadParams |

**典型工作流（API）：**

```
CreateApplication → CreateApplicationVersion（配置Prompt/ASR/TTS）
→ PublishApplicationVersion → BridgeWebCall（测试）
→ UpdateSubscription（配置事件回调）
```

所有接口的 RAM Action 前缀为 `bailianvoicebot:`，授权粒度为操作级，资源类型为全部资源（`*`）。建议使用 RAM 子账号并遵循最小权限原则。

## 计费说明

根据[伶鹊CCAI-语音对话机器人产品计费说明](../../raw/_short/billing-information-lingque-ccai-voice-dialogue--3055defccb38d6ed.md)：

- 免费开通，不使用不产生费用
- **按实际通话时长计费：0.1 元/分钟**
- 账单详情前往阿里云费用与成本中心查询

## 限制和注意事项

> **注意**：产品概述文档中使用"通义晓蜜CCAI"名称，而计费文档和操作指南标题使用"伶鹊CCAI"，两者指同一产品，属于品牌名称迭代，功能无差异。

- 当前仅支持 **Prompt 构建模式**，不支持可视化流程编排
- 预置指令模板共 4 种：通用场景、服务满意度调研、家电上门安装预约、游戏福利推送介绍
- 控制台调试不支持变量注入，生产环境需通过 API 传入变量值
- ListVoices 接口的 PageSize 固定为 1000，不可修改
- 自签名对接复杂度高（约 5 个工作日），建议优先使用官方 SDK 或联系技术支持（钉钉群：147535001692）
- 克隆音状态分为 `Draft` 和 `Published`，需发布后方可在应用中使用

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


