# agent development application gallery

百炼平台的应用广场提供了丰富的官方预置 Agent 应用，涵盖教育、音频处理、[多模态交互](../concepts/multimodal-interaction.md)、法律金融及智能搜索等多个垂直领域。开发者可以直接调用这些成熟的应用接口，或参考其架构设计快速构建自定义 Agent。本文档汇总了当前可用的核心应用列表及其主要功能场景。

### 支持的模型与功能分类

应用广场中的 Agent 主要分为以下几类，开发者可根据业务需求选择对应的能力模块：

*   **教育与知识辅导**
    *   **通义拍照解题辅导**：针对学生场景，提供基于图像识别的解题步骤分析与辅导。
    *   **通义深度搜索**：具备深度检索能力的 Agent，适用于复杂信息挖掘场景。
    *   **千问联网检索 Agent**：结合实时网络数据，增强回答的时效性与准确性。

*   **音视频与多模态处理**
    *   **通义听悟 Agent**：专注于会议记录、视频内容理解及摘要生成。
    *   **通义音频播客生成**：支持将文本转化为高质量播客音频。
    *   **[多模态交互](../concepts/multimodal-interaction.md)开发套件**：提供图文、语音等多模态输入输出的基础开发组件。
    *   **通义多模态翻译**：支持跨语言的多模态内容转换。

*   **行业垂直解决方案**
    *   **通义法睿**：面向法律领域的专业咨询与分析 Agent。
    *   **通义点金**：聚焦金融行业的智能分析与辅助决策工具。
    *   **析言 GBI**：基于自然语言的数据查询与分析助手。
    *   **全妙解决方案类产品 / 轻应用系列**：提供通用型的企业级解决方案模板。

*   **客服与对话分析**
    *   **伶鹊 CCAI-对话分析 AIO**：用于客服对话的质量检测与分析。
    *   **伶鹊 CCAI-语音对话机器人**：支持语音交互的智能客服机器人。
    *   **伶鹊 CCAI-客服对话 Agent**：专门优化客服场景的对话逻辑 Agent。
    *   **通义数据挖掘**：从非结构化数据中提取关键信息与洞察。

### 使用方式与集成建议

所有应用广场中的 Agent 均通过标准 API 接口提供服务。开发者在 [应用广场](../../raw/application-user-guide/agent-development/application-gallery.md) 中选定目标应用后，需遵循以下步骤进行集成：

1.  **获取应用 ID**：在控制台创建或启用对应应用，获取唯一的 `AppId`。
2.  **配置参数**：根据具体应用场景（如 [官方应用-通义听悟Agent](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent.md)），调整输入格式、输出长度及温度等关键参数。
3.  **API 调用**：使用百炼 SDK 或直接 HTTP 请求调用 `/api/v1/apps/{app_id}/completion` 接口。

> **注意**：部分高级功能（如多模态输入）可能需要特定的模型版本支持，请在调用前确认所选应用的底层模型兼容性。

### 限制和注意事项

*   **配额管理**：不同应用的 QPS（每秒查询率）和 Token 消耗限额可能有所不同，高并发场景下请提前申请扩容。
*   **数据隐私**：涉及敏感行业（如 [通义法睿](../../raw/application-user-guide/agent-development/application-gallery/tongyi-farui.md) 或 [通义点金](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin.md)）的应用，务必遵守相关合规要求，避免上传未脱敏的个人隐私数据。
*   **功能迭代**：应用广场的内容会随平台更新而动态调整，建议定期查阅 [应用广场](../../raw/application-user-guide/agent-development/application-gallery.md) 的最新文档以获取新增应用或废弃接口的通知。

## 来源文档

- [应用广场](../../raw/application-user-guide/agent-development/application-gallery.md) · [官网](https://help.aliyun.com/zh/model-studio/application-gallery)


