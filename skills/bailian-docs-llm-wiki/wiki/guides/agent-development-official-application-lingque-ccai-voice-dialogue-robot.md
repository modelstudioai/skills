# agent development official application lingque ccai voice dialogue robot

通义晓蜜 CCAI-语音对话机器人是百炼平台提供的官方应用，支持通过 Prompt 构建模式快速搭建具备大模型对话、语音播报及实时交互能力的智能体。该应用允许开发者自定义人设、音色及高级配置，并提供了完整的 API 接口以实现多端集成与自动化管理。

## 核心功能与配置

### Prompt 构建模式
机器人配置主要基于 Prompt 构建模式，开发者可通过结构化文本定义角色、技能及约束条件。系统内置了通用场景、服务满意度调研等多种指令模板，同时也支持完全自定义指令。在指令中可使用 `${xxx}` 样式插入变量，或通过 `#[...]` 格式添加特殊指令（如挂机指令 `#[HangUp]`）。

详细的产品能力介绍及优势分析请参考 [语音对话机器人产品概述](../../raw/_short/product-0verview-904083736bb27a58.md)。

### 模型选择
目前支持的对话模型包括：
*   通义千问-Plus
*   通义千问-Max
*   通义千问-Turbo

开发者可通过 API `ListNluModels` 获取当前可用的对话模型列表及其 ID。

### 语音配置 (TTS)
支持对语音输出的精细化控制，关键参数如下：
*   **音色模板**：提供多种大模型音色（如龙小夏 V2 等），也支持通过克隆音管理创建自定义音色。
*   **音量**：范围 0～100，值越大声音越响亮。
*   **语速**：范围 -500～500，值越大语速越快。
*   **音调**：范围 -500～500，值越大音调越高昂。

> **注意**：控制台调试窗口目前不支持传入变量，仅用于验证基础配置效果。正式调用需通过 API 或集成方式传入变量。

### 高级配置
*   **静默超时**：可配置时长范围为 1～60 秒。当用户回复超过设定时间后，机器人将自动播报静默话术。

## 使用方式

### 控制台操作
1.  **创建应用**：进入 [应用广场](https://bailian.console.aliyun.com/#/app-market)，搜索“通义晓蜜CCAI-语音对话机器人”并开通。
2.  **配置机器人**：在“我的应用”中创建新应用，依次配置模型、指令信息、变量、语音参数及高级设置。
3.  **测试与发布**：点击“拨打”按钮进行实时语音测试，确认无误后点击“发布”使配置生效。

具体操作步骤及界面说明详见 [语音对话机器人操作指南](../../raw/_short/operation-guide-341a932f019348c8.md)。

### API 集成
百炼为该产品提供了 OpenAPI (`BailianVoiceBot/2025-01-01`)，采用 RPC 签名风格。主要功能模块包括：
*   **应用管理**：创建、更新、删除应用及版本管理 (`CreateApplication`, `UpdateApplicationVersion` 等)。
*   **变量管理**：增删改查业务变量 (`CreateVariable`, `ListVariable` 等)。
*   **热词管理**：维护 ASR 识别热词库 (`CreateVocabulary`, `ImportVocabulary` 等)。
*   **克隆音管理**：上传音频样本以生成定制音色 (`CreateCloneVoice`, `ListCloneVoiceModels` 等)。
*   **三方语音配置**：接入豆包、科大讯飞等第三方 TTS/ASR 引擎 (`CreateVoiceAccessProfile` 等)。
*   **消息订阅**：配置 MQ 事件推送，如通话接通、结束、录音就绪等状态通知 (`UpdateSubscription`)。

所有 API 均需准备 AccessKey，建议遵循最小权限原则配置 RAM 策略。API 概览及 SDK 下载指引参见 [API参考](../../raw/_short/api-reference-chat6-710599d481f3e291.md)。

## 计费说明

伶鹊 CCAI-语音对话机器人采用**按量付费**模式，免费开通服务，仅在实际产生通话时收费。

| 计费项 | 单价 |
| :--- | :--- |
| 通话时长 | 0.1 元/分钟 |

账单详情可在阿里云费用中心查询。更多计费规则请查阅 [伶鹊CCAI-语音对话机器人产品计费说明](../../raw/_short/billing-information-lingque-ccai-voice-dialogue--3055defccb38d6ed.md)。

## 限制与注意事项

1.  **并发限制**：应用创建时可设置并发数量（默认示例为 10），实际业务高并发场景需评估资源配额。
2.  **变量传递**：控制台测试环境不支持动态变量注入，必须在生产环境通过 API 调用时传入 `Variables` 参数才能生效。
3.  **自签名复杂度**：若不使用官方 SDK 而选择自签名对接 API，技术细节复杂且耗时较长（约 5 个工作日），强烈建议使用官方封装的多语言 SDK 或联系技术支持。
4.  **数据监控**：调用量数据按小时上报，控制台可查看近 15 天的 Token 消耗趋势（总输入/输出 Token），便于成本优化。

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
- [DeleteVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-deletevariable-7c5271aa15639a44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deletevariable)
- [ListVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-listvariable-462f64578d59af69.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvariable)
- [UpdateVariable - 更新变量](../../raw/_short/api-bailianvoicebot-2025-01-01-updatevariable-b80bd228277646f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updatevariable)
- [CreateVariable](../../raw/_short/api-bailianvoicebot-2025-01-01-createvariable-d1308d6ebe89c76f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createvariable)
- [三方语音配置](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-three-way-voi-178337299da7c814.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-three-way-voice-configuration)
- [ListVoiceEngines - 获取三方语音引擎列表](../../raw/_short/api-bailianvoicebot-2025-01-01-listvoiceengines-98d143cebd47d7e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvoiceengines)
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
- [DeleteCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-deleteclonevoice-727cffde29a328a2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deleteclonevoice)
- [ListCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-listclonevoice-b52c319e14d63ca5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listclonevoice)
- [UpdateCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-updateclonevoice-0e5b3e30598f9fba.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updateclonevoice)
- [应用管理](../../raw/_short/api-bailianvoicebot-2025-01-01-dir-application-m-dd31dc5a4da4f315.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-dir-application-management)
- [ListNluModels](../../raw/_short/api-bailianvoicebot-2025-01-01-listnlumodels-3666b64a51e391c7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listnlumodels)
- [DeleteApplication](../../raw/_short/api-bailianvoicebot-2025-01-01-deleteapplication-9b84e9b87fd151d3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-deleteapplication)
- [ListBackgroundMusics](../../raw/_short/api-bailianvoicebot-2025-01-01-listbackgroundmus-fe993b4c2242eae6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listbackgroundmusics)
- [PreviewVoice - TTS合成试听](../../raw/_short/api-bailianvoicebot-2025-01-01-previewvoice-3dde56b04f55b657.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-previewvoice)
- [CreateCloneVoice](../../raw/_short/api-bailianvoicebot-2025-01-01-createclonevoice-7b39a48a8f79b3b1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createclonevoice)
- [CreateApplicationVersion](../../raw/_short/api-bailianvoicebot-2025-01-01-createapplication-0010e1d19b940395.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createapplicationversion)
- [ListApplications](../../raw/_short/api-bailianvoicebot-2025-01-01-listapplications-4a71f51cfc7fc8ed.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listapplications)
- [ListVoices](../../raw/_short/api-bailianvoicebot-2025-01-01-listvoices-e1924082f3684eeb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-listvoices)
- [CreateApplication](../../raw/_short/api-bailianvoicebot-2025-01-01-createapplication-accebf2655f77566.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createapplication)
- [UpdateApplicationVersion](../../raw/_short/api-bailianvoicebot-2025-01-01-updateapplication-396d3974205b9979.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updateapplicationversion)
- [PublishApplicationVersion](../../raw/_short/api-bailianvoicebot-2025-01-01-publishapplicatio-5650857b5047bf77.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-publishapplicationversion)
- [BridgeWebCall](../../raw/_short/api-bailianvoicebot-2025-01-01-bridgewebcall-bf1bdc82d4be852a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-bridgewebcall)
- [GetDataChannelCredential](../../raw/_short/api-bailianvoicebot-2025-01-01-getdatachannelcre-c91633cfe2d6898e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getdatachannelcredential)
- [GenerateFileUploadParams](../../raw/_short/api-bailianvoicebot-2025-01-01-generatefileuploa-7b5767898dfce792.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-generatefileuploadparams)
- [版本说明](../../raw/_short/api-bailianvoicebot-2025-01-01-changeset-68ad8693f0eaddf5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-changeset)
- [UpdateApplication - 修改语音机器人应用](../../raw/_short/api-bailianvoicebot-2025-01-01-updateapplication-b5590f3e1b8177a1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updateapplication)
- [GetApplication](../../raw/_short/api-bailianvoicebot-2025-01-01-getapplication-ed15e755cb168597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getapplication)


