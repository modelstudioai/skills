# agent development tongyi dianjin

通义点金是百炼平台应用广场中面向金融领域的模型应用，基于阿里云千问大模型构建，通过金融业务智能体、金融模型等形式对外提供能力。开发者可通过 API 调用其金融场景能力，按实际消耗的 Token 后付费。本文汇总产品定位、版本差异、计费与接入方式，便于在 Agent 开发中评估是否引入该能力。

## 功能与定位

根据 [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md)，点金专注于金融领域，主要提供两类服务形态：

- **金融业务智能体**：面向具体金融业务流程的封装能力。
- **金融模型**：以模型接口形式提供的金融领域推理能力。

底层依赖阿里云千问大模型，属于垂直领域增强应用，而非通用对话模型。在 Agent 编排中可作为金融子任务的专用节点使用。

> **注意**：现有文档仅给出产品级描述，未列出具体支持的模型名称、上下文长度或可调用的智能体清单。集成前需通过 [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md) 中链接的「API参考」页面确认实际可用接口与参数。

## 产品版本与关键限制

| 版本 | 限流（QPM） | 文档解析模型 | 适用场景 |
| --- | --- | --- | --- |
| 标准版 | 60 次/分钟 | 基础版 | 常规金融问答与轻量调用 |
| 高级版 | 300 次/分钟 | 可使用 Pro 版文档解析模型 | 高并发、对文档解析精度有要求的场景 |

关键约束：

- QPM 为账号级每分钟请求上限，超出会触发限流，批量任务需在客户端做节流与重试。
- Pro 版文档解析模型仅高级版可用；若业务涉及研报、财报等复杂版式文档解析，标准版可能无法满足效果要求。

## 计费规则

- **计费方式**：各应用接口按实际消耗 Token 后付费，开通服务本身不收费。
- **计费口径**：输入 + 输出的总 Token 数。
- **单价**（每千 Token）：标准版 0.01 元，高级版 0.1 元。
- **结算周期**：按每小时使用量计费，可在费用与成本中心的明细账单中查询消费明细。

高级版单价为标准版的 10 倍，选型时应结合 QPM 需求与文档解析质量综合评估，而非仅看限流指标。余额不足时会收到短信或邮件提醒，生产环境建议配置额度告警以避免调用中断。

## 使用方式

1. **开通服务**：通过阿里云商品页 `sfm_dianjin_public_cn` 开通通义点金（开通免费）。
2. **控制台体验**：登录点金产品使用页面 `https://dianjin.biz.aliyun.com/` 验证效果与业务匹配度。
3. **API 集成**：参照 [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md) 目录下的「API参考」获取接口定义，在 Agent 中以工具/子模型方式调用。
4. **用量监控**：在费用中心核对小时级账单，结合 Token 消耗优化 prompt 长度。

## 注意事项

- 文档未提供鉴权方式、Endpoint、请求/响应结构等细节，不要凭通用千问 API 格式假设点金接口兼容，务必以官方 API 参考为准。
- 金融场景输出可能存在事实性偏差，涉及投顾、合规类结论时需增加人工复核或规则校验层。
- 限流与计费均按版本区分，切换版本后需同步调整客户端并发策略与成本预算。
- 咨询渠道：客户服务经理或钉钉客服群 132335001643。

## 来源文档

- [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-dianjin)
- [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-dianjin-overview)


