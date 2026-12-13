# agent development official application aipodcast

通义音频播客生成（AIPodcast）是百炼应用广场中的官方应用，以通义千问大模型为基座，将文档或文案转换为 AI 主持人对话形式的播客音频。它通过阿里云 OpenAPI（产品代号 `AIPodcast`，版本 `2025-02-28`）以「提交任务 + 轮询结果」的异步方式调用，返回完整音频、文字稿以及分段音频。本页汇总其能力范围、接口参数、接入方式与计费/限流约束，便于开发者直接对接。

## 功能与能力

根据 [通义音频播客生成产品介绍](../../raw/_short/brief-introduction-of-ai-podcast-48bbd614d1b43afa.md)，产品侧声明的能力如下：

| 功能点 | 说明 |
| --- | --- |
| 文档输入 | 支持 word、pdf、txt 等文档资料，生成音频解读 |
| 声音复刻 | 可复刻输入的样例声音作为生成音频的音色 |
| 话题延伸 | 在原文基础上做适度话题延展 |
| 主题指定 | 指定重点关注主题 |
| 语种 | 中文 / 英文 |

在 API 层面，实际可控的能力对应为：文件链接输入（`fileUrls`）、纯文本输入（`text`）、主题（`topic`）、对话人数（`counts`）、预置音色（`voices`）、语种（`sourceLang`）。

> **注意**：产品介绍中的「声音复刻」在 [PodcastTaskSubmit - 播客任务提交](../../raw/_short/api-aipodcast-2025-02-28-podcasttasksubmit-ff3fccf040dd47a8.md) 中没有对应参数，`voices` 仅接受固定枚举的预置音色，无法上传样例音频。若需自定义音色，需通过其他语音复刻能力实现，不要按产品简介直接假设 API 支持。

> **注意**：产品简介描述为「两位 AI 主持人对谈」，但 API 的 `counts` 支持 `1`（单人）与 `2`（双人），单人播报是可用形态。

## 接入准备

### 服务接入点

来自 [服务接入点](../../raw/_short/api-aipodcast-2025-02-28-endpoint-13781b4accf32576.md)，当前仅提供一个地域：

| 地域 | 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- | --- |
| 华北2（北京） | cn-beijing | `aipodcast.cn-beijing.aliyuncs.com` | `aipodcast-vpc.cn-beijing.aliyuncs.com` |

### SDK 与签名

据 [API概览](../../raw/_short/api-aipodcast-2025-02-28-overview-ffc9a319f87196d1.md)：

- OpenAPI 采用 **ROA** 签名风格，官方提供多语言预置 SDK（`AIPodcast` / `2025-02-28`），推荐直接使用 SDK 或 OpenAPI Explorer 生成代码。
- 自签名对接复杂度高（文档估计约 5 个工作日），建议先咨询官方技术支持（钉钉群 147535001692）。
- 调用前需准备 AccessKey；建议使用仅具备 API 访问权限的 RAM 用户，并按最小权限原则配置策略，避免使用主账号 AK。

### RAM 授权

RamCode 为 `aipodcast`，授权粒度为**操作级**，不支持资源级授权（`Resource` 必须为 `"*"`），也未定义产品级条件关键字。可用 Action：

| Action | 对应 API |
| --- | --- |
| `aipodcast:PodcastTaskSubmit` | PodcastTaskSubmit |
| `aipodcast:PodcastTaskResultQuery` | PodcastTaskResultQuery |

最小可用策略示例：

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

> **注意**：[授权信息](../../raw/_short/api-aipodcast-2025-02-28-ram-05641249da0317ee.md) 一方面说明访问级别取值为 Write/Read/List，另一方面两个 Action 的「访问级别」列均标为 `none`。以实际表格为准，不要依赖访问级别做策略分组。

## 使用方式

整体流程：`PodcastTaskSubmit` 提交任务拿到 `taskId` → 轮询 `PodcastTaskResultQuery` 直到 `taskStatus` 为终态 → 在有效期内下载 `resultUrl` / `extraResult` 中的音频与文字稿。

### 1. 提交任务：PodcastTaskSubmit

```text
POST /podcast/task/submit HTTP/1.1
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 百炼业务空间 ID，如 `llm-ep8ba0dr6seiddxx` |
| `fileUrls` | array\<string\> | 否 | 用于生成播客的文件可访问链接（如带签名的 OSS URL） |
| `text` | string | 否 | 直接提供的文案 |
| `topic` | string | 否 | 播客主题，如「甲流来袭，我们该如何应对？」 |
| `counts` | integer | 否 | 对话人数：`1` 单人、`2` 双人 |
| `voices` | array\<string\> | 否 | 音色列表，数组首个元素为第一位对话人的音色 |
| `sourceLang` | string | 否 | 结果语种（播客稿 + 音频），仅支持中英文，默认中文（`zh`） |

`voices` 可选枚举：

- 女声：`Cherry`、`Chelsie`、`Serena`、`en_female`、`news_female`
- 男声：`Ethan`、`en_male`、`news_male`
- 方言：`Dylan`（北京话-男声）、`Jada`（吴语-女声）、`Sunny`（四川话-女声）

返回体核心字段：`code`、`message`、`requestId`、`success`、`httpStatusCode`，以及 `data.taskId`、`data.taskStatus`。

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

> **注意**：提交接口的返回示例中 `taskStatus` 直接为 `SUCCEEDED`，这只是文档示例值。任务是异步的，提交后通常处于 `PENDING`/`RUNNING`，必须通过查询接口确认最终状态，不能以提交响应判定生成完成。

### 2. 查询结果：PodcastTaskResultQuery

```text
POST /podcast/task HTTP/1.1
```

请求参数：`workspaceId`（必填）、`taskId`（必填）。注意查询路径为 `/podcast/task`，与提交路径 `/podcast/task/submit` 不同，不要自行拼接 `/query` 之类的后缀。

返回 `data` 中的关键字段（见 [PodcastTaskResultQuery - 播客任务结果查询](../../raw/_short/api-aipodcast-2025-02-28-podcasttaskresultquery-06be27df643be515.md)）：

| 字段 | 说明 |
| --- | --- |
| `taskId` | 任务唯一标识 |
| `taskStatus` | 任务状态，见下表 |
| `script` | 播客文字稿（未交互增强），JSON 字符串，元素为 `{"text": ..., "speaker": "speaker-1/2"}` |
| `resultUrl` | 对象，含 `audio`（完整音频 mp3）与 `script`（文字稿 txt）下载链接，**有效期 1 小时** |
| `extraResult` | 分段音频等详细信息 |

`extraResult` 结构：

- `segment`：`list[float]` 二元组，分段音频时长坐标（毫秒）
- `segmentDetails[].index`：分段下标
- `segmentDetails[].time`：分段音频起止位置
- `segmentDetails[].audioSegmentUrl`：分段音频下载链接，**有效期 1 小时**
- `segmentDetails[].script.speaker` / `.text`：该段的主理人与文字稿

### 3. 任务状态机

| 状态 | 含义 | 处理建议 |
| --- | --- | --- |
| `PENDING` | 待执行 | 继续轮询 |
| `RUNNING` | 执行中 | 继续轮询 |
| `SUCCEEDED` | 成功 | 立即下载并转存结果 |
| `FAILED` | 失败 | 记录 `requestId` 排查，按需重试 |
| `INVALID` | 失效 | 视为终态，重新提交 |
| `UNKNOWN` | 未知 | 重试查询，必要时联系支持 |

两个接口的完整清单见 [API目录](../../raw/_short/api-aipodcast-2025-02-28-dir-49b6e411fcaf9f76.md)，也可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

## 计费与限流

- 后付费，按**成功生成音频的次数**计费；仅开通服务不产生费用。
- 开通赠送 **100 次**免费体验额度，超出后 **0.6 元/次**。
- 控制台页面使用次数与 API 调用次数**共享额度**，页面体验同样消耗免费额度并计入收费。
- 限流：每个开通账号 **5 QPM**（每分钟不超过 5 次请求）。
- 账户可用额度不足时会收到短信/邮件提醒。

## 限制与注意事项

1. **地域单一**：仅 `cn-beijing` 提供接入点，跨地域部署需走公网或北京 VPC 接入地址。
2. **结果链接短时效**：`resultUrl` 与 `audioSegmentUrl` 均为 1 小时有效的签名 URL，任务成功后应立即下载转存到自有存储，不要长期缓存链接。
3. **输入需可公网访问**：`fileUrls` 传入的是可访问链接（示例为带签名的 OSS URL），需自行保证链接在任务执行期间有效；文档未给出文件大小、页数与格式白名单的硬性上限，长文档建议先做拆分与验证。
4. **轮询节奏受 QPM 约束**：5 QPM 是账号级限制，提交与查询共享。批量场景需做队列与退避，避免高频轮询挤占提交配额。
5. **语种范围**：`sourceLang` 仅支持中文与英文，默认中文；方言音色（Dylan/Jada/Sunny）属于音色维度，与语种参数不等价。
6. **文字稿有两个版本**：`script` 字段标注为「未交互增强」，与 `resultUrl.script` 下载文件、`extraResult` 分段文字稿可能存在差异，做字幕对齐时优先使用 `segmentDetails` 的时间坐标。
7. **权限无法按空间隔离**：RAM 仅支持操作级授权、`Resource` 只能为 `*`，无法用策略限制到某个 `workspaceId`；多业务空间隔离需在应用层实现。
8. **错误码**：接口错误码统一在阿里云错误中心（`AIPodcast/2025-02-28`）查询，排障时保留 `requestId`。

> **注意**：原始文档中 `PodcastTaskResultQuery` 的返回示例在 `extraResult` 处被截断，字段类型标注为 `any`。实际解析时应对 `resultUrl`/`extraResult` 做宽松反序列化与空值兜底，不要按固定强类型 schema 硬编码。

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


