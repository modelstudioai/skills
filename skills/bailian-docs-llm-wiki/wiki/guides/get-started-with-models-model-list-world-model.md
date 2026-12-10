# get started with models model list world model

百炼平台的世界模型（HappyOyster 系列）是一类基于多模态输入实时生成可交互世界场景的模型，输出为视频流。当前提供三个变体：Adventure（开放探索）、Directing（沉浸演绎）和 Acting（角色互动），分别面向不同的交互范式。所有模型的推理服务均由阿里云百炼提供。

## 支持的模型与能力对比

| 模型 | 定位 | 输入模态 | 输出模态 | 实时交互 | 时间线控制 | 衍生世界创建 | 状态 |
|------|------|----------|----------|----------|------------|--------------|------|
| `happyoyster-1.0-adventure` | 开放式世界探索，支持位移和镜头控制 | Text / Image | Video | ✅ | ❌ | ✅ | 正式可用 |
| `happyoyster-1.0-directing` | 文本驱动世界实时演绎 | Text / Image | Video | ✅ | ✅ | ✅ | 正式可用 |
| `happyoyster-1.0-acting` | 指定人设风格的角色演绎互动 | Text / Image | Video | — | — | — | **邀测阶段** |

详细能力说明参见各模型文档：[happyoyster-1.0-adventure](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-adventure.md)、[happyoyster-1.0-directing](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-directing.md)、[happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md)。

> **注意**：Acting 模型目前处于邀测阶段，其文档未列出"模型能力"表格（实时交互、时间线控制等字段缺失），实际能力需以邀测开通后的接口文档为准。

## 区域可用性

| 区域 | Adventure | Directing | Acting |
|------|-----------|-----------|--------|
| 华北2（北京） | ✅ | ❌ | ❌ |
| 新加坡（国际） | ✅ | ✅ | ✅ |
| 美国·弗吉尼亚（全球） | ✅ | ✅ | ✅ |

> **注意**：仅 Adventure 在华北2（北京）区域可用；Directing 和 Acting 目前只部署在海外区域。国内开发者如需使用这两个模型，需选择新加坡或弗吉尼亚 endpoint。

## 计费说明

所有模型按**世界创建次数 + 世界体验时长（秒）**计费，部分模型额外收取指令注入费用。以下为中国区/弗吉尼亚原价（单位：人民币元）：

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

> **注意**：新加坡区域价格略高于弗吉尼亚（约 12% 溢价），具体数值见各模型原始文档。以上为原价，限时优惠请前往[百炼控制台模型广场](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/all)查看。

## 关键参数与限制

- **上下文长度 / 最大输入输出长度**：三个模型均未公布具体数值（文档标记为 "—"）。
- **RPM（每分钟请求数）**：所有区域均未公布限流值，实际并发能力需联系百炼确认。
- **输出分辨率**：Adventure 仅支持 480P；Directing 和 Acting 支持 480P / 720P。

## 使用方式概要

1. **世界创建**：通过文本描述或参考图像初始化一个世界场景。Directing 无参考图创建成本显著更高（2 元 vs 0.05 元），建议尽量提供参考图。
2. **实时交互 / 世界体验**：创建后进入实时视频流会话，按时长计费。Adventure 侧重位移与镜头控制；Directing / Acting 通过文本指令注入驱动场景或角色演绎。
3. **指令注入**（Directing / Acting）：在体验过程中随时发送文本指令改变世界状态或角色行为，按次计费。

完整模型列表入口见 [世界模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model.md)。

## 注意事项

- Acting 模型需申请邀测资格后方可调用，未开通后调用将返回权限错误。
- 世界体验按秒计费，长时间保持会话会产生较高费用，建议在交互结束后及时关闭会话。
- 各模型的具体 API 调用协议（WebSocket / HTTP streaming 等）未在模型列表页说明，需参考对应的 API 接入文档。

## 来源文档

- [世界模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-world-model)
- [happyoyster-1.0-adventure](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-adventure.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-adventure)
- [happyoyster-1.0-directing](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-directing.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-directing)
- [happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-acting)


