# get started with models model list world model

百炼平台的世界模型（World Model）是一类以多模态输入（文本/图像）生成可交互世界场景、并输出视频流的模型，当前包含 HappyOyster 系列的 `adventure`、`directing`、`acting` 三个模型。三者定位不同：adventure 侧重实时探索与镜头/位移控制，directing 侧重文本驱动的世界实时演绎与时间线控制，acting 侧重角色人设演绎（邀测中）。本页汇总三者的能力差异、地域可用性、计费项与价格、以及调用时需要注意的限制，模型清单见 [世界模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model.md)。

## 支持的模型与能力对比

| 模型 | 定位 | 输入模态 | 输出模态 | 实时交互 | 时间线控制 | 衍生世界创建 | 状态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `happyoyster-1.0-adventure` | 开放式世界探索，支持位移与镜头控制 | Text / Image | Video | 支持 | 不支持（北京） | 支持 | 可用 |
| `happyoyster-1.0-directing` | 文本驱动世界实时演绎 | Text / Image | Video | 支持 | 支持 | 支持 | 可用 |
| `happyoyster-1.0-acting` | 指定人设风格的角色与场景演绎 | Text / Image（据模型简介） | 文档未列出 | 文档未列出 | 文档未列出 | 文档未列出 | **邀测阶段** |

三个模型的推理服务供应商均为阿里云百炼。

> **注意**：[happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md) 缺少「模型能力」章节，其模态与交互能力仅能从模型简介推断；同时该模型处于邀测阶段，需先获得邀测资格才能调用。

> **注意**：[happyoyster-1.0-adventure](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-adventure.md) 仅在华北2（北京）的能力表中显式标注「时间线控制：不支持」，新加坡与美国（弗吉尼亚）的能力表未列出该项。若业务依赖时间线控制，应选择 `happyoyster-1.0-directing`。

## 地域可用性

| 模型 | 华北2（北京） | 新加坡（部署范围：国际） | 美国·弗吉尼亚（部署范围：全球） |
| --- | --- | --- | --- |
| `happyoyster-1.0-adventure` | ✅ | ✅ | ✅ |
| `happyoyster-1.0-directing` | ❌ 未列出 | ✅ | ✅ |
| `happyoyster-1.0-acting` | ❌ 未列出 | ✅ | ✅ |

> **注意**：只有 adventure 提供华北2（北京）的能力与价格数据。若需在国内地域部署，目前仅 adventure 有明确文档依据；directing/acting 的国内可用性需向百炼确认。

## 关键参数与计费项

世界模型不按 token 计费，而是按「世界创建次数 + 指令注入次数 + 世界体验时长（秒）」计费，体验单价随分辨率（480P / 720P）变化。

### happyoyster-1.0-adventure

| 计费项 | 北京（元） | 新加坡（元） | 美国·弗吉尼亚（元） | 单位 |
| --- | --- | --- | --- | --- |
| 世界创建 | 0.05 | 0.056146398 | 0.05 | 每次 |
| 世界体验（480P） | 0.2 | 0.224586 | 0.2 | 每秒 |

adventure 未提供 720P 计费项，即当前仅 480P 体验档位。

### happyoyster-1.0-directing

| 计费项 | 新加坡（元） | 美国·弗吉尼亚（元） | 单位 |
| --- | --- | --- | --- |
| 世界创建（无参考图） | 2.269918662 | 2 | 每次 |
| 世界创建（有参考图） | 0.056146398 | 0.05 | 每次 |
| 指令注入 | 0.112292796 | 0.1 | 每次 |
| 世界体验（480P） | 0.393025 | 0.35 | 每秒 |
| 世界体验（720P） | 0.625631 | 0.55 | 每秒 |

> **注意**：directing 的「无参考图创建」单价约为「有参考图创建」的 40 倍（美国地域 2 元 vs 0.05 元）。对成本敏感的场景应尽量传入参考图创建世界，详见 [happyoyster-1.0-directing](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-directing.md)。

### happyoyster-1.0-acting

| 计费项 | 新加坡（元） | 美国·弗吉尼亚（元） | 单位 |
| --- | --- | --- | --- |
| 世界创建 | 0.056146398 | 0.05 | 每次 |
| 指令注入 | 0.056146398 | 0.05 | 每次 |
| 世界体验（480P） | 0.224586 | 0.2 | 每秒 |
| 世界体验（720P） | 0.336878 | 0.3 | 每秒 |

以上均为调用原价，不含限时优惠；实际优惠与结算价以[百炼控制台模型市场](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/all)为准。

## 使用方式

原始文档为模型卡（能力/价格/限流），未包含 API 端点与请求示例。从计费项可归纳出典型调用生命周期：

1. **世界创建**：提交文本提示，或文本 + 参考图（图像输入），生成初始世界场景。directing 区分「有/无参考图」两种创建路径，价格差异显著。
2. **世界体验**：进入实时会话，按体验秒数计费；选择 480P 或 720P（adventure 仅 480P）。
   - adventure：通过实时交互、位移与镜头控制进行探索。
   - directing：在任意时刻注入文本指令，驱动世界继续演绎；支持时间线控制。
   - acting：在任意时刻注入文本指令，驱动角色实时演绎互动。
3. **指令注入**：directing / acting 按次单独计费，需将指令频次纳入成本估算。
4. **衍生世界创建**：adventure 与 directing 均标注支持，可基于已有世界派生新世界。

成本估算公式（近似）：
`总费用 ≈ 创建单价 × 创建次数 + 指令注入单价 × 注入次数 + 体验单价(分辨率) × 体验秒数`

具体请求参数、会话协议与 SDK 用法请以百炼控制台模型市场中对应模型的 API 参考为准。

## 限制与注意事项

- **上下文长度未公开**：三个模型的「最大输入长度 / 最大输出长度 / 上下文长度」在文档中均为 `—`，不要按 token 上下文假设设计输入截断逻辑。
- **限流未公开**：三个模型各地域的 RPM 均为 `—`。上线前需确认实际配额，并在客户端实现重试与退避，避免实时会话因限流中断。
- **邀测门槛**：`happyoyster-1.0-acting` 处于邀测阶段，未获资格时调用会失败，不应作为默认生产链路。
- **分辨率与地域绑定**：720P 仅在 directing / acting 的计费表中出现，且这两个模型未列出北京地域；跨地域迁移时需重新核对分辨率与价格。
- **计费单位差异**：国际地域价格以人民币「元」展示且为小数换算值（如 0.056146398），实际结算币种与精度请以控制台账单为准。
- **实时长会话成本**：体验按秒计费，长时间挂起的会话会持续产生费用，建议在客户端设置空闲超时与主动结束逻辑。

## 来源文档

- [世界模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-world-model)
- [happyoyster-1.0-adventure](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-adventure.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-adventure)
- [happyoyster-1.0-directing](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-directing.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-directing)
- [happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-acting)


