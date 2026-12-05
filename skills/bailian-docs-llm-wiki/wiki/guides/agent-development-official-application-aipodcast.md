# agent development official application aipodcast

通义音频播客生成（AIPodcast）是百炼官方应用之一，以通义千问大模型为基座，将文档或文案转换为 AI 主持人对谈形式的播客音频。开发者通过异步任务接口提交生成请求并轮询结果，可获取完整音频、文字稿及分段音频。本文汇总其功能范围、API 参数与调用限制，供集成开发参考。

## 功能概览

根据[通义音频播客生成产品介绍](../../raw/_short/brief-introduction-of-ai-podcast-48bbd614d1b43afa.md)，核心能力包括：

| 功能 | 说明 |
| --- | --- |
| 文档输入 | 支持 word、pdf、txt 等文档资料，通过文件 URL 传入 |
| 声音复刻 | 可复刻输入的样例声音作为生成音频的音色 |
| 话题延伸 | 在原始内容基础上进行适当话题延展 |
| 主题指定 | 通过 `topic` 参数指定播客重点内容 |
| 语种 | 中文（zh）、英文（en），默认中文 |
| 对话人数 | 单人或双人对谈 |

> **注意**：产品介绍中提到的"声音复刻"功能，在 [PodcastTaskSubmit - 播客任务提交](../../raw/_short/api-aipodcast-2025-02-28-podcasttasksubmit-ff3fccf040dd47a8.md) 的请求参数中未提供样例音频上传字段，仅有预置音色枚举。如需声音复刻能力，请通过服务钉钉群（147535001692）确认接入方式。

## API 接入

### 基本信息

- 产品代码：`AIPodcast/2025-02-28`，采用 ROA 签名风格，官方提供多语言 SDK（详见 [API概览](../../raw/_short/api-aipodcast-2025-02-28-overview-ffc9a319f87196d1.md)）。
- 调用前需准备 AccessKey；建议使用仅具备 API 访问权限的 RAM 用户，遵循最小权限原则。
- 自签名对接复杂度高（约 5 个工作日），建议优先使用 SDK。

### 服务接入点

当前仅支持华北2（北京）地域（`cn-beijing`）：

| 网络 | 地址 |
| --- | --- |
| 公网 | `aipodcast.cn-beijing.aliyuncs.com` |
| VPC | `aipodcast-vpc.cn-beijing.aliyuncs.com` |

### 调用流程

典型的异步两步调用：

1. **提交任务**：`POST /podcast/task/submit`（PodcastTaskSubmit），返回 `taskId`。
2. **查询结果**：`POST /podcast/task`（PodcastTaskResultQuery），传入 `workspaceId` 和 `taskId`，轮询直至 `taskStatus` 为终态。

任务状态枚举：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCEEDED`（成功）、`INVALID`（失效）、`FAILED`（失败）、`UNKNOWN`（未知）。

## 关键参数

### PodcastTaskSubmit 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 百炼业务空间 ID，如 `llm-ep8ba0dr6seiddxx` |
| `fileUrls` | array\<string\> | 否 | 输入文档的可访问 URL 列表（如 OSS 签名链接） |
| `text` | string | 否 | 直接传入文案内容 |
| `topic` | string | 否 | 播客主题，作为内容重点 |
| `counts` | integer | 否 | 对话人数：`1` 单人、`2` 双人 |
| `voices` | array\<string\> | 否 | 音色列表，数组首位对应第一个对话人 |
| `sourceLang` | string | 否 | 输出语种：`zh`（默认）/ `en` |

预置音色枚举：

- 男声：`Dylan`（北京话）、`Ethan`、`news_male`、`en_male`
- 女声：`Cherry`、`Chelsie`、`Serena`、`news_female`、`en_female`、`Jada`（吴语）、`Sunny`（四川话）

### PodcastTaskResultQuery 返回数据

`data` 中的主要字段：

- `taskId` / `taskStatus`：任务标识与状态。
- `script`：播客文字稿（JSON 字符串），每条含 `speaker`（`speaker-1` / `speaker-2`）与 `text`。
- `resultUrl`：包含 `audio`（完整音频 mp3）和 `script`（文字稿 txt）的下载链接，**有效期 1 小时**。
- `extraResult`：分段详情：
  - `segment`：各段时长坐标（毫秒区间，`list[float]`）
  - `segmentDetails[]`：`index`（段下标）、`time`（位置区间）、`audioSegmentUrl`（分段音频链接，有效期 1 小时）、`script.speaker` / `script.text`

完整字段定义见 [PodcastTaskResultQuery - 播客任务结果查询](../../raw/_short/api-aipodcast-2025-02-28-podcasttaskresultquery-06be27df643be515.md)。

## RAM 授权

RamCode 为 `aipodcast`，授权粒度为操作级，不支持资源级 ARN（`Resource` 须为 `"*"`），无产品级条件关键字。可用 Action：

- `aipodcast:PodcastTaskSubmit`
- `aipodcast:PodcastTaskResultQuery`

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

## 计费与限流

- 按成功生成音频的次数后付费，仅开通不产生费用。
- 开通赠送 **100 次免费额度**，超出后每次成功生成 **0.6 元**。
- 限流：**5 QPM**（每账号每分钟不超过 5 次请求）。
- 控制台页面使用次数与 API 调用次数共享额度。

## 限制与注意事项

- **地域限制**：目前仅提供 `cn-beijing` 接入点，其他地域不可用。
- **链接时效**：`resultUrl` 与 `audioSegmentUrl` 均为 1 小时有效期的签名链接，任务完成后应及时下载转存，避免过期后需重新查询。
- **输入方式**：文档需以可公网访问的 URL（如带签名的 OSS 链接）传入，接口本身不接受文件直传。
- **轮询设计**：任务为异步执行，建议以合理间隔轮询查询接口，同时注意 5 QPM 限流对提交与查询请求的整体约束。
- **语种范围**：仅支持中英文输出；方言音色（北京话、吴语、四川话）属于中文音色选项。
- **错误处理**：以响应中的 `success` / `code` 判断调用结果，错误码可在阿里云错误中心（AIPodcast/2025-02-28）查询。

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


