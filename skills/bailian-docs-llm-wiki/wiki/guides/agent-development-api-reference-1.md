# agent development api reference 1

本文档汇总了百炼平台“全妙轻应用系列”（QuanMiaoLightApp）的 API 参考信息，涵盖电商文案、影视剧本、视频理解、智能拆条及企业 VOC 挖掘等场景。开发者可通过预置 SDK 或自签名方式调用这些 OpenAPI，实现特定业务逻辑的自动化处理。

## 支持的模型与功能场景

该系列 API 主要面向垂直领域的轻量级应用场景，具体功能模块如下：

*   **电商零售**：支持推广文案写作 (`RunMarketingInformationWriting`) 和内容实体抽取 (`RunMarketingInformationExtract`)。
*   **传媒/零售**：提供文章风格与格式学习 (`RunStyleWriting`) 能力。
*   **影视互娱**：包含剧本整理、交互式创作、策划及续写等功能 (`RunScriptRefine`, `RunScriptChat` 等)。
*   **视频理解与拆条**：支持在线/离线视频分析任务提交与查询 (`SubmitVideoAnalysisTask`, `RunVideoAnalysis`)，以及智能拆条服务 (`RunVideoDetectShot`)。注意使用智能拆条前需先开通免费的影视传媒视频理解服务。
*   **车机热点问答**：提供播报单问答、自定义摘要生成及热点推荐 (`RunHotTopicChat`, `RunHotTopicSummary`, `GenerateBroadcastNews`)。
*   **企业数据挖掘**：包括泛企业 VOC 挖掘 (`RunEnterpriseVocAnalysis`) 和线索标签挖掘 (`RunTagMiningAnalysis`)。
*   **其他工具**：网络内容安全审核 (`RunNetworkContentAudit`)、作文批改 (`RunEssayCorrection`) 及 OCR 解析 (`RunOcrParse`)。

详细的功能列表及接口定义可参考 [API概览](../../raw/_short/api-quanmiaolightapp-2024-08-01-overview-0bb70ed3772b8ff1.md)。

## 关键参数与服务接入

### 服务接入点 (Endpoint)
目前仅支持亚太地区的华北2（北京）地域。
*   **公网接入地址**：`quanmiaolightapp.cn-beijing.aliyuncs.com`
*   **VPC接入地址**：`quanmiaolightapp-vpc.cn-beijing.aliyuncs.com`

更多接入细节请查阅 [服务接入点](../../raw/_short/api-quanmiaolightapp-2024-08-01-endpoint-4d4e2ec8c206af82.md)。

### 授权与安全配置
本产品采用 ROA 签名风格。访问控制（RAM）权限策略中，`Resource` 字段必须指定为 `"*"`，因为 QuanMiaoLightApp 不支持资源级 ARN 授权。建议遵循最小权限原则，创建仅具备 API 访问权限的 RAM 用户并配置 AccessKey。

具体的 Action 列表及权限结构说明参见 [授权信息](../../raw/_short/api-quanmiaolightapp-2024-08-01-ram-5a964f17dc4eea55.md)。

## 使用方式

1.  **SDK 调用**：阿里云已封装 Java、Python、Go 等多种语言的 SDK，开发者可直接下载调用，无需处理复杂的签名逻辑。
2.  **自签名对接**：若现有 SDK 无法满足需求，需自行实现 ROA 签名机制。由于自签名细节复杂（预计耗时约 5 个工作日），官方强烈建议加入服务钉钉群（147535001692）获取专家指导。
3.  **异步任务模式**：部分耗时较长的操作（如视频分析、批量标签挖掘）采用异步模式，需通过 `Submit...Task` 提交任务，再通过 `Get...Task` 轮询状态或结果。

## 限制与注意事项

> **注意**：根据 [版本说明](../../raw/_short/api-quanmiaolightapp-2024-08-01-changeset-22b678c21d286cd1.md)，近期多个核心接口发生了变更，请务必检查您的集成代码是否兼容：
> *   **2026-01-14**：`GetEssayCorrectionTask` 和 `RunEssayCorrection` 的错误码及返回结构发生变更。
> *   **2025-12-16**：`RunVideoAnalysis` 和 `SubmitVideoAnalysisTask` 的入参、错误码及返回结构均有调整。
> *   **2025-10-20**：新增了智能拆条相关的多个 OpenAPI（如 `UpdateVideoDetectShotConfig`, `SubmitVideoDetectShotTask` 等）。

此外，使用“影视传媒智能拆条”功能时，必须先免费开通“影视传媒视频理解”服务，否则调用将失败。

## 来源文档

- [API概览](../../raw/_short/api-quanmiaolightapp-2024-08-01-overview-0bb70ed3772b8ff1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-overview)
- [API参考](../../raw/_short/api-reference-1-bd7b12764ecc4c91.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-1)
- [服务接入点](../../raw/_short/api-quanmiaolightapp-2024-08-01-endpoint-4d4e2ec8c206af82.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-endpoint)
- [授权信息](../../raw/_short/api-quanmiaolightapp-2024-08-01-ram-5a964f17dc4eea55.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-ram)
- [API目录](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-cdcb14cc02c51250.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir)
- [版本说明](../../raw/_short/api-quanmiaolightapp-2024-08-01-changeset-22b678c21d286cd1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-changeset)


