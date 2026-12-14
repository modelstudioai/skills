# agent development light application guidelines for use

百炼平台的全妙系列轻应用为开发者提供了开箱即用的垂直场景 AI 能力，涵盖电商文案、内容创作、视频理解及企业数据挖掘等领域。这些应用基于大模型构建，支持零代码调试与 API 集成，旨在通过标准化的输入输出接口快速赋能业务场景。本文档汇总了各核心轻应用的功能特性、关键参数配置及使用限制，帮助开发者高效接入。

## 支持的模型与功能概览

全妙系列轻应用针对特定业务场景进行了深度优化，不同应用支持的底层模型及核心功能有所差异：

*   **电商文案智能可控生成**：支持 `千问-Max` 和 `千问-Plus` 模型。主要功能包括基础营销文案写作（如小红书笔记、朋友圈推广）和可控式文案生成（商品标题、摘要），支持精准字数控制 [使用指南](../../raw/_short/light-application-guidelines-for-use-9c20b0e0235f974c.md)。
*   **传媒/零售文章风格与格式学习**：默认使用 `通义千问-Max` 模型且不支持修改。该应用具备零代码训练能力，通过分析样例文章提取文体特征，用于后续自定义文体创作 [传媒/零售文章风格与格式学习](../../raw/_short/media-retail-article-style-and-format-learning-8c4530ece55cc26f.md)。
*   **影视互娱剧本创作**：内置 Agent 链路以解决长上下文逻辑对齐问题，接口标准对齐 OpenAI 规范。支持交互式写作，用户可通过指令逐步构建人物设定、场面设计等剧本要素 [影视互娱剧本创作](../../raw/_short/film-and-television-script-creation-2960efd1c55bbf3d.md)。
*   **影视传媒视频理解**：整合 ASR、VLM 和 LLM 能力。VL 分析支持 `通义千问VL-Max-Latest` 等模型；文本加工支持 `千问-Max-Latest`、`DeepSeek-R1` 等多种大语言模型。支持十大常见应用场景及子任务模板 [影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md)。
*   **泛企业线索/VOC挖掘 & 网络内容安全审核**：默认使用 `千问-Max` 模型，部分应用也支持 `通义千问-Plus-Latest` 或 `Qwen-Long`。主要用于从非结构化数据中提取标签、用户画像或进行合规性扫描 [泛企业线索挖掘](../../raw/_short/pan-enterprise-clue-mining-ac62dc5c4b8992ae.md)。
*   **作文批改助手**：使用专用的 `通义千问3-作业学习强化模型` 或 `通义千问-作业学习校对模型V2`，支持 OCR 识别学生手写作文并进行结构化评分 [作文批改助手](../../raw/_short/composition-correction-assistant-026b16e12789aa24.md)。

## 关键参数配置

在“效果调试”页签中，开发者需根据具体应用设置以下关键参数，以确保生成结果符合预期：

### 1. 输入素材与约束
*   **电商文案**：需指定“创作类型”（7大类营销文体），并填写“创作主题及参考素材”。高级配置中可添加“核心技能”、“优先原则”及“正面样本”以微调输出风格 [电商文案智能可控生成](../../raw/_short/intelligent-and-controllable-generation-of-e-com-2b318e596c72856a.md)。
*   **文章风格学习**：最多上传 10 篇样例文章，总字数不超过 4000 字。测试时需输入具体的“写作主题”和可选的“参考素材” [传媒/零售文章风格与格式学习](../../raw/_short/media-retail-article-style-and-format-learning-8c4530ece55cc26f.md)。
*   **视频理解**：上传视频后，需配置 VL 分析的 Prompt 以及文本加工的 Prompt。支持增加最多 3 个文本模型任务并行处理 [影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md)。
*   **线索/VOC挖掘**：需定义“任务描述”（限 500 字）和“内容标签”（名称限 20 字符，含义限 2000 字符）。支持批量导入标签定义，并可开启“补充业务知识”开关 [泛企业线索挖掘](../../raw/_short/pan-enterprise-clue-mining-ac62dc5c4b8992ae.md)。

### 2. 输出格式控制
*   **JSON 结构化输出**：泛企业线索挖掘、VOC 挖掘、内容安全审核及作文批改均推荐或强制使用 JSON 格式输出。开发者可利用“智能生成 JSON 格式”功能一键生成模板，确保 KEY 与定义的标签一一对应 [泛企业VOC挖掘](../../raw/_short/pan-enterprise-voc-mining-24240a9c49d3d7b5.md)。
*   **字数与风格**：电商文案支持精确字数控制；车机新闻问答支持自定义聚合摘要的写作风格 Prompt，调整人设、格式及配图数量 [车机网络热点信息互动问答](../../raw/_short/car-machine-content-platform-news-hot-list-inter-5e947327d29f600b.md)。

## 使用方式与 API 集成

所有轻应用均遵循统一的控制台操作路径：**应用广场 -> 选择应用 -> 查看详情 -> 效果调试**。

1.  **在线调试**：在控制台完成参数配置并点击“创作”或“开始挖掘”，右侧窗口将实时展示结果。
2.  **API 获取**：调试满意后，切换至 **API** 页签，系统将根据当前配置自动生成对应的 Java 或 Python SDK 调用示例。
3.  **调用模式**：
    *   **实时流式 API**：适用于单条请求，采用 Server-Sent Events (SSE) 协议返回结果，适合对延迟敏感的场景 [泛企业线索挖掘](../../raw/_short/pan-enterprise-clue-mining-ac62dc5c4b8992ae.md)。
    *   **批处理 API**：适用于大量文件或多段文本处理。后台创建任务后，开发者需通过任务 ID 轮询状态直至完成 [网络内容安全审核](../../raw/_short/network-content-security-audit-d7f9cf239f3d3564.md)。

> **注意**：
> 关于视频理解的并发限制存在文档间差异。[影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md) 的“常见问题”章节提到建议并发度控制在 20 QPM 以内，但在“查看 API 示例”章节中指出实时模式最多支持 1 并发，异步模式默认提供 2 个免费并发（可扩展至 10 并发）。请以实际控制台显示的配额为准，若需更高并发请联系技术支持。

## 限制与注意事项

*   **计费说明**：
    *   多数应用（如电商文案、剧本创作、车机问答等）参与新用户限时免费福利，额度用完后按 Token 后付费 [电商文案智能可控生成](../../raw/_short/intelligent-and-controllable-generation-of-e-com-2b318e596c72856a.md)。
    *   视频理解应用需单独开通服务，且 VL 分析和文本加工步骤均消耗 Token。增加抽帧间隔可降低 Token 消耗但会损失细节精度 [影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md)。
    *   文章风格学习中，“重新分析特点并学习”会导致之前的分析结果作废并重新消耗 Token [传媒/零售文章风格与格式学习](../../raw/_short/media-retail-article-style-and-format-learning-8c4530ece55cc26f.md)。

*   **资源限制**：
    *   **视频文件**：在线任务要求单个视频 < 512MB，分辨率 < 1080P，时长 ≤ 60分钟；离线任务要求 < 1GB。支持 `.flv`, `.mp4`, `.mov` 等格式 [影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md)。
    *   **文档素材**：VOC 挖掘支持 `.xlsx`, `.csv`, `.pdf` 等格式，单文件最大 20MB [泛企业VOC挖掘](../../raw/_short/pan-enterprise-voc-mining-24240a9c49d3d7b5.md)。
    *   **图片输入**：作文批改助手支持上传 1 张作文照片，最大 10MB [作文批改助手](../../raw/_short/composition-correction-assistant-026b16e12789aa24.md)。

*   **数据持久化**：
    *   在 VOC 挖掘等应用中，若勾选“保存输入项”，配置仅保存在浏览器本地存储中。清除缓存或切换账号将导致保存的标签和筛选条件丢失 [泛企业VOC挖掘](../../raw/_short/pan-enterprise-voc-mining-24240a9c49d3d7b5.md)。

## 来源文档

- [使用指南](../../raw/_short/light-application-guidelines-for-use-9c20b0e0235f974c.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-guidelines-for-use)
- [电商文案智能可控生成](../../raw/_short/intelligent-and-controllable-generation-of-e-com-2b318e596c72856a.md) · [官网](https://help.aliyun.com/zh/model-studio/intelligent-and-controllable-generation-of-e-commerce-copywriting)
- [传媒/零售文章风格与格式学习](../../raw/_short/media-retail-article-style-and-format-learning-8c4530ece55cc26f.md) · [官网](https://help.aliyun.com/zh/model-studio/media-retail-article-style-and-format-learning)
- [影视互娱剧本创作](../../raw/_short/film-and-television-script-creation-2960efd1c55bbf3d.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-script-creation)
- [影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md) · [官网](https://help.aliyun.com/zh/model-studio/media-video-understanding)
- [车机网络热点信息互动问答](../../raw/_short/car-machine-content-platform-news-hot-list-inter-5e947327d29f600b.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-content-platform-news-hot-list-interaction)
- [泛企业线索挖掘](../../raw/_short/pan-enterprise-clue-mining-ac62dc5c4b8992ae.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-clue-mining)
- [泛企业VOC挖掘](../../raw/_short/pan-enterprise-voc-mining-24240a9c49d3d7b5.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining)
- [网络内容安全审核](../../raw/_short/network-content-security-audit-d7f9cf239f3d3564.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit)
- [作文批改助手](../../raw/_short/composition-correction-assistant-026b16e12789aa24.md) · [官网](https://help.aliyun.com/zh/model-studio/composition-correction-assistant)


