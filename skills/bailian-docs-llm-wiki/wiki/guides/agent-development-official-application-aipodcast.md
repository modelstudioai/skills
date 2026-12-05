# agent development official application aipodcast

通义音频播客生成（AIPodcast）是百炼平台官方应用之一，基于通义千问大模型将文档或文案转换为 AI 主持人对谈形式的播客音频。开发者通过异步任务 API（提交 + 轮询查询）集成该能力，支持中英文输出、多种预置音色及单人/双人对话模式。本文汇总产品能力、API 参数与调用限制，供接入参考。

## 功能概览

根据[通义音频播客生成产品介绍](../../raw/_short/brief-introduction-of-ai-podcast-48bbd614d1b43afa.md)，核心功能包括：

| 功能 | 说明 |
| --- | --- |
| 文档输入 | 支持 word、pdf、txt 等文档资料，生成音频解读概述 |
| 声音复刻 | 可复刻输入的样例声音作为生成音频的音色 |
| 话题延伸 | 在文档原始内容基础上进行适当话题延展 |
| 主题指定 | 通过 `topic` 参数指定播客重点内容 |
| 语种支持 | 中文（zh）或英文，默认中文 |

> **注意**：产品介绍中提到的"声音复刻"功能，在当前 [PodcastTaskSubmit - 播客任务提交](../../raw/_short/api-aipodcast-2025-02-28-podcasttasksubmit-ff3fccf040dd47a8.md) 的请求参数中未提供样例声音上传字段，仅有预置音色枚举。如需声音复刻能力，请通过服务钉钉群（147535001692）确认接入方式。

## API 接入

### 基本信息

- **产品版本**：`AIPodcast/2025-02-28`，采用 ROA 签名风格，详见 [API概览](../../raw/_short/api-aipodcast-2025-02-28-overview-ffc9a319f87196d1.md)。
- **SDK**：官方提供多语言预置 SDK，建议直接使用；自签名对接复杂度高（约 5 个工作日），建议先咨询技术支持。
- **鉴权**：需准备 AccessKey。建议使用仅具备 API 访问权限的 RAM 用户，遵循最小权限原则。

### 服务接入点

当前仅支持华北2（北京）地域（`cn-beijing`）：

| 网络 | 接入地址 |
| --- | --- |
| 公网 | `aipodcast.cn-beijing.aliyuncs.com` |
| VPC | `aipodcast-vpc.cn-beijing.aliyuncs.com` |

### RAM 授权

RamCode 为 `aipodcast`，授权粒度为操作级，不支持资源级授权（`Resource` 必须为 `"*"`）。可用 Action：

- `aipodcast:PodcastTaskSubmit`
- `aipodcast:PodcastTaskResultQuery`

## 调用流程

典型流程为两步异步调用：

1. 调用 `PodcastTaskSubmit`（`POST /podcast/task/submit`）提交任务，获取 `taskId`。
2. 使用 `taskId` 轮询 `PodcastTaskResultQuery`（`POST /podcast/task`），直到 `taskStatus` 为终态。

任务状态枚举：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCEEDED`（成功）、`INVALID`（失效）、`FAILED`（失败）、`UNKNOWN`（未知）。

### PodcastTaskSubmit 关键参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 百炼业务空间 ID，如 `llm-ep8ba0dr6seiddxx` |
| `fileUrls` | array\<string\> | 否 | 输入文档的可访问 URL 列表（如 OSS 签名链接） |
| `text` | string | 否 | 直接传入文案内容 |
| `topic` | string | 否 | 播客主题，作为内容重点 |
| `counts` | integer | 否 | 对话人数：`1` 单人、`2` 双人 |
| `voices` | array\<string\> | 否 | 音色列表，数组首位对应第一个对话人 |
| `sourceLang` | string | 否 | 输出语种，`zh`（默认）或英文 |

预置音色枚举：

- 男声：`Dylan`（北京话）、`Ethan`、`news_male`、`en_male`
- 女声：`Cherry`、`Chelsie`、`Serena`、`news_female`、`en_female`、`Jada`（吴语）、`Sunny`（四川话）

返回 `data.taskId` 与 `data.taskStatus`。

> **注意**：提交接口的正常返回示例中 `taskStatus` 直接为 `SUCCEEDED`，但实际生成为异步过程，提交后通常应处于 `PENDING`/`RUNNING`，请以查询接口返回的状态为准，不要依赖提交响应中的状态判断任务完成。

### PodcastTaskResultQuery 关键参数与返回

请求参数（均必填）：`workspaceId`、`taskId`。详细定义见 [PodcastTaskResultQuery - 播客任务结果查询](../../raw/_short/api-aipodcast-2025-02-28-podcasttaskresultquery-06be27df643be515.md)。

成功后 `data` 包含：

- `script`：播客文字稿（JSON 字符串，含 `speaker` / `text` 逐句结构，未交互增强）。
- `resultUrl`：完整音频（`audio`，mp3）与文字稿（`script`，txt）的下载链接。
- `extraResult`：分段详情：
  - `segment`：各分段时长坐标（毫秒，`list[float]`）
  - `segmentDetails[].index` / `time` / `audioSegmentUrl` / `script.speaker` / `script.text`

**所有下载链接（含分段音频）有效期均为 1 小时**，请在获取结果后及时下载转存。

## 计费与限制

- **限流**：每个开通账号 5 QPM（每分钟不超过 5 次请求）。
- **计费**：按成功生成音频的次数后付费，仅开通不产生费用。
- **免费额度**：开通赠送 100 次；超出后每次成功生成 0.6 元。
- **额度共享**：控制台页面使用次数与 API 调用次数共享同一额度。
- 账户可用额度不足时会收到短信/邮件提醒，注意监控余额避免调用失败。

## 注意事项

- 输入文件需以可公网访问的 URL 形式传入（如带签名的 OSS 链接），注意源链接自身的有效期。
- 轮询查询也计入 QPM 限流，建议采用退避策略控制查询频率，为提交请求预留配额。
- 错误码参见阿里云错误中心（AIPodcast/2025-02-28）；可在 OpenAPI Explorer 中在线调试两个接口并自动生成 SDK 示例代码。

## 来源文档

- [官方应用-通义音频播客生成](../../raw/application-user-guide/agent-development/application-gallery/official-application-aipodcast.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-aipodcast)
- [通义音频播客生成产品介绍](../../raw/_short/brief-introduction-of-ai-podcast-48bbd614d1b43afa.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-ai-podcast)
- [服务接入点](../../raw/_short/api-aipodcast-2025-02-28-endpoint-13781b4accf32576.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-endpoint)
- [API概览](../../raw/_short/api-aipodcast-2025-02-28-overview-ffc9a319f87196d1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-overview)
- [API参考](../../raw/_short/api-reference-aipodcast-7931926f0c70e316.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-aipodcast)
- [授权信息](../../raw/_short/api-aipodcast-2025-02-28-ram-05641249da0317ee.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-ram)
- [PodcastTaskResultQuery - 播客任务结果查询](../../raw/_short/api-aipodcast-2025-02-28-podcasttaskresultquery-06be27df643be515.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-podcasttaskresultquery)
- [API目录](../../raw/_short/api-aipodcast-2025-02-28-dir-49b6e411fcaf9f76.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-dir)
- [PodcastTaskSubmit - 播客任务提交](../../raw/_short/api-aipodcast-2025-02-28-podcasttasksubmit-ff3fccf040dd47a8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-podcasttasksubmit)


