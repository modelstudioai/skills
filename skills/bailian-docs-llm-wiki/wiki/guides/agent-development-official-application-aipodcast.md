# agent development official application aipodcast

通义音频播客生成（AIPodcast）是百炼应用广场中的官方应用，以通义千问大模型为基座，将文档、文案或指定主题转换为 AI 主持人对谈形式的播客音频与文字稿。该能力通过 `AIPodcast/2025-02-28` 版本的 OpenAPI 提供，采用「提交任务 + 轮询查询」的异步调用模式，支持中英文输出与多种预置音色。

## 功能与支持范围

根据 [通义音频播客生成产品介绍](../../raw/_short/brief-introduction-of-ai-podcast-48bbd614d1b43afa.md)：

| 功能点 | 说明 |
| --- | --- |
| 文档输入 | 支持 word、pdf、txt 等文档资料，生成音频解读概述 |
| 话题延伸 | 在原文基础上做适度延展，使对话更完整 |
| 主题指定 | 通过 `topic` 指定播客重点内容 |
| 语种 | 中文（`zh`）、英文，默认中文 |
| 声音复刻 | 产品文档声明可复刻样例声音作为音色 |

> **注意**：产品介绍中的「声音复刻」在 [PodcastTaskSubmit - 播客任务提交](../../raw/_short/api-aipodcast-2025-02-28-podcasttasksubmit-ff3fccf040dd47a8.md) 的请求参数中没有对应字段，API 仅支持 `voices` 预置音色枚举。若需复刻音色，请确认是否有其他入口或联系技术支持。

> **注意**：产品介绍描述为「两位 AI 主持人对谈」，但 API 的 `counts` 参数支持 1（单人）和 2（双人），实际以 API 为准。

## 关键参数

### PodcastTaskSubmit（`POST /podcast/task/submit`）

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 百炼业务空间 ID，如 `llm-ep8ba0dr6seiddxx` |
| `fileUrls` | array\<string\> | 否 | 输入文件的可公网访问链接（如带签名的 OSS URL） |
| `topic` | string | 否 | 播客主题 |
| `text` | string | 否 | 直接提供文案内容 |
| `counts` | integer | 否 | 对话人数：1 单人、2 双人 |
| `voices` | array\<string\> | 否 | 音色列表，数组首个元素对应第一位对话人 |
| `sourceLang` | string | 否 | 输出语种（播客稿 + 音频），`zh` / 英文，默认中文 |

返回 `data.taskId` 与 `data.taskStatus`，`taskId` 用于后续查询。

### 音色枚举（`voices`）

- 男声：`Ethan`、`en_male`、`news_male`
- 女声：`Cherry`、`Chelsie`、`Serena`、`en_female`、`news_female`
- 方言：`Dylan`（北京话-男声）、`Jada`（吴语-女声）、`Sunny`（四川话-女声）

### PodcastTaskResultQuery（`POST /podcast/task`）

请求参数仅 `workspaceId` 与 `taskId`，两者均必填。详见 [PodcastTaskResultQuery - 播客任务结果查询](../../raw/_short/api-aipodcast-2025-02-28-podcasttaskresultquery-06be27df643be515.md)。

> **注意**：查询接口的请求路径为 `POST /podcast/task`（不含 `/query` 后缀），提交接口为 `POST /podcast/task/submit`，容易混淆，请以文档中的请求语法为准。

## 使用方式

### 1. 前置准备

- 开通服务并获取 AccessKey；按 [API概览](../../raw/_short/api-aipodcast-2025-02-28-overview-ffc9a319f87196d1.md) 的建议，使用仅具备 API 访问权限的 RAM 用户，遵循最小权限原则。
- 本产品 OpenAPI 采用 **ROA 签名风格**，推荐使用官方多语言 SDK；自签名对接复杂度高（约 5 个工作日），官方建议先通过服务钉钉群（147535001692）获取指导。
- 也可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

### 2. 服务接入点

| 地域 | 地域 ID | 公网 | VPC |
| --- | --- | --- | --- |
| 华北2（北京） | cn-beijing | `aipodcast.cn-beijing.aliyuncs.com` | `aipodcast-vpc.cn-beijing.aliyuncs.com` |

目前仅提供北京地域，参见 [服务接入点](../../raw/_short/api-aipodcast-2025-02-28-endpoint-13781b4accf32576.md)。

### 3. RAM 授权

RamCode 为 `aipodcast`，授权粒度为**操作级**，不支持资源级授权，`Resource` 必须写 `"*"`，且未定义产品级条件关键字。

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

详见 [授权信息](../../raw/_short/api-aipodcast-2025-02-28-ram-05641249da0317ee.md)。

### 4. 调用流程

1. 准备输入：上传文档到可公网访问的存储（如 OSS）并生成带签名的 URL，或直接准备 `text` / `topic`。
2. 调用 `PodcastTaskSubmit`，记录返回的 `taskId`。
3. 轮询 `PodcastTaskResultQuery`，直到 `taskStatus` 为终态。
4. 从 `resultUrl` 下载完整音频与文字稿，或从 `extraResult` 获取分段音频。

提交接口正常返回示例：

```json
{
  "code": "success",
  "message": "success",
  "requestId": "9CE5B91A-6E6B-55FB-A1AF-037DF01C84B3",
  "success": true,
  "httpStatusCode": 200,
  "data": {
    "taskId": "63c4e0eaab3b4c0db208ecafa990e8d1",
    "taskStatus": "SUCCEEDED"
  }
}
```

## 任务状态与结果结构

`taskStatus` 取值：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCEEDED`（成功）、`INVALID`（失效）、`FAILED`（失败）、`UNKNOWN`（未知）。建议对 `PENDING` / `RUNNING` 继续轮询，对 `INVALID` / `FAILED` / `UNKNOWN` 做异常处理。

查询接口 `data` 主要字段：

| 字段 | 说明 |
| --- | --- |
| `taskId` / `taskStatus` | 任务标识与状态 |
| `script` | 播客文字稿（未交互增强），JSON 字符串，元素为 `{"text": ..., "speaker": "speaker-1/2"}` |
| `resultUrl` | 对象，含 `audio`（完整音频 mp3）与 `script`（文字稿 txt）下载链接，**有效期 1 小时** |
| `extraResult` | 分段详情 |

`extraResult` 结构：

- `segment`：`list[float]` 二元组，分段音频起止时间坐标（毫秒）
- `segmentDetails.index`：分段下标
- `segmentDetails.time`：分段音频位置
- `segmentDetails.audioSegmentUrl`：分段音频下载链接，**有效期 1 小时**
- `segmentDetails.script.speaker` / `.text`：该分段的主理人与文字稿

## 限制和注意事项

- **限流**：每个开通账号 5 QPM（每分钟不超过 5 次请求）。轮询查询也计入请求，需控制轮询频率（建议间隔 ≥ 12 秒或采用退避策略）。
- **计费**：按成功生成音频的次数后付费；开通赠送 100 次免费额度，超出后每次成功生成 0.6 元。仅开通不调用不产生费用。
- **额度共享**：控制台页面使用次数与 API 调用次数共享同一免费额度与计费口径。
- **链接时效**：`resultUrl` 与 `audioSegmentUrl` 均为 1 小时有效的临时链接，需在有效期内转存到自有存储，不要持久化保存该 URL。
- **输入链接可访问性**：`fileUrls` 必须是服务端可直接下载的公网地址；使用 OSS 私有 Bucket 时需生成足够有效期的签名 URL。
- **语种范围**：目前仅支持中文与英文，`sourceLang` 同时决定文字稿与音频语种。
- **地域限制**：仅 `cn-beijing` 提供接入点，跨地域调用需走公网或对应 VPC 地址。
- **错误码**：详见 OpenAPI 错误中心（`AIPodcast/2025-02-28`）。

## 来源文档

- [官方应用-通义音频播客生成](../../raw/application-user-guide/agent-development/application-gallery/official-application-aipodcast.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-aipodcast)
- [通义音频播客生成产品介绍](../../raw/_short/brief-introduction-of-ai-podcast-48bbd614d1b43afa.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-ai-podcast)
- [API参考](../../raw/_short/api-reference-aipodcast-7931926f0c70e316.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-aipodcast)
- [API概览](../../raw/_short/api-aipodcast-2025-02-28-overview-ffc9a319f87196d1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-overview)
- [服务接入点](../../raw/_short/api-aipodcast-2025-02-28-endpoint-13781b4accf32576.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-endpoint)
- [授权信息](../../raw/_short/api-aipodcast-2025-02-28-ram-05641249da0317ee.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-ram)
- [API目录](../../raw/_short/api-aipodcast-2025-02-28-dir-49b6e411fcaf9f76.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-dir)
- [PodcastTaskResultQuery - 播客任务结果查询](../../raw/_short/api-aipodcast-2025-02-28-podcasttaskresultquery-06be27df643be515.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-podcasttaskresultquery)
- [PodcastTaskSubmit - 播客任务提交](../../raw/_short/api-aipodcast-2025-02-28-podcasttasksubmit-ff3fccf040dd47a8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-podcasttasksubmit)


