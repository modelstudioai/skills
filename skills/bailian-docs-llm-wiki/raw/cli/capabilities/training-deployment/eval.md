---
source_url: https://help.aliyun.com/zh/model-studio/cli/eval
---

# 模型评测

阿里云百炼 CLI 模型评测命令速查：基线、自定义任务、维度、报告、用例与排行榜。

在终端完成模型评测全流程：创建基线或自定义评测任务、管理评分维度、查看报告与用例、维护排行榜。

> **重要**
>
> 任意命令追加 `--help` 可查看完整参数说明，例如 `bl eval task create --help`。本文命令明细以 bl 2.25.0 为基准核实。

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
| `--scenario <text-generation\|vision-understanding>` | string | 否 | 按评测场景过滤；省略时返回当前租户的全部基准 |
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
| `--scenario <text-generation\|vision-understanding\|text-to-image\|image-to-image\|image-to-video-first-frame\|image-to-video-first-last-frame>` | string | 否 | 仅返回能力匹配该评测场景的模型 |
| `--capability <judge-score\|judge-classify>` | string | 否 | 列出 LLM 维度的裁判模型而非评测对象；忽略 --source |
| `--name <name>` | string | 否 | 按名称过滤（服务端过滤） |
| `--page <n>` | number | 否 | 页码，从 1 开始（默认：1） |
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
| `--page <n>` | number | 否 | 页码，从 1 开始（默认：1） |
| `--page-size <n>` | number | 否 | 每页条数（默认：10） |
| `--order-by <field>` | string | 否 | 排序字段，默认由服务端决定 |
| `--order <asc\|desc>` | string | 否 | 排序方向 |

**示例**：列出名称包含 quality 的维度组

<a id="code-block-12"></a>

```bash
bl eval dimension list --name quality
```

<a id="bl-eval-dimension-get"></a>

### bl eval dimension get

按 ID 查询维度版本，或查询同组的其他版本。需要 Console 鉴权。

**语法**

<a id="code-block-13"></a>

```bash
bl eval dimension get --dimension-id <id> [--version-number <n>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--dimension-id <id>` | number | 是 | 维度版本 ID；组级操作可传该组内任一版本的 ID |
| `--version-number <n>` | number | 否 | `--dimension-id` 所属维度组内的版本号 |

**示例**：查询维度版本

<a id="code-block-14"></a>

```bash
bl eval dimension get --dimension-id 123
```

**示例**：查询同组的指定版本

<a id="code-block-15"></a>

```bash
bl eval dimension get --dimension-id 123 --version-number 2
```

带 `--version-number` 时返回 `requested` 与 `version` 两个字段：所传版本的详情，以及该组所选版本的完整配置。

<a id="bl-eval-dimension-create"></a>

### bl eval dimension create

创建维度组及其首个草稿版本。需要 Console 鉴权。

**语法**

<a id="code-block-16"></a>

```bash
bl eval dimension create --name <name> --type <type> [type options] [--template-code <code>] [--config-file <json|path|@file>] [--description <text>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--name <name>` | string | 否 | 维度组名称（最多 50 字符） |
| `--type <llm-score\|llm-classify\|rule\|manual>` | string | 是 | 维度类型，决定后续类型专属选项 |
| `--judge-target-id <model-id>` | string | 否 | llm-score / llm-classify 的裁判模型 ID；可通过 target list --capability 查询 |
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

<a id="code-block-17"></a>

```bash
bl eval dimension create --name answer-quality --type llm-score --judge-target-id qwen-plus --prompt "Rate the answer." --min-score 0 --max-score 5 --pass-threshold 3
```

<a id="bl-eval-dimension-update"></a>

### bl eval dimension update

更新维度组的当前草稿；`--name` 重命名维度组。需要 Console 鉴权。

**语法**

<a id="code-block-18"></a>

```bash
bl eval dimension update --dimension-id <id> [--name <name>] [--description <text>] \
  [--judge-target-id <id>] [--prompt <text>|--prompt-file <path>] \
  [--pass-labels <a,b>] [--fail-labels <a,b>] [--min-score <n> --max-score <n>] \
  [--pass-threshold <n>] [--code <python>|--code-file <path>] [--samples <path>] \
  [--config-file <json|path|@file>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--dimension-id <id>` | number | 是 | 维度版本 ID；组级操作可传该组内任一版本的 ID |
| `--name <name>` | string | 否 | 维度组的新名称（最多 50 字符）；重命名维度组 |
| `--judge-target-id <model-id>` | string | 否 | llm-score / llm-classify 的裁判模型 ID；可通过 target list --capability 查询 |
| `--prompt <text>` | string | 否 | 大模型维度的裁判 Prompt；与 --prompt-file 互斥 |
| `--prompt-file <path>` | string | 否 | 从文件读取裁判 Prompt；与 --prompt 互斥 |
| `--pass-labels <a,b>` | string | 否 | llm-classify / manual 的通过标签，逗号分隔 |
| `--fail-labels <a,b>` | string | 否 | llm-classify / manual 的失败标签，逗号分隔 |
| `--min-score <n>` | number | 否 | llm-score / rule 的最小分；必须与 --max-score 同时提供 |
| `--max-score <n>` | number | 否 | llm-score / rule 的最大分；必须与 --min-score 同时提供 |
| `--pass-threshold <n>` | number | 否 | llm-score / rule 的通过阈值，取值在 \[min, max\] 内 |
| `--code <python>` | string | 否 | \--type rule 的 Python 源码；与 --code-file 互斥 |
| `--code-file <path>` | string | 否 | 从文件读取 Python 源码；与 --code 互斥 |
| `--samples <path>` | string | 否 | 样例 JSONL 文件；每行转为一条 paramsSamples 输入（最多 100 条） |
| `--config-file <json\|path\|@file>` | string | 否 | JSON/YAML 配置（内联、文件路径或 @file）；显式选项覆盖同名字段 |
| `--description <text>` | string | 否 | 新的描述 |

**示例**：重命名维度组

<a id="code-block-19"></a>

```bash
bl eval dimension update --dimension-id 123 --name better-name
```

**示例**：更新裁判 Prompt

<a id="code-block-20"></a>

```bash
bl eval dimension update --dimension-id 123 --prompt "Score 1-5 for helpfulness."
```

**示例**：通过配置文件更新草稿

<a id="code-block-21"></a>

```bash
bl eval dimension update --dimension-id 123 --config-file ./grader-config.json
```

-   `--dimension-id` 可为该组任一版本的 ID，CLI 自动定位当前草稿。
-   显式选项覆盖草稿的 `graderConfig`；`--config-file`（`graderConfig` 对象）整体替换。仅传 `--name` 时只重命名维度组。

<a id="bl-eval-dimension-copy"></a>

### bl eval dimension copy

把一个维度版本复制为新维度组的草稿。需要 Console 鉴权。

**语法**

<a id="code-block-22"></a>

```bash
bl eval dimension copy --dimension-id <id> --name <name> [--description <text>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--dimension-id <id>` | number | 是 | 维度版本 ID；组级操作可传该组内任一版本的 ID |
| `--name <name>` | string | 是 | 新维度组名称（最多 50 字符） |
| `--description <text>` | string | 否 | 新维度组描述；默认沿用来源描述 |

**示例**：复制维度版本为新维度组

<a id="code-block-23"></a>

```bash
bl eval dimension copy --dimension-id 123 --name answer-quality-v2
```

复制得到的是新草稿；对返回的 `dimensionId` 执行 `dimension publish` 才能发布。

<a id="bl-eval-dimension-publish"></a>

### bl eval dimension publish

发布维度组的当前草稿。需要 Console 鉴权。

**语法**

<a id="code-block-24"></a>

```bash
bl eval dimension publish --dimension-id <id> [--version-description <text>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--dimension-id <id>` | number | 是 | 维度版本 ID；组内任意版本 ID 均可用于组级操作 |
| `--version-description <text>` | string | 否 | 版本记录，显示在版本列表中 |

**示例**：发布维度草稿

<a id="code-block-25"></a>

```bash
bl eval dimension publish --dimension-id 123 --version-description "首版评分标准"
```

<a id="bl-eval-dimension-delete"></a>

### bl eval dimension delete

删除整个维度组，包括草稿和全部已发布版本。需要 Console 鉴权。

> **警告**
>
> 该操作会永久删除该维度组及其全部版本，且无法撤销。

**语法**

<a id="code-block-26"></a>

```bash
bl eval dimension delete --dimension-id <id> [--yes]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--dimension-id <id>` | number | 是 | 维度版本 ID；组级操作可传该组内任一版本的 ID |
| `--yes` | switch | 否 | 确认此高风险操作 |

**示例**：删除维度组

<a id="code-block-27"></a>

```bash
bl eval dimension delete --dimension-id 123 --yes
```

维度组仍被引用时服务端会拒绝删除，CLI 原样透传该错误。`--dimension-id` 可为该组任一版本的 ID。

<a id="bl-eval-dimension-version-list"></a>

### bl eval dimension version list

列出维度组的全部版本（草稿和已发布）。需要 Console 鉴权。

**语法**

<a id="code-block-28"></a>

```bash
bl eval dimension version list --dimension-id <id>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--dimension-id <id>` | number | 是 | 维度版本 ID；组级操作可传该组内任一版本的 ID |

**示例**：列出维度组版本

<a id="code-block-29"></a>

```bash
bl eval dimension version list --dimension-id 123
```

<a id="bl-eval-dimension-version-get"></a>

### bl eval dimension version get

查询维度组某个版本的完整配置。需要 Console 鉴权。

**语法**

<a id="code-block-30"></a>

```bash
bl eval dimension version get --dimension-id <id> --version-number <n>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--dimension-id <id>` | number | 是 | 维度版本 ID；组级操作可传该组内任一版本的 ID |
| `--version-number <n>` | number | 是 | `--dimension-id` 所属维度组内的版本号 |

**示例**：查询指定版本的配置

<a id="code-block-31"></a>

```bash
bl eval dimension version get --dimension-id 123 --version-number 1
```

<a id="bl-eval-dimension-version-update"></a>

### bl eval dimension version update

更新维度版本记录。

**语法**

<a id="code-block-32"></a>

```bash
bl eval dimension version update --dimension-id <id> --version-description <text>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--dimension-id <id>` | number | 是 | 维度版本 ID；组级操作可传该组内任一版本的 ID |
| `--version-description <text>` | string | 是 | 版本记录，显示在版本列表中 |

**示例**：更新版本记录

<a id="code-block-33"></a>

```bash
bl eval dimension version update --dimension-id 123 --version-description "首版评分标准"
```

`--dimension-id` 必须是该版本自身的 ID；传 `dimension publish` 或 `dimension version list` 返回的 id。

<a id="bl-eval-dimension-version-restore"></a>

### bl eval dimension version restore

用历史版本的配置覆盖当前草稿。需要 Console 鉴权。

> **警告**
>
> 该操作会用历史版本覆盖当前草稿的配置，草稿中未发布的修改将丢失。

**语法**

<a id="code-block-34"></a>

```bash
bl eval dimension version restore --dimension-id <id> --version-number <n> [--yes]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--dimension-id <id>` | number | 是 | 维度版本 ID；组级操作可传该组内任一版本的 ID |
| `--version-number <n>` | number | 是 | `--dimension-id` 所属维度组内的版本号 |
| `--yes` | switch | 否 | 确认此高风险操作 |

**示例**：恢复历史版本到草稿

<a id="code-block-35"></a>

```bash
bl eval dimension version restore --dimension-id 123 --version-number 2 --yes
```

仅改动草稿，已发布版本不受影响；需再次执行 `dimension publish` 才能发布恢复后的配置。

<a id="bl-eval-dimension-template-list"></a>

### bl eval dimension template list

列出预置评分器模板，或每种类型的编辑器默认模板。需要 Console 鉴权。

**语法**

<a id="code-block-36"></a>

```bash
bl eval dimension template list [--type <type>] [--category <category>] [--name <name>] [--page <n>] [--page-size <n>] | --default
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--type <llm-score\|llm-classify\|rule\|manual>` | string | 否 | 按维度类型筛选 |
| `--category <category>` | string | 否 | 按模板分类筛选，如 GENERAL\_QUALITY |
| `--name <name>` | string | 否 | 按名称筛选（服务端过滤） |
| `--page <n>` | number | 否 | 页码，从 1 开始（默认：1） |
| `--page-size <n>` | number | 否 | 每页条数（默认：10） |
| `--default` | switch | 否 | 改为查询编辑器默认模板（每种类型一条）；忽略筛选和分页 |

**示例**：按维度类型列出模板

<a id="code-block-37"></a>

```bash
bl eval dimension template list --type llm-score
```

**示例**：按分类和名称筛选模板

<a id="code-block-38"></a>

```bash
bl eval dimension template list --category GENERAL_QUALITY --name 相关性
```

**示例**：查询编辑器默认模板

<a id="code-block-39"></a>

```bash
bl eval dimension template list --default
```

<a id="bl-eval-dimension-template-get"></a>

### bl eval dimension template get

查询单个预置评分器模板及其完整 `graderConfig`。需要 Console 鉴权。

**语法**

<a id="code-block-40"></a>

```bash
bl eval dimension template get --template-code <code> [--type <type>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--template-code <code>` | string | 是 | dimension template list 返回的模板编码 |
| `--type <llm-score\|llm-classify\|rule\|manual>` | string | 否 | 把服务端检索范围缩小到一种维度类型 |

**示例**：查询预置模板

<a id="code-block-41"></a>

```bash
bl eval dimension template get --template-code general_quality
```

**示例**：限定维度类型查询预置模板

<a id="code-block-42"></a>

```bash
bl eval dimension template get --template-code general_quality --type llm-score
```

<a id="bl-eval-dimension-optimize"></a>

### bl eval dimension optimize

把简易裁判 Prompt 优化为可直接执行的完整 Prompt（异步）。需要 Console 鉴权。

**语法**

<a id="code-block-43"></a>

```bash
bl eval dimension optimize --type <type> (--prompt <text> | --prompt-file <path>) [--interval <s>] [--poll-timeout <s>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--type <llm-score\|llm-classify>` | string | 是 | Prompt 所属的维度类型 |
| `--prompt <text>` | string | 否 | 待优化的简易 Prompt；与 --prompt-file 互斥 |
| `--prompt-file <path>` | string | 否 | 从文件读取 Prompt；与 --prompt 互斥 |
| `--interval <seconds>` | number | 否 | 轮询间隔，单位秒（默认：2） |
| `--poll-timeout <seconds>` | number | 否 | 总等待时限，单位秒（默认：120）；超时退出 5 |

**示例**：优化简易评分 Prompt

<a id="code-block-44"></a>

```bash
bl eval dimension optimize --type llm-score --prompt "给回答的实用性打分"
```

**示例**：从文件读取待优化 Prompt

<a id="code-block-45"></a>

```bash
bl eval dimension optimize --type llm-classify --prompt-file ./rough-prompt.txt
```

本命令不保存任何内容：优化结果只在 `optimizedPrompt` 中输出；写入文件后可通过 `dimension create --prompt-file` 使用。

<a id="bl-eval-dimension-test"></a>

### bl eval dimension test

用样例试运行评分器，不读写已保存的草稿（异步）。需要 Console 鉴权。

**语法**

<a id="code-block-46"></a>

```bash
bl eval dimension test --dimension-id <id> --samples <path> | --type <type> --config-file <json|path|@file> --samples <path>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--dimension-id <id>` | number | 否 | 试运行该维度版本 ID 已保存的配置 |
| `--type <llm-score\|llm-classify\|rule\|manual>` | string | 否 | 试运行配置的评分器类型；不是筛选条件 |
| `--config-file <json\|path\|@file>` | string | 否 | JSON/YAML 配置（内联、文件路径或 @file）；显式选项覆盖同名字段 |
| `--samples <path>` | string | 是 | 试运行样例 JSONL；每行转为一条 CHATML 输入，键与 Prompt 变量一致 |
| `--interval <seconds>` | number | 否 | 轮询间隔，单位秒（默认：2） |
| `--poll-timeout <seconds>` | number | 否 | 总等待时限，单位秒（默认：120）；超时退出 5 |

**示例**：试运行已保存的维度配置

<a id="code-block-47"></a>

```bash
bl eval dimension test --dimension-id 123 --samples ./grader-samples.jsonl
```

**示例**：用配置文件试运行评分器

<a id="code-block-48"></a>

```bash
bl eval dimension test --type llm-score --config-file ./grader-config.json --samples ./grader-samples.jsonl
```

-   二选一：`--dimension-id`（任一版本 ID；详情提供 `graderType` 和 `graderConfig`）或 `--type` 加 `--config-file`（`graderConfig` 对象）。服务端只执行传入的配置，不保存任何内容。
-   大模型评分器可能拒绝缺少 Prompt 变量的样例；每条失败在其对应的结果条目中单独报告。

<a id="bl-eval-task-create"></a>

### bl eval task create

创建自定义评测任务（taskType GRADER），推理在服务端启动。需要 Console 鉴权。

> **警告**
>
> 创建任务会启动模型推理并对被评测模型及 LLM 裁判维度计费。

**语法**

<a id="code-block-49"></a>

```bash
bl eval task create --name <name> --target-id <model-id> --scenario <scenario> (--dataset-id <id> | --result-file <path>) (--dimension-ids <ids> | --dimension-config <json>) [options]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--name <name>` | string | 否 | 评测任务名称（最多 50 字符） |
| `--description <text>` | string | 否 | 任务描述 |
| `--target-id <id>` | string | 否 | 待评测模型 |
| `--scenario <text-generation\|vision-understanding\|text-to-image\|image-to-image\|image-to-video-first-frame\|image-to-video-first-last-frame>` | string | 否 | 评测场景；必须与评测数据集类型匹配 |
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

<a id="code-block-50"></a>

```bash
bl eval task create --name qa-eval --target-id qwen-plus --scenario text-generation --dataset-id <dataset-id> --dimension-ids 101,102 --concurrency 8 --samples-per-case 3
```

<a id="bl-eval-task-list"></a>

### bl eval task list

列出评测任务。需要 Console 鉴权。

**语法**

<a id="code-block-51"></a>

```bash
bl eval task list [--name <name>] [--status <status>] [--type custom|baseline|legacy-baseline] [--page <n>] [--page-size <n>] [--order-by <field>] [--order asc|desc]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--name <name>` | string | 否 | 按名称过滤（服务端过滤） |
| `--status <WAITING\|RUNNING\|SCORING\|MARKING\|FINISH\|ABORTED\|FAILED>` | string | 否 | 按任务状态过滤 |
| `--type <custom\|baseline\|legacy-baseline>` | string | 否 | 按任务类型过滤；省略时列出全部类型，含旧版基线 |
| `--page <n>` | number | 否 | 页码，从 1 开始（默认：1） |
| `--page-size <n>` | number | 否 | 每页条数（默认：10） |
| `--order-by <field>` | string | 否 | 排序字段，默认由服务端决定 |
| `--order <asc\|desc>` | string | 否 | 排序方向 |

**示例**：列出已完成的自定义评测任务

<a id="code-block-52"></a>

```bash
bl eval task list --type custom --status FINISH --page 1 --page-size 20
```

<a id="bl-eval-task-get"></a>

### bl eval task get

获取评测任务详情；--follow 等待任务完成或进入人工标注阶段。需要 Console 鉴权。

**语法**

<a id="code-block-53"></a>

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

<a id="code-block-54"></a>

```bash
bl eval task get --task-id 123 --follow --interval 10 --poll-timeout 86400
```

<a id="bl-eval-task-rename"></a>

### bl eval task rename

重命名评测任务。需要 Console 鉴权。

**语法**

<a id="code-block-55"></a>

```bash
bl eval task rename --task-id <id> --name <name>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--task-id <id>` | number | 是 | 评测任务 ID |
| `--name <name>` | string | 是 | 任务的新名称（最多 50 字符） |

**示例**：重命名评测任务

<a id="code-block-56"></a>

```bash
bl eval task rename --task-id 123 --name qa-v2
```

<a id="bl-eval-task-abort"></a>

### bl eval task abort

终止运行中的评测任务；WAITING 与终态任务会被拒绝。需要 Console 鉴权。

> **警告**
>
> 终止会停止推理与评分，任务无法恢复。

**语法**

<a id="code-block-57"></a>

```bash
bl eval task abort --task-id <id> [--yes]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--task-id <id>` | number | 是 | 评测任务 ID |
| `--yes` | switch | 否 | 确认此高风险操作 |

**示例**：终止评测任务

<a id="code-block-58"></a>

```bash
bl eval task abort --task-id 123 --yes
```

先读取任务状态；WAITING、FINISH、ABORTED、FAILED 状态不可终止，与控制台一致。

<a id="bl-eval-task-delete"></a>

### bl eval task delete

删除已完成的评测任务及其报告。需要 Console 鉴权。

> **警告**
>
> 该操作会永久删除任务及评测结果，且无法撤销。

**语法**

<a id="code-block-59"></a>

```bash
bl eval task delete --task-id <id> [--yes]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--task-id <id>` | number | 是 | 评测任务 ID |
| `--yes` | switch | 否 | 确认此高风险操作 |

**示例**：删除评测任务

<a id="code-block-60"></a>

```bash
bl eval task delete --task-id 123 --yes
```

仅 FINISH、ABORTED、FAILED 状态可删除。已关联排行榜的任务会被服务端拒绝，请先执行 `ranking task remove`。

<a id="bl-eval-task-dimension-add"></a>

### bl eval task dimension add

为等待人工标注的任务追加已发布的人工维度。需要 Console 鉴权。

**语法**

<a id="code-block-61"></a>

```bash
bl eval task dimension add --task-id <id> --dimension-ids <id,id>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--task-id <id>` | number | 是 | 评测任务 ID |
| `--dimension-ids <id,id>` | string | 是 | 已发布的维度版本 ID，逗号分隔 |

**示例**：为任务追加人工维度

<a id="code-block-62"></a>

```bash
bl eval task dimension add --task-id 123 --dimension-ids 201,202
```

仅接受已发布的人工维度；可用 `dimension list --type manual --published` 查询。

<a id="bl-eval-task-dimension-remove"></a>

### bl eval task dimension remove

从任务移除维度；相关标注被清除，已有分桶失效。需要 Console 鉴权。

> **警告**
>
> 移除维度会删除该维度的评分与人工标注，并使已有分桶配置失效。

**语法**

<a id="code-block-63"></a>

```bash
bl eval task dimension remove --task-id <id> --dimension-ids <id,id> [--yes]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--task-id <id>` | number | 是 | 评测任务 ID |
| `--dimension-ids <id,id>` | string | 是 | 已发布的维度版本 ID，逗号分隔 |
| `--yes` | switch | 否 | 确认此高风险操作 |

**示例**：从任务移除维度

<a id="code-block-64"></a>

```bash
bl eval task dimension remove --task-id 123 --dimension-ids 201 --yes
```

<a id="bl-eval-report-get"></a>

### bl eval report get

获取评测报告：任务详情、得分、通过率、各维度统计、坏例与用量。需要 Console 鉴权。

**语法**

<a id="code-block-65"></a>

```bash
bl eval report get --task-id <id>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--task-id <id>` | number | 是 | 评测任务 ID |

**示例**：获取评测报告

<a id="code-block-66"></a>

```bash
bl eval report get --task-id 123
```

<a id="bl-eval-report-compare"></a>

### bl eval report compare

并排比较 2–5 个相同模态的评测任务。需要 Console 鉴权。

**语法**

<a id="code-block-67"></a>

```bash
bl eval report compare --task-ids <id,id>[,id...]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--task-ids <id,id>` | string | 是 | 2–5 个相同模态的任务 ID，逗号分隔 |

**示例**：比较两个评测任务

<a id="code-block-68"></a>

```bash
bl eval report compare --task-ids 101,102
```

<a id="bl-eval-case-list"></a>

### bl eval case list

按推理（sample）或按问题（aggregate pass@k）列出评测用例。需要 Console 鉴权。

**语法**

<a id="code-block-69"></a>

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
| `--page <n>` | number | 否 | 页码，从 1 开始（默认：1） |
| `--page-size <n>` | number | 否 | 每页条数（默认：服务端最大值） |

**示例**：列出失败的评测用例

<a id="code-block-70"></a>

```bash
bl eval case list --task-id 123 --status FAIL --search-input 天气
```

<a id="bl-eval-case-get"></a>

### bl eval case get

查询单个 Case：逐次采样行的完整内容，或一道题的全部采样。需要 Console 鉴权。

**语法**

<a id="code-block-71"></a>

```bash
bl eval case get --view sample --case-code <code> [--no-realtime] | --view aggregate --task-id <id> --eval-target-code <code> --eval-data-code <code>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--view <sample\|aggregate>` | string | 否 | sample 为逐次采样；aggregate 为按题聚合（pass@k）。默认 sample |
| `--task-id <id>` | number | 否 | 任务 ID（聚合视图） |
| `--case-code <code>` | string | 否 | 逐次采样行 code（evalOutputCode），来自 case list --view sample |
| `--no-realtime` | switch | 否 | 不刷新媒体短期 URL（默认刷新） |
| `--eval-target-code <code>` | string | 否 | 评测对象编码（聚合视图） |
| `--eval-data-code <code>` | string | 否 | 题目编码（evalDataCode），来自 case list --view aggregate |

**示例**：查询逐次采样行的完整内容

<a id="code-block-72"></a>

```bash
bl eval case get --view sample --case-code <code>
```

**示例**：查询一道题的全部采样

<a id="code-block-73"></a>

```bash
bl eval case get --view aggregate --task-id 123 --eval-target-code <code> --eval-data-code <code>
```

逐次采样视图需要 `--case-code`；聚合视图需要 `--task-id`、`--eval-target-code` 与 `--eval-data-code`。

<a id="bl-eval-case-export"></a>

### bl eval case export

将评测用例导出到本地 XLSX 或 JSONL 文件。需要 Console 鉴权。

**语法**

<a id="code-block-74"></a>

```bash
bl eval case export --task-id <id> [--out <path>] [--format xlsx|jsonl] [--eval-target-code <code>] [--view sample|aggregate] [--k <n>] [--bucket-config-code <code> --bucket-codes <c,c>] [--interval <s>] [--poll-timeout <s>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--task-id <id>` | number | 是 | 评测任务 ID |
| `--eval-target-code <code>` | string | 否 | 评测对象 code；省略时从任务详情读取（target-<modelId>） |
| `--out <path>` | string | 否 | 输出文件；默认为当前目录下的 <task-id>.<format> |
| `--format <xlsx\|jsonl>` | string | 否 | 文件格式（默认：xlsx） |
| `--view <sample\|aggregate>` | string | 否 | sample：每次推理一行；aggregate：每个问题一行（pass@k）。默认 sample |
| `--k <n>` | number | 否 | pass@k；仅 aggregate 视图有效（默认：1） |
| `--bucket-config-code <code>` | string | 否 | bucket apply 返回的分桶配置 code；按分桶过滤 |
| `--bucket-codes <code,code>` | string | 否 | 分桶 code，逗号分隔；OTHER 为系统分桶 |
| `--interval <seconds>` | number | 否 | 轮询间隔秒数（默认：3） |
| `--poll-timeout <seconds>` | number | 否 | 总等待预算秒数（默认：3600）；超时退出 5 |

**示例**：导出评测用例到 XLSX

<a id="code-block-75"></a>

```bash
bl eval case export --task-id 123 --format xlsx --out ./result.xlsx
```

<a id="bl-eval-case-save-dataset"></a>

### bl eval case save-dataset

把评测 Case 回流为平台数据集（评测集或训练集）。需要 Console 鉴权。

> **警告**
>
> 该操作会在平台数据集库中新建一个数据集版本。

**语法**

<a id="code-block-76"></a>

```bash
bl eval case save-dataset --task-id <id> --name <dataset-name> [--dataset-type eval|eval-chatml|train] [--eval-target-code <code>] [--view sample|aggregate] [--k <n>] [--bucket-config-code <code> --bucket-codes <c,c>] [--interval <s>] [--poll-timeout <s>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--task-id <id>` | number | 是 | 评测任务 ID |
| `--eval-target-code <code>` | string | 否 | 评测对象编码；省略时从任务详情读取（target-<modelId>） |
| `--name <name>` | string | 是 | 新评测集名称（最多 50 字符） |
| `--dataset-type <eval\|eval-chatml\|train>` | string | 否 | 回流的数据集类型，默认 eval；eval-chatml 仅文本生成可用 |
| `--view <sample\|aggregate>` | string | 否 | sample 为逐次采样；aggregate 为按题聚合（pass@k）。默认 sample |
| `--k <n>` | number | 否 | pass@k 的 k；仅聚合视图可用（默认：1） |
| `--bucket-config-code <code>` | string | 否 | bucket apply 返回的分桶配置编码；按桶筛选 |
| `--bucket-codes <code,code>` | string | 否 | 逗号分隔的桶编码；OTHER 为系统桶 |
| `--interval <seconds>` | number | 否 | 轮询间隔，单位秒（默认：3） |
| `--poll-timeout <seconds>` | number | 否 | 总等待时限，单位秒（默认：3600）；超时退出 5 |
| `--yes` | switch | 否 | 确认此高风险操作 |

**示例**：把评测用例保存为训练集

<a id="code-block-77"></a>

```bash
bl eval case save-dataset --task-id 123 --name hard-cases --dataset-type train
```

**示例**：按分桶结果保存评测集

<a id="code-block-78"></a>

```bash
bl eval case save-dataset --task-id 123 --name hard-eval --bucket-config-code <code> --bucket-codes <bucket-code>
```

`datasetType` 由任务场景与 `--dataset-type` 换算：eval（默认）、eval-chatml（仅文本生成）或 train。输出原样保留服务端字段；`datasetId` 与 `datasetName` 由服务端返回时透传。WAITING 与旧版基线任务不可回流。

<a id="bl-eval-annotation-set"></a>

### bl eval annotation set

提交单条采样的人工标注。需要 Console 鉴权。

**语法**

<a id="code-block-79"></a>

```bash
bl eval annotation set --case-code <code> --labels <json|@file>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--case-code <code>` | string | 是 | 逐次采样行 code（evalOutputCode），来自 case list --view sample |
| `--labels <json\|@file>` | string | 是 | 维度标注 {"<dimension-key>": "<value>"}；键为任务 columnConfig.graderColumns\[\].key |

**示例**：为单条采样提交标注

<a id="code-block-80"></a>

```bash
bl eval annotation set --case-code <code> --labels '{"<dimension-key>": "Pass"}'
```

**示例**：从文件读取标注

<a id="code-block-81"></a>

```bash
bl eval annotation set --case-code <code> --labels @labels.json
```

单样本多次推理时每条采样各有一个 code，需逐个标注；多条请用 `annotation import`。

<a id="bl-eval-annotation-import"></a>

### bl eval annotation import

从 JSONL 文件批量导入人工标注，每行一个 `{case_code, labels}`。需要 Console 鉴权。

> **警告**
>
> 每行都会覆盖对应 Case 的已有标注；失败的行保留原标注。

**语法**

<a id="code-block-82"></a>

```bash
bl eval annotation import --file <labels.jsonl|-> [--yes]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--file <path\|->` | string | 是 | JSONL 文件或标准输入：{"case\_code": "<code>", "labels": {"<dimension-key>": "Pass"}} |
| `--yes` | switch | 否 | 确认此高风险操作 |

**示例**：从 JSONL 文件导入人工标注

<a id="code-block-83"></a>

```bash
bl eval annotation import --file ./labels.jsonl
```

-   部分失败也会处理完全部行，输出成功/失败数量、每条失败及服务端错误；存在失败时退出码非零。
-   逐行顺序提交；失败的行保留原标注，重跑同一文件即可重试。

<a id="bl-eval-bucket-apply"></a>

### bl eval bucket apply

为已完成任务应用整套分桶配置，并等待生效。需要 Console 鉴权。

> **警告**
>
> 应用会覆盖该视图的整套分桶配置，原有分桶失效。

**语法**

<a id="code-block-84"></a>

```bash
bl eval bucket apply --task-id <id> --config-file <json|path|@file> [--view sample|aggregate] [--k <n>] [--eval-target-code <code>] [--interval <s>] [--poll-timeout <s>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--task-id <id>` | number | 是 | 评测任务 ID |
| `--config-file <json\|path\|@file>` | string | 是 | 分桶配置 {"buckets":\[{"bucketName":"...","conditions":\[{"dimensionKey":"...","operator":"FAIL"}\]}\]}；order 按数组顺序填写 |
| `--view <sample\|aggregate>` | string | 否 | sample 为逐次采样；aggregate 为按题聚合（pass@k）。默认 sample |
| `--k <n>` | number | 否 | pass@k 的 k；仅聚合视图可用（默认：1） |
| `--eval-target-code <code>` | string | 否 | 评测对象编码；省略时从任务详情读取 |
| `--interval <seconds>` | number | 否 | 轮询间隔，单位秒（默认：3） |
| `--poll-timeout <seconds>` | number | 否 | 总等待时限，单位秒（默认：600）；超时退出 5 |
| `--yes` | switch | 否 | 确认此高风险操作 |

**示例**：为任务应用逐次采样分桶

<a id="code-block-85"></a>

```bash
bl eval bucket apply --task-id 123 --config-file ./buckets.json --view sample
```

**示例**：为任务应用聚合视图分桶

<a id="code-block-86"></a>

```bash
bl eval bucket apply --task-id 123 --config-file ./buckets.json --view aggregate --k 3
```

-   仅评测完成的任务可用（服务端校验）。逐次采样视图条件用 PASS/FAIL；聚合视图用 BETWEEN 配合 min/max 与 pass@k。dimensionKey 来自 `task get` 的 columnConfig.graderColumns\[\].key。“其他”桶由服务端生成。
-   输出为 getEvalBucketConfig 终态：bucketConfigCode、status、processedCount/totalCount 及 buckets\[\].bucketCode（供 `case export --bucket-codes` 使用）。

<a id="bl-eval-bucket-clear"></a>

### bl eval bucket clear

按配置编码清空某视图当前生效的分桶配置。需要 Console 鉴权。

> **警告**
>
> 该操作会移除该配置的全部分桶；按这些桶编码筛选 Case 将失效。

**语法**

<a id="code-block-87"></a>

```bash
bl eval bucket clear --bucket-config-code <code> [--yes]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--bucket-config-code <code>` | string | 是 | bucket apply 返回的分桶配置编码 |
| `--yes` | switch | 否 | 确认此高风险操作 |

**示例**：清空分桶配置

<a id="code-block-88"></a>

```bash
bl eval bucket clear --bucket-config-code <code> --yes
```

没有单桶删除：apply 覆盖整套配置，clear 删除整套；要调整分桶请重新执行 `bucket apply`。

<a id="bl-eval-ranking-create"></a>

### bl eval ranking create

创建绑定维度的排行榜；绑定后维度不可更改。需要 Console 鉴权。

**语法**

<a id="code-block-89"></a>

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

<a id="code-block-90"></a>

```bash
bl eval ranking create --name model-quality --dimension-ids 101,102
```

<a id="bl-eval-ranking-list"></a>

### bl eval ranking list

列出排行榜。需要 Console 鉴权。

**语法**

<a id="code-block-91"></a>

```bash
bl eval ranking list [--name <name>] [--dimension-ids <id,id>] [--page <n>] [--page-size <n>] [--order-by <field>] [--order asc|desc]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--name <name>` | string | 否 | 按名称过滤（服务端过滤） |
| `--dimension-ids <id,id>` | string | 否 | 仅返回绑定这些维度 ID 的排行榜 |
| `--page <n>` | number | 否 | 页码，从 1 开始（默认：1） |
| `--page-size <n>` | number | 否 | 每页条数（默认：10） |
| `--order-by <field>` | string | 否 | 排序字段，默认由服务端决定 |
| `--order <asc\|desc>` | string | 否 | 排序方向 |

**示例**：列出排行榜

<a id="code-block-92"></a>

```bash
bl eval ranking list --page 1 --page-size 20
```

<a id="bl-eval-ranking-get"></a>

### bl eval ranking get

获取排行榜及其行：每个任务在每个绑定维度上的得分。需要 Console 鉴权。

**语法**

<a id="code-block-93"></a>

```bash
bl eval ranking get --ranking-id <id> [--filters <json>] [--sort <json>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--ranking-id <id>` | number | 是 | 排行榜 ID |
| `--filters <json\|@file>` | string | 否 | 维度过滤器：\[{"dimensionId":101,"operator":"GE","value":80}\]；运算符 GE/LE/GT/LT/EQ |
| `--sort <json>` | string | 否 | 按单个维度排序：{"dimensionId":101,"order":"desc"} |

**示例**：获取排行榜并按维度降序排列

<a id="code-block-94"></a>

```bash
bl eval ranking get --ranking-id 7 --sort '{"dimensionId":101,"order":"desc"}'
```

<a id="bl-eval-ranking-task-add"></a>

### bl eval ranking task add

把已有任务加入排行榜。需要 Console 鉴权。

**语法**

<a id="code-block-95"></a>

```bash
bl eval ranking task add --ranking-id <id> --task-ids <id,id>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--ranking-id <id>` | number | 是 | 排行榜 ID |
| `--task-ids <id,id>` | string | 是 | 任务 ID，逗号分隔 |

**示例**：把任务加入排行榜

<a id="code-block-96"></a>

```bash
bl eval ranking task add --ranking-id 7 --task-ids 1001,1002
```

任务须与排行榜维度一致；约束由服务端校验，错误原样透传。

<a id="bl-eval-ranking-task-remove"></a>

### bl eval ranking task remove

从排行榜移除任务；任务本身保留。需要 Console 鉴权。

> **警告**
>
> 这些任务将从该排行榜消失；如不再需要请用 task delete 删除任务。

**语法**

<a id="code-block-97"></a>

```bash
bl eval ranking task remove --ranking-id <id> --task-ids <id,id> [--yes]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--ranking-id <id>` | number | 是 | 排行榜 ID |
| `--task-ids <id,id>` | string | 是 | 任务 ID，逗号分隔 |
| `--yes` | switch | 否 | 确认此高风险操作 |

**示例**：从排行榜移除任务

<a id="code-block-98"></a>

```bash
bl eval ranking task remove --ranking-id 7 --task-ids 1001 --yes
```

<a id="bl-eval-ranking-delete"></a>

### bl eval ranking delete

删除排行榜；已绑定的任务保留。需要 Console 鉴权。

> **警告**
>
> 该操作会删除排行榜；已绑定的评测任务不会被删除。

**语法**

<a id="code-block-99"></a>

```bash
bl eval ranking delete --ranking-id <id> [--yes]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--ranking-id <id>` | number | 是 | 排行榜 ID |
| `--yes` | switch | 否 | 确认此高风险操作 |

**示例**：删除排行榜

<a id="code-block-100"></a>

```bash
bl eval ranking delete --ranking-id 7 --yes
```
