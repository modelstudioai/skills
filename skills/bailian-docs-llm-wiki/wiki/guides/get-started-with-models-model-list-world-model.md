# get started with models model list world model

百炼平台的世界模型系列（HappyOyster）提供基于多模态输入的实时交互式视频生成能力，支持开放式世界探索、沉浸式演绎及角色互动。开发者可通过文本或图像指令创建并控制虚拟场景，实现低延迟的视频流输出与动态交互体验。

## 支持的模型与功能差异

目前世界模型主要包含三个子模型，分别针对不同的应用场景进行了优化。具体能力对比如下：

| 模型名称 | 核心定位 | 关键特性 | 部署区域 |
| :--- | :--- | :--- | :--- |
| **happyoyster-1.0-adventure** | 开放式世界探索 | 支持位移和镜头控制的沉浸式无边探索；不支持时间线控制。 | 北京、新加坡、弗吉尼亚 |
| **happyoyster-1.0-directing** | 沉浸式世界演绎 | 支持通过文本驱动世界实时演绎；支持时间线控制。 | 新加坡、弗吉尼亚 |
| **happyoyster-1.0-acting** | 角色实时互动 | 专注于指定人设风格的角色生成与互动；目前处于邀测阶段。 | 新加坡、弗吉尼亚 |

> **注意**：`happyoyster-1.0-adventure` 在华北2（北京）区域可用，而 `directing` 和 `acting` 模型目前仅在新加坡和美国（弗吉尼亚）区域提供服务。此外，[happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md) 明确标注为“邀测阶段”，使用前需确认账号权限。

## 输入输出与上下文限制

所有世界模型均遵循统一的多模态输入规范，但在上下文长度限制上存在信息缺失或待定情况。

*   **输入模态**：支持 **Text**（文本）和 **Image**（图像）。
*   **输出模态**：统一输出 **Video**（视频流）。
*   **上下文限制**：根据 [happyoyster-1.0-adventure](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-adventure.md) 等文档显示，最大输入/输出长度及上下文长度参数当前标记为“—”（未公开或无硬性截断限制），建议在实际开发中通过 API 响应错误码进行边界测试。

## 计费模式与价格参考

世界模型的计费主要由“世界创建”、“指令注入”（部分模型）和“世界体验时长”组成。不同区域和分辨率的价格存在差异。

### happyoyster-1.0-adventure
*   **世界创建**：约 0.05 元/次（北京/弗吉尼亚），0.056 元/次（新加坡）。
*   **世界体验**：480P 分辨率下约为 0.2 - 0.22 元/秒。
*   *注：该模型文档中未列出 720P 选项及指令注入费用。*

### happyoyster-1.0-directing
*   **世界创建**：区分有无参考图。无参考图较贵（约 2.27 元/次），有参考图较便宜（约 0.056 元/次）。
*   **指令注入**：约 0.11 元/次。
*   **世界体验**：支持 480P 和 720P。以新加坡为例，480P 约 0.39 元/秒，720P 约 0.63 元/秒。

### happyoyster-1.0-acting
*   **世界创建**：约 0.056 元/次。
*   **指令注入**：约 0.056 元/次。
*   **世界体验**：支持 480P 和 720P。以新加坡为例，480P 约 0.22 元/秒，720P 约 0.34 元/秒。

> **注意**：以上价格为原价，不包含限时优惠。详细活动信息请前往百炼控制台查看。各模型的具体费率可能随区域调整，请以 [happyoyster-1.0-directing](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-directing.md) 等最新文档为准。

## 使用方式与限流说明

1.  **调用流程**：通常先调用“世界创建”接口初始化场景，随后通过“指令注入”或直接发送交互请求来驱动视频流的实时生成。
2.  **限流策略**：所有模型文档中的 RPM（每分钟请求数）限制当前均标记为“—”。这意味着默认情况下可能没有严格的公开 RPM 限制，或者限制由底层资源池动态决定。
3.  **地域选择**：
    *   若需在中国大陆境内处理数据，仅可选择 `happyoyster-1.0-adventure`（北京节点）。
    *   若需使用 `directing` 或 `acting` 模型，必须配置国际端点（新加坡或弗吉尼亚）。

## 总结与建议

*   **选型建议**：需要自由漫游和镜头控制选 **Adventure**；需要剧情编排和时间线回溯选 **Directing**；需要特定角色对话互动选 **Acting**。
*   **成本优化**：对于 `Directing` 模型，尽量使用“有参考图”模式创建世界，可大幅降低初始创建成本（从 ~2.27 元降至 ~0.056 元）。
*   **状态监控**：由于 `Acting` 模型处于邀测期且部分上下文参数未公开，建议在集成前进行充分的压力测试和兼容性验证。

## 来源文档

- [happyoyster-1.0-adventure](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-adventure.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-adventure)
- [happyoyster-1.0-directing](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-directing.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-directing)
- [happyoyster-1.0-acting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model/happyoyster-1-0-acting.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-1-0-acting)
- [世界模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-world-model.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-world-model)


