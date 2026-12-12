# get started with models model list world model

百炼世界模型（World Model）是一类以文本/图像为输入、以视频为输出的实时交互式生成模型，可在运行时持续接收控制指令并生成连续画面。当前模型列表包含 `happyoyster-1.0-adventure`、`happyoyster-1.0-directing`、`happyoyster-1.0-acting` 三个模型，分别面向自由探索、剧情演绎和角色演绎场景。本文汇总三者的能力差异、地域可用性、计费项与已知限制，便于选型和成本估算。

## 支持的模型

模型清单见 [世界模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model.md)，三个模型的推理服务供应商均为阿里云百炼。

| 模型 ID | 定位 | 交互方式 | 状态 |
| --- | --- | --- | --- |
| `happyoyster-1.0-adventure` | 开放式世界探索 | 实时位移 + 镜头控制，无边界探索 | 正式可用 |
| `happyoyster-1.0-directing` | 开放式世界演绎 | 任意时刻用文本驱动世界实时演绎 | 正式可用 |
| `happyoyster-1.0-acting` | 角色演绎 | 生成指定人设风格的角色与场景，用文本驱动角色实时互动 | **邀测阶段** |

三个模型的输入模态均为 Text + Image，输出模态均为 Video。

### 能力矩阵

| 能力项 | adventure | directing | acting |
| --- | --- | --- | --- |
| 输入 / 输出模态 | Text、Image / Video | Text、Image / Video | Text、Image / Video |
| 实时交互 | 支持 | 支持 | 文档未列出能力表 |
| 衍生世界创建 | 支持 | 支持 | 文档未列出能力表 |
| 时间线控制 | **不支持** | 支持 | 文档未列出能力表 |

> **注意**：[happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md) 原文未提供「模型能力」表格，但已给出计费项（含指令注入、720P 体验），说明其实际具备实时交互与指令注入能力。能力项以控制台/邀测说明为准，不要据此表判定 acting 不支持某能力。

### 地域可用性

| 地域 | 部署范围 | adventure | directing | acting |
| --- | --- | --- | --- | --- |
| 华北2（北京） | 中国站 | 支持 | 未列出 | 未列出 |
| 新加坡 | 国际 | 支持 | 支持 | 支持 |
| 美国（弗吉尼亚） | 全球 | 支持 | 支持 | 支持 |

> **注意**：只有 adventure 提供华北2（北京）的能力与价格数据；directing 与 acting 的原文仅有新加坡、美国（弗吉尼亚）两个地域。若业务必须部署在中国站，目前只能选 adventure；跨地域调用前请确认 endpoint 与模型开通情况。

## 关键参数与计费项

世界模型不按 token 计费，而是按「创建次数 + 指令次数 + 体验时长（秒）× 分辨率」计费。理解这几个计费项即可反推调用模型：

| 计费项 | 含义 | 涉及模型 |
| --- | --- | --- |
| 世界创建 | 一次世界初始化（由文本/图像生成初始场景） | 全部 |
| 世界创建（有/无参考图） | directing 区分是否携带参考图，**无参考图价格显著更高** | directing |
| 指令注入 | 运行中注入一次文本指令（驱动演绎/互动） | directing、acting |
| 世界体验（480P / 720P） | 按生成视频秒数计费，分辨率越高单价越高 | 全部（adventure 仅列出 480P） |

### 单价（原价，单位：元）

**华北2（北京）**

| 计费项 | adventure |
| --- | --- |
| 世界创建 | 0.05 / 次 |
| 世界体验（480P） | 0.2 / 秒 |

**美国（弗吉尼亚），部署范围：全球**

| 计费项 | adventure | directing | acting |
| --- | --- | --- | --- |
| 世界创建 | 0.05 / 次 | 无参考图 2 / 次；有参考图 0.05 / 次 | 0.05 / 次 |
| 指令注入 | — | 0.1 / 次 | 0.05 / 次 |
| 世界体验（480P） | 0.2 / 秒 | 0.35 / 秒 | 0.2 / 秒 |
| 世界体验（720P） | — | 0.55 / 秒 | 0.3 / 秒 |

**新加坡，部署范围：国际**

| 计费项 | adventure | directing | acting |
| --- | --- | --- | --- |
| 世界创建 | 0.056146398 / 次 | 无参考图 2.269918662 / 次；有参考图 0.056146398 / 次 | 0.056146398 / 次 |
| 指令注入 | — | 0.112292796 / 次 | 0.056146398 / 次 |
| 世界体验（480P） | 0.224586 / 秒 | 0.393025 / 秒 | 0.224586 / 秒 |
| 世界体验（720P） | — | 0.625631 / 秒 | 0.336878 / 秒 |

成本估算示例（美国弗吉尼亚，directing，带参考图，480P，60 秒体验 + 10 次指令注入）：
`0.05 + 10 × 0.1 + 60 × 0.35 = 22.05 元`。同条件下不带参考图创建则为 `2 + 1 + 21 = 24 元`。

> **注意**：以上均为原价，不含限时优惠。实际结算价请以[百炼控制台模型市场](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/all)为准；新加坡地域单价约为美国（弗吉尼亚）的 1.12 倍，跨地域部署时需一并考虑成本差异。

## 使用方式

原文未给出 API 参数与代码示例，以下为根据计费项与能力项归纳的调用流程，具体请求字段请查阅各模型的 API 参考文档：

1. **开通与鉴权**：在百炼控制台开通对应模型（acting 需先申请邀测资格），获取 API Key，并按目标地域选择 endpoint（北京 / 新加坡 / 弗吉尼亚）。
2. **创建世界**：提交文本 prompt，可选携带参考图，触发一次「世界创建」计费。directing 场景强烈建议携带参考图——无参考图创建单价是有参考图的约 40 倍。
3. **进入体验会话**：以流式方式获取生成的视频帧，按秒计费；分辨率（480P / 720P）在会话建立时确定，直接影响单价。
4. **运行时控制**：
   - adventure：发送位移与镜头控制信号进行探索，不产生「指令注入」计费项。
   - directing / acting：在任意时刻注入文本指令驱动世界或角色演绎，每次注入单独计费。
5. **衍生世界**：adventure 与 directing 支持基于已有世界创建衍生世界，可用于分支剧情或多视角复用初始场景，避免重复支付高额创建费用。
6. **结束会话**：及时关闭体验会话，避免空转时长继续按秒计费。

选型建议：
- 需要自由漫游、镜头/位移控制、且必须在中国站部署 → `adventure`。
- 需要按时间线编排剧情、文本实时改写世界 → `directing`（唯一支持时间线控制）。
- 需要固定人设的角色实时互动 → `acting`（先确认邀测资格）。

## 限制和注意事项

- **上下文与限流未公开**：三个模型的「最大输入长度」「最大输出长度」「上下文长度」以及 RPM 在原文中均为 `—`，见 [happyoyster-1.0-adventure](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-adventure.md) 与 [happyoyster-1.0-directing](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-directing.md)。生产接入前需向百炼确认并发与配额，不要按「无限流」设计压测和重试策略。
- **邀测限制**：`happyoyster-1.0-acting` 处于邀测阶段，接口与价格可能变动，不建议直接用于线上关键链路。
- **分辨率支持不一致**：adventure 原文仅列出 480P 计费项，未提供 720P；如需 720P 输出，选择 directing 或 acting。
- **时间线控制不可跨模型假设**：adventure 明确「时间线控制：不支持」，需要时间线编排的逻辑无法直接迁移到 adventure。
- **按秒计费的风险**：体验时长是主要成本来源（480P 每秒 0.2~0.39 元），务必设置会话最长时长与空闲自动断开；指令注入按次计费，高频轮询式注入会快速放大成本。
- **地域与部署范围**：新加坡为「国际」、美国（弗吉尼亚）为「全球」部署范围，涉及数据出境与合规要求时需提前评估。

## 来源文档

- [世界模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-world-model)
- [happyoyster-1.0-adventure](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-adventure.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-adventure)
- [happyoyster-1.0-directing](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-directing.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-directing)
- [happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-acting)


