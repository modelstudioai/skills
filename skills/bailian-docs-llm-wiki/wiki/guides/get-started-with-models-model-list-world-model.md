# get started with models model list world model

百炼平台的世界模型（World Model）系列基于多模态输入（文本/图像）生成可实时交互的虚拟世界场景，输出为视频流。当前提供三个模型变体：Adventure（开放探索）、Directing（导演式演绎）和 Acting（角色互动），分别面向不同的交互范式。所有模型的推理服务均由阿里云百炼提供。

## 支持的模型与核心能力

根据 [世界模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model.md) 列表页，当前包含以下三个模型：

| 模型 | 定位 | 输入模态 | 输出模态 | 实时交互 | 时间线控制 | 衍生世界创建 |
|------|------|----------|----------|----------|------------|--------------|
| `happyoyster-1.0-adventure` | 开放式世界探索，支持位移和镜头控制 | Text / Image | Video | ✅ | ❌ | ✅ |
| `happyoyster-1.0-directing` | 文本驱动世界实时演绎生成 | Text / Image | Video | ✅ | ✅ | ✅ |
| `happyoyster-1.0-acting` | 指定人设风格的角色实时演绎互动 | Text / Image | Video | ✅ | — | — |

**关键区别：**
- **Adventure** 侧重空间探索（位移 + 镜头），不支持时间线控制。
- **Directing** 侧重叙事演绎，支持时间线控制和指令注入，可在任意时刻通过文本改变世界走向。
- **Acting** 侧重角色交互，通过文本驱动特定人设角色的实时表演。

> **注意**：`happyoyster-1.0-acting` 目前处于**邀测阶段**，需申请开通后方可使用。详见 [happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md)。

## 部署区域

各模型的可用地域不同：

| 模型 | 华北2（北京） | 新加坡（国际） | 美国·弗吉尼亚（全球） |
|------|:---:|:---:|:---:|
| adventure | ✅ | ✅ | ✅ |
| directing | ❌ | ✅ | ✅ |
| acting | ❌ | ✅ | ✅ |

> **注意**：仅 Adventure 模型在华北2（北京）地域可用；Directing 和 Acting 当前仅部署在海外节点。国内开发者如需使用后两者，需注意网络延迟和合规要求。

## 计费说明

所有模型按**世界创建次数**和**体验时长（秒）**计费，部分模型额外收取**指令注入**费用。以下为原价（不含活动优惠），实际价格请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/all)确认。

### happyoyster-1.0-adventure

参考 [happyoyster-1.0-adventure](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-adventure.md)：

| 计费项 | 北京（元） | 弗吉尼亚（元） | 新加坡（元） | 单位 |
|--------|-----------|---------------|-------------|------|
| 世界创建 | 0.05 | 0.05 | 0.056146398 | 每次 |
| 世界体验（480P） | 0.2 | 0.2 | 0.224586 | 每秒 |

### happyoyster-1.0-directing

参考 [happyoyster-1.0-directing](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-directing.md)：

| 计费项 | 弗吉尼亚（元） | 新加坡（元） | 单位 |
|--------|---------------|-------------|------|
| 世界创建（无参考图） | 2 | 2.269918662 | 每次 |
| 世界创建（有参考图） | 0.05 | 0.056146398 | 每次 |
| 指令注入 | 0.1 | 0.112292796 | 每次 |
| 世界体验（480P） | 0.35 | 0.393025 | 每秒 |
| 世界体验（720P） | 0.55 | 0.625631 | 每秒 |

### happyoyster-1.0-acting

| 计费项 | 弗吉尼亚（元） | 新加坡（元） | 单位 |
|--------|---------------|-------------|------|
| 世界创建 | 0.05 | 0.056146398 | 每次 |
| 指令注入 | 0.05 | 0.056146398 | 每次 |
| 世界体验（480P） | 0.2 | 0.224586 | 每秒 |
| 世界体验（720P） | 0.3 | 0.336878 | 每秒 |

**成本提示：** Directing 模型在无参考图模式下创建世界的费用显著高于其他模型（约 40 倍），建议尽量提供参考图以降低成本。

## 关键参数与限制

- **上下文长度**：三个模型的最大输入长度、最大输出长度和上下文长度均未公开具体数值（文档标注为 "—"）。
- **RPM 限流**：所有模型在所有地域的每分钟请求数限制均未公开具体数值。
- **输出分辨率**：Adventure 仅支持 480P；Directing 和 Acting 支持 480P 和 720P。

## 使用方式

1. 在百炼控制台开通对应模型的访问权限（Acting 需额外申请邀测资格）。
2. 通过 API 调用，传入文本描述或参考图像创建世界。
3. 建立实时连接后，通过位移/镜头控制（Adventure）或文本指令注入（Directing / Acting）进行交互。
4. 接收实时视频流输出。

具体 API 接口规范请参考百炼平台的 API 文档。

## 注意事项

- 新加坡节点的价格以人民币标注但数值略高于北京/弗吉尼亚，可能涉及汇率换算，结算时请以控制台实际账单为准。
- 世界体验按时长计费，长时间保持连接会持续产生费用，建议在不需要时及时关闭会话。
- 各模型的 RPM 限制未公开，高并发场景下建议提前联系平台确认配额。

## 来源文档

- [happyoyster-1.0-adventure](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-adventure.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-adventure)
- [世界模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-world-model)
- [happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-acting)
- [happyoyster-1.0-directing](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-directing.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-directing)


