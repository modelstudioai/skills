# agent development tongyi dianjin

通义点金是基于阿里云千问大模型构建的金融领域专用智能体应用，旨在通过金融业务智能体和专用模型提供精准的金融服务能力。开发者可通过百炼平台接入该应用，利用其强大的文档解析与语义理解能力，快速构建面向金融场景的 AI 助手或自动化工作流。

### 核心功能与版本差异

通义点金主要提供金融领域的模型推理服务，支持标准版和高级版两种产品形态，两者在性能限制和功能特性上存在显著差异：

*   **标准版**：适用于常规业务场景，限流为 60 QPM（每分钟不超过 60 次请求）。
*   **高级版**：适用于对性能和文档解析效果有精细要求的场景，限流提升至 300 QPM，并额外支持 Pro 版文档解析模型。

详细的产品定位及版本对比信息，请参考 [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md)。

### 计费规则与成本估算

通义点金采用按实际消耗 Token 后付费的模式，开通服务本身不产生费用。计费逻辑基于调用模型的输入和输出总 Token 数进行计算，并按每小时使用量出账。

| 产品版本 | 计费单价（每千 Token） | 适用场景建议 |
| :--- | :--- | :--- |
| 标准版 | 0.01 元 | 低频调用、基础问答、非复杂文档处理 |
| 高级版 | 0.1 元 | 高频并发、高精度文档解析、复杂金融分析 |

> **注意**：若您的可用额度（包括阿里云账号余额和代金券）低于待结算的账单金额，系统将发送余额不足提醒，可能导致服务中断。建议在费用与成本中心定期查看明细账单。

### 使用方式与接入入口

开发者可通过以下方式体验和使用通义点金：

1.  **Web 端体验**：直接访问 [点金产品使用页面](https://dianjin.biz.aliyun.com/) 进行功能测试。
2.  **API 集成**：通过百炼平台的 API 接口进行程序化调用。具体的接口参数定义、请求示例及错误码说明，请查阅官方文档中的 [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md) 章节下的 API 参考部分。

### 限制与注意事项

*   **QPS/QPM 限制**：务必根据所选版本遵守相应的限流策略，超出限制将导致请求失败。如需更高并发，请联系客户服务经理评估升级方案。
*   **文档解析能力**：仅高级版支持 Pro 版文档解析模型，若业务涉及大量非结构化金融文档的高精度提取，必须选择高级版。
*   **技术支持**：如遇技术疑问，可加入钉钉客服群（群号：132335001643）或联系专属客户经理获取支持。

## 来源文档

- [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-dianjin-overview)
- [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-dianjin)


