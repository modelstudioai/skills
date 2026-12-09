# agent development tongyi dianjin

通义点金是基于阿里云千问大模型、面向金融领域的模型应用，通过金融业务智能体和金融模型对外提供服务。开发者可通过 API 调用其能力，按 Token 用量后付费。本文汇总产品版本、计费规则与接入要点，便于在百炼平台的应用开发中选型和集成。

## 产品定位与入口

根据[产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md)，点金专注于金融领域，以金融业务智能体、金融模型等形式提供应用服务。

- **体验入口**：[点金产品使用页面](https://dianjin.biz.aliyun.com/)
- **开通服务**：通过[开通页面](https://common-buy.aliyun.com/?commodityCode=sfm_dianjin_public_cn)开通，开通本身不收费
- **技术支持**：联系客户服务经理，或加入钉钉客服群（群号：132335001643）

文档导航见[通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md)，其中包含「产品简介」与「API参考」两个子页面。

## 产品版本与关键参数

| 版本 | 限流（QPM） | 文档解析模型 | 计费单价（每千 Token） |
| --- | --- | --- | --- |
| 标准版 | 60 | 基础版 | 0.01 元 |
| 高级版 | 300 | 支持 Pro 版文档解析模型 | 0.1 元 |

选型建议：

- **标准版**：适合调用量较低、对文档解析精度要求一般的场景。
- **高级版**：适合高并发或对文档解析效果有精细要求的场景，可使用 Pro 版文档解析模型。注意其单价为标准版的 10 倍，需结合调用量评估成本。

> **注意**：QPM 为每分钟请求数上限（标准版 60、高级版 300），超出会触发限流。批量处理场景需在客户端做速率控制与重试退避。

## 计费规则

依据[产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md)中的计费说明：

- **计费方式**：各应用接口按实际消耗的 Token 后付费；仅开通服务不产生费用。
- **计费逻辑**：按调用模型的**输入 + 输出总 Token 数**计费。
- **计费周期**：按每小时使用量结算。
- **账单查询**：在费用与成本中心的[明细账单](https://usercenter2.aliyun.com/finance/expense-report/expense-detail-by-instance)中查看消费明细。
- **余额提醒**：当可用额度（账号余额 + 代金券）低于待结算金额时，会收到短信或邮件提醒。

成本估算示例：标准版下，单次请求输入 + 输出共 2,000 Token，费用约 `2 × 0.01 = 0.02` 元；同样用量在高级版下约 `2 × 0.1 = 0.2` 元。

## 使用方式

1. 通过开通页面开通通义点金服务。
2. 在[点金产品使用页面](https://dianjin.biz.aliyun.com/)体验金融智能体与模型能力，确认业务适配性。
3. 参考 API 文档进行接口集成。接口定义、请求参数与返回结构详见[通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md)所指向的「API参考」子页面（`tongyi-dianjin/api-reference-3.md`）。
4. 上线前根据预估 QPS 选择标准版或高级版，并在客户端实现限流保护。

> **注意**：本次提供的原始文档仅包含产品简介与目录页，未包含 API 参考的具体内容。接口路径、鉴权方式、请求/响应字段等需查阅 `api-reference-3.md` 原文，本文不做推测性描述。

## 限制与注意事项

- **限流约束**：标准版 60 QPM、高级版 300 QPM，属于硬性上限，需在调用侧做好排队与重试。
- **Pro 文档解析**：仅高级版可用，标准版无法调用 Pro 版文档解析模型。
- **计费口径**：输入与输出 Token 均计费，长上下文或多轮对话会显著增加成本，建议控制 [prompt](prompt.md) 长度并复用结果。
- **欠费风险**：后付费模式下需关注账户余额，避免因额度不足导致服务中断。
- **领域限定**：点金面向金融场景优化，非金融通用任务建议评估其他千问模型应用。

## 来源文档

- [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-dianjin-overview)
- [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-dianjin)


