# world model api reference

百炼平台的世界模型 API 主要集成了 HappyOyster 系列能力，旨在为开发者提供交互式内容生成与模拟服务。目前该模块支持冒险（Adventure）、导演（Directing）以及处于邀测阶段的表演（Acting）三种核心场景接口。开发者需根据具体业务需求选择对应的 Open API 进行集成，并注意部分功能可能受限于内测资格或特定参数配置。

### 支持的模型与功能

HappyOyster 世界模型通过不同的子接口满足多样化的交互需求，具体功能划分如下：

*   **Adventure Open API**：专注于构建互动式冒险体验，允许用户通过指令驱动角色在虚拟世界中探索。详细接口定义及请求示例请参见 [Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md)。
*   **Directing Open API**：提供类似“导演”视角的控制能力，适用于需要精确控制镜头语言、场景调度或多角色互动的复杂叙事场景。相关参数说明可查阅 [Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md)。
*   **Acting Open API**：侧重于角色表演与情感表达，目前该接口仍处于**邀测中**状态，仅对获得白名单权限的开发者开放。若需申请测试资格或了解初步接口规范，请参考 [Acting Open API参考（邀测中）](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md)。

### 关键参数与使用方式

虽然各子接口的具体参数有所不同，但调用 HappyOyster 世界模型 API 时通常遵循以下通用逻辑：

1.  **身份验证**：所有请求必须包含有效的 `Authorization` Header，使用百炼平台生成的 API Key 进行鉴权。
2.  **输入构造**：
    *   对于 **Adventure** 和 **Directing** 接口，通常需要传入初始场景描述、角色设定以及用户的实时操作指令（如移动方向、动作触发等）。
    *   对于 **Acting** 接口，重点在于情感标签、台词文本及肢体动作参数的组合。
3.  **响应处理**：API 返回的数据通常包含更新后的世界状态快照、生成的视频/图像流地址或下一轮交互的建议选项。开发者需解析 JSON 响应体中的 `data` 字段以获取具体内容。

> **注意**：由于 Acting Open API 处于邀测阶段，其接口签名、参数结构及返回格式可能在正式发布前发生不兼容变更。建议在生产环境集成前，务必确认当前账号是否具备访问权限，并密切关注官方文档的版本更新日志。

### 限制与注意事项

*   **并发限制**：世界模型计算资源消耗较大，不同等级的账户可能有不同的 QPS（每秒查询率）限制。高频调用可能导致限流错误，建议实现指数退避重试机制。
*   **内容安全**：所有生成的文本、图像及视频内容均经过平台内置的安全过滤系统。若输入指令涉及违规内容，API 将返回特定的错误码而非生成结果。
*   **延迟预期**：相较于传统 LLM 文本生成，世界模型的渲染与推理耗时较长。建议在客户端设计加载状态或异步回调机制，以提升用户体验。

## 来源文档

- [世界模型](../../raw/model-api-reference/world-model-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/world-model-api-reference)


