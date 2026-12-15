# agent development official application aipodcast

通义音频播客生成是基于通义千问大模型的官方应用，能够将文档或文本内容自动转化为由两位 AI 主持人对话形式的播客音频。该服务支持声音复刻、话题延伸及多语种生成，适用于媒体创作、企业培训等场景，开发者可通过 API 提交任务并查询生成结果。

## 核心功能与支持模型

该应用以通义千问大模型为基座，主要提供以下能力：
*   **文档转音频**：支持上传 Word、PDF、TXT 等格式文档，或直接输入文案，生成对应的播客解读。
*   **AI 主持对谈**：默认生成双人对话形式（可配置单人），模拟真实播客的互动感。
*   **声音复刻与音色选择**：支持指定多种预置音色（如北京话男声、新闻女声、四川话女声等），也支持基于样例声音进行复刻。
*   **主题与语种控制**：允许指定播客的核心主题，并支持中文和英文两种输出语种。

详细的功能定义与应用场景介绍请参考 [通义音频播客生成产品介绍](../../raw/_short/brief-introduction-of-ai-podcast-48bbd614d1b43afa.md)。

## API 使用方式

接入该服务需通过阿里云 OpenAPI 进行调用，采用 ROA 签名风格。主要涉及两个核心接口：`PodcastTaskSubmit`（提交任务）和 `PodcastTaskResultQuery`（查询结果）。

### 1. 提交播客生成任务 (PodcastTaskSubmit)

*   **请求路径**：`POST /podcast/task/submit`
*   **关键参数**：
    *   `workspaceId` (必填): 百炼业务空间 ID。
    *   `text` / `fileUrls`: 二选一，传入待转换的文案字符串或文件的可访问链接。
    *   `topic`: 可选，指定播客生成的重点主题。
    *   `counts`: 可选，对话人数，枚举值为 `1` (单人) 或 `2` (双人)，默认为双人。
    *   `voices`: 可选，数组类型，指定主持人音色。例如 `["news_female", "Dylan"]`。
    *   `sourceLang`: 可选，输出语种，支持 `zh` (默认) 或 `en`。

更多参数细节及示例请参见 [PodcastTaskSubmit - 播客任务提交](../../raw/_short/api-aipodcast-2025-02-28-podcasttasksubmit-ff3fccf040dd47a8.md)。

### 2. 查询任务结果 (PodcastTaskResultQuery)

*   **请求路径**：`POST /podcast/task`
*   **关键参数**：
    *   `workspaceId` (必填): 百炼业务空间 ID。
    *   `taskId` (必填): 提交任务时返回的唯一标识。
*   **返回数据**：
    *   `taskStatus`: 任务状态，包括 `PENDING`, `RUNNING`, `SUCCEEDED`, `FAILED` 等。
    *   `resultUrl`: 包含 `audio` (MP3 链接) 和 `script` (文字稿链接) 的对象。**注意**：这些 URL 有效期仅为一小时，需在获取后立即下载或处理。
    *   `extraResult`: 包含分段音频的时间坐标、分段下载链接及对应文字稿，便于前端实现进度条或字幕同步。

具体响应结构解析请参考 [PodcastTaskResultQuery - 播客任务结果查询](../../raw/_short/api-aipodcast-2025-02-28-podcasttaskresultquery-06be27df643be515.md)。

## 限制与注意事项

*   **限流策略**：每个开通账号的调用限制为 **5 QPM**（每分钟不超过 5 次请求）。
*   **计费模式**：按成功生成音频的次数后付费。开通服务赠送 100 次免费额度，超出部分每次收费 0.6 元。页面操作与 API 调用共享此额度。
*   **资源时效性**：API 返回的音频文件和文字稿链接均为临时 OSS 地址，有效期严格限制为 **1 小时**。开发者必须在收到成功回调或轮询到 `SUCCEEDED` 状态后，立即将文件转存至自己的存储系统中。
*   **安全建议**：建议使用 RAM 用户而非主账号 AccessKey 进行 API 调用，并遵循最小权限原则配置策略。RAM 授权代码为 `aipodcast`，目前不支持资源级授权，需在策略中指定 `"Resource": "*"`。

## 来源文档

- [官方应用-通义音频播客生成](../../raw/application-user-guide/agent-development/application-gallery/official-application-aipodcast.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-aipodcast)
- [通义音频播客生成产品介绍](../../raw/_short/brief-introduction-of-ai-podcast-48bbd614d1b43afa.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-ai-podcast)
- [API参考](../../raw/_short/api-reference-aipodcast-7931926f0c70e316.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-aipodcast)
- [API概览](../../raw/_short/api-aipodcast-2025-02-28-overview-ffc9a319f87196d1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-overview)
- [服务接入点](../../raw/_short/api-aipodcast-2025-02-28-endpoint-13781b4accf32576.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-endpoint)
- [API目录](../../raw/_short/api-aipodcast-2025-02-28-dir-49b6e411fcaf9f76.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-dir)
- [授权信息](../../raw/_short/api-aipodcast-2025-02-28-ram-05641249da0317ee.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-ram)
- [PodcastTaskResultQuery - 播客任务结果查询](../../raw/_short/api-aipodcast-2025-02-28-podcasttaskresultquery-06be27df643be515.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-podcasttaskresultquery)
- [PodcastTaskSubmit - 播客任务提交](../../raw/_short/api-aipodcast-2025-02-28-podcasttasksubmit-ff3fccf040dd47a8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-podcasttasksubmit)


