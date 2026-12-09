# agent development tongyi dianjin

通义点金是基于阿里云千问大模型、面向金融领域的模型应用，通过金融业务智能体和金融模型等形式提供服务。开发者可通过 API 接口调用其能力，按 Token 用量后付费。本文汇总产品版本、计费规则及使用入口等核心信息。

## 产品定位与功能

根据[产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md)，通义点金专注于金融领域，提供以下服务形式：

- **金融业务智能体**：面向金融场景的智能体应用
- **金融模型**：基于千问大模型的金融领域专用模型

底层依赖阿里云千问（Qwen）大模型，高级版额外支持 Pro 版文档解析模型。

## 产品版本与关键参数

| 参数 | 标准版 | 高级版 |
|------|--------|--------|
| QPM 限流 | 60 次/分钟 | 300 次/分钟 |
| 文档解析模型 | 基础版 | Pro 版 |
| 计费单价（每千 Token） | 0.01 元 | 0.1 元 |

> **注意**：高级版单价为标准版的 10 倍，选型时需结合调用量和文档解析精度需求综合评估。

## 使用方式

### 产品入口

- **Web 体验页面**：[https://dianjin.biz.aliyun.com/](https://dianjin.biz.aliyun.com/)
- **API 接入**：参见[通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md)中列出的 API 参考文档。

### 开通与计费

1. 前往[开通服务页面](https://common-buy.aliyun.com/?commodityCode=sfm_dianjin_public_cn)完成服务开通（开通本身不收费）。
2. 调用接口后，按输入 + 输出的总 Token 数计费，每小时结算一次。
3. 在费用与成本中心的[明细账单](https://usercenter2.aliyun.com/finance/expense-report/expense-detail-by-instance)查看消费记录。

详细计费规则见[产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md)。

## 限制与注意事项

- **限流**：标准版 60 QPM、高级版 300 QPM，超出将被限流，需在客户端做好重试与退避策略。
- **余额预警**：当可用额度（账号余额 + 代金券）低于待结算账单金额时，系统会发送短信或邮件提醒，请及时充值避免服务中断。
- **技术支持**：如有疑问联系客户服务经理，或加入钉钉客服群（群号：`132335001643`）。

## 来源文档

- [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-dianjin)
- [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-dianjin-overview)


