# get started with models model list world model

百炼平台的世界模型（HappyOyster 系列）是一类基于多模态输入实时生成可交互世界场景的模型，输出为视频流。当前提供三个变体：Adventure（探索互动）、Directing（演绎控制）和 Acting（角色演绎），分别面向不同的交互场景。所有模型的推理服务均由阿里云百炼提供。

## 支持的模型与功能对比

| 模型 | 定位 | 输入模态 | 输出模态 | 衍生世界创建 | 实时交互 | 时间线控制 | 状态 |
|------|------|----------|----------|-------------|---------|-----------|------|
| happyoyster-1.0-adventure | 沉浸式无边探索，支持位移和镜头控制 | Text / Image | Video | ✅ | ✅ | ❌（北京区域明确不支持） | 可用 |
| happyoyster-1.0-directing | 文本驱动世界实时演绎生成 | Text / Image | Video | ✅ | ✅ | ✅ | 可用 |
| happyoyster-1.0-acting | 指定人设风格的角色实时演绎互动 | Text / Image | Video | — | — | — | **邀测阶段** |

详细能力说明参见各模型文档：[happyoyster-1.0-adventure](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-adventure.md)、[happyoyster-1.0-directing](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-directing.md)、[happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md)。

> **注意**：Adventure 模型在华北2（北京）区域的能力表中明确标注"时间线控制：不支持"，但新加坡和美国（弗吉尼亚）区域的能力表未列出该项。Directing 模型在所有区域均支持时间线控制。如需时间线控制能力，应选择 Directing。

## 部署区域

| 模型 | 华北2（北京） | 新加坡（国际） | 美国·弗吉尼亚（全球） |
|------|:---:|:---:|:---:|
| adventure | ✅ | ✅ | ✅ |
| directing | ❌ | ✅ | ✅ |
| acting | ❌ | ✅ | ✅ |

Adventure 是唯一支持国内（北京）区域部署的世界模型。

## 计费说明

世界模型采用按次 + 按时长的复合计费方式，主要计费项包括：

- **世界创建**：初始化一个世界场景，按次计费。Directing 区分有/无参考图两种价格。
- **指令注入**：向世界发送文本指令驱动演绎，按次计费（仅 Directing 和 Acting）。
- **世界体验**：实时视频流输出，按秒计费，区分 480P 和 720P 分辨率。

### 各模型价格概览（美国·弗吉尼亚区域，单位：元）

| 计费项 | Adventure | Directing | Acting |
|--------|-----------|-----------|--------|
| 世界创建（无参考图） | 0.05/次 | 2.00/次 | 0.05/次 |
| 世界创建（有参考图） | — | 0.05/次 | — |
| 指令注入 | — | 0.10/次 | 0.05/次 |
| 世界体验 480P | 0.20/秒 | 0.35/秒 | 0.20/秒 |
| 世界体验 720P | — | 0.55/秒 | 0.30/秒 |

> **注意**：Directing 无参考图创建世界的费用（2 元/次）远高于有参考图（0.05 元/次），差异约 40 倍。建议尽量提供参考图以降低成本。新加坡区域价格略高于美国区域，具体数值见 [世界模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model.md) 下各子文档。

以上为原价，实际可能存在限时优惠，请前往[百炼控制台模型市场](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/all)查看。

## 关键参数与限制

- **上下文长度**：三个模型的最大输入长度、最大输出长度和上下文长度均未公开（文档标注为 "—"）。
- **RPM 限流**：所有模型在所有区域的每分钟请求数限制均未公开，需联系百炼获取配额信息。
- **输出分辨率**：Adventure 仅支持 480P；Directing 和 Acting 支持 480P 和 720P。

## 使用注意事项

1. **Acting 模型处于邀测阶段**，需要申请开通后才能调用，详见 [happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md)。
2. **模型选型建议**：需要自由探索和镜头控制选 Adventure；需要文本指令驱动剧情演绎选 Directing；需要角色扮演互动选 Acting。
3. **成本控制**：世界体验按秒计费，长时间运行会产生较高费用，建议在客户端实现超时自动断开机制。
4. **区域选择**：国内业务优先使用北京区域的 Adventure；需要 Directing 或 Acting 能力时须使用海外区域（新加坡或美国）。

## 来源文档

- [世界模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-world-model)
- [happyoyster-1.0-directing](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-directing.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-directing)
- [happyoyster-1.0-adventure](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-adventure.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-adventure)
- [happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-acting)


