# agent development tongyi dianjin

通义点金是阿里云百炼应用广场中面向金融领域的模型应用，基于千问大模型，通过金融业务智能体、金融模型等形式对外提供应用服务。它以独立的产品站点和接口形式交付，按调用消耗的 Token 后付费，并按产品版本区分限流与文档解析能力。本文汇总开发者接入前需要确认的版本参数、计费规则与使用限制。

## 产品定位与能力

根据 [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md)，点金的能力主要通过两类形式提供：

- **金融业务智能体**：面向金融场景的应用服务。
- **金融模型**：以模型接口形式调用。

文档中明确提及的模型能力为**文档解析模型**，其中 **Pro 版文档解析模型仅高级版可用**，适用于对解析效果有精细要求的场景。

> **注意**：原始文档未列出完整的模型清单、模型名称与调用参数。具体接口、请求/响应字段请以 [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md) 目录下链接的「API 参考」为准，不要按通用千问模型的参数假设直接套用。

## 关键参数：版本对比

| 项目 | 标准版 | 高级版 |
| --- | --- | --- |
| 限流 | 60 QPM（每分钟 ≤ 60 次请求） | 300 QPM（每分钟 ≤ 300 次请求） |
| Pro 版文档解析模型 | 不支持 | 支持 |
| 计费单价（每千 Token） | 0.01 元 | 0.1 元 |
| 适用场景 | 常规调用 | 对性能与文档解析效果有精细要求 |

参数来源见 [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md) 的「产品版本」与「计费单价」章节。

> **注意**：高级版单价为标准版的 **10 倍**，而限流仅提升 5 倍（60 → 300 QPM）。若仅为提高并发而升级高级版，成本增幅会显著高于吞吐增幅，建议先评估是否确实需要 Pro 版文档解析能力。

## 使用方式

1. **开通服务**：通过阿里云开通页（`commodityCode=sfm_dianjin_public_cn`）开通，**开通本身不收费**。
2. **访问产品**：登录点金产品使用页面 `https://dianjin.biz.aliyun.com/` 进行体验与调用。
3. **接口集成**：按 API 参考文档对接应用接口，接口入口索引见 [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md)。
4. **账单核对**：在费用与成本中心的「明细账单」中按实例查看消费明细。
5. **技术支持**：联系客户服务经理，或加入钉钉客服群（群号 132335001643）。

## 计费规则

- **计费方式**：各应用接口按实际消耗 Token 后付费。
- **计费口径**：通过通义点金调用模型的**输入 + 输出总 Token 数**。
- **计费周期**：按每小时使用量计费。
- **余额提醒**：当可用额度（账号余额 + 代金券）低于待结算账单金额时，会收到余额不足的短信或邮件提醒。

以上规则依据 [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md) 的「计费规则」「计费周期和账单查询」章节。

## 限制与注意事项

- **QPM 硬限制**：标准版 60 QPM、高级版 300 QPM。批量文档解析或批处理任务需在客户端做限速与重试退避，避免触发限流。
- **版本能力绑定**：Pro 版文档解析模型与高级版绑定，标准版无法通过参数开启。
- **成本可控性**：计费按输入+输出总 Token 计，长文档解析场景输入 Token 占比高，建议在调用前估算文档长度对应的 Token 量。
- **后付费风险**：服务开通免费但调用即时产生费用，压测或回归测试前应确认所用版本，避免误用高级版单价。
- **文档覆盖范围**：本页仅覆盖产品简介中的版本、计费与入口信息；模型列表、鉴权方式、请求参数、错误码等未在原始文档中给出，需查阅 API 参考后再落地实现。

## 来源文档

- [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-dianjin-overview)
- [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-dianjin)


