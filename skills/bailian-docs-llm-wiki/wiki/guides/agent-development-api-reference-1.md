# agent development api reference 1

本文档汇总了百炼平台“全妙轻应用系列”（QuanMiaoLightApp）的 API 参考信息，涵盖电商文案、影视剧本、视频理解、智能拆条及企业 VOC 挖掘等场景。开发者可通过该文档了解 API 的标准签名风格、多语言 SDK 支持情况、RAM 授权配置及服务接入点，从而快速集成相关 AI 能力。

## 支持的模型与功能场景

QuanMiaoLightApp 提供了一系列针对特定垂直场景优化的轻量级应用接口，主要功能模块如下：

*   **电商零售**：支持推广文案写作 (`RunMarketingInformationWriting`) 和内容实体抽取 (`RunMarketingInformationExtract`)。
*   **传媒/零售**：提供文章风格与格式学习 (`RunStyleWriting`) 能力。
*   **影视互娱**：包含剧本整理、交互式创作、策划及续写等功能 (`RunScriptRefine`, `RunScriptChat` 等)。
*   **视频处理**：
    *   **视频理解**：支持在线任务 (`RunVideoAnalysis`) 和异步任务提交/查询 (`SubmitVideoAnalysisTask`, `GetVideoAnalysisTask`)，以及配置管理。
    *   **智能拆条**：支持节目、新闻等场景的视频拆条，提供在线 (`RunVideoDetectShot`) 和异步 (`SubmitVideoDetectShotTask`) 模式。注意使用拆条功能需先开通影视传媒视频理解服务。
*   **车机/内容平台**：提供热点信息互动问答 (`RunHotTopicChat`)、自定义摘要生成 (`RunHotTopicSummary`) 及播报单推荐。
*   **企业分析**：支持泛企业 VOC 挖掘 (`RunEnterpriseVocAnalysis`) 和线索标签挖掘 (`RunTagMiningAnalysis`)。
*   **其他工具**：包括网络内容安全审核 (`RunNetworkContentAudit`)、作文批改 (`RunEssayCorrection`) 及 OCR 解析 (`RunOcrParse`)。

详细的功能列表及接口定义请参见 [API概览](../../raw/_short/api-quanmiaolightapp-2024-08-01-overview-0bb70ed3772b8ff1.md)。

## 关键参数与调用方式

### API 标准与 SDK
本产品 OpenAPI 采用 **ROA (Resource Oriented Architecture)** 签名风格。阿里云已封装常见编程语言的 SDK，建议优先通过 [下载SDK](https://api.aliyun.com/api-tools/sdk/QuanMiaoLightApp?version=2024-08-01) 进行调用，以屏蔽底层签名细节。若需自签名对接，由于技术复杂度较高，建议联系技术支持团队获取指导。

### 身份认证与安全
调用 API 前必须准备 AccessKey。出于安全考虑，强烈建议遵循最小权限原则 (PoLP)，创建仅具备 API 访问权限的 RAM 用户并配置其 AccessKey，而非直接使用阿里云主账号密钥。

### 服务接入点
目前 QuanMiaoLightApp 仅在亚太地区的华北2（北京）地域提供服务。
*   **公网接入地址**：`quanmiaolightapp.cn-beijing.aliyuncs.com`
*   **VPC 接入地址**：`quanmiaolightapp-vpc.cn-beijing.aliyuncs.com`

更多接入点详情可查阅 [服务接入点](../../raw/_short/api-quanmiaolightapp-2024-08-01-endpoint-4d4e2ec8c206af82.md)。

## 授权与权限管理

访问控制（RAM）用于管理用户身份与资源访问权限。QuanMiaoLightApp 的 RAM Code 为 `quanmiaolightapp`，支持的授权粒度为**操作级**。

在配置 RAM 权限策略时，需注意以下关键点：
1.  **资源限制**：该产品不支持在策略语句中指定具体的资源 ARN。若要允许访问，必须在策略中将 `Resource` 字段设置为 `"*"`。
2.  **条件关键字**：产品未定义级别的条件关键字，仅支持通用条件关键字。
3.  **Action 定义**：每个 API 对应一个 Action，例如 `quanmiaolightapp:RunVideoAnalysis`。部分操作如 `CancelAsyncTask` 标记为 create 级别，而大多数读取类操作标记为 get 或 list 级别。

完整的 Action 列表及策略结构示例请参考 [授权信息](../../raw/_short/api-quanmiaolightapp-2024-08-01-ram-5a964f17dc4eea55.md)。

## 版本变更与注意事项

API 接口处于持续迭代中，开发者需关注近期的重要变更，特别是涉及错误码和返回结构的调整，这可能会影响现有代码的兼容性。

> **注意**：根据 [版本说明](../../raw/_short/api-quanmiaolightapp-2024-08-01-changeset-22b678c21d286cd1.md)，2025 年 12 月 16 日对视频理解相关接口（`GetVideoAnalysisTask`, `RunVideoAnalysis`, `SubmitVideoAnalysisTask`）进行了重大更新，包括入参、返回结构及错误码的变更。此外，2026 年 1 月 14 日对作文批改相关接口也进行了类似调整。建议在升级 SDK 或重构业务逻辑时，仔细核对最新版的 API 文档。

对于异步任务（如视频分析、标签挖掘），系统提供了批量取消 (`BatchCancelTasks`) 和状态查询 (`BatchQueryTaskStatus`) 接口，建议在生产环境中实现相应的轮询或回调机制以优化用户体验。

## 来源文档

- [API概览](../../raw/_short/api-quanmiaolightapp-2024-08-01-overview-0bb70ed3772b8ff1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-overview)
- [授权信息](../../raw/_short/api-quanmiaolightapp-2024-08-01-ram-5a964f17dc4eea55.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-ram)
- [服务接入点](../../raw/_short/api-quanmiaolightapp-2024-08-01-endpoint-4d4e2ec8c206af82.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-endpoint)
- [API参考](../../raw/_short/api-reference-1-bd7b12764ecc4c91.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-1)
- [API目录](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-cdcb14cc02c51250.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir)
- [版本说明](../../raw/_short/api-quanmiaolightapp-2024-08-01-changeset-22b678c21d286cd1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-changeset)


