---
source_url: https://help.aliyun.com/zh/model-studio/cli/eval
---

# 模型评测

阿里云百炼 CLI 模型评测命令速查：基线、自定义任务、维度、报告、用例与排行榜。

在终端完成模型评测全流程：创建基线或自定义评测任务、管理评分维度、查看报告与用例、维护排行榜。

> **重要**
>
> 任意命令追加 `--help` 可查看完整参数说明，例如 `bl eval task create --help`。本文命令明细以 bl 2.17.0 为基准核实。

<a id="命令速查"></a>

## 命令速查

<a id="bl-eval-benchmark-list"></a>

### bl eval benchmark list

列出当前地域的基准目录，按类别分组。需要 Console 鉴权。

**语法**

<a id="code-block"></a>

```bash
bl eval benchmark list [--scenario text-generation|vision-understanding] [--category <category>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--scenario <text-generation\|vision-understanding>` | string | 否 | 按评测场景过滤；省略返回全部基准 |
| `--category <category>` | string | 否 | 仅保留指定类别（general、math、code、long\_context、domain、safety）；省略返回全部类别 |

**示例**：列出文本生成场景的基准目录

<a id="code-block-2"></a>

```bash
bl eval benchmark list --scenario text-generation
```

<a id="bl-eval-benchmark-get"></a>

### bl eval benchmark get

按 code 获取单个基准详情（含条目数与层级结构）。需要 Console 鉴权。

**语法**

<a id="code-block-3"></a>

```bash
bl eval benchmark get --benchmark-code <code> [--scenario text-generation|vision-understanding] [--category <category>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--benchmark-code <code>` | string | 是 | 基准 code，例如 mmmlu\_v1 |
| `--scenario <text-generation\|vision-understanding>` | string | 否 | 限定查询场景；省略搜索全部场景 |
| `--category <category>` | string | 否 | 仅保留指定类别；省略返回全部类别 |

**示例**：获取 mmmlu\_v1 基准详情

<a id="code-block-4"></a>

```bash
bl eval benchmark get --benchmark-code mmmlu_v1
```

<a id="bl-eval-baseline-create"></a>

### bl eval baseline create

创建基线评测任务（taskType GRADER\_BENCHMARK）。需要 Console 鉴权。

> **警告**
>
> 该操作会对选定模型运行基准并产生推理 Token 费用。

**语法**

<a id="code-block-5"></a>

```bash
bl eval baseline create --name <name> --target-id <model-id> --scenario <scenario> --benchmark-codes <code,code> [--sample-percent <n>] [options]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--name <name>` | string | 否 | 任务名称 |
| `--target-id <id>` | string | 否 | 待评测模型 ID |
| `--scenario <text-generation\|vision-understanding>` | string | 否 | 基线场景，仅支持 text-generation 和 vision-understanding |
| `--benchmark-codes <code,code>` | string | 否 | 基准 code，逗号分隔（来自 benchmark list） |
| `--benchmark-config <json\|@file>` | string | 否 | 每个基准的下钻层级：{"<code>":\["level/path"\]}；未列出的 code 运行全集 |
| `--sample-percent <n>` | number | 否 | 每个基准采样 1–100%；省略运行全集 |
| `--system-prompt <text>` | string | 否 | 被评测模型的系统提示词 |
| `--system-prompt-file <path>` | string | 否 | 从文件读取系统提示词 |
| `--model-params <json\|@file>` | string | 否 | 推理参数（JSON/YAML 或 @file），原样发送给模型 |
| `--concurrency <n>` | number | 否 | 并发数 1–20；文本和视觉默认 8，图像生成默认 3，视频默认 1 |
| `--config-file <json\|path\|@file>` | string | 否 | JSON/YAML 配置（内联、文件路径或 @file）；显式选项覆盖同名字段 |
| `--yes` | switch | 否 | 确认此高风险操作 |

**示例**：创建文本生成基线任务

<a id="code-block-6"></a>

```bash
bl eval baseline create --name text-baseline --target-id qwen-plus --scenario text-generation --benchmark-codes mmmlu_v1,humaneval_v1 --sample-percent 20
```

<a id="bl-eval-target-list"></a>

### bl eval target list

列出可评测模型或可用裁判模型。需要 Console 鉴权。

**语法**

<a id="code-block-7"></a>

```bash
bl eval target list [--source official|deployed] [--scenario <scenario>] [--capability judge-score|judge-classify] [--name <name>] [--page <n>] [--page-size <n>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--source <official\|deployed>` | string | 否 | official：服务端分页的基础模型；deployed：最多 100 个已部署模型，不分页；省略合并两者 |
| `--scenario <...>` | string | 否 | 仅返回能力匹配该评测场景的模型 |
| `--capability <judge-score\|judge-classify>` | string | 否 | 列出 LLM 维度的裁判模型而非评测对象；忽略 --source |
| `--name <name>` | string | 否 | 按名称过滤（服务端过滤） |
| `--page <n>` | number | 否 | 页码（默认：1） |
| `--page-size <n>` | number | 否 | 每页条数（默认：10） |

**示例**：列出文本生成场景的可评测模型

<a id="code-block-8"></a>

```bash
bl eval target list --scenario text-generation
```

<a id="bl-eval-target-get"></a>

### bl eval target get

获取评测对象的动态推理参数 schema。需要 Console 鉴权。

**语法**

<a id="code-block-9"></a>

```bash
bl eval target get --target-id <id>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--target-id <model-id>` | string | 是 | 模型 ID |

**示例**：获取 qwen-plus 的推理参数 schema

<a id="code-block-10"></a>

```bash
bl eval target get --target-id qwen-plus
```

<a id="bl-eval-dimension-list"></a>

### bl eval dimension list

列出维度组及其最新发布版和当前草稿 ID。需要 Console 鉴权。

**语法**

<a id="code-block-11"></a>

```bash
bl eval dimension list [--name <name>] [--type <type>] [--published] [--page <n>] [--page-size <n>] [--order-by <field>] [--order asc|desc]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--name <name>` | string | 否 | 按名称过滤（服务端过滤） |
| `--type <llm-score\|llm-classify\|rule\|manual>` | string | 否 | 按维度类型过滤 |
| `--published` | switch | 否 | 列出已发布版本而非维度组；用于查找手动维度以添加到任务 |
| `--page <n>` | number | 否 | 页码（默认：1） |
| `--page-size <n>` | number | 否 | 每页条数（默认：10） |
| `--order-by <field>` | string | 否 | 排序字段 |
| `--order <asc\|desc>` | string | 否 | 排序方向 |

**示例**：列出名称包含 quality 的维度组

<a id="code-block-12"></a>

```bash
bl eval dimension list --name quality
```

<a id="bl-eval-dimension-create"></a>

### bl eval dimension create

创建维度组及其首个草稿版本。需要 Console 鉴权。

**语法**

<a id="code-block-13"></a>

```bash
bl eval dimension create --name <name> --type <type> [type options] [--template-code <code>] [--config-file <json|path|@file>] [--description <text>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--name <name>` | string | 否 | 维度组名称（最多 50 字符） |
| `--type <llm-score\|llm-classify\|rule\|manual>` | string | 是 | 维度类型，决定后续类型专属选项 |
| `--judge-target-id <model-id>` | string | 否 | llm-score / llm-classify 的裁判模型 ID |
| `--prompt <text>` | string | 否 | LLM 维度的裁判提示词；与 --prompt-file 互斥 |
| `--prompt-file <path>` | string | 否 | 从文件读取裁判提示词；与 --prompt 互斥 |
| `--pass-labels <a,b>` | string | 否 | llm-classify / manual 的通过标签，逗号分隔 |
| `--fail-labels <a,b>` | string | 否 | llm-classify / manual 的失败标签，逗号分隔 |
| `--min-score <n>` | number | 否 | llm-score / rule 的最小分值；需与 --max-score 同时提供 |
| `--max-score <n>` | number | 否 | llm-score / rule 的最大分值；需与 --min-score 同时提供 |
| `--pass-threshold <n>` | number | 否 | llm-score / rule 在 \[min, max\] 内的通过阈值 |
| `--code <python>` | string | 否 | \--type rule 的 Python 源码；与 --code-file 互斥 |
| `--code-file <path>` | string | 否 | 从文件读取 Python 源码；与 --code 互斥 |
| `--samples <path>` | string | 否 | 样本记录 JSONL 文件；每行成为一个 paramsSamples 输入（最多 100） |
| `--description <text>` | string | 否 | 维度描述 |
| `--template-code <code>` | string | 否 | 从预设模板的 graderConfig 起步；显式选项覆盖其字段 |
| `--config-file <json\|path\|@file>` | string | 否 | JSON/YAML 配置（内联、文件路径或 @file）；显式选项覆盖同名字段 |

**示例**：创建 LLM 评分类维度

<a id="code-block-14"></a>

```bash
bl eval dimension create --name answer-quality --type llm-score --judge-target-id qwen-plus --prompt "Rate the answer." --min-score 0 --max-score 5 --pass-threshold 3
```

<a id="bl-eval-dimension-publish"></a>

### bl eval dimension publish

发布维度组的当前草稿。需要 Console 鉴权。

**语法**

<a id="code-block-15"></a>

```bash
bl eval dimension publish --dimension-id <id> [--version-description <text>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--dimension-id <id>` | number | 是 | 维度版本 ID；组内任意版本 ID 均可用于组级操作 |
| `--version-description <text>` | string | 否 | 版本记录，显示在版本列表中 |

**示例**：发布维度草稿

<a id="code-block-16"></a>

```bash
bl eval dimension publish --dimension-id 123 --version-description "首版评分标准"
```

<a id="bl-eval-task-create"></a>

### bl eval task create

创建自定义评测任务（taskType GRADER），推理在服务端启动。需要 Console 鉴权。

> **警告**
>
> 创建任务会启动模型推理并对被评测模型及 LLM 裁判维度计费。

**语法**

<a id="code-block-17"></a>

```bash
bl eval task create --name <name> --target-id <model-id> --scenario <scenario> (--dataset-id <id> | --result-file <path>) (--dimension-ids <ids> | --dimension-config <json>) [options]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--name <name>` | string | 否 | 评测任务名称（最多 50 字符） |
| `--description <text>` | string | 否 | 任务描述 |
| `--target-id <id>` | string | 否 | 待评测模型 |
| `--scenario <...>` | string | 否 | 评测场景；必须与评测数据集类型匹配 |
| `--dataset-id <id>` | string | 否 | 已发布的评测数据集版本 ID（在线推理） |
| `--result-file <path>` | string | 否 | 已有推理结果（XLS/XLSX，最大 2 MB）用于离线评分；仅限 text-generation |
| `--dimension-ids <id,id>` | string | 否 | 已发布维度版本 ID，逗号分隔 |
| `--dimension-config <json\|@file>` | string | 否 | 模板维度及参数：\[{"type":"template","templateCode":"...","templateParams":{...}}\]；可与 --dimension-ids 组合 |
| `--system-prompt <text>` | string | 否 | 被评测模型的系统提示词 |
| `--system-prompt-file <path>` | string | 否 | 从文件读取系统提示词 |
| `--model-params <json\|@file>` | string | 否 | 推理参数（JSON/YAML 或 @file），原样发送给模型 |
| `--concurrency <n>` | number | 否 | 并发数 1–20；文本和视觉默认 8，图像生成默认 3，视频默认 1 |
| `--samples-per-case <n>` | number | 否 | 每个样本的推理次数；默认 1，最多 20 |
| `--ranking-id <id>` | number | 否 | 创建时加入指定排行榜 |
| `--config-file <json\|path\|@file>` | string | 否 | JSON/YAML 配置（内联、文件路径或 @file）；显式选项覆盖同名字段 |
| `--yes` | switch | 否 | 确认此高风险操作 |

**示例**：创建在线评测任务

<a id="code-block-18"></a>

```bash
bl eval task create --name qa-eval --target-id qwen-plus --scenario text-generation --dataset-id <dataset-id> --dimension-ids 101,102 --concurrency 8 --samples-per-case 3
```

<a id="bl-eval-task-list"></a>

### bl eval task list

列出评测任务。需要 Console 鉴权。

**语法**

<a id="code-block-19"></a>

```bash
bl eval task list [--name <name>] [--status <status>] [--type custom|baseline|legacy-baseline] [--page <n>] [--page-size <n>] [--order-by <field>] [--order asc|desc]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--name <name>` | string | 否 | 按名称过滤（服务端过滤） |
| `--status <WAITING\|RUNNING\|SCORING\|MARKING\|FINISH\|ABORTED\|FAILED>` | string | 否 | 按任务状态过滤 |
| `--type <custom\|baseline\|legacy-baseline>` | string | 否 | 按任务类型过滤；省略列出全部类型 |
| `--page <n>` | number | 否 | 页码（默认：1） |
| `--page-size <n>` | number | 否 | 每页条数（默认：10） |
| `--order-by <field>` | string | 否 | 排序字段 |
| `--order <asc\|desc>` | string | 否 | 排序方向 |

**示例**：列出已完成的自定义评测任务

<a id="code-block-20"></a>

```bash
bl eval task list --type custom --status FINISH --page 1 --page-size 20
```

<a id="bl-eval-task-get"></a>

### bl eval task get

获取评测任务详情；--follow 等待任务完成或进入人工标注阶段。需要 Console 鉴权。

**语法**

<a id="code-block-21"></a>

```bash
bl eval task get --task-id <id> [--follow] [--interval <seconds>] [--poll-timeout <seconds>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--task-id <id>` | number | 是 | 评测任务 ID |
| `--follow` | switch | 否 | 轮询直到 FINISH/ABORTED/FAILED 或 MARKING；Ctrl+C 停止等待并退出 130 |
| `--interval <seconds>` | number | 否 | 轮询间隔秒数（默认：10） |
| `--poll-timeout <seconds>` | number | 否 | 总等待预算秒数（默认：3600）；超时退出 5 |

**示例**：等待评测任务完成

<a id="code-block-22"></a>

```bash
bl eval task get --task-id 123 --follow --interval 10 --poll-timeout 86400
```

<a id="bl-eval-report-get"></a>

### bl eval report get

获取评测报告：任务详情、得分、通过率、各维度统计、坏例与用量。需要 Console 鉴权。

**语法**

<a id="code-block-23"></a>

```bash
bl eval report get --task-id <id>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--task-id <id>` | number | 是 | 评测任务 ID |

**示例**：获取评测报告

<a id="code-block-24"></a>

```bash
bl eval report get --task-id 123
```

<a id="bl-eval-report-compare"></a>

### bl eval report compare

并排比较 2–5 个相同模态的评测任务。需要 Console 鉴权。

**语法**

<a id="code-block-25"></a>

```bash
bl eval report compare --task-ids <id,id>[,id...]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--task-ids <id,id>` | string | 是 | 2–5 个相同模态的任务 ID，逗号分隔 |

**示例**：比较两个评测任务

<a id="code-block-26"></a>

```bash
bl eval report compare --task-ids 101,102
```

<a id="bl-eval-case-list"></a>

### bl eval case list

按推理（sample）或按问题（aggregate pass@k）列出评测用例。需要 Console 鉴权。

**语法**

<a id="code-block-27"></a>

```bash
bl eval case list --task-id <id> [--view sample|aggregate] [--k <n>] [--eval-target-code <code>] [--status <s,s>] [--search-input <text>] [--search-output <text>] [--filters <json>] [--bucket-config-code <code> --bucket-codes <c,c>] [--page <n>] [--page-size <n>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--task-id <id>` | number | 是 | 评测任务 ID |
| `--view <sample\|aggregate>` | string | 否 | sample：每次推理一行；aggregate：每个问题一行（pass@k）。默认 sample |
| `--k <n>` | number | 否 | pass@k；仅 aggregate 视图有效（默认：1） |
| `--bucket-config-code <code>` | string | 否 | bucket apply 返回的分桶配置 code；按分桶过滤 |
| `--bucket-codes <code,code>` | string | 否 | 分桶 code，逗号分隔；OTHER 为系统分桶 |
| `--status <status,status>` | string | 否 | 按用例状态过滤，逗号分隔（仅 sample 视图） |
| `--search-input <text>` | string | 否 | 搜索输入和参考答案（仅 sample 视图） |
| `--search-output <text>` | string | 否 | 搜索模型输出（仅 sample 视图） |
| `--filters <json\|@file>` | string | 否 | 维度过滤器：\[{"fieldName":"<dimension-key>","fieldType":"...","filterOperator":"...","values":\[...\]}\]（仅 sample 视图） |
| `--eval-target-code <code>` | string | 否 | 评测对象 code；省略时从任务详情读取 |
| `--page <n>` | number | 否 | 页码（默认：1） |
| `--page-size <n>` | number | 否 | 每页条数（默认：服务端最大值） |

**示例**：列出失败的评测用例

<a id="code-block-28"></a>

```bash
bl eval case list --task-id 123 --status FAIL --search-input 天气
```

<a id="bl-eval-case-export"></a>

### bl eval case export

将评测用例导出到本地 XLSX 或 JSONL 文件。需要 Console 鉴权。

**语法**

<a id="code-block-29"></a>

```bash
bl eval case export --task-id <id> [--out <path>] [--format xlsx|jsonl] [--eval-target-code <code>] [--view sample|aggregate] [--k <n>] [--bucket-config-code <code> --bucket-codes <c,c>] [--interval <s>] [--poll-timeout <s>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--task-id <id>` | number | 是 | 评测任务 ID |
| `--eval-target-code <code>` | string | 否 | 评测对象 code；省略时从任务详情读取 |
| `--out <path>` | string | 否 | 输出文件；默认为当前目录下的 <task-id>.<format> |
| `--format <xlsx\|jsonl>` | string | 否 | 文件格式（默认：xlsx） |
| `--view <sample\|aggregate>` | string | 否 | sample：每次推理一行；aggregate：每个问题一行（pass@k）。默认 sample |
| `--k <n>` | number | 否 | pass@k；仅 aggregate 视图有效（默认：1） |
| `--bucket-config-code <code>` | string | 否 | bucket apply 返回的分桶配置 code；按分桶过滤 |
| `--bucket-codes <code,code>` | string | 否 | 分桶 code，逗号分隔；OTHER 为系统分桶 |
| `--interval <seconds>` | number | 否 | 轮询间隔秒数（默认：3） |
| `--poll-timeout <seconds>` | number | 否 | 总等待预算秒数（默认：3600）；超时退出 5 |

**示例**：导出评测用例到 XLSX

<a id="code-block-30"></a>

```bash
bl eval case export --task-id 123 --format xlsx --out ./result.xlsx
```

<a id="bl-eval-ranking-create"></a>

### bl eval ranking create

创建绑定维度的排行榜；绑定后维度不可更改。需要 Console 鉴权。

**语法**

<a id="code-block-31"></a>

```bash
bl eval ranking create --name <name> --dimension-ids <id,id> [--description <text>] [--task-ids <id,id>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--name <name>` | string | 是 | 排行榜名称（最多 50 字符） |
| `--description <text>` | string | 否 | 排行榜描述 |
| `--dimension-ids <id,id>` | string | 是 | 用于排名的维度版本 ID，逗号分隔；CLI 自动解析组 code |
| `--task-ids <id,id>` | string | 否 | 任务 ID，逗号分隔 |

**示例**：创建排行榜

<a id="code-block-32"></a>

```bash
bl eval ranking create --name model-quality --dimension-ids 101,102
```

<a id="bl-eval-ranking-list"></a>

### bl eval ranking list

列出排行榜。需要 Console 鉴权。

**语法**

<a id="code-block-33"></a>

```bash
bl eval ranking list [--name <name>] [--dimension-ids <id,id>] [--page <n>] [--page-size <n>] [--order-by <field>] [--order asc|desc]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--name <name>` | string | 否 | 按名称过滤（服务端过滤） |
| `--dimension-ids <id,id>` | string | 否 | 仅返回绑定这些维度 ID 的排行榜 |
| `--page <n>` | number | 否 | 页码（默认：1） |
| `--page-size <n>` | number | 否 | 每页条数（默认：10） |
| `--order-by <field>` | string | 否 | 排序字段 |
| `--order <asc\|desc>` | string | 否 | 排序方向 |

**示例**：列出排行榜

<a id="code-block-34"></a>

```bash
bl eval ranking list --page 1 --page-size 20
```

<a id="bl-eval-ranking-get"></a>

### bl eval ranking get

获取排行榜及其行：每个任务在每个绑定维度上的得分。需要 Console 鉴权。

**语法**

<a id="code-block-35"></a>

```bash
bl eval ranking get --ranking-id <id> [--filters <json>] [--sort <json>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--ranking-id <id>` | number | 是 | 排行榜 ID |
| `--filters <json\|@file>` | string | 否 | 维度过滤器：\[{"dimensionId":101,"operator":"GE","value":80}\]；运算符 GE/LE/GT/LT/EQ |
| `--sort <json>` | string | 否 | 按单个维度排序：{"dimensionId":101,"order":"desc"} |

**示例**：获取排行榜并按维度降序排列

<a id="code-block-36"></a>

```bash
bl eval ranking get --ranking-id 7 --sort '{"dimensionId":101,"order":"desc"}'
```
