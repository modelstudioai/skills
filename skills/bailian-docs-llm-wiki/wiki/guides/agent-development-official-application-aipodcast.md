# agent development official application aipodcast

通义音频播客生成（AIPodcast）是百炼平台官方应用之一，以通义千问大模型为基座，将文档或文案转换为 AI 主持人对谈形式的播客音频。开发者通过异步任务 API（提交 + 轮询查询）获取完整音频、文字稿及分段音频，适用于媒体创作、企业培训、教育教学等长文本转音频场景。本文汇总其功能、API 参数、调用方式与限制。

## 功能概览

根据[通义音频播客生成产品介绍](../../raw/_short/brief-introduction-of-ai-podcast-48bbd614d1b43afa.md)，核心能力包括：

| 功能 | 说明 |
| --- | --- |
| 文档输入 | 支持 word、pdf、txt 等文档资料，生成音频解读概述 |
| 声音复刻 | 可复刻输入的样例声音作为生成音频的音色 |
| 话题延伸 | 在原始内容基础上适当延展话题 |
| 主题指定 | 通过 `topic` 指定播客重点内容 |
| 语种 | 中文 / 英文（默认中文） |
| 对话人数 | 单人或双人对谈 |

> **注意**：产品介绍中提到的"声音复刻"能力，在当前 [PodcastTaskSubmit - 播客任务提交](../../raw/_short/api-aipodcast-2025-02-28-podcasttasksubmit-ff3fccf040dd47a8.md) 的请求参数中没有对应的样例音频入参，仅有预置音色枚举 `voices`。如需声音复刻，请以控制台页面能力或最新 API 文档为准。

## API 接入

### 基本信息

- 产品版本：`AIPodcast/2025-02-28`，OpenAPI 采用 ROA 签名风格，详见 [API概览](../../raw/_short/api-aipodcast-2025-02-28-overview-ffc9a319f87196d1.md)。
- 官方提供多语言 SDK；自签名对接复杂度高（约 5 个工作日），建议优先使用 SDK 或通过服务钉钉群（147535001692）获取指导。
- 调用前需准备 AccessKey。建议使用仅具备 API 访问权限的 RAM 用户，遵循最小权限原则。

### 服务接入点

目前仅提供华北2（北京）地域（见[服务接入点](../../raw/_short/api-aipodcast-2025-02-28-endpoint-13781b4accf32576.md)）：

| 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- |
| cn-beijing | aipodcast.cn-beijing.aliyuncs.com | aipodcast-vpc.cn-beijing.aliyuncs.com |

### RAM 授权

RamCode 为 `aipodcast`，授权粒度为操作级，不支持资源级授权（`Resource` 必须为 `"*"`），无产品级条件关键字。可用 Action：

- `aipodcast:PodcastTaskSubmit`
- `aipodcast:PodcastTaskResultQuery`

详见[授权信息](../../raw/_short/api-aipodcast-2025-02-28-ram-05641249da0317ee.md)。

## 关键接口与参数

### PodcastTaskSubmit — 任务提交

```text
POST /podcast/task/submit HTTP/1.1
```

请求参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| workspaceId | string | 是 | 百炼业务空间 id，如 `llm-ep8ba0dr6seiddxx` |
| fileUrls | array\<string\> | 否 | 用于生成播客的文件可访问链接（如 OSS 签名 URL） |
| text | string | 否 | 直接传入文案 |
| topic | string | 否 | 播客主题，如"甲流来袭，我们该如何应对？" |
| counts | integer | 否 | 对话人数：`1` 单人、`2` 双人 |
| voices | array\<string\> | 否 | 音色列表，数组首位对应第一个对话人 |
| sourceLang | string | 否 | 结果语种（播客稿 + 音频），`zh` / `en`，默认 `zh` |

`voices` 可选枚举值：

- 男声：`Dylan`（北京话）、`Ethan`、`news_male`、`en_male`
- 女声：`Cherry`、`Chelsie`、`Serena`、`news_female`、`en_female`、`Jada`（吴语）、`Sunny`（四川话）

返回 `data.taskId`（任务唯一标识）和 `data.taskStatus`。

### PodcastTaskResultQuery — 结果查询

```text
POST /podcast/task HTTP/1.1
```

请求参数：`workspaceId`（必填）、`taskId`（必填）。

任务状态枚举：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCEEDED`（成功）、`INVALID`（失效）、`FAILED`（失败）、`UNKNOWN`（未知）。

成功后返回（详见 [PodcastTaskResultQuery - 播客任务结果查询](../../raw/_short/api-aipodcast-2025-02-28-podcasttaskresultquery-06be27df643be515.md)）：

- `script`：播客文字稿（未交互增强），JSON 数组，每项含 `speaker`（`speaker-1` / `speaker-2`）与 `text`。
- `resultUrl`：包含 `audio`（完整音频 mp3）与 `script`（文字稿 txt）的下载链接，**有效期 1 小时**。
- `extraResult`：分段详情：
  - `segment`：分段时长坐标列表（毫秒）
  - `segmentDetails[]`：`index`、`time`、`audioSegmentUrl`（分段音频链接，有效期 1 小时）、`script.speaker`、`script.text`

## 典型调用流程

1. 准备文件的可访问 URL（或直接使用 `text` 文案），调用 `PodcastTaskSubmit` 提交任务，记录返回的 `taskId`。
2. 轮询 `PodcastTaskResultQuery`，直到 `taskStatus` 为 `SUCCEEDED`（或 `FAILED` / `INVALID` 终止）。
3. 在链接有效期内（1 小时）下载 `resultUrl.audio` 及分段音频并转存至自有存储；如需展示逐句字幕，使用 `extraResult.segmentDetails` 的时间坐标。

两个接口均可在 OpenAPI Explorer 中在线调试并自动生成 SDK 示例代码。

## 计费与限流

- 按调用次数后付费，仅开通不产生费用；按**成功生成音频的次数 × 单价**计费。
- 开通赠送 100 次免费额度，超出后每次成功生成 0.6 元。
- 页面使用次数与 API 调用次数**共享额度**。
- 每个开通账号限流 **5 QPM**（每分钟不超过 5 次请求）。

## 限制与注意事项

- 结果下载链接（完整音频、文字稿、分段音频）有效期均为 1 小时，务必及时转存。
- 语种仅支持中文和英文；地域仅支持 cn-beijing。
- 轮询查询也计入请求频率，设计轮询间隔时需注意 5 QPM 的整体限流。
- RAM 策略只能授权到操作级，无法按任务/资源隔离权限。
- 错误码参见错误中心（AIPodcast/2025-02-28）。

> **注意**：`PodcastTaskSubmit` 文档中的正常返回示例里 `taskStatus` 直接为 `SUCCEEDED`，这与异步任务的语义不符——提交接口通常返回 `PENDING` 或 `RUNNING`，实际状态应以 `PodcastTaskResultQuery` 的查询结果为准，不要依赖提交响应中的状态判断任务完成。

## 来源文档

- [官方应用-通义音频播客生成](../../raw/application-user-guide/agent-development/application-gallery/official-application-aipodcast.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-aipodcast)
- [通义音频播客生成产品介绍](../../raw/_short/brief-introduction-of-ai-podcast-48bbd614d1b43afa.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-ai-podcast)
- [API概览](../../raw/_short/api-aipodcast-2025-02-28-overview-ffc9a319f87196d1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-overview)
- [API参考](../../raw/_short/api-reference-aipodcast-7931926f0c70e316.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-aipodcast)
- [授权信息](../../raw/_short/api-aipodcast-2025-02-28-ram-05641249da0317ee.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-ram)
- [API目录](../../raw/_short/api-aipodcast-2025-02-28-dir-49b6e411fcaf9f76.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-dir)
- [PodcastTaskResultQuery - 播客任务结果查询](../../raw/_short/api-aipodcast-2025-02-28-podcasttaskresultquery-06be27df643be515.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-podcasttaskresultquery)
- [PodcastTaskSubmit - 播客任务提交](../../raw/_short/api-aipodcast-2025-02-28-podcasttasksubmit-ff3fccf040dd47a8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-podcasttasksubmit)
- [服务接入点](../../raw/_short/api-aipodcast-2025-02-28-endpoint-13781b4accf32576.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-endpoint)


