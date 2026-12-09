# get started with models model list world model

百炼平台的世界模型（HappyOyster 系列）是一类基于多模态输入实时生成可交互视频场景的模型，支持通过文本/图像创建世界并以实时交互方式驱动内容生成。当前提供三个变体：Adventure（开放探索）、Directing（导演演绎）和 Acting（角色互动），分别面向不同的交互范式。本文汇总各模型的能力差异、计费结构和部署区域，帮助开发者快速选型。

## 支持的模型与核心能力

| 模型 | 定位 | 输入模态 | 输出模态 | 实时交互 | 时间线控制 | 衍生世界创建 |
|------|------|----------|----------|----------|------------|--------------|
| happyoyster-1.0-adventure | 开放式无边探索 | Text / Image | Video | ✅ | ❌ | ✅ |
| happyoyster-1.0-directing | 文本驱动实时演绎 | Text / Image | Video | ✅ | ✅ | ✅ |
| happyoyster-1.0-acting | 角色人设互动演绎 | Text / Image | Video | ✅ | — | — |

**关键区别：**

- **Adventure** 侧重位移和镜头控制的沉浸式探索，不支持时间线控制。详见 [happyoyster-1.0-adventure](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-adventure.md)。
- **Directing** 支持在任意时刻通过文本指令注入驱动世界演绎，并具备时间线控制能力。详见 [happyoyster-1.0-directing](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-directing.md)。
- **Acting** 聚焦于指定人设风格的角色生成与实时互动，目前处于**邀测阶段**。详见 [happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md)。

> **注意**：Acting 模型文档未列出"模型能力"表格（如时间线控制、衍生世界创建等），具体能力边界需以邀测接入后的实际接口为准。

## 部署区域

| 模型 | 华北2（北京） | 新加坡（国际） | 美国-弗吉尼亚（全球） |
|------|:---:|:---:|:---:|
| adventure | ✅ | ✅ | ✅ |
| directing | ❌ | ✅ | ✅ |
| acting | ❌ | ✅ | ✅ |

> **注意**：仅 Adventure 在华北2（北京）区域可用；Directing 和 Acting 当前仅部署在海外节点。国内业务如需低延迟接入，目前只能选择 Adventure。

## 计费结构

所有模型的推理服务供应商均为阿里云百炼，按调用次数和体验时长计费。以下为美国（弗吉尼亚）区域的原价参考（单位：人民币元）：

### Adventure

| 计费项 | 价格 | 单位 |
|--------|------|------|
| 世界创建 | 0.05 | 每次 |
| 世界体验（480P） | 0.2 | 每秒 |

### Directing

| 计费项 | 价格 | 单位 |
|--------|------|------|
| 世界创建（无参考图） | 2.0 | 每次 |
| 世界创建（有参考图） | 0.05 | 每次 |
| 指令注入 | 0.1 | 每次 |
| 世界体验（480P） | 0.35 | 每秒 |
| 世界体验（720P） | 0.55 | 每秒 |

### Acting

| 计费项 | 价格 | 单位 |
|--------|------|------|
| 世界创建 | 0.05 | 每次 |
| 指令注入 | 0.05 | 每次 |
| 世界体验（480P） | 0.2 | 每秒 |
| 世界体验（720P） | 0.3 | 每秒 |

> **注意**：Directing 无参考图创建世界的费用（2 元/次）远高于有参考图（0.05 元/次），开发时应优先提供参考图以控制成本。新加坡区域价格略高于弗吉尼亚，具体以控制台实时显示为准。

## 使用方式概述

世界模型的典型调用流程为：

1. **创建世界** — 提交文本描述或参考图像，生成初始世界场景。
2. **实时体验** — 建立流式连接，获取实时生成的视频帧。
3. **交互控制** — 根据模型类型发送不同指令：
   - Adventure：位移、镜头方向控制
   - Directing / Acting：文本指令注入，驱动场景或角色演绎

具体的 API 接口规范和 SDK 用法请参考各模型的独立文档及百炼控制台模型广场。

## 限制与注意事项

- **上下文限制**：三个模型的最大输入长度、最大输出长度和上下文长度均未公开具体数值（文档标注为 "—"）。
- **限流**：RPM（每分钟请求数）未公开具体配额，生产环境建议提前联系百炼确认并发上限。
- **分辨率**：Adventure 当前仅支持 480P 输出；Directing 和 Acting 支持 480P 和 720P。
- **邀测限制**：Acting 模型尚未正式开放，需申请邀测资格后方可调用。
- **价格时效性**：以上价格为原价，限时优惠活动请前往[百炼控制台模型广场](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/all)查看。

完整的模型列表入口见 [世界模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model.md)。

## 来源文档

- [世界模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-world-model)
- [happyoyster-1.0-adventure](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-adventure.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-adventure)
- [happyoyster-1.0-directing](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-directing.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-directing)
- [happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-acting)


