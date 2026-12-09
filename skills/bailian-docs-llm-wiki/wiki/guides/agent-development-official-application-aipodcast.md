# agent development official application aipodcast

通义音频播客生成（AIPodcast）是百炼平台官方应用之一，基于通义千问大模型将文档或文案转换为 AI 主持人对谈形式的播客音频。开发者通过异步任务 API（提交 + 轮询查询）完成集成，支持中英文、单/双人对话及多种预置音色。本文汇总产品能力、API 参数与调用限制，供接入参考。

## 功能概览

根据[通义音频播客生成产品介绍](../../raw/_short/brief-introduction-of-ai-podcast-48bbd614d1b43afa.md)，核心能力包括：

| 功能 | 说明 |
| --- | --- |
| 文档解读 | 上传 word、pdf、txt 等文档，生成音频解读概述 |
| 声音复刻 | 复刻输入的样例声音作为生成音频的音色 |
| 话题延伸 | 在原始内容基础上适当延展话题 |
| 主题指定 | 通过 `topic` 参数指定播客重点内容 |
| 语种支持 | 中文（`zh`）或英文，默认中文 |

> **注意**：产品介绍中提到的"声音复刻"能力，在当前 [PodcastTaskSubmit - 播客任务提交](../../raw/_short/api-aipodcast-2025-02-28-podcasttasksubmit-ff3fccf040dd47a8.md) 的请求参数中未体现对应字段（`voices` 仅支持预置音色枚举）。如需声音复刻，请确认是否有独立接口或联系技术支持。

## API 接入

### 基本信息

- **产品版本**：`AIPodcast/2025-02-28`，采用 ROA 签名风格，详见 [API概览](../../raw/_short/api-aipodcast-2025-02-28-overview-ffc9a319f87196d1.md)。
- **SDK**：官方提供多语言预置 SDK，建议优先使用；自签名对接复杂度高（约 5 个工作日），可加入钉钉群 147535001692 获取指导。
- **鉴权**：使用 AccessKey，建议创建仅具备 API 访问权限的 RAM 用户并按最小权限原则配置策略。RAM 代码为 `aipodcast`，授权粒度为操作级，`Resource` 只能填 `"*"`（不支持资源 ARN）。

### 服务接入点

目前仅部署于华北2（北京）：

| 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- |
| cn-beijing | aipodcast.cn-beijing.aliyuncs.com | aipodcast-vpc.cn-beijing.aliyuncs.com |

### 调用流程

1. 调用 `PodcastTaskSubmit`（`POST /podcast/task/submit`）提交任务，获得 `taskId`。
2. 轮询 `PodcastTaskResultQuery`（`POST /podcast/task`），传入 `workspaceId` 和 `taskId`，直到 `taskStatus` 为终态。

任务状态枚举：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCEEDED`（成功）、`INVALID`（失效）、`FAILED`（失败）、`UNKNOWN`（未知）。

## 关键参数

### PodcastTaskSubmit 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| workspaceId | string | 是 | 百炼业务空间 ID，如 `llm-ep8ba0dr6seiddxx` |
| fileUrls | array\<string\> | 否 | 文档的可访问 URL 列表（如带签名的 OSS 链接） |
| text | string | 否 | 直接传入文案内容 |
| topic | string | 否 | 播客主题，如"甲流来袭，我们该如何应对？" |
| counts | integer | 否 | 对话人数：1（单人）或 2（双人） |
| voices | array\<string\> | 否 | 音色列表，数组首位对应第一个对话人 |
| sourceLang | string | 否 | 结果语种（播客稿 + 音频），`zh` / 英文，默认中文 |

预置音色枚举：

- 男声：`Dylan`（北京话）、`Ethan`、`news_male`、`en_male`
- 女声：`Cherry`、`Chelsie`、`Serena`、`news_female`、`en_female`、`Jada`（吴语）、`Sunny`（四川话）

### PodcastTaskResultQuery 返回数据

任务成功后，`data` 中包含：

- **script**：播客文字稿（JSON 字符串，含 `speaker` / `text` 逐句结构，未交互增强）。
- **resultUrl**：包含 `audio`（完整音频 mp3）和 `script`（文字稿 txt）的下载链接，**有效期一小时**。
- **extraResult**：分段详情：
  - `segment`：各分段音频时长坐标（毫秒）
  - `segmentDetails[]`：每段的 `index`、`time`、`audioSegmentUrl`（分段音频下载链接，同样一小时有效）、`script.speaker`、`script.text`

> **注意**：所有结果 URL（完整音频、文字稿、分段音频）均为限时签名链接，请在获取后一小时内下载或转存，不要将链接持久化到业务系统。

## 计费与限流

- 按成功生成音频的次数后付费，仅开通不产生费用。
- 开通赠送 **100 次免费额度**，超出后每次成功生成 **0.6 元**。
- 页面使用次数与 API 调用次数**共享额度**。
- 每个账号限流 **5 QPM**（每分钟不超过 5 次请求），批量场景需自行做请求节流与重试。

## 注意事项

- 输入文件需提供公网可访问的 URL（示例为带签名的 OSS 链接），注意源文件链接自身的有效期。
- `fileUrls`、`text`、`topic` 均为可选参数，但实际使用中至少应提供内容来源（文件或文案），否则无法生成有意义的播客。
- 两个 API 的 RAM Action 分别为 `aipodcast:PodcastTaskSubmit` 和 `aipodcast:PodcastTaskResultQuery`，均无条件关键字与关联操作，可直接写入自定义权限策略。
- 调试可使用 OpenAPI Explorer 在线运行并自动生成 SDK 示例代码；错误码参见阿里云错误中心（AIPodcast/2025-02-28）。

## 来源文档

- [通义音频播客生成产品介绍](../../raw/_short/brief-introduction-of-ai-podcast-48bbd614d1b43afa.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-ai-podcast)
- [官方应用-通义音频播客生成](../../raw/application-user-guide/agent-development/application-gallery/official-application-aipodcast.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-aipodcast)
- [API概览](../../raw/_short/api-aipodcast-2025-02-28-overview-ffc9a319f87196d1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-overview)
- [API参考](../../raw/_short/api-reference-aipodcast-7931926f0c70e316.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-aipodcast)
- [服务接入点](../../raw/_short/api-aipodcast-2025-02-28-endpoint-13781b4accf32576.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-endpoint)
- [授权信息](../../raw/_short/api-aipodcast-2025-02-28-ram-05641249da0317ee.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-ram)
- [PodcastTaskSubmit - 播客任务提交](../../raw/_short/api-aipodcast-2025-02-28-podcasttasksubmit-ff3fccf040dd47a8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-podcasttasksubmit)
- [API目录](../../raw/_short/api-aipodcast-2025-02-28-dir-49b6e411fcaf9f76.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-dir)
- [PodcastTaskResultQuery - 播客任务结果查询](../../raw/_short/api-aipodcast-2025-02-28-podcasttaskresultquery-06be27df643be515.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-podcasttaskresultquery)


