# agent development official application aipodcast

通义音频播客生成（AIPodcast）是百炼应用广场中的官方应用，以通义千问大模型为基座，将文档、文案或指定主题转换为 AI 主持人对谈形式的播客音频与文字稿。该能力通过 `AIPodcast/2025-02-28` 版本的 OpenAPI 以「提交任务 + 轮询结果」的异步方式调用，适用于媒体创作、企业培训、教育教学等长文本音频化场景。本页汇总其功能范围、接口参数、接入方式与限制，便于开发者快速集成。

## 功能与支持范围

根据 [通义音频播客生成产品介绍](../../raw/_short/brief-introduction-of-ai-podcast-48bbd614d1b43afa.md)：

| 功能点 | 说明 |
| --- | --- |
| 文档输入 | 支持 word、pdf、txt 等文档资料，据此生成音频解读 |
| 声音复刻 | 可复刻输入的样例声音作为生成音频的音色 |
| 话题延伸 | 在原文内容基础上做适度延展，使对话更有启发性 |
| 主题指定 | 指定特定主题作为播客的重点内容 |
| 语种 | 中文、英文 |

对话人数支持单人（`counts=1`）与双人（`counts=2`）两种形态。

> **注意**：产品介绍中声明的「声音复刻」能力，在 [PodcastTaskSubmit - 播客任务提交](../../raw/_short/api-aipodcast-2025-02-28-podcasttasksubmit-ff3fccf040dd47a8.md) 的请求参数中并未开放：`voices` 仅接受固定枚举音色，也没有样例音频上传字段。如需声音复刻，请通过控制台页面或咨询官方技术支持确认开放方式。

## 接入准备

### 服务接入点

仅亚太-华北2（北京）提供接入，见 [服务接入点](../../raw/_short/api-aipodcast-2025-02-28-endpoint-13781b4accf32576.md)：

| 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- |
| cn-beijing | aipodcast.cn-beijing.aliyuncs.com | aipodcast-vpc.cn-beijing.aliyuncs.com |

### SDK 与签名

- OpenAPI 采用 **ROA** 签名风格，官方提供多语言预置 SDK，建议优先使用 SDK 或 OpenAPI Explorer 调试，避免自签名。
- 自签名对接复杂度高（官方预估约 5 个工作日），建议先通过服务钉钉群（147535001692）获取指导。
- 调用前需准备 AccessKey；建议使用仅具备 API 访问权限的 RAM 用户，并按最小权限原则配置策略，不要使用阿里云主账号 AccessKey。

### RAM 授权

RamCode 为 `aipodcast`，授权粒度为**操作级**，不支持资源级授权（`Resource` 必须为 `*`），也未定义产品级条件关键字。详见 [授权信息](../../raw/_short/api-aipodcast-2025-02-28-ram-05641249da0317ee.md)。

| Action | 对应 API | 资源类型 |
| --- | --- | --- |
| `aipodcast:PodcastTaskSubmit` | PodcastTaskSubmit | 全部资源 `*` |
| `aipodcast:PodcastTaskResultQuery` | PodcastTaskResultQuery | 全部资源 `*` |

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

## 使用方式

整体流程：`PodcastTaskSubmit` 提交生成任务 → 拿到 `taskId` → 轮询 `PodcastTaskResultQuery` 直到 `taskStatus` 为终态 → 下载 `resultUrl` 中的音频与文字稿。

### 1. 提交任务：PodcastTaskSubmit

```
POST /podcast/task/submit HTTP/1.1
```

请求参数：

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| workspaceId | string | 是 | 百炼业务空间 ID，如 `llm-ep8ba0dr6seiddxx` |
| fileUrls | array\<string\> | 否 | 用于生成播客的文件可访问链接（如带签名的 OSS URL） |
| topic | string | 否 | 播客内容主题，如「甲流来袭，我们该如何应对？」 |
| counts | integer | 否 | 对话人数：`1` 单人、`2` 双人 |
| voices | array\<string\> | 否 | 指定音色，数组首个元素为第一个对话人的音色 |
| text | string | 否 | 直接给定文案 |
| sourceLang | string | 否 | 结果语种（播客稿 + 音频），仅 `zh`/`en`，默认 `zh` |

`voices` 可选值：

- 女声：`Cherry`、`Chelsie`、`Serena`、`en_female`、`news_female`
- 男声：`Ethan`、`en_male`、`news_male`
- 方言：`Dylan`（北京话-男声）、`Jada`（吴语-女声）、`Sunny`（四川话-女声）

返回 `data.taskId`（任务唯一标识）与 `data.taskStatus`。

> **注意**：提交接口的返回示例中 `taskStatus` 为 `SUCCEEDED`，这只是文档示例值。任务为异步执行，实际提交后通常处于 `PENDING`/`RUNNING`，必须通过结果查询接口轮询确认，不要在提交返回后直接取结果。

### 2. 查询结果：PodcastTaskResultQuery

```
POST /podcast/task HTTP/1.1
```

请求参数：`workspaceId`（string，必填）、`taskId`（string，必填）。

返回关键字段（详见 [PodcastTaskResultQuery - 播客任务结果查询](../../raw/_short/api-aipodcast-2025-02-28-podcasttaskresultquery-06be27df643be515.md)）：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| data.taskId | string | 任务唯一标识 |
| data.taskStatus | string | `PENDING` / `RUNNING` / `SUCCEEDED` / `INVALID` / `FAILED` / `UNKNOWN` |
| data.script | string | 播客文字稿（未交互增强），JSON 字符串，元素含 `text`、`speaker` |
| data.resultUrl | any | 结果链接对象，含 `audio`（mp3）与 `script`（txt），**有效期 1 小时** |
| data.extraResult | any | 分段音频等详细信息 |

`extraResult` 结构：

- `segment`：`list[float]`  pairs，分段音频时长坐标（毫秒）
- `segmentDetails.index`：分段下标
- `segmentDetails.time`：分段音频起止位置
- `segmentDetails.audioSegmentUrl`：分段音频下载链接，**有效期 1 小时**
- `segmentDetails.script.speaker` / `.text`：该段的主理人与文字稿

两个接口均返回统一外层字段：`code`、`message`、`requestId`、`success`、`httpStatusCode`。建议以 `success` 判断调用是否成功，并保留 `requestId` 用于链路追溯。

### 轮询建议

- 以 `taskStatus` 为唯一判定依据：`SUCCEEDED` 取结果；`FAILED`/`INVALID` 视为终止并记录 `requestId`；`PENDING`/`RUNNING` 继续等待；`UNKNOWN` 按可重试处理。
- 轮询间隔需满足账号级 5 QPM 限流（提交与查询共享账号配额），建议间隔 ≥ 12 秒或采用退避策略。
- 拿到 `resultUrl` / `audioSegmentUrl` 后立即下载转存，避免链接过期后重新查询。

## 计费与限流

- 后付费，按**成功生成音频的次数**计费；仅开通服务不产生费用。
- 开通赠送 100 次免费额度，超出后每次成功生成 **0.6 元**。
- 控制台页面使用次数与 API 调用次数**共享**同一免费额度与计费口径。
- 每个开通账号限流 **5 QPM**（每分钟不超过 5 次请求）。
- 账户可用额度（余额 + 代金券）不足待结算账单时，会收到短信/邮件提醒。

## 限制与注意事项

1. **地域限制**：目前仅 `cn-beijing` 提供公网与 VPC 接入点，跨地域调用需自行评估网络时延。
2. **语种限制**：`sourceLang` 仅支持中文与英文，默认中文；方言音色（Dylan/Jada/Sunny）属于音色维度，不等于新增语种。
3. **链接时效**：输入 `fileUrls` 需保证在任务执行期间可访问（建议使用有效期充足的签名 URL）；输出音频/文字稿链接有效期仅 1 小时。
4. **授权粒度**：不支持资源 ARN 与产品级条件关键字，无法按业务空间做 RAM 资源级隔离，需在应用层通过 `workspaceId` 自行管控。
5. **输入组合**：`fileUrls`、`text`、`topic` 均为可选，官方文档未明确三者的优先级与互斥关系；建议单次调用只使用一种主输入（文档或文案），`topic` 作为补充约束，并在业务侧做实测验证。
6. **人数与音色一致性**：`voices` 数组顺序对应对话人顺序，长度应与 `counts` 匹配，否则可能出现音色分配不符合预期。
7. **错误码**：文档未内联错误码表，需查阅 AIPodcast 2025-02-28 版本的错误中心；集成时应对非 `success` 响应做统一异常处理与重试上限控制。

> **注意**：`workspaceId` 示例值在提交接口（`llm-ep8ba0dr6seiddxx`）与查询接口（`llm-ep8ba0dr6seiddri`）文档中不一致，二者仅为示意，实际请使用自己控制台中的业务空间 ID，且提交与查询必须使用同一业务空间。

## 来源文档

- [官方应用-通义音频播客生成](../../raw/application-user-guide/agent-development/application-gallery/official-application-aipodcast.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-aipodcast)
- [通义音频播客生成产品介绍](../../raw/_short/brief-introduction-of-ai-podcast-48bbd614d1b43afa.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-ai-podcast)
- [API参考](../../raw/_short/api-reference-aipodcast-7931926f0c70e316.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-aipodcast)
- [API概览](../../raw/_short/api-aipodcast-2025-02-28-overview-ffc9a319f87196d1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-overview)
- [服务接入点](../../raw/_short/api-aipodcast-2025-02-28-endpoint-13781b4accf32576.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-endpoint)
- [API目录](../../raw/_short/api-aipodcast-2025-02-28-dir-49b6e411fcaf9f76.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-dir)
- [授权信息](../../raw/_short/api-aipodcast-2025-02-28-ram-05641249da0317ee.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-ram)
- [PodcastTaskSubmit - 播客任务提交](../../raw/_short/api-aipodcast-2025-02-28-podcasttasksubmit-ff3fccf040dd47a8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-podcasttasksubmit)
- [PodcastTaskResultQuery - 播客任务结果查询](../../raw/_short/api-aipodcast-2025-02-28-podcasttaskresultquery-06be27df643be515.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aipodcast-2025-02-28-podcasttaskresultquery)


