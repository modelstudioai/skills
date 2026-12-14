# agent development official application aipodcast

通义音频播客生成是基于通义千问大模型的 AI 内容创作应用，能够将文档或文本自动转化为由两位 AI 主持人对话形式的播客音频。该服务支持声音复刻、话题延伸及多语种生成，适用于媒体创作、企业培训等场景，开发者可通过 API 提交任务并查询结果。

## 核心功能与支持模型

该应用以通义千问大模型为基座，主要提供以下能力：
*   **文档转音频**：支持 Word、PDF、TXT 等格式文档上传，自动生成解读概述。
*   **智能对话生成**：不仅复述原文，还会进行适当的话题延展，使对话更具深度。
*   **音色定制**：支持指定多种预设音色（如北京话男声、新闻女声等），也支持声音复刻。
*   **多语种支持**：目前仅支持中文和英文的音频内容生成。

详细的功能列表与应用场景可参考 [通义音频播客生成产品介绍](../../raw/_short/brief-introduction-of-ai-podcast-48bbd614d1b43afa.md)。

## API 使用方式与关键参数

API 采用 ROA 签名风格，版本号为 `2025-02-28`。使用前需准备阿里云 AccessKey，建议通过 RAM 用户配置最小权限策略。主要包含两个接口：

### 1. 提交播客任务 (PodcastTaskSubmit)
*   **请求路径**：`POST /podcast/task/submit`
*   **关键参数**：
    *   `workspaceId` (必填)：百炼业务空间 ID。
    *   `fileUrls` / `text`：输入源，支持文件链接或直接传入文案字符串。
    *   `topic`：指定播客主题。
    *   `counts`：对话人数，枚举值为 `1` (单人) 或 `2` (双人)。
    *   `voices`：指定人声音色数组，起始元素对应第一个对话人。可选值包括 `Dylan`, `Cherry`, `Ethan`, `news_female` 等。
    *   `sourceLang`：语种选择，默认 `zh`，支持 `en`。

### 2. 查询任务结果 (PodcastTaskResultQuery)
*   **请求路径**：`POST /podcast/task`
*   **关键参数**：
    *   `workspaceId` (必填)：业务空间 ID。
    *   `taskId` (必填)：提交任务时返回的唯一标识。
*   **返回数据**：包含 `taskStatus` (PENDING/RUNNING/SUCCEEDED/FAILED 等)、`script` (文字稿 JSON) 以及 `resultUrl` (音频和脚本下载链接)。

> **注意**：`resultUrl` 中的音频和脚本链接有效期为一小时，请在获取后及时下载或处理。

具体的接口定义、请求示例及错误码详情，请参阅 [API概览](../../raw/_short/api-aipodcast-2025-02-28-overview-ffc9a319f87196d1.md) 及 [PodcastTaskSubmit - 播客任务提交](../../raw/_short/api-aipodcast-2025-02-28-podcasttasksubmit-ff3fccf040dd47a8.md)。

## 限制与注意事项

*   **调用限流**：每个开通账号的限流为 **5 QPM**（每分钟不超过 5 次请求）。
*   **计费模式**：按成功生成音频的次数后付费。开通服务赠送 100 次免费额度，超出部分每次收费 0.6 元。页面使用次数与 API 调用次数共享额度。
*   **安全接入**：阿里云账号 AccessKey 泄露风险极高，强烈建议使用 RAM 用户并遵循最小权限原则。若需自签名对接，因技术复杂度高，建议联系技术支持团队。
*   **地域接入点**：目前主要支持华北 2（北京）地域，公网接入地址为 `aipodcast.cn-beijing.aliyuncs.com`。

关于 RAM 授权的具体 Action 和资源定义，请参考 [授权信息](../../raw/_short/api-aipodcast-2025-02-28-ram-05641249da0317ee.md)。

## 来源文档

- [通义音频播客生成产品介绍](../../raw/_short/brief-introduction-of-ai-podcast-48bbd614d1b43afa.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-ai-podcast)
- [API参考](../../raw/_short/api-reference-aipodcast-7931926f0c70e316.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-aipodcast)
- [API概览](../../raw/_short/api-aipodcast-2025-02-28-overview-ffc9a319f87196d1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-overview)
- [授权信息](../../raw/_short/api-aipodcast-2025-02-28-ram-05641249da0317ee.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-ram)
- [API目录](../../raw/_short/api-aipodcast-2025-02-28-dir-49b6e411fcaf9f76.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-dir)
- [PodcastTaskResultQuery - 播客任务结果查询](../../raw/_short/api-aipodcast-2025-02-28-podcasttaskresultquery-06be27df643be515.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-podcasttaskresultquery)
- [PodcastTaskSubmit - 播客任务提交](../../raw/_short/api-aipodcast-2025-02-28-podcasttasksubmit-ff3fccf040dd47a8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-podcasttasksubmit)
- [官方应用-通义音频播客生成](../../raw/application-user-guide/agent-development/application-gallery/official-application-aipodcast.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-aipodcast)
- [服务接入点](../../raw/_short/api-aipodcast-2025-02-28-endpoint-13781b4accf32576.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-endpoint)


