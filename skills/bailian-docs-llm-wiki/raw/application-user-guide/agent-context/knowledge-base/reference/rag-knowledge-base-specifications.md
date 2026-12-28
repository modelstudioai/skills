---
source_url: https://help.aliyun.com/zh/model-studio/rag-knowledge-base-specifications
---

# 容量与限制

查询业务空间、知识库、数据集、文件、切片、服务和 API 的使用限制。

按对象查看限制。文件接入步骤见[选择数据集并接入文件](../data-connection-overview/data-connection.md)，接口频率限制见[限流与退避](../../../../application-api-reference/rag-api/rag-api-rate-limits.md)，规格和存储费用见[Knowledge（原 RAG） 计费](../../../agent-billing/billing-for-knowledge-base.md)。

<a id="空间与知识库"></a>

<a id="h-rag-limits-space"></a>

## 空间与知识库

业务空间是资源隔离的顶层容器，每个空间下可创建多个知识库。

| 项目 | 上限 | 说明 |
| --- | --- | --- |
| 单账号业务空间数 | 20 | 主账号空间标记为默认 |
| 单业务空间知识库数 | 无限制 | — |
| 知识库名称长度 | 1–20 字 | 业务空间内唯一 |
| 知识库描述长度 | 200 字 | — |
| 单知识库文档数 | 100,000 | 大于此值建议拆分知识库 |

<a id="文件上传"></a>

<a id="h-rag-limits-upload"></a>

## 文件上传

知识库支持文档、表格、图片、音视频等多种文件类型，不同类型的格式和大小约束不同。

<a id="文档与文本"></a>

<a id="h-rag-limits-upload-doc"></a>

### 文档与文本

| 类型 | 格式 | 单文件上限 |
| --- | --- | --- |
| 文档 | .doc / .docx / .ppt / .pptx / .pdf | 150 MB 或 1000 页 |
| 纯文本 | .md / .txt / .html | 建议 10 MB 以内 |
| 表格（文档搜索知识库） | .xls / .xlsx | 建议 10 MB 以内、10 万行以内 |
| 数据表（数据查询知识库） | .xls / .xlsx | ≤ 20 MB |

> **说明**
>
> PDF 文件直接提取文本；扫描件自动 OCR 识别。表格按行切片，首行作字段名。Markdown 按标题切分，HTML 自动剥离 script / style 标签。

<a id="图片"></a>

<a id="h-rag-limits-upload-image"></a>

### 图片

| 项目 | 限制 |
| --- | --- |
| 格式 | .png / .jpg / .jpeg / .bmp / .gif |
| 单图大小 | ≤ 20 MB |
| 尺寸约束 | 最短边 > 15px，长边 < 8192px，长宽比 < 50 |

<a id="音视频"></a>

<a id="h-rag-limits-upload-media"></a>

### 音视频

| 项目 | 限制 |
| --- | --- |
| 音频格式 | .aac / .amr / .flac / .flv / .m4a / .mp3 / .mpeg / .ogg / .opus / .wav / .webm / .wma |
| 视频格式 | .mp4 / .mkv / .avi / .mov / .wmv |
| 单文件大小 | ≤ 512 MB |
| 单次导入数量 | 50 个（音频与视频数量合计） |
| 音视频知识库文件总数 | 标准版最多 10 个（音频与视频合计）；旗舰版无限制 |

文件总数一行仅列出标准版与旗舰版的限制，不适用于判断企业版的音视频容量。各版本的检索并发和存储计费见[知识库规格费用](../../../agent-billing/billing-for-knowledge-base.md#c8e0de82bfjdy)。

<a id="通用上传限制"></a>

<a id="h-rag-limits-upload-general"></a>

### 通用上传限制

| 项目 | 上限 |
| --- | --- |
| 单次上传文件数 | 50 |

<a id="切片"></a>

<a id="h-rag-limits-chunk"></a>

## 切片

切片是知识库检索单元，导入时配置切分策略和分段长度。

| 项目 | 范围 | 默认值 |
| --- | --- | --- |
| 最大分段长度 | 10–6000 | 600（token） |
| 切片内容长度 | 0–6000 字 | 手动新增切片时 |
| 切片标题 | 0–50 字 | 用于切片列表展示 |

> **警告**
>
> 切片方式（智能切分 / 按长度 / 按页 / 按标题 / 按正则 / 按符号）和最大分段长度在[导入数据](../data-connection-overview/documents.md)时配置，创建后不可更改。

<a id="知识检索与问答服务"></a>

<a id="h-rag-limits-service"></a>

## 知识检索与问答服务

检索服务和问答服务是知识库对外的调用入口，以下限制在创建服务时配置。

| 项目 | 范围 | 默认值 |
| --- | --- | --- |
| 单服务绑定知识库数 | 15 | — |
| 服务名称 | 最多 40 字符 | 必填 |
| 服务描述 | 最多 200 字符 | 可选 |
| 问答提示词 | 最多 50,000 字符 | 可选 |
| 初步向量检索 TopK | 0–200 | 50（控制台基础文档问答） |
| 初步关键词检索 TopK | 0–200 | 50（控制台基础文档问答） |
| 相似度阈值 | 0–1 | 0.20（控制台创建知识库时） |
| 最大召回数量 | 控制台 1–20，API 1–200 | 5 |
| 标签长度（创建服务时） | 每个最多 32 字符 | 输入后回车确认 |

同一知识库的初步向量检索 TopK 与初步关键词检索 TopK 之和必须大于或等于最大召回数量，且不超过 400。例如，最大召回数量为 5、关键词检索 TopK 为 0 时，向量检索 TopK 至少为 5。

<a id="数据集"></a>

<a id="h-rag-limits-dataset"></a>

## 数据集

数据集用于从外部数据源导入文件到知识库。

| 项目 | 上限 | 说明 |
| --- | --- | --- |
| 文件数据集存储（平台托管） | 100,000 个文件 / 1 TB | 限时免费 |
| 单次上传文件数 | 50 | — |
| 数据集名称 | 20 字 | — |
| 数据集描述 | 200 字 | — |

<a id="api-限制"></a>

<a id="h-rag-limits-api"></a>

## API 限制

<a id="批量操作"></a>

<a id="h-rag-limits-api-batch"></a>

### 批量操作

| 接口 | 单次上限 | 文档 |
| --- | --- | --- |
| 批量删除切片 | 10 个 | [删除切片](../../../../application-api-reference/rag-api/rag-api-chunks/rag-api-delete-chunk.md) |
| 批量查询文件 | 20 个 ID | [查询文件详情](../../../../application-api-reference/rag-api/rag-api-data-import/rag-api-list-file.md) |

<a id="请求频率"></a>

<a id="h-rag-limits-api-rate"></a>

### 请求频率

知识库管理和数据导入接口按 QPS 限流；知识检索与问答服务按实例绑定的知识库最低并发限流。超出时返回 HTTP `429`。完整限流规则见[限流说明](../../../../application-api-reference/rag-api/rag-api-rate-limits.md)。

| 接口类别 | QPS 上限 |
| --- | --- |
| 检索 | 2,000 |
| 任务状态查询 | 20 |
| 文档 / 文件查询 | 5–15 |
| 知识库管理 | 10 |
| 切片管理 | 10 |
| 数据集管理 | 2–5 |
| 监控数据 | 1 |

> **重要**
>
> 如果当前限额无法满足业务需求，请通过工单申请提升配额。
