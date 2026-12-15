# agent development light application guidelines for use

百炼平台的全妙系列轻应用为开发者提供了开箱即用的垂直场景 AI 能力，涵盖电商文案、视频理解、内容审核及企业数据挖掘等领域。这些应用通过标准化的控制台界面和 API 接口，降低了大模型在特定业务场景下的集成门槛，支持从效果调试到生产部署的快速闭环。

## 核心功能与应用场景

全妙轻应用系列针对不同的业务痛点提供了专用解决方案，主要包含以下几类核心能力：

*   **营销与内容创作**：包括[电商文案智能可控生成](../../raw/_short/intelligent-and-controllable-generation-of-e-com-2b318e596c72856a.md)，支持基于模板的精准字数控制和风格统一；以及[影视互娱剧本创作](../../raw/_short/film-and-television-script-creation-2960efd1c55bbf3d.md)，提供交互式写作体验和长篇幅剧本构建能力。
*   **多模态理解与分析**：[影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md)整合了 ASR、VLM 和 LLM，支持视频摘要、标签提取及复杂问答；[传媒/零售文章风格与格式学习](../../raw/_short/media-retail-article-style-and-format-learning-8c4530ece55cc26f.md)则允许用户零代码训练自定义文体模型。
*   **企业数据智能处理**：涵盖[泛企业VOC挖掘](../../raw/_short/pan-enterprise-voc-mining-24240a9c49d3d7b5.md)用于非结构化数据的标签化处理，[泛企业线索挖掘](../../raw/_short/pan-enterprise-clue-mining-ac62dc5c4b8992ae.md)用于销售机会识别，以及[网络内容安全审核](../../raw/_short/network-content-security-audit-d7f9cf239f3d3564.md)用于违规内容检测。
*   **教育与资讯服务**：包括[作文批改助手](../../raw/_short/composition-correction-assistant-026b16e12789aa24.md)和[车机网络热点信息互动问答](../../raw/_short/car-machine-content-platform-news-hot-list-inter-5e947327d29f600b.md)。

## 关键参数与配置指南

不同轻应用的配置项存在差异，但通常遵循“基础输入 + 高级控制”的逻辑。以下是各模块的关键参数说明：

### 1. 模型选择
大多数文本类轻应用（如电商文案、VOC挖掘）默认或支持选择 `千问-Max` 或 `千问-Plus` 模型。部分应用如[影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md)支持更细粒度的模型组合，包括视觉语言模型（如 `通义千问VL-Max-Latest`）和大语言模型（如 `Qwen3-235B-A22B`）。

> **注意**：关于模型选择的描述在不同文档中存在细微差异。例如，电商文案明确支持 `千问-Max` 和 `千问-Plus`，而视频理解则列出了更多最新版本的模型选项。建议以具体应用控制台内的实时可选列表为准。

### 2. 提示词与控制策略
*   **电商文案**：支持“补充其他要求”（核心技能、优先原则）和“正面样本”注入，以实现可控式生成。
*   **VOC/线索挖掘**：核心在于“任务描述”和“内容标签”的定义。支持多级标签（如 `品牌名称-产品功能`）和批量导入标签定义。输出格式推荐 JSON，并支持“智能生成JSON格式”辅助配置。
*   **视频理解**：分为 VL 分析指令和文本加工指令。支持最多添加 3 个文本模型任务，并可配置抽帧策略（快速/标准/自定义）以平衡精度与 Token 消耗。

### 3. 输入限制
*   **文件类型**：VOC 挖掘支持 `.xlsx`, `.csv`, `.pdf`, `.docx` 等格式，单文件最大 20MB。视频理解支持 `.mp4`, `.mov`, `.avi` 等主流格式。
*   **视频规格**：在线任务通常要求单个视频 < 512MB，分辨率 < 1080P，时长 < 60分钟。离线任务可放宽至 1GB，并通过 API 扩缩并发。
*   **文本长度**：文章风格学习中，样例文章总字数不超过 4000 字。

## 使用方式与 API 集成

所有轻应用均遵循统一的开发流程：**控制台调试 -> 查看 API 示例 -> 代码集成**。

1.  **效果调试**：在应用控制台的“效果调试”页签中，填入测试数据并调整参数，直至获得满意结果。此过程会消耗 Token，需注意计费规则。
2.  **API 获取**：调试完成后，切换至“API”页签，系统会根据当前配置自动生成 Java 或 Python 调用示例。
3.  **调用模式**：
    *   **实时流式 API**：适用于对延迟敏感的场景，采用 Server-Sent Events (SSE) 协议返回结果。
    *   **批处理 API**：适用于海量数据处理，后台创建任务，需通过任务 ID 轮询状态。

## 限制与注意事项

*   **计费模式**：多数轻应用参与新用户限时免费福利，额度用完后按实际调用的模型输入/输出 Token 后付费。具体计费详情参见各应用的计费文档。
*   **Token 消耗优化**：
    *   在视频理解中，增加抽帧间隔可显著降低 Token 消耗，但会牺牲画面理解的细腻度。
    *   在文章风格学习中，“重新分析特点”会重复消耗 Token，若仅对学习结果不满意，可复用已有的分析结果进行二次创作。
*   **并发限制**：视频理解的实时模式默认共享资源池，最多支持 1 并发；异步模式默认提供 2 个免费并发，可扩展至 10 并发。
*   **数据隐私**：上传的素材（如学生作文、企业 VOC 数据）将用于模型推理，请确保符合内部数据安全规范。

## 来源文档

- [电商文案智能可控生成](../../raw/_short/intelligent-and-controllable-generation-of-e-com-2b318e596c72856a.md) · [官网](https://help.aliyun.com/zh/model-studio/intelligent-and-controllable-generation-of-e-commerce-copywriting)
- [传媒/零售文章风格与格式学习](../../raw/_short/media-retail-article-style-and-format-learning-8c4530ece55cc26f.md) · [官网](https://help.aliyun.com/zh/model-studio/media-retail-article-style-and-format-learning)
- [使用指南](../../raw/_short/light-application-guidelines-for-use-9c20b0e0235f974c.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-guidelines-for-use)
- [影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md) · [官网](https://help.aliyun.com/zh/model-studio/media-video-understanding)
- [影视互娱剧本创作](../../raw/_short/film-and-television-script-creation-2960efd1c55bbf3d.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-script-creation)
- [车机网络热点信息互动问答](../../raw/_short/car-machine-content-platform-news-hot-list-inter-5e947327d29f600b.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-content-platform-news-hot-list-interaction)
- [泛企业VOC挖掘](../../raw/_short/pan-enterprise-voc-mining-24240a9c49d3d7b5.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining)
- [泛企业线索挖掘](../../raw/_short/pan-enterprise-clue-mining-ac62dc5c4b8992ae.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-clue-mining)
- [作文批改助手](../../raw/_short/composition-correction-assistant-026b16e12789aa24.md) · [官网](https://help.aliyun.com/zh/model-studio/composition-correction-assistant)
- [网络内容安全审核](../../raw/_short/network-content-security-audit-d7f9cf239f3d3564.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit)


