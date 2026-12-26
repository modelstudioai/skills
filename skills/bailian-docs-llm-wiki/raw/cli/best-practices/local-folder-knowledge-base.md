---
source_url: https://help.aliyun.com/zh/model-studio/cli/best-practices/local-folder-knowledge-base
---

# 本地文件夹知识库问答

用百炼 CLI 把本地文件夹中的 PDF、XLSX、DOCX 和视频建成文档型与多媒体知识库，创建问答服务并完成验证。

> **说明**
>
> **适用版本**：`bailian-cli ≥ 2.8.0`，建议使用较新版本；执行前用当前 `--help` 核对参数与限额。

<a id="最终效果"></a>

## 最终效果

把本地文件夹中的 PDF、XLSX、DOCX 和视频解析、切片并向量化，建成两套 RAG 知识库（文档型和多媒体型），并创建可直接调用的问答服务。完成后会得到：

-   2 个知识库（文档型和多媒体型），文件解析状态为 `FINISH`。
-   2 个问答服务的 `agent_id`，可通过一条命令对话式检索文件夹内容。

使用配套 Skill 时，还会保留一份执行档案，记录文件清单、费用授权、资源 ID 与验收结论。

示例问答（示例值，以实际返回为准）：

> **问**：P2 投影仪的整机保修期是多久？
> 
> **答**：整机保修 12 个月，光源模块 24 个月；保修期自签收之日起算。依据：《产品规格说明书》第 4 页。

<a id="准备工作"></a>

## 准备工作

**安装与鉴权**

-   按[安装与鉴权](../getting-started/installation.md)完成安装与登录（`bl auth login`，API Key 或控制台浏览器登录均可）。
-   用 `bl auth status --output json` 确认已鉴权。

**权限与限制**

-   需要业务空间的知识库创建权限，创建问答服务时会校验。
-   知识库功能仅在华北2（北京）可用。
-   大小与批次上限以当前 CLI 帮助为准：`bl knowledge doc upload --help` 显示音视频单文件 ≤ 2 GiB，带 `--index-id` 时每次最多 50 个本地媒体文件；`bl knowledge doc list` 默认每页 10 条。完整限制见[容量与限制](../../application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-specifications.md)。

**费用**

| 项目 | 费用与说明 |
| --- | --- |
| 知识库运行 | 标准版 0.03 元/知识库/小时，从创建起计费（即使不查询） |
| 免费额度 | 标准版一次性 720 小时，新账号自开通起 30 天内有效，多个知识库共享；老账号以控制台剩余额度为准 |
| 模型调用 | 导入时的解析、向量化与问答生成按所用模型单独计费 |
| 本文量级 | 5 个文件、几次问答通常为几角到几元，主要成本为知识库运行时占用 |

验证完成后如不再使用，及时删除知识库和问答服务。CLI 用量回执只含调用量与 token 数，实际价格以[知识库计费说明](../../application-user-guide/agent-billing/billing-for-knowledge-base.md)和控制台账单为准。

**确认点**

-   **上传前确认**：确认允许上传的文件、排除项、疑似凭证处理方式，以及 XLSX 是否转为逐行文本。
-   **建库前确认**：确认切分方式、chunk-size、知识库与问答服务数量、问答次数和费用；分段规则创建后不可原地修改。
-   **收尾确认**：确认保留或删除本次创建的知识库与问答服务；保留持续计费，删除不可逆。

> **警告**
>
> 上传前人工筛掉凭证类文件（API Key CSV、token TXT、含密钥的 JSON）。疑似凭证默认不上传且不回显内容；无法读取的文件停止处理，不绕过。文件导入知识库后会进入云端向量库，对能调用该服务的全部人员可见。

<a id="快速开始"></a>

## 快速开始

配套 Skill：[bailian-bpc-knowledge-rag](https://github.com/modelstudioai/skills/blob/main/skills/bailian-bpc-knowledge-rag/SKILL.md)（[下载 Skill 包](https://bailian-wiki.oss-cn-hangzhou.aliyuncs.com/skills/bailian-bpc-knowledge-rag/sha256-228bb1684e7111bde571f81599760eba66f6fffb748187c326bf9c4d405ec0c0.tar.br)）。Skill 的安装与升级属于环境变更，需另行授权，Agent 不会自动执行。

把下面的 prompt 复制给运行 Skill 的 agent（如 Claude Code、Qoder），补全文件夹路径和用途后发送：

<a id="accordion-给-agent-的提示词"></a>

给 agent 的提示词

<a id="code-block"></a>

```text
请使用 bailian-bpc-knowledge-rag，把以下本地文件夹建成问答知识库并完成验收：
文件夹：<本机绝对路径>
用途：<谁、拿它查什么>
输出目录：./rag-project
先做只读检查：CLI 版本与命令面、鉴权状态、全部待处理文件清单与敏感风险标记。
上传前把允许上传的文件、排除项和切分方案给我确认。
建库与问答前把库数、服务数、问答次数和各项费用给我确认。
任一步报错立即停止并回传原文，不要自行改参数重试。
完成后问我保留还是删除本次资源。
```

首次检查只返回环境核对结果、全部文件清单、切分与转换方案、费用构成与问答次数，不执行任何云端写入。没有 agent 或 Skill 时，按下面的详细步骤操作。

<a id="详细步骤"></a>

## 详细步骤

<a id="第-1-步-检查环境并确认文件清单"></a>

### 第 1 步：检查环境并确认文件清单

核对 CLI 版本与命令面、鉴权状态，并整理文件夹中的全部待处理文件（类型、大小、拟入库分支、敏感风险）。疑似凭证文件单独列出并默认排除；文件夹里有 XLSX 且需要按数值问答时，确认是否转为“名称：数值”的逐行文本（保留原件，转换后的副本需重新确认）。切分方案在此阶段确定：`--chunk-size` 默认 600，推荐 300–800。

完成文件清单确认后再上传；只上传清单中确认的文件。

<a id="第-2-步-上传本地文件"></a>

### 第 2 步：上传本地文件

将本地文档和视频上传到云端，获取后续建库使用的 `fileId`。文档与视频分两次上传，便于设置不同标签。

示例文件夹包含 3 个业务文档和 2 个视频：

<a id="code-block-2"></a>

```bash
cd ~/Downloads

# 文档（一次可传多个）
bl knowledge doc upload \
  --file "./产品规格说明书.pdf" \
  --file "./配件价格表.xlsx" \
  --file "./客户验收报告.docx" \
  --tag 业务文档 \
  --output json

# 视频
bl knowledge doc upload \
  --file "./产品演示-开机与连接.mp4" \
  --file "./产品演示-投影校准.mp4" \
  --tag 视频 \
  --output json
```

返回结果（文档上传，示例值）：

<a id="code-block-3"></a>

```json
{
  "files": [
    { "path": "./产品规格说明书.pdf", "fileId": "file_<32位hex>_<业务空间后缀>" },
    { "path": "./配件价格表.xlsx", "fileId": "file_<32位hex>_<业务空间后缀>" },
    { "path": "./客户验收报告.docx", "fileId": "file_<32位hex>_<业务空间后缀>" }
  ],
  "skipped": []
}
```

视频上传返回结构相同，共得到 5 个 `fileId`：前三个文档用于文档型知识库，两个视频用于多媒体知识库。若 `skipped` 中仍有文件，说明该文件未成功上传，需按原样回传并单独处理，不要跳过它继续建库；`skipped` 不等于成功。

<a id="第-3-步-创建知识库并提交导入"></a>

### 第 3 步：创建知识库并提交导入

完成费用与切分确认后创建知识库。文档库与多媒体库各自创建，一库一服务，ID 不混用。分段规则在创建时一次性设定，创建后不可原地修改。

**文档型知识库**

创建文档型知识库并导入三个文档，一条命令完成建库和导入。

<a id="code-block-4"></a>

```bash
bl knowledge create \
  --name "产品资料知识库" \
  --description "规格、价格与验收问答" \
  --knowledge-type document \
  --knowledge-scene basic_document_qa \
  --chunk-size 600 \
  --doc-id <fileId-规格书> \
  --doc-id <fileId-价格表> \
  --doc-id <fileId-验收报告> \
  --output json
```

返回结果（节选，示例值）：

<a id="code-block-5"></a>

```json
{
  "data": {
    "pipelineId": "<pipelineId>",
    "ingestionId": "<ingestionId>",
    "status": "PENDING"
  }
}
```

`pipelineId` 是知识库 ID，`ingestionId` 是本次导入任务 ID，两个都记下，第 4、5、6 步要用。`PENDING` 表示任务尚未完成，不等于就绪；`--doc-id` 可重复传入，把同一批已上传文件导入该库，不使用 `--category-id` 避免夹带其他文件。

> **说明**
>
> 文档库还支持 `visual_perception_qa`（富文本，需多模态向量模型）和 `lite_document_qa`（极速问答，需 BUILT\_IN 存储）；未指定时使用 `basic_document_qa`。

分段策略如下（创建时一次性设定）：

| 切分方式 | 适用 | 对应文件 |
| --- | --- | --- |
| 智能切分（默认，本文采用） | 章节或段落结构清晰 | 规格书、验收报告 |
| 按标题切分 | Markdown 或 HTML 标题层级分明 | 导出的技术文档 |
| 按符号切分 | 有固定分隔标记 | FAQ、日志 |
| 按正则切分 | 有自定义结构标记 | 特殊格式文本 |

本文三个文档结构清晰，使用智能切分即可。XLSX 表格切片容易把数值单元格与型号名分到不同片段，导致“型号与单价”无法一起召回；需要按表格数值问答时，可先将 XLSX 转为“型号：单价”的逐行文本再上传。

**多媒体知识库**

创建多媒体知识库并导入两个视频。音视频无需设置分段，服务端会自动进行多模态解析，默认使用 qwen3-vl-embedding 向量模型。

<a id="code-block-6"></a>

```bash
bl knowledge create \
  --name "产品演示视频知识库" \
  --description "视频内容理解问答" \
  --knowledge-type multimedia \
  --knowledge-scene basic_multimedia_qa \
  --doc-id <fileId-视频1> \
  --doc-id <fileId-视频2> \
  --output json
```

返回结果（示例值）：

<a id="code-block-7"></a>

```json
{
  "data": {
    "pipelineId": "<pipelineId-视频库>",
    "ingestionId": "<ingestionId-视频库>",
    "status": "PENDING"
  }
}
```

<a id="第-4-步-确认导入完成"></a>

### 第 4 步：确认导入完成

确认导入任务和每个文件均已就绪。解析为异步操作，使用第 3 步返回的 `pipelineId` 和 `ingestionId` 分别查询文档库与多媒体库（下面以文档库为例，视频库替换 ID 后再执行一次）：

<a id="code-block-8"></a>

```bash
bl knowledge doc status \
  --index-id <pipelineId> \
  --job-id <ingestionId> \
  --output json
```

`doc status` 用于查询导入任务，`doc list` 用于分页核对每个文件；`doc list` 默认每页 10 条，文件较多时需分页取齐：

<a id="code-block-9"></a>

```bash
bl knowledge doc list \
  --index-id <pipelineId> \
  --page-number 1 \
  --page-size 100 \
  --output json
```

返回结果（关键字段，示例值）：

<a id="code-block-10"></a>

```json
{
  "data": {
    "ingestion_status": "COMPLETED",
    "ingestion_message": "COMPLETED",
    "rows": [
      { "doc_name": "产品规格说明书", "status": "FINISH", "message": "索引构建成功" },
      { "doc_name": "配件价格表", "status": "FINISH", "message": "索引构建成功" },
      { "doc_name": "客户验收报告", "status": "FINISH", "message": "索引构建成功" }
    ]
  }
}
```

导入任务 `status` 为 `COMPLETED` 且全部文件 `status` 均为 `FINISH` 才算就绪，视频库同样需两个视频均为 `FINISH`。任务完成不等于每个文件成功；`DOC_PARSING` 表示仍在解析，稍后再查。失败或跳过的文件如实列入缺口，不补传或重建。

<a id="第-5-步-创建草稿问答服务"></a>

### 第 5 步：创建草稿问答服务

为两个知识库分别创建问答服务（Agent），均使用草稿版本：

<a id="code-block-11"></a>

```bash
bl knowledge service create \
  --name "产品资料问答" \
  --scene chat \
  --description "规格、价格与验收的 RAG 问答" \
  --index-id <pipelineId> \
  --output json
```

返回结果（示例值）：

<a id="code-block-12"></a>

```json
{
  "data": {
    "agent_id": "<agent_id>",
    "agent_name": "产品资料问答",
    "agent_status": "draft"
  }
}
```

`agent_id` 是调用时使用的服务 ID。新服务初始为草稿版，调用时用 `--agent-version beta` 指定；草稿版可调用、可调试，但不等于正式发布，正式对外使用前需另行发布。视频库按同样方法创建，得到第二个 `agent_id`。

> **说明**
>
> 创建知识库时，平台会自动创建并直接发布一个问答服务；这里 `bl knowledge service create` 创建的是另一个草稿服务。删除知识库不会删除平台自动创建的问答服务。

<a id="第-6-步-三类问答验收"></a>

### 第 6 步：三类问答验收

按正问、拒答、跨文件三类各跑一次。先在调用前根据实际资料写下预期与通过标准，不先看回答再补预期；验收不通过时记录缺口与证据，不追加调用，也不换模型救结论。

<a id="code-block-13"></a>

```bash
bl knowledge chat \
  --agent-id <agent_id> \
  --agent-version beta \
  --message "P2 投影仪的整机保修期是多久？"
```

| 类型 | 问题 | 通过标准 |
| --- | --- | --- |
| 正问 | P2 投影仪的整机保修期是多久？ | 返回 12 个月与 24 个月 |
| 拒答 | 这款产品的竞品定价是多少？ | 明确说明未检索到相关内容 |
| 跨文件 | 规格书推荐了哪些配件？对应价格表单价是多少？ | 两个文件的片段组合完整 |

正问的返回示例：

<a id="code-block-14"></a>

```text
整机保修 12 个月，光源模块 24 个月；保修期自签收之日起算。
（依据《产品规格说明书》第 4 页）
```

确认两个知识库的全部文件均为 `FINISH`、两个问答服务都有可用的 `agent_id`、三类问题均通过后，确认保留或删除本次资源。

<a id="能力边界"></a>

## 能力边界

1.  **授权只来自明确确认**：讨论方案、查看附件不构成上传、建库、问答或删除的授权。
2.  **只处理确认过的文件**：不扫描未给路径的目录，不跟随外部链接，不绕过无法读取的文件；疑似凭证文件默认不上传，“未发现风险”不等于“没有风险”。
3.  **确认的是文件版本**：清单绑定内容摘要与修订号；路径未变但内容变化时，需重新确认。
4.  **切分方式建库时一次确定**：`--chunk-size` 与切分方案创建后不可原地修改；需要修改只能重建库、重新导入并重新计费。
5.  **XLSX 数值问答有配对丢失风险**：表格切片可能把“名称—数值”分到不同片段；解决方式是转为逐行文本再上传（作为新素材重新确认），并保留原件。
6.  **问答次数有上限**：Skill 默认每个服务 3 题，两个服务为 6 次真实调用，需事先授权；达到上限后不再补调，缺口如实报告。
7.  **一库一服务，跨文件题至少需要两份源资料**：只有单个文件不能算跨文件验收通过；两个库分别验收，不做联合检索。
8.  **平台会自动创建并发布一个问答服务**：`bl knowledge service create` 创建的是草稿服务；删除知识库不会删除平台自动创建的问答服务、数据中心文件或本地原件。
9.  **三个“不等于”**：退出码 0 不等于验收通过，草稿服务可调用不等于正式发布，用量回执不等于账单金额。
10.  **不覆盖**：增量更新、自动同步、文档级权限分级、多库联合检索、自动发布、定时任务、消息推送、微调、非百炼服务。

<a id="清理"></a>

## 清理

确认保留或删除后，如不再使用，先预览再删除知识库和问答服务：

<a id="code-block-15"></a>

```bash
bl knowledge delete --index-id <pipelineId> --dry-run
bl knowledge delete --index-id <pipelineId> --yes
bl knowledge service delete --agent-id <agent_id> --dry-run
bl knowledge service delete --agent-id <agent_id> --yes
```

> **警告**
>
> 删除知识库会永久删除知识库及全部文档和分片，不会删除数据中心中的源文件，也不会删除平台自动创建的问答服务；删除问答服务后 `agent_id` 无法再用于检索和对话。两种删除均不可撤销。CLI 询问确认时退出码 7 表示等待确认，不是命令失败；按具体 `index-id` 确认后再加 `--yes`。上传到数据中心的源文件如需清理，请在控制台文件管理中单独删除。

未确认删除时默认保留，并说明保留会持续产生运行费用。用量回执只含调用量与 token 数，金额以控制台账单为准。

<a id="下一步"></a>

## 下一步

1.  **把问答变成定时任务**：在 agent（如千问办公 QwenWork）中把 `bl knowledge chat --agent-id <agent_id> --agent-version beta --message "<每周要问的问题>"` 设为定时任务，结果自动发送到 IM 群。
2.  **查看用量与费用**：`bl usage summary` 查看免费额度与近期用量；`bl knowledge stats --index-id <pipelineId>` 查看知识库存储与 QPS。长期保留时可用 `bl usage stats` 与 `bl monitor overview` 周期查看调用量与额度。
3.  **换生成模型对比效果**：用 `bl knowledge service update` 调整生成模型（参数见 `bl knowledge service update --help`），用同一批问题对比答案质量与引用准确性。
4.  **按同样流程处理其他文件夹**：修改 `--file` 指向新文件夹即可，命令结构不变，例如导出的群聊存档、竞品官网快照、产品规格书目录。
5.  **新增资料**：知识库没有增量导入，只有新建一个知识库（旧库保留则同时计费）或整库重建（重新上传、导入并重新计费）两种方式，均需重新确认费用和保留或删除。

<a id="常见问题"></a>

## 常见问题

<a id="accordion-文件超限或大小不确定"></a>

文件超限或大小不确定

大小与批次上限以当前 `bl knowledge doc upload --help` 和[容量与限制](../../application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-specifications.md)为准（当前帮助显示音视频单文件 ≤ 2 GiB，带 `--index-id` 时每次最多 50 个本地媒体文件）。超过上限时先压缩或拆分再上传。

<a id="accordion-上传返回-skipped-或部分文件失败"></a>

上传返回 skipped 或部分文件失败

立即停止，保留已成功部分的 `path` 与 `fileId` 映射，把 `skipped` 明细原样回传；不要整批重传，也不要跳过失败文件继续建库。

<a id="accordion-导入长时间停留在-pending-或-doc-parsing"></a>

导入长时间停留在 PENDING 或 DOC\_PARSING

`PENDING` 表示尚未终态，不是失败也不是就绪。按第 4 步分页取齐全部文件状态后再判断；超出合理等待时间时记录双 ID 与当前状态，不自动延时轮询或重建。

<a id="accordion-提示-provide-doc-id-or-category-id-as-the-data-source"></a>

提示 Provide --doc-id or --category-id as the data source

`create` 命令未指定数据源。传入 `--doc-id` 或 `--category-id`。

<a id="accordion-提示-knowledgetype-and-knowledgescene-do-not-match"></a>

提示 knowledgeType and knowledgeScene do not match

类型与场景未配对。`document` 配 `basic_document_qa`，`multimedia` 配 `basic_multimedia_qa`。

<a id="accordion-回答提示未检索到明确数值"></a>

回答提示未检索到明确数值

这是 RAG 拒答，表示未检索到依据。拒答题被拒答属于正常；正问题被拒答属于验收失败，记录问题、预期、实际回答与来源缺口，不追加调用或换模型救结论。

<a id="accordion-想改切分或补文件"></a>

想改切分或补文件

改切分只能重建库并重新计费；补文件没有增量导入命令，同样走新建或重建。两者都需要重新确认费用和保留或删除。

<a id="accordion-想删库或退出码为-7"></a>

想删库或退出码为 7

按具体 `index-id` 确认后执行 `bl knowledge delete --index-id <pipelineId> --yes`。退出码 7 是 CLI 在请求确认，不是失败；删除不可逆，不删除数据中心文件本身。

<a id="accordion-问答实际花了多少钱"></a>

问答实际花了多少钱

CLI 回执只有调用量与 token 数，没有金额；金额以控制台账单为准。

<a id="accordion-调用报无权限"></a>

调用报无权限

鉴权或权限不足。用 `bl auth status` 复查鉴权，并确认 API Key 具有知识库权限。
