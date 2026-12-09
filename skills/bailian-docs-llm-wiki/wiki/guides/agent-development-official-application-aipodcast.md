# agent development official application aipodcast

通义音频播客生成（AIPodcast）是百炼平台官方应用之一，以通义千问大模型为基座，将文档或文案转换为两位 AI 主持人对谈形式的播客音频。开发者通过异步任务 API（提交 + 轮询查询）接入，支持指定主题、音色、对话人数与中英文输出。本文汇总其功能范围、API 参数、调用流程与计费限制，便于快速集成。

## 功能概览

根据 [通义音频播客生成产品介绍](../../raw/_short/brief-introduction-of-ai-podcast-48bbd614d1b43afa.md)，核心能力如下：

| 功能 | 说明 |
| --- | --- |
| 文档输入 | 支持 word、pdf、txt 等文档资料，生成音频解读概述 |
| 声音复刻 | 可复刻输入的样例声音作为生成音频的音色 |
| 话题延伸 | 在原始内容基础上做适度延展，使对话更自然 |
| 主题指定 | 通过 `topic` 指定播客重点内容 |
| 语种 | 中文（`zh`）、英文（`en`），默认中文 |
| 对话人数 | 单人或双人对谈 |

> **注意**：产品介绍中提到的「声音复刻」能力，在 [PodcastTaskSubmit - 播客任务提交](../../raw/_short/api-aipodcast-2025-02-28-podcasttasksubmit-ff3fccf040dd47a8.md) 的请求参数中没有对应字段，`voices` 仅支持预置音色枚举。如需自定义音色复刻，请通过服务钉钉群（147535001692）确认当前开放方式。

## API 基本信息

- 产品版本：`AIPodcast/2025-02-28`
- 签名风格：**ROA**（非 RPC），建议直接使用官方多语言 SDK；自签名复杂度高（约 5 个工作日工作量），不推荐自行实现。详见 [API概览](../../raw/_short/api-aipodcast-2025-02-28-overview-ffc9a319f87196d1.md)。
- 鉴权：阿里云 AccessKey，建议使用 RAM 用户并按最小权限原则授权。

### 服务接入点

目前仅提供华北 2（北京）地域，参见 [服务接入点](../../raw/_short/api-aipodcast-2025-02-28-endpoint-13781b4accf32576.md)：

| 地域 ID | 公网地址 | VPC 地址 |
| --- | --- | --- |
| cn-beijing | `aipodcast.cn-beijing.aliyuncs.com` | `aipodcast-vpc.cn-beijing.aliyuncs.com` |

### 接口列表

| API | 方法与路径 | 用途 |
| --- | --- | --- |
| PodcastTaskSubmit | `POST /podcast/task/submit` | 提交播客生成任务，返回 `taskId` |
| PodcastTaskResultQuery | `POST /podcast/task` | 按 `taskId` 查询任务状态与结果 |

两个接口均可在 OpenAPI Explorer 中在线调试并自动生成 SDK 示例代码。

## 关键参数

### PodcastTaskSubmit 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 百炼业务空间 ID，如 `llm-ep8ba0dr6seiddxx` |
| `fileUrls` | array\<string\> | 否 | 待解析文件的可访问 URL 列表（如带签名的 OSS 链接） |
| `text` | string | 否 | 直接提供文案内容 |
| `topic` | string | 否 | 播客主题，作为内容重点 |
| `counts` | integer | 否 | 对话人数：`1` 单人、`2` 双人 |
| `voices` | array\<string\> | 否 | 音色列表，数组首位对应第一个说话人 |
| `sourceLang` | string | 否 | 输出语种（含文字稿与音频），`zh` / `en`，默认 `zh` |

预置音色枚举：

- 男声：`Ethan`、`news_male`、`en_male`、`Dylan`（北京话）
- 女声：`Cherry`、`Chelsie`、`Serena`、`news_female`、`en_female`、`Jada`（吴语）、`Sunny`（四川话）

返回体核心字段为 `data.taskId` 与 `data.taskStatus`。

### PodcastTaskResultQuery 请求与返回

请求参数：`workspaceId`（必填）、`taskId`（必填）。

返回 `data` 中的关键字段：

| 字段 | 说明 |
| --- | --- |
| `taskStatus` | `PENDING` 待执行 / `RUNNING` 执行中 / `SUCCEEDED` 成功 / `FAILED` 失败 / `INVALID` 失效 / `UNKNOWN` 未知 |
| `script` | 播客文字稿（未交互增强），JSON 数组，元素含 `speaker`（`speaker-1`/`speaker-2`）与 `text` |
| `resultUrl` | 完整结果的下载链接对象，含 `audio`（mp3）与 `script`（txt） |
| `extraResult.segment` | `list[float]` 分段音频时长坐标（毫秒） |
| `extraResult.segmentDetails[]` | 每段含 `index`、`time`、`audioSegmentUrl`、`script.speaker`、`script.text` |

完整字段与示例见 [PodcastTaskResultQuery - 播客任务结果查询](../../raw/_short/api-aipodcast-2025-02-28-podcasttaskresultquery-06be27df643be515.md)。

## 使用方式

典型调用流程为「提交 → 轮询 → 下载」：

1. **准备凭证**：创建 RAM 用户并获取 AccessKey，授予 `aipodcast:PodcastTaskSubmit` 与 `aipodcast:PodcastTaskResultQuery` 权限。
2. **提交任务**：调用 `POST /podcast/task/submit`，传入 `workspaceId` 及 `fileUrls` 或 `text`，可选设置 `topic`、`counts`、`voices`、`sourceLang`，记录返回的 `taskId`。
3. **轮询状态**：调用 `POST /podcast/task` 查询，直到 `taskStatus` 变为 `SUCCEEDED`（或 `FAILED`/`INVALID`）。注意受 5 QPM 限流约束，轮询间隔建议不小于 12 秒。
4. **拉取结果**：从 `resultUrl.audio` 下载完整音频，或用 `extraResult.segmentDetails` 做逐段播放/字幕对齐。

RAM 授权要点（详见 [授权信息](../../raw/_short/api-aipodcast-2025-02-28-ram-05641249da0317ee.md)）：

- RamCode 为 `aipodcast`，授权粒度为**操作级**。
- 不支持资源级 ARN，策略中必须写 `"Resource": "*"`。
- 无产品级条件关键字，仅可使用通用条件关键字。

最小权限策略示例：

```json
{
  "Version": "1",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "aipodcast:PodcastTaskSubmit",
        "aipodcast:PodcastTaskResultQuery"
      ],
      "Resource": "*"
    }
  ]
}
```

## 限制与注意事项

- **限流**：每个开通账号 5 QPM（每分钟不超过 5 次请求）。提交与查询共用配额，需控制轮询频率。
- **计费**：按成功生成音频的次数后付费，单价 0.6 元/次；开通赠送 100 次免费额度。**控制台页面使用次数与 API 调用次数共享额度**，压测时请注意消耗。
- **结果链接有效期 1 小时**：`resultUrl` 与 `extraResult.segmentDetails[].audioSegmentUrl` 均为带签名的临时链接，必须在有效期内转存到自有存储，不要直接持久化到数据库或前端长期引用。
- **输入文件可访问性**：`fileUrls` 需为服务端可直接下载的链接（如 OSS 签名 URL），并确保签名有效期覆盖任务排队与执行时间。
- **地域单一**：仅 `cn-beijing` 提供接入点，跨地域调用需评估网络延迟；VPC 内网调用请使用 `aipodcast-vpc.cn-beijing.aliyuncs.com`。
- **错误码**：统一查阅 AIPodcast 2025-02-28 错误中心；响应体中 `success`、`code`、`httpStatusCode` 三者需一并判断，不能仅依赖 HTTP 状态码。

> **注意**：[PodcastTaskSubmit - 播客任务提交](../../raw/_short/api-aipodcast-2025-02-28-podcasttasksubmit-ff3fccf040dd47a8.md) 的返回示例中 `taskStatus` 直接为 `SUCCEEDED`，但该接口本质是异步任务提交，实际调用通常返回 `PENDING` 或 `RUNNING`。请勿以提交响应的状态判定生成完成，必须以 PodcastTaskResultQuery 的结果为准。

> **注意**：产品介绍描述为「两位 AI 主持人对谈」，而 API 的 `counts` 参数支持 `1`（单人）。以 API 参数为准，单人模式可用于独白式播报场景。

## 来源文档

- [官方应用-通义音频播客生成](../../raw/application-user-guide/agent-development/application-gallery/official-application-aipodcast.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-aipodcast)
- [通义音频播客生成产品介绍](../../raw/_short/brief-introduction-of-ai-podcast-48bbd614d1b43afa.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-ai-podcast)
- [API参考](../../raw/_short/api-reference-aipodcast-7931926f0c70e316.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-aipodcast)
- [API概览](../../raw/_short/api-aipodcast-2025-02-28-overview-ffc9a319f87196d1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-overview)
- [授权信息](../../raw/_short/api-aipodcast-2025-02-28-ram-05641249da0317ee.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-ram)
- [PodcastTaskResultQuery - 播客任务结果查询](../../raw/_short/api-aipodcast-2025-02-28-podcasttaskresultquery-06be27df643be515.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-podcasttaskresultquery)
- [服务接入点](../../raw/_short/api-aipodcast-2025-02-28-endpoint-13781b4accf32576.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-endpoint)
- [API目录](../../raw/_short/api-aipodcast-2025-02-28-dir-49b6e411fcaf9f76.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-dir)
- [PodcastTaskSubmit - 播客任务提交](../../raw/_short/api-aipodcast-2025-02-28-podcasttasksubmit-ff3fccf040dd47a8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-podcasttasksubmit)


