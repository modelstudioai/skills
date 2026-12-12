# agent development tongyi dianjin

通义点金是百炼应用广场中面向金融领域的模型应用，底层基于阿里云千问大模型，通过金融业务智能体与金融模型对外提供应用服务。开发者可通过点金产品页面体验，或通过应用接口以 API 方式集成，按实际消耗的 Token 后付费。本文汇总其版本能力、限流与计费参数、接入方式及注意事项。

## 功能与能力范围

根据 [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md)：

- **模型底座**：阿里云千问（Qwen）大模型，针对金融领域做了应用层封装。
- **服务形态**：金融业务智能体、金融模型两类应用服务形式。
- **文档解析**：提供文档解析能力，其中 **Pro 版文档解析模型仅高级版可用**，适用于对解析效果有精细要求的场景。

> **注意**：原始文档未列出具体可调用的模型名称清单、接口列表与请求/响应参数。集成前请以 [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md) 目录下挂的《API 参考》为准，不要按通用千问 API 的参数假设直接对接。

## 关键参数：版本、限流与单价

| 产品版本 | 限流（QPM） | Pro 版文档解析模型 | 计费单价（每千 Token） |
| --- | --- | --- | --- |
| 标准版 | 60（每分钟 ≤ 60 次请求） | 不支持 | 0.01 元 |
| 高级版 | 300（每分钟 ≤ 300 次请求） | 支持 | 0.1 元 |

计费口径（见 [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md)）：

- **计费量**：调用模型的**输入 + 输出总 Token 数**，不区分输入/输出单价。
- **计费方式**：后付费；仅开通服务本身不收费。
- **计费周期**：按每小时使用量结算。

## 使用方式

1. **开通服务**：通过阿里云购买页开通（commodityCode：`sfm_dianjin_public_cn`），开通动作不产生费用。
2. **控制台体验**：登录点金产品使用页面 `https://dianjin.biz.aliyun.com/` 进行功能验证。
3. **API 集成**：按《API 参考》调用各应用接口；接口按实际 Token 消耗计费，需在代码侧统计输入与输出 Token 总量以估算成本。文档索引见 [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md)。
4. **账单核对**：在费用与成本中心的「明细账单」中按实例查看消费明细，用于对账与成本归因。
5. **技术支持**：联系客户服务经理，或加入钉钉客服群（群号：132335001643）。

## 限制与注意事项

- **限流是硬约束**：标准版 60 QPM、高级版 300 QPM。批量文档处理或并发智能体调用需在客户端做令牌桶/队列削峰，并对限流错误实现退避重试。
- **版本切换影响成本量级**：高级版单价为标准版的 10 倍（0.1 元 vs 0.01 元/千 Token）。若仅为提升 QPM 而升级高级版，需重新评估长文本场景下的 Token 成本。
- **Pro 文档解析不可跨版本使用**：标准版无法调用 Pro 版文档解析模型，解析效果敏感的业务需直接选用高级版。
- **余额风险**：可用额度（账号余额 + 代金券）低于待结算账单金额时，会收到余额不足的短信/邮件提醒；后付费模式下应配置额度告警，避免欠费影响线上调用。

> **注意**：两篇原始文档均为产品与计费层面的说明，未提供鉴权方式、Endpoint、错误码及 SDK 示例；同时未说明限流是按账号、按 API 还是按版本内所有接口共享统计。上线前需向客服或《API 参考》确认这些细节，避免按经验值设计并发。

## 来源文档

- [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-dianjin)
- [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-dianjin-overview)


