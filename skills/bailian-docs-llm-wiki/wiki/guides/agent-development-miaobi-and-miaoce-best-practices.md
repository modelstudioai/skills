# agent development miaobi and miaoce best practices

全妙（Quanmiao）系列解决方案为开发者提供了从内容生成、智能搜索到视频混剪及 PPT 生成的完整 API 链路。本文档汇总了妙笔、妙策、妙搜等核心模块的最佳实践，涵盖 SDK 集成、关键参数配置及典型业务场景的代码示例，旨在帮助开发者快速构建基于大模型的企业级应用。

## 1. 环境准备与 SDK 集成

所有全妙系列产品均通过阿里云 OpenAPI 进行调用，需统一使用 `alibabacloud-aimiaobi20230801` SDK。不同功能模块对 SDK 版本有特定要求，建议始终获取最新版本以兼容新特性。

### Maven 依赖配置
```xml
<dependency>
    <groupId>com.aliyun</groupId>
    <artifactId>alibabacloud-aimiaobi20230801</artifactId>
    <!-- 请根据具体模块需求选择版本，如妙笔推荐 1.0.103+，妙读推荐 1.0.86+ -->
    <version><latest_version></version>
</dependency>
```

### 环境变量配置
调用前需配置以下环境变量或参数：
*   **ALIBABA_CLOUD_ACCESS_KEY_ID / SECRET**：用于身份鉴权。
*   **WORKSPACE_ID**：百炼业务空间 ID。
*   **ENDPOINT**：固定为 `aimiaobi.cn-beijing.aliyuncs.com`。

> **注意**：部分文档中提到的 SDK 版本号存在差异（如 [最佳实践](../../raw/_short/miaobi-and-miaoce-best-practices-18dbf6dd3625e3f2.md) 索引页未指定具体版本，而子文档分别指定了 1.0.30, 1.0.81, 1.0.103 等）。实际开发中请以阿里云 OpenAPI 门户发布的最新稳定版为准，避免因版本过低导致接口缺失。

## 2. 核心功能模块最佳实践

### 2.1 妙笔 (Miaobi)：内容生成与写作
妙笔主要提供文章直接生成和模板化生成能力，支持联网溯源。

*   **关键参数**：
    *   `prompt`：写作指令。
    *   `useSearch`：是否启用联网搜索增强。
    *   `sourceTraceMethod`：溯源方式，如 `modelSourceTrace`。
*   **调用方式**：推荐使用 SSE（Server-Sent Events）流式响应，以便实时展示生成进度。

参考 [妙笔API最佳实践](../../raw/_short/best-practices-for-miaobi-api-c21821e26400df38.md) 中的 Java/Python 示例代码，重点在于处理 `ResponseIterable` 并解析 `task-progress-start-generating` 事件以获取文本片段。

### 2.2 妙策 (Miaoce)：新闻话题聚合
妙策适用于对大量非结构化文本进行语义聚类和分析。

*   **典型场景**：给定一批新闻或文档，自动聚合成不同的主题簇。
*   **流程**：
    1.  提交任务：调用 `SubmitDocClusterTask`，传入文档列表。
    2.  轮询状态：调用 `GetDocClusterTask`，直到状态不为 `RUNNING` 或 `PENDING`。
    3.  获取结果：解析返回的 `Topics` 列表。

详见 [妙策API最佳实践](../../raw/_short/best-practices-for-miaoce-api-0c799d74212f1c13.md)，其中强调了异步客户端的配置及轮询机制的实现细节。

### 2.3 妙搜 (Miaosou)：智能搜索与数据源管理
妙搜支持内置互联网搜索及企业私有知识库搜索。

*   **数据源类型**：
    1.  **系统内置**：互联网通用搜索。
    2.  **API 引入**：需联系后台技术维护，暂未开放自定义。
    3.  **文件上传**：通过数据集 API 维护索引。
*   **对接方案**：需先通过 `CreateDataset` 等接口管理数据源，再通过 `RunSearchGeneration` 进行搜索生成。

关于三方搜索服务的接入规范，请参考 [三方搜索API模板](../../raw/_short/third-party-search-api-template-d17eed946ef83ed7.md)，该文档定义了标准的 HTTP POST 请求结构及 Article 对象字段映射规则。

### 2.4 其他扩展能力

*   **智能审校**：支持基础文章、图片及联网事实性审校。需遵循“提交任务 -> 轮询结果 -> 导出报告”的流程。具体实现可参考 [智能审校最佳实践](../../raw/_short/best-practices-for-smart-audit-fbc5e690b412918f.md)。
*   **视频混剪**：严格遵循三步走策略：`asyncUploadVideo`（上传素材）-> `asyncCreateClipsTimeLine`（生成时间线）-> `asyncCreateClipsTask`（生成视频）。每个阶段必须等待上一阶段完成后方可进入下一阶段。
*   **PPT 生成**：支持大纲生成与内容填充。**重要提示**：PPT 流式接口建议通过本地环境直接调用，避免使用阿里云 OpenAPI 网关，以减少延迟并确保稳定性。

## 3. 限制与注意事项

1.  **资源限制**：
    *   视频混剪单个素材不超过 200MB，总时长不超过 20 分钟。
    *   智能审校轮询最大次数通常为 300 次（每次间隔 5 秒），超时将抛出异常。
2.  **临时文件处理**：
    *   在智能审校等涉及文件下载的场景中，文件默认保存至系统临时目录 (`java.io.tmpdir`)。开发者需注意该目录可能被操作系统自动清理，建议立即下载后迁移至永久存储或云存储。
3.  **并发与性能**：
    *   所有异步接口均建议使用连接池复用 Client 实例，避免频繁创建销毁带来的开销。
    *   对于长耗时任务（如视频生成、大规模文档聚类），务必实现健壮的重试机制和状态监控。

## 来源文档

- [最佳实践](../../raw/_short/miaobi-and-miaoce-best-practices-18dbf6dd3625e3f2.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-and-miaoce-best-practices)
- [智能审校最佳实践](../../raw/_short/best-practices-for-smart-audit-fbc5e690b412918f.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-smart-audit)
- [妙搜API最佳实践](../../raw/_short/best-practices-for-miaosou-api-a3ea91ad17194cbd.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaosou-api)
- [妙策API最佳实践](../../raw/_short/best-practices-for-miaoce-api-0c799d74212f1c13.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaoce-api)
- [妙读最佳实践](../../raw/_short/miaodu-best-practices-65d5a7e85423aa75.md) · [官网](https://help.aliyun.com/zh/model-studio/miaodu-best-practices)
- [视频混剪最佳实践](../../raw/_short/best-practices-for-video-mixing-and-cutting-bd28dc7a62dad338.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-video-mixing-and-cutting)
- [PPT生成最佳实践](../../raw/_short/ppt-generation-best-practices-019a3b75f1392a3a.md) · [官网](https://help.aliyun.com/zh/model-studio/ppt-generation-best-practices)
- [妙笔API最佳实践](../../raw/_short/best-practices-for-miaobi-api-c21821e26400df38.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaobi-api)
- [三方搜索API模板](../../raw/_short/third-party-search-api-template-d17eed946ef83ed7.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-search-api-template)


