# agent development tongyi dianjin

通义点金是基于阿里云千问大模型、专注于金融领域的模型应用，通过金融业务智能体和金融模型提供应用服务。本文档汇总其产品版本、计费规则及使用方式，供开发者集成参考。

## 产品概述

根据[产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md)，点金基于千问大模型构建，面向金融场景，可通过金融业务智能体、金融模型等形式提供应用服务。

- **产品入口**：[点金产品使用页面](https://dianjin.biz.aliyun.com/)
- **技术支持**：联系客户服务经理，或加入钉钉客服群（群号：132335001643）

## 产品版本与限流

| 版本 | 限流（QPM） | 特性 |
| --- | --- | --- |
| 标准版 | 60 | 基础功能 |
| 高级版 | 300 | 可使用 Pro 版文档解析模型，适用于对性能和文档解析效果有精细要求的用户 |

## 计费规则

- **计费方式**：按实际消耗的 Token 后付费，仅开通服务不收费。
- **计费逻辑**：按调用模型的输入和输出总 Token 数计费。
- **计费周期**：按每小时使用量计费。
- **账单查询**：在费用与成本中心的明细账单中查看消费明细。

### 计费单价

| 产品版本 | 单价（每千 Token） |
| --- | --- |
| 标准版 | 0.01 元 |
| 高级版 | 0.1 元 |

> **注意**：高级版单价为标准版的 10 倍，选型时需结合 QPM 需求和文档解析精度要求综合评估成本。

## 使用方式

1. [开通服务](https://common-buy.aliyun.com/?commodityCode=sfm_dianjin_public_cn)（开通本身不收费）。
2. 登录[点金产品使用页面](https://dianjin.biz.aliyun.com/)进行体验。
3. 通过 API 接口集成到业务系统，具体接口定义参见[通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md)中列出的 API 参考文档。

## 限制和注意事项

- **限流约束**：标准版 60 QPM、高级版 300 QPM，超出限制的请求将被拒绝，高并发场景需选择高级版或做好客户端限流。
- **余额提醒**：若可用额度（含账号余额和代金券）低于待结算账单金额，将收到余额不足的短信或邮件提醒，请及时充值避免服务中断。
- **领域限定**：点金专注金融领域，非金融通用场景建议评估其他千问系列模型应用。

更多产品结构与 API 入口信息可参考[通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md)目录页；版本与计费的详细说明以[产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md)为准。

## 来源文档

- [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-dianjin)
- [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-dianjin-overview)


