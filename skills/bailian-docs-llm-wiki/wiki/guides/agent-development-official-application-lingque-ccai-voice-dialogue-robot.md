# agent development official application lingque ccai voice dialogue robot

通义晓蜜 CCAI-语音对话机器人是百炼平台提供的官方应用，支持通过 Prompt 构建模式快速搭建具备大模型对话、语音播报及实时交互能力的智能体。该应用允许开发者自定义音色、语速及人设指令，并支持多端集成与 API 调用，适用于客服外呼、满意度调研等场景。

## 核心功能与配置

### 1. Prompt 构建模式
机器人配置主要基于 Prompt 构建模式，开发者可通过结构化文本定义角色、技能及约束条件。
*   **模型选择**：支持通义千问-Plus、通义千问-Max、通义千问-Turbo 等大模型。
*   **指令模板**：内置通用场景、服务满意度调研、家电上门安装预约、游戏福利推送介绍等官方模板，也支持完全自定义。
*   **变量注入**：在指令中可使用 `${xxx}` 样式插入动态变量，实现个性化对话内容。
*   **特殊指令**：支持在回复中添加 `#[HangUp]` 等指令以控制通话行为（如自动挂机）。

详细配置步骤请参考 [语音对话机器人操作指南](../../raw/_short/operation-guide-341a932f019348c8.md)。

### 2. 语音参数配置
为了实现自然的语音交互，系统提供精细的 TTS（文本转语音）参数调节能力：
*   **音色模板**：可选择预置的大模型音色（如龙小夏 V2），或通过 API 管理克隆音色。
*   **音量**：范围 0～100，数值越大声音越响亮。
*   **语速**：范围 -500～500，数值越大语速越快。
*   **音调**：范围 -500～500，数值越大音调越高昂。
*   **静默超时**：高级配置中可设置 1～60 秒的静默超时时长，超时后系统将播报预设的静默话术。

> **注意**：目前通过控制台调试窗口测试时，不支持传入动态变量，仅用于验证基础 Prompt 和语音效果。

### 3. 三方语音引擎支持
除了百炼自有的 TTS 引擎，该产品还支持接入第三方语音引擎，包括豆包（VOLC）、科大讯飞（IFLYTEK）等。开发者需通过 API 创建对应的 `VoiceAccessProfile` 来配置 AppKey、ApiKey 等鉴权信息。具体接口参见 [CreateVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-createvoiceaccess-15fc791559669311.md)。

## API 使用方式

本产品采用 RPC 签名风格的 OpenAPI，版本号为 `BailianVoiceBot/2025-01-01`。阿里云提供了 Java、Python 等多语言 SDK，建议优先使用 SDK 进行开发以避免复杂的签名计算。

### 关键 API 模块
1.  **应用管理**：
    *   `CreateApplication` / `UpdateApplication`：创建或修改语音机器人应用基本信息。
    *   `PublishApplicationVersion`：发布应用版本，使配置生效。
    *   `ListApplications`：查询当前业务空间下的应用列表。
2.  **变量管理**：
    *   `CreateVariable` / `UpdateVariable`：定义对话中使用的动态变量（如用户姓名、年龄）。
    *   `ListVariable`：获取变量列表，支持模糊搜索。
3.  **热词管理**：
    *   `CreateVocabulary` / `ImportVocabulary`：上传或创建热词库，提升 ASR（语音识别）对专业术语的识别准确率。
4.  **消息订阅 (MQ)**：
    *   `UpdateSubscription`：配置 RocketMQ 事件订阅，接收通话接通 (`Established`)、结束 (`Released`)、录音就绪 (`RecordingReady`) 等异步通知。

完整的 API 目录及授权信息请查阅 [API概览](../../raw/_short/api-bailianvoicebot-2025-01-01-overview-77158f70e4ded133.md)。

## 计费说明

伶鹊 CCAI-语音对话机器人采用**按量付费**模式，无固定月租费用。
*   **开通费用**：免费开通，不使用不产生费用。
*   **通话费用**：**0.1 元/分钟**。计费依据为实际通话时长。

账单详情可在阿里云“费用与成本”中心查询。更多计费规则详见 [伶鹊CCAI-语音对话机器人产品计费说明](../../raw/_short/billing-information-lingque-ccai-voice-dialogue--3055defccb38d6ed.md)。

## 限制与注意事项

1.  **安全最佳实践**：强烈建议使用 RAM 用户而非主账号 AccessKey 进行 API 调用，并遵循最小权限原则配置策略。若需自签名对接，建议加入官方钉钉群（147535001692）获取技术支持。
2.  **并发控制**：应用创建时可设置 `Concurrency`（并发数），默认值通常为 10，需根据业务流量合理调整以避免限流。
3.  **数据监控**：控制台提供按时、按日的调用量报表，包含总 Token、输入/输出 Token 统计，便于成本预估。
4.  **音色克隆**：支持通过 `CreateCloneVoice` API 上传音频文件进行音色克隆，目前支持的模型包括 CosyVoice 和 QwenVc。

## 来源文档

- [语音对话机器人产品概述](../../raw/_short/product-0verview-904083736bb27a58.md) · [官网](https://help.aliyun.com/zh/model-studio/product-0verview)
- [官方应用-伶鹊CCAI-语音对话机器人](../../raw/_short/official-application-lingque-ccai-voice-dialogue-87d810de69596730.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-lingque-ccai-voice-dialogue-robot)
- [API参考](../../raw/_short/api-reference-chat6-710599d481f3e291.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-chat6)
- [伶鹊CCAI-语音对话机器人产品计费说明](../../raw/_short/billing-information-lingque-ccai-voice-dialogue--3055defccb38d6ed.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-information-lingque-ccai-voice-dialogue-robot)
- [语音对话机器人操作指南](../../raw/_short/operation-guide-341a932f019348c8.md) · [官网](https://help.aliyun.com/zh/model-studio/operation-guide)
- [API概览](../../raw/_short/api-bailianvoicebot-2025-01-01-overview-77158f70e4ded133.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-overview)
- [API目录](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-a3e0aaebf3254205.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir)
- [授权信息](../../raw/_short/api-bailianvoicebot-2025-01-01-ram-4713103d26ee7c45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-ram)
- [MQ消息订阅配置](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-mq-message-su-7a9c10d5b3f73d74.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-mq-message-subscription-configuration)
- [UpdateSubscription - 更新订阅信息](../../raw/_short/api-bailianvoicebot-2025-01-01-updatesubscriptio-60509edb5ab772d9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatesubscription)
- [GetSubscription](../../raw/_short/api-bailianvoicebot-2025-01-01-getsubscription-bc2d89609963ed9f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getsubscription)
- [变量管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-variable-mana-af8af34f5ca75e40.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-variable-management)
- [DisableSubscription](../../raw/_short/api-bailianvoicebot-2025-01-01-disablesubscripti-f22896c4b14c0b95.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-disablesubscription)
- [DeleteVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevariable-7c5271aa15639a44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevariable)
- [UpdateVariable - 更新变量](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevariable-b80bd228277646f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevariable)
- [ListVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-listvariable-462f64578d59af69.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvariable)
- [三方语音配置](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-three-way-voi-178337299da7c814.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-three-way-voice-configuration)
- [ListVoiceEngines - 获取三方语音引擎列表](../../raw/_short/api-bailianvoicebot-2025-01-01-listvoiceengines-98d143cebd47d7e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvoiceengines)
- [CreateVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-createvariable-d1308d6ebe89c76f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvariable)
- [ListVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-listvoiceaccesspr-b2d8f87a2cf31303.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvoiceaccessprofile)
- [UpdateVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevoiceaccess-275b3f4aa3b62c8f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevoiceaccessprofile)
- [DeleteVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevoiceaccess-0720f5024c08aaff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevoiceaccessprofile)
- [UpdateVocabulary - 更新热词](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevocabulary-87dfb4e4e91641d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevocabulary)
- [热词管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-hot-word-mana-01409403a2eca9db.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-hot-word-management)
- [ListVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-listvocabulary-01d0a1445904e554.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvocabulary)
- [CreateVoiceAccessProfile](../../raw/_short/api-bailianvoicebot-2025-01-01-createvoiceaccess-15fc791559669311.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvoiceaccessprofile)
- [ImportVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-importvocabulary-3077594317ee2467.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-importvocabulary)
- [GetVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-getvocabulary-fe02b4db6537645d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getvocabulary)
- [ExportVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-exportvocabulary-b749fae412983446.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-exportvocabulary)
- [DeleteVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevocabulary-997e231c7b3790ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevocabulary)
- [克隆音管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-clone-tone-ma-15c36b38ca385ad1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-clone-tone-management)
- [ListCloneVoiceModels](../../raw/_short/api-bailianvoicebot-2025-01-01-listclonevoicemod-266c15dd2f6bef8e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listclonevoicemodels)
- [DeleteCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-deleteclonevoice-727cffde29a328a2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deleteclonevoice)
- [ListCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-listclonevoice-b52c319e14d63ca5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listclonevoice)
- [CreateCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-createclonevoice-7b39a48a8f79b3b1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createclonevoice)
- [UpdateCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-updateclonevoice-0e5b3e30598f9fba.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updateclonevoice)
- [DeleteApplication](../../raw/_short/api-bailianvoicebot-2025-01-01-deleteapplication-9b84e9b87fd151d3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deleteapplication)
- [应用管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-application-m-dd31dc5a4da4f315.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-application-management)
- [ListNluModels](../../raw/_short/api-bailianvoicebot-2025-01-01-listnlumodels-3666b64a51e391c7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listnlumodels)
- [PreviewVoice - TTS合成试听](../../raw/_short/api-bailianvoicebot-2025-01-01-previewvoice-3dde56b04f55b657.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-previewvoice)
- [ListVoices](../../raw/_short/api-bailianvoicebot-2025-01-01-listvoices-e1924082f3684eeb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvoices)
- [ListBackgroundMusics](../../raw/_short/api-bailianvoicebot-2025-01-01-listbackgroundmus-fe993b4c2242eae6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listbackgroundmusics)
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
- [CreateVocabulary](../../raw/_short/api-bailianvoicebot-2025-01-01-createvocabulary-3e19496a7be85c91.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvocabulary)


