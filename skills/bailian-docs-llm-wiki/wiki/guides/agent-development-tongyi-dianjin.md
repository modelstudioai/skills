# agent development tongyi dianjin

通义点金是基于阿里云千问大模型构建的金融领域专用应用，通过智能体和模型服务提供垂直场景支持。开发者可通过百炼平台接入其 API，根据业务需求选择标准版或高级版以平衡性能与成本。

### 核心功能与版本差异

通义点金主要提供金融业务智能体及金融模型调用能力。产品分为两个版本，关键区别在于限流阈值和文档解析能力：

*   **标准版**：适用于常规业务场景，限流为 60 QPM（每分钟请求数）。
*   **高级版**：适用于对性能和文档解析效果有精细要求的场景，限流提升至 300 QPM，并支持使用 Pro 版文档解析模型。

详细的产品定义及版本特性可参考 [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md)。

### 计费规则与参数

通义点金采用按实际消耗 Token 后付费的模式，仅开通服务不产生费用。计费逻辑基于输入和输出的总 Token 数，具体单价如下：

| 产品版本 | 计费单价（每千 Token） |
| :--- | :--- |
| 标准版 | 0.01 元 |
| 高级版 | 0.1 元 |

> **注意**：高级版的单位价格（0.1 元/千 Token）是标准版（0.01 元/千 Token）的 10 倍。虽然高级版提供了更高的并发限制和更强的解析能力，但在高流量场景下需仔细评估成本效益比。

计费周期为每小时结算一次，开发者可在阿里云费用与成本中心的明细账单中查询消费记录。若账户可用额度低于待结算金额，系统将发送余额不足提醒。关于具体的计费入口和账单查询路径，请参见 [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md) 中的“计费规则”章节。

### 使用方式与支持

开发者可以通过以下途径接入和使用通义点金：

1.  **API 集成**：通过百炼平台的 API 参考文档进行程序化调用。具体的接口定义、参数说明及代码示例请查阅 [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/api-reference-3.md)。
2.  **控制台体验**：登录 [点金产品使用页面](https://dianjin.biz.aliyun.com/) 进行可视化体验和测试。
3.  **技术支持**：如遇问题，可联系客户服务经理或加入钉钉客服群（群号：132335001643）进行咨询。

在开发过程中，建议优先阅读 [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md) 的主页索引，以获取最新的产品动态和文档结构指引。

## 来源文档

- [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-dianjin)
- [产品简介](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/tongyi-dianjin-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-dianjin-overview)


