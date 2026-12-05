# agent development tongyi dianjin

通义点金是基于阿里云千问大模型、面向金融领域的模型应用，通过金融业务智能体和金融模型等形式提供服务。开发者可通过百炼平台的智能体开发能力接入点金的 API，在金融场景中实现文档解析、业务问答等功能。本文汇总产品版本、计费规则及接入要点，供开发者快速参考。

## 支持的模型与功能

根据 [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md)，通义点金的核心能力包括：

- **金融业务智能体**：面向金融场景的预置智能体，可直接调用。
- **金融模型服务**：基于千问大模型的金融领域专用模型接口。
- **文档解析**：高级版额外支持 Pro 版文档解析模型，适用于对解析精度有较高要求的场景。

具体的 API 接口列表和参数说明，请参阅 [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md) 中链接的 API 参考文档。

## 产品版本与关键参数

| 维度 | 标准版 | 高级版 |
|------|--------|--------|
| QPM 限流 | 60 次/分钟 | 300 次/分钟 |
| Pro 版文档解析 | 不支持 | 支持 |
| 计费单价（每千 Token） | 0.01 元 | 0.1 元 |

> **注意**：高级版单价为标准版的 10 倍，选型时需结合调用量和文档解析需求综合评估成本。

## 使用方式

1. **开通服务**：前往 [开通页面](https://common-buy.aliyun.com/?commodityCode=sfm_dianjin_public_cn) 完成服务开通（开通本身不收费）。
2. **在线体验**：登录 [点金产品使用页面](https://dianjin.biz.aliyun.com/) 进行功能验证。
3. **API 接入**：按照 API 参考文档构造请求，通过接口调用金融智能体或模型服务。详细接口定义见 [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md) 所引用的 API 参考页。

## 计费规则

- **计费方式**：按实际消耗的 Token 后付费，输入 + 输出总 Token 数计费。
- **计费周期**：每小时结算一次。
- **账单查询**：在费用与成本中心的明细账单中查看消费记录。
- 若可用额度低于待结算金额，系统会发送余额不足的短信或邮件提醒。

## 限制与注意事项

- **QPM 限流**：标准版 60 QPM、高级版 300 QPM，超出将被限流，高并发场景需提前规划版本选择或申请配额调整。
- **技术支持**：如有疑问可联系客户服务经理，或加入钉钉客服群（群号：`132335001643`）。
- **API 细节缺失**：当前原始文档仅包含产品概览信息，具体请求参数、响应结构、错误码等需查阅独立的 API 参考文档，建议开发者在集成前完整阅读该部分。

## 来源文档

- [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-dianjin)
- [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-dianjin-overview)


