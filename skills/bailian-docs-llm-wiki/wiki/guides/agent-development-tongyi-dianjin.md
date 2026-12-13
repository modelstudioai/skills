# agent development tongyi dianjin

通义点金（Dianjin）是基于阿里云千问大模型、面向金融领域的模型应用，通过金融业务智能体和金融模型对外提供应用服务。它以独立的产品入口和 API 接口形式提供服务，按调用消耗的 Token 后付费，并区分标准版与高级版两档能力与限流。本页汇总开发者接入时需要关注的版本差异、计费口径与限制，细节以 [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md) 为准。

## 能力与文档结构

通义点金在百炼应用开发文档中以独立目录组织，包含产品简介与 API 参考两部分，见 [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md)：

- **产品简介**：产品定位、入口、版本、计费规则与单价。
- **API 参考**：各应用接口的调用方式与参数定义（`tongyi-dianjin/api-reference-3.md`）。

> **注意**：本次汇总的原始材料中，[通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md) 仅为目录页，API 参考正文未包含在内。因此下文不给出具体请求参数、鉴权方式与返回结构，接入前请直接查阅该目录下的 API 参考文档，避免按通用千问 API 的参数假设实现。

## 版本与关键限制

| 版本 | 限流 | 文档解析模型 | 计费单价（每千 Token） |
| --- | --- | --- | --- |
| 标准版 | 60 QPM（每分钟 ≤ 60 次请求） | 默认文档解析模型 | 0.01 元 |
| 高级版 | 300 QPM（每分钟 ≤ 300 次请求） | 可使用 Pro 版文档解析模型 | 0.1 元 |

选型要点：

- **吞吐**：高级版限流为标准版的 5 倍，批量文档处理或高并发场景需评估 60 QPM 是否够用。
- **解析效果**：只有高级版可用 Pro 版文档解析模型，对研报、财报等复杂版式文档有精细要求时应选高级版。
- **成本**：高级版单价为标准版的 10 倍，单价与限流并非同比例提升，需按实际 Token 量核算。

以上版本与限流定义来自 [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md)。

## 计费口径

- **计费方式**：各应用接口按实际消耗 Token 后付费；仅开通服务不产生费用。
- **计费逻辑**：按通过通义点金调用模型的**输入 + 输出总 Token 数**计费，不区分输入/输出单价。
- **结算周期**：按每小时使用量计费。
- **账单查询**：费用与成本中心 → 明细账单（按实例查看消费明细）。
- **余额提醒**：可用额度（账号余额 + 代金券）低于待结算金额时，会收到短信或邮件提醒。

> **注意**：点金的计费单价按“产品版本”而非按具体模型划分，与百炼平台上常规模型按模型、按输入/输出分别定价的方式不同。做成本估算时不要直接套用千问模型的价目表，应以 [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md) 中的版本单价为准。

## 使用方式

1. **开通服务**：通过阿里云商品页开通通义点金（`commodityCode=sfm_dianjin_public_cn`），开通本身不收费。
2. **选择版本**：根据 QPM 需求与文档解析质量要求选择标准版或高级版。
3. **控制台体验**：登录点金产品使用页面 `https://dianjin.biz.aliyun.com/` 进行功能验证。
4. **接口集成**：按 API 参考文档实现调用，并在客户端做限流控制（标准版 60 QPM / 高级版 300 QPM），建议对 429/限流错误实现退避重试。
5. **成本监控**：上线后按小时粒度核对明细账单中的 Token 消耗。

## 注意事项

- **限流是硬性约束**：QPM 为每分钟请求数上限，而非 Token 上限；长文档场景下单次请求 Token 量大，费用增长可能快于请求数增长，需同时监控两个维度。
- **文档解析能力与版本绑定**：如果业务依赖 Pro 版解析效果，切换回标准版会导致解析质量下降，属于不可逆的能力降级，需在架构上提前区分。
- **价格与版本信息可能变动**：本页数据取自当前原始文档快照，实际单价、限流与开通方式请以线上产品页与官方文档为准。
- **支持渠道**：疑问可联系客户服务经理，或加入钉钉客服群（群号 132335001643）。

## 来源文档

- [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-dianjin-overview)
- [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-dianjin)


