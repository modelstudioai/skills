---
source_url: https://help.aliyun.com/zh/model-studio/cli/usage-quota
---

# 用量与配额

阿里云百炼 CLI 用量与费用查询、免费额度、限流管理、模型权限与 Token Plan 的命令速查。

在终端查询模型用量与费用、管理免费额度用完即停、限流与模型权限，以及 Token Plan 席位。

> **重要**
>
> 任意命令追加 `--help` 可查看完整参数说明，例如 `bl usage overview --help`。用量、费用与免费额度命令以 bl 2.27.1 为基准核实；限流、模型权限与 Token Plan 命令以 bl 2.8.0 为基准核实。

<a id="用量统计"></a>

## 用量统计

模型用量和费用查询使用 OpenAPI 凭证：阿里云 OAuth，或 AK/SK（`--access-key-id`、`--access-key-secret`，可选 `--security-token`，也可通过 `ALIBABA_CLOUD_ACCESS_KEY_ID`、`ALIBABA_CLOUD_ACCESS_KEY_SECRET`、`ALIBABA_CLOUD_SECURITY_TOKEN` 环境变量提供）。免费额度命令使用控制台登录凭证。

**通用查询参数**

以下参数适用于用量查询命令；账单查询命令除特别说明外同样适用。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--days <n>` | string | 否 | 含今天的自然日数（分钟默认 1 天，小时和天默认 7 天）。不能与 `--start`、`--end` 或月粒度同时使用 |
| `--start <time>` | string | 否 | 起点（含，格式与 `--granularity` 一致）。模型用量最早可查 2026-09-01 |
| `--end <time>` | string | 否 | 终点（含）。分段时从下一个时间点续查。起止时间按粒度使用 `YYYY-MM`、`YYYY-MM-DD`、`YYYY-MM-DD HH` 或 `YYYY-MM-DD HH:mm` |
| `--granularity <minute\|hour\|day\|month>` | string | 否 | 时间粒度（默认：day）。单次最多 1440 分钟、168 小时、31 天或 12 个月 |
| `--api-key-id <id,...>` | string | 否 | 按 API Key ID 筛选，逗号分隔。候选值通过 `bl usage dimensions --dimension api-key-id` 查询，账单命令使用 `bl billing dimensions` |
| `--inference-type <online\|batch>` | string | 否 | 推理类型：online（在线推理）或 batch（离线批量推理）。用量查询默认 online，账单查询默认包含全部类型 |
| `--business-region <code,...>` | string | 否 | 业务地域筛选，逗号分隔。候选值通过 `bl usage dimensions --dimension business-region` 查询 |
| `--service-site <code,...>` | string | 否 | 服务区域筛选，逗号分隔。候选值通过 `bl usage dimensions --dimension service-site` 查询 |
| `--call-source <code,...>` | string | 否 | 调用来源筛选，逗号分隔。候选值通过 `bl usage dimensions --dimension call-source` 查询 |
| `--region-id <cn-beijing\|ap-southeast-1\|us-east-1>` | string | 否 | ModelStudio OpenAPI 地域（环境变量：`BAILIAN_MODELSTUDIO_REGION`）。使用 OAuth 时需与当前配置的地域一致；预发请设置 `BAILIAN_PRE=1`，不要使用 `cn-hangzhou` |
| `--workspace-id <id>` | string | 否 | 显式业务空间筛选；省略时查询全部可见业务空间 |

分页命令的 JSON 输出包含 `pagination`（`page`、`pageSize`、`total`、`totalPages`、`hasMore`）。

<a id="bl-usage-overview"></a>

### bl usage overview

查询筛选范围内的模型用量合计。需要 OpenAPI 凭证。

**语法**

<a id="code-block"></a>

```bash
bl usage overview [--model <code,...>] [query flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <code,...>` | string | 否 | 模型 Code，逗号分隔 |

**示例**：查询最近 7 天指定模型的用量合计

<a id="code-block-2"></a>

```bash
bl usage overview --days 7 --model qwen-plus
```

-   模型用量从 2026-09-01 起可查。显式传入更早的 `--start` 时命令报错，并按粒度给出可执行的 `--start`/`--end` 重试建议；`--days` 跨过该日期时自动调整起止范围并在输出中提示；区间完全早于该日期时返回错误，可在费用与成本的账单明细中筛选百炼查看更早的计费用量和金额。
-   起止时间均包含在内，分段时下一段从上一段终点的下一个时间点开始。分钟、小时、天、月的单次上限分别为 1440 分钟、168 小时、31 天和 12 个月；超过上限时按原粒度分段查询。按小时或分钟分段时，跨夏令时切换的区间不会误算。

<a id="bl-usage-models"></a>

### bl usage models

分页查询各模型的用量。需要 OpenAPI 凭证。

**语法**

<a id="code-block-3"></a>

```bash
bl usage models [--model <code,...>] [--model-category <category,...>] [--page <n>] [--page-size <n>] [query flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <code,...>` | string | 否 | 模型 Code，逗号分隔 |
| `--model-category <category,...>` | string | 否 | 模型分类筛选，逗号分隔 |
| `--page <n>` | number | 否 | 页码，从 1 开始（默认：1） |
| `--page-size <n>` | number | 否 | 每页条数（默认：20，最大：50） |

**示例**：查询最近 7 天文本模型的用量列表

<a id="code-block-4"></a>

```bash
bl usage models --days 7 --model-category Text --page-size 20 --output json
```

<a id="bl-usage-trend"></a>

### bl usage trend

查询用量指标随时间的变化趋势。需要 OpenAPI 凭证。

**语法**

<a id="code-block-5"></a>

```bash
bl usage trend [--model <code,...>] [--metric <metric>] [--group-by <dimension>] [query flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--metric <metric>` | string | 否 | 趋势指标：call-count、token、image-count、media-duration、speech-synthesis-character、voice-replica-count、tool-call-count、pdf-page-count。在线推理默认 call-count，离线批量推理默认使用首个可用且非 call-count 的指标 |
| `--group-by <dimension>` | string | 否 | 分组维度：model、api-key-id、workspace、business-region、service-site（默认：model） |
| `--model <code,...>` | string | 否 | 模型 Code，逗号分隔 |

**示例**：按工作空间查看最近 7 天的 Token 用量趋势

<a id="code-block-6"></a>

```bash
bl usage trend --days 7 --metric token --group-by workspace
```

<a id="bl-usage-breakdown"></a>

### bl usage breakdown

查询单个模型的用量明细。需要 OpenAPI 凭证。

**语法**

<a id="code-block-7"></a>

```bash
bl usage breakdown --model <code> [--section <section>] [--group-by <dimension>] [--metric <metric>] [--context-length <value>] [--quantity-unit <value>] [query flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <code>` | string | 是 | 模型 Code；候选值通过 `bl usage dimensions --dimension model` 查询 |
| `--section <summary\|model-usage\|tool-usage\|call-count\|all>` | string | 否 | 输出章节（默认：all） |
| `--group-by <amount-type\|api-key-id\|workspace\|business-region\|service-site>` | string | 否 | 对模型、工具和调用次数趋势分组（默认：amount-type） |
| `--metric <call-count\|token\|image-count\|media-duration\|speech-synthesis-character\|voice-replica-count\|tool-call-count\|pdf-page-count>` | string | 否 | 指标，应用于匹配的章节。模型用量默认跟随概览中首个有数据的指标（回退：token）；调用次数使用 call-count，工具用量使用 tool-call-count 或 pdf-page-count |
| `--context-length <value>` | string | 否 | model-usage 章节的上下文长度筛选；候选值通过 `bl usage dimensions --dimension context-length --model <code>` 查询 |
| `--quantity-unit <value>` | string | 否 | tool-usage 章节的用量单位筛选；候选值通过 `bl usage dimensions --dimension quantity-unit --model <code>` 查询 |

**示例**：查看指定模型最近 7 天的用量明细

<a id="code-block-8"></a>

```bash
bl usage breakdown --model qwen-plus --days 7 --output json
```

**示例**：按工作空间查看指定模型的调用次数

<a id="code-block-9"></a>

```bash
bl usage breakdown --model qwen-plus --section call-count --group-by workspace
```

<a id="bl-usage-dimensions"></a>

### bl usage dimensions

列出用量筛选维度的候选值。需要 OpenAPI 凭证。

**语法**

<a id="code-block-10"></a>

```bash
bl usage dimensions --dimension <dimension> [--model <code,...>] [query flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--dimension <api-key-id\|model\|workspace\|business-region\|service-site\|call-source\|inference-type\|model-category\|context-length\|quantity-unit>` | string | 是 | 要列出候选值的维度 |
| `--model <code,...>` | string | 否 | 可选模型筛选，适用于 context-length 和 quantity-unit |

**示例**：列出可用的 API Key ID

<a id="code-block-11"></a>

```bash
bl usage dimensions --dimension api-key-id --days 7
```

**示例**：列出指定模型支持的上下文长度

<a id="code-block-12"></a>

```bash
bl usage dimensions --dimension context-length --model qwen-plus --days 7
```

<a id="bl-usage-token-plan"></a>

### bl usage token-plan

查看 Token Plan 配额使用情况，显示月度配额的使用比例和重置时间。

**语法**

<a id="code-block-13"></a>

```bash
bl usage token-plan [flags]
```

该命令仅支持全局参数。

**示例**：查看 Token Plan 配额使用情况并输出 JSON

<a id="code-block-14"></a>

```bash
bl usage token-plan --output json
```

-   展示接口返回的全部配额窗口。
-   JSON 输出包含 `hasQuotaData`，用于区分没有配额数据与正常结果。

<a id="bl-usage-coding-plan"></a>

### bl usage coding-plan

查看 Coding Plan 配额使用情况。

**语法**

<a id="code-block-15"></a>

```bash
bl usage coding-plan [flags]
```

该命令仅支持全局参数。

**示例**：查看 Coding Plan 配额使用情况并输出 JSON

<a id="code-block-16"></a>

```bash
bl usage coding-plan --output json
```

<a id="bl-token-plan-harness-quota"></a>

### bl token-plan harness-quota

查看 Token Plan harness 权益额度用量。

**语法**

<a id="code-block-17"></a>

```bash
bl token-plan harness-quota [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--type <type>` | string | 否 | 按类型筛选 harness 列表：official\_tool、infrastructure |

**示例**：按类型筛选并查看 harness 权益额度用量

<a id="code-block-18"></a>

```bash
bl token-plan harness-quota --type official_tool
```

<a id="bl-usage-analyze"></a>

### bl usage analyze

用一次付费 Chat 请求分析在线模型用量。需要 API Key；实时查询还需 OpenAPI 凭证。本命令使用独立查询参数，不适用上方通用查询参数。

**语法**

<a id="code-block-19"></a>

```bash
bl usage analyze [--days <n> | --start <date> --end <date> | --input <file|->] [--question <text>] [--analysis-model <model>] [--report <file.html|file.pdf>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--days <n>` | string | 否 | 近 1–31 个完整自然日（UTC+8，默认 7），与上一周期对比 |
| `--start <YYYY-MM-DD>` | string | 否 | 起始日期（含当日） |
| `--end <YYYY-MM-DD>` | string | 否 | 结束日期（含当日） |
| `--model <code,...>` | string | 否 | 筛选查询的模型，逗号分隔 |
| `--workspace-id <id>` | string | 否 | 显式业务空间筛选；省略时查询全部可见业务空间 |
| `--api-key-id <id,...>` | string | 否 | 按 API Key ID 筛选，逗号分隔。候选值通过 `bl usage dimensions --dimension api-key-id` 查询 |
| `--region-id <cn-beijing\|ap-southeast-1\|us-east-1>` | string | 否 | ModelStudio OpenAPI 地域（环境变量：`BAILIAN_MODELSTUDIO_REGION`）。使用 OAuth 时需与 Profile 地域一致；预发请设置 `BAILIAN_PRE=1`，不要使用 `cn-hangzhou` |
| `--group-by <workspace\|api-key-id>` | string | 否 | 按匿名化的工作空间或 API Key 细分趋势 |
| `--analysis-model <model>` | string | 否 | 用于分析的 Chat 模型（默认：qwen4-max，独立于文本模型） |
| `--question <text>` | string | 否 | 发送给 Chat 的问题，不要包含敏感信息 |
| `--input <file\|->` | string | 否 | 复用查询 JSON（文件或标准输入），不发起 OpenAPI 读取 |
| `--report <file.html\|file.pdf>` | string | 否 | 将可视化报告保存为新文件，不覆盖已有文件；生成 PDF 需本机 Chrome 或 Chromium（Windows 支持 Edge） |
| `--api-key <key>` | string | 否 | API Key |
| `--base-url <url>` | string | 否 | API 基础地址 |
| `--access-key-id <key>` | string | 否 | 阿里云 AccessKey ID（环境变量：`ALIBABA_CLOUD_ACCESS_KEY_ID`） |
| `--access-key-secret <key>` | string | 否 | 阿里云 AccessKey Secret（环境变量：`ALIBABA_CLOUD_ACCESS_KEY_SECRET`） |
| `--security-token <token>` | string | 否 | 阿里云 STS Security Token（环境变量：`ALIBABA_CLOUD_SECURITY_TOKEN`） |

**示例**：预览近 7 天的分析计划

<a id="code-block-20"></a>

```bash
bl usage analyze --days 7 --dry-run
```

**示例**：询问近 7 天变化最大的因素

<a id="code-block-21"></a>

```bash
bl usage analyze --days 7 --question "What changed the most?"
```

**示例**：离线复用查询 JSON 并输出 JSON 结果

<a id="code-block-22"></a>

```bash
bl usage analyze --input - --output json
```

**示例**：生成 HTML 报告

<a id="code-block-23"></a>

```bash
bl usage analyze --days 7 --report analysis.html
```

-   一次 Chat 请求会将聚合统计（标签已脱敏）和问题发送到配置的模型端点，可能产生推理费用。
-   使用 `--report` 时 qwen4-max 使用思考模式，输出为文件回执和本地模型别名键，请对照查询结果核对模型结论。
-   分析默认模型独立于 `default_text_model`；JSON 结论会引用证据，建议的检查项不会自动执行。
-   部分解读未通过核验时不再整份失败：仅省略未核验语句，其余结论、数据与图表保留；JSON 的 `status` 为 `partial`（全部通过时为 `ok`），使用 `--report` 时 `issues` 列出省略原因。
-   实时查询需要 OpenAPI 凭证；`--input` 接受按日用量 overview/models/trend JSON，或同时包含 `usage`、`billing`、`previousUsage`、`previousBilling` 的组合；请传入完整模型列表。

<a id="费用账单"></a>

## 费用账单

费用查询命令使用 OpenAPI 凭证，并支持通用查询参数。以下账单筛选参数适用于对应命令：

| 参数 | 类型 | 必填 | 适用命令 | 说明 |
| --- | --- | --- | --- | --- |
| `--maas-type` | string | 否 | overview、trend、breakdown、details、export、dimensions | 产品类型筛选：overview、trend、breakdown 支持 inference、training；details、export、dimensions 另支持 model\_units（DTU）与 capacity\_reserved（PTU） |
| `--base-model <code,...>` | string | 否 | overview、trend、details、export、dimensions | 基础模型筛选，逗号分隔。候选值通过 `bl billing dimensions --dimension base-model` 查询 |
| `--fee-type <billing\|subscription>` | string | 否 | overview、trend、details、export、dimensions | 费用类型筛选 |
| `--charge-type <postpaid\|prepaid>` | string | 否 | overview、trend、details、export、dimensions | 付费类型筛选 |
| `--article-code <code,...>` | string | 否 | overview、trend、details、export、dimensions | 商品 Code 筛选，逗号分隔。候选值通过 `bl billing dimensions --dimension article-code` 查询 |
| `--model <code,...>` | string | 否 | details、export；breakdown 为必填 | 推理或 DTU 的模型 Code，逗号分隔。候选值通过 `bl billing dimensions --dimension model-name` 查询；训练或 PTU 使用 `--base-model` |
| `--res-code <code,...>` | string | 否 | details、export、breakdown | 计费项筛选，逗号分隔。候选值通过 `bl billing dimensions --dimension res-code` 查询 |
| `--amount-type <code,...>` | string | 否 | breakdown | 规格或用量类型筛选，逗号分隔。候选值通过 `bl billing dimensions --dimension amount-type` 查询 |

<a id="bl-billing-overview"></a>

### bl billing overview

查询费用概览总额与分组金额。需要 OpenAPI 凭证。

**语法**

<a id="code-block-24"></a>

```bash
bl billing overview [--group-by <dimension>] [--top-num <n>] [--bill-month <YYYY-MM>] [--zero-filter <true|false>] [query flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--group-by <fee-type\|base-model\|api-key-id\|maas-type\|workspace\|service-site\|business-region\|article-code>` | string | 否 | 单一分组维度（默认：fee-type） |
| `--top-num <n>` | string | 否 | 返回分组数（默认：10，最大：10） |
| `--bill-month <YYYY-MM>` | string | 否 | 账期月份模式；不能与 `--start`、`--end`、`--days` 或 `--granularity` 同时使用 |
| `--zero-filter <true\|false>` | string | 否 | 是否过滤 0 金额分组（默认：false） |

**示例**：按费用类型查看最近 7 天的费用概览

<a id="code-block-25"></a>

```bash
bl billing overview --days 7 --group-by fee-type
```

**示例**：按账期月份查看基础模型费用分组

<a id="code-block-26"></a>

```bash
bl billing overview --bill-month 2026-09 --group-by base-model --top-num 10
```

<a id="bl-billing-trend"></a>

### bl billing trend

查询费用金额随时间的变化趋势。需要 OpenAPI 凭证。

**语法**

<a id="code-block-27"></a>

```bash
bl billing trend [--group-by <dimension>] [--top-num <n>] [--no-history] [--zero-filter <true|false>] [query flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--group-by <fee-type\|base-model\|api-key-id\|maas-type\|workspace\|service-site\|business-region\|article-code>` | string | 否 | 单一分组维度（默认：base-model） |
| `--top-num <n>` | string | 否 | 返回分组数（默认：10，最大：10） |
| `--zero-filter <true\|false>` | string | 否 | 是否过滤 0 金额分组（默认：true） |
| `--no-history` | switch | 否 | 关闭等长上一周期对比 |

**示例**：查看最近 7 天后付费按量费用趋势

<a id="code-block-28"></a>

```bash
bl billing trend --days 7 --group-by base-model --fee-type billing --charge-type postpaid
```

**示例**：查看最近 30 天按费用类型的费用趋势

<a id="code-block-29"></a>

```bash
bl billing trend --days 30 --group-by fee-type --no-history
```

-   未指定 `--fee-type` 或 `--charge-type` 时，默认按 `fee-type=billing`、`charge-type=postpaid` 筛选。

<a id="bl-billing-details"></a>

### bl billing details

分页查询账单明细行。需要 OpenAPI 凭证。

**语法**

<a id="code-block-30"></a>

```bash
bl billing details [--page <n>] [--page-size <n>] [--sort <period:asc|period:desc>] [--zero-filter <true|false>] [query flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--page <n>` | number | 否 | 页码，从 1 开始（默认：1） |
| `--page-size <n>` | number | 否 | 每页条数（默认：20，最大：20） |
| `--sort <period:asc\|period:desc>` | string | 否 | 排序方式（默认：period:desc） |
| `--zero-filter <true\|false>` | string | 否 | 是否过滤 0 金额行（默认：false） |

**示例**：分页查询最近 7 天的账单明细

<a id="code-block-31"></a>

```bash
bl billing details --days 7 --page-size 20 --output json
```

**示例**：查询指定推理模型的账单明细

<a id="code-block-32"></a>

```bash
bl billing details --maas-type inference --model qwen-plus --days 7
```

<a id="bl-billing-breakdown"></a>

### bl billing breakdown

查询单个模型的费用构成（原价、优惠和应付金额）。需要 OpenAPI 凭证。

**语法**

<a id="code-block-33"></a>

```bash
bl billing breakdown --model <code> [--currency <code>] [query flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <code>` | string | 是 | 模型 Code；候选值通过 `bl billing dimensions --dimension model-name` 查询 |
| `--currency <code>` | string | 否 | 币种代码 |

**示例**：查看指定模型最近 7 天的费用构成

<a id="code-block-34"></a>

```bash
bl billing breakdown --model qwen-plus --days 7 --output json
```

<a id="bl-billing-dimensions"></a>

### bl billing dimensions

列出费用筛选维度的候选值。需要 OpenAPI 凭证。

**语法**

<a id="code-block-35"></a>

```bash
bl billing dimensions --dimension <dimension> [query flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--dimension <maas-type\|base-model\|model-name\|api-key-id\|workspace\|business-region\|service-site\|amount-type\|inference-type\|model-category\|fee-type\|charge-type\|call-source\|article-code\|res-code\|line-item-category\|line-item-type\|subscription-type>` | string | 是 | 要列出候选值的维度 |

**示例**：列出可用的基础模型

<a id="code-block-36"></a>

```bash
bl billing dimensions --dimension base-model --days 7
```

**示例**：列出可用的费用类型

<a id="code-block-37"></a>

```bash
bl billing dimensions --dimension fee-type --days 30
```

-   默认按 `fee-type=billing` 筛选候选值；查询 `--dimension fee-type` 时不附带该筛选。

<a id="bl-billing-export"></a>

### bl billing export

导出全部匹配的账单明细，默认等待并下载。需要 OpenAPI 凭证。

**语法**

<a id="code-block-38"></a>

```bash
bl billing export [--output-file <path> | --async] [query flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--sort <period:asc\|period:desc>` | string | 否 | 排序方式（默认：period:desc） |
| `--zero-filter <true\|false>` | string | 否 | 是否过滤 0 金额行（默认：false） |
| `--output-file <path>` | string | 否 | 等待导出完成并保存到指定新文件，不覆盖已有文件 |
| `--async` | switch | 否 | 仅提交导出任务并返回任务 ID，不等待下载 |

**示例**：导出最近 7 天的账单明细到文件

<a id="code-block-39"></a>

```bash
bl billing export --days 7 --output-file ./billing.xlsx
```

**示例**：异步提交指定模型的账单导出任务

<a id="code-block-40"></a>

```bash
bl billing export --model qwen-plus --days 30 --async --output json
```

-   默认在当前目录保存 `billing-<task-id>`，扩展名与导出格式一致。等待两分钟后仍未完成时，使用 `bl billing export get --task-id <id>` 继续查询或下载。
-   `--async` 与 `--output-file` 不能同时使用。

<a id="bl-billing-export-get"></a>

### bl billing export get

查询已有账单导出任务，或等待并下载导出文件。需要 OpenAPI 凭证。

**语法**

<a id="code-block-41"></a>

```bash
bl billing export get --task-id <id> [--output-file <path>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--task-id <id>` | string | 是 | 账单导出任务 ID |
| `--output-file <path>` | string | 否 | 等待导出完成并保存到指定新文件，不覆盖已有文件 |

**示例**：查询导出任务状态

<a id="code-block-42"></a>

```bash
bl billing export get --task-id <id>
```

**示例**：等待并下载导出文件

<a id="code-block-43"></a>

```bash
bl billing export get --task-id <id> --output-file ./billing.xlsx
```

<a id="bl-billing-export-list"></a>

### bl billing export list

列出近期账单明细导出任务。需要 OpenAPI 凭证。

**语法**

<a id="code-block-44"></a>

```bash
bl billing export list [--max-results <n>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--max-results <n>` | number | 否 | 返回最近的任务数（1～50，默认：20） |

**示例**：查看最近 10 条导出记录

<a id="code-block-45"></a>

```bash
bl billing export list --max-results 10 --output json
```

<a id="bl-billing-analyze"></a>

### bl billing analyze

结合在线用量，用一次付费 Chat 请求分析后付费账单。需要 API Key；实时查询还需 OpenAPI 凭证。本命令使用独立查询参数，不适用上方通用查询参数与账单筛选参数。

**语法**

<a id="code-block-46"></a>

```bash
bl billing analyze [--days <n> | --start <date> --end <date> | --input <file|->] [--question <text>] [--analysis-model <model>] [--report <file.html|file.pdf>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--days <n>` | string | 否 | 近 1–31 个完整自然日（UTC+8，默认 7），与上一周期对比 |
| `--start <YYYY-MM-DD>` | string | 否 | 起始日期（含当日） |
| `--end <YYYY-MM-DD>` | string | 否 | 结束日期（含当日） |
| `--model <code,...>` | string | 否 | 筛选查询的模型，逗号分隔 |
| `--workspace-id <id>` | string | 否 | 显式业务空间筛选；省略时查询全部可见业务空间 |
| `--api-key-id <id,...>` | string | 否 | 按 API Key ID 筛选，逗号分隔。候选值通过 `bl usage dimensions --dimension api-key-id` 查询 |
| `--region-id <cn-beijing\|ap-southeast-1\|us-east-1>` | string | 否 | ModelStudio OpenAPI 地域（环境变量：`BAILIAN_MODELSTUDIO_REGION`）。使用 OAuth 时需与 Profile 地域一致；预发请设置 `BAILIAN_PRE=1`，不要使用 `cn-hangzhou` |
| `--group-by <workspace\|api-key-id>` | string | 否 | 按匿名化的工作空间或 API Key 细分趋势 |
| `--analysis-model <model>` | string | 否 | 用于分析的 Chat 模型（默认：qwen4-max，独立于文本模型） |
| `--question <text>` | string | 否 | 发送给 Chat 的问题，不要包含敏感信息 |
| `--input <file\|->` | string | 否 | 复用查询 JSON（文件或标准输入），不发起 OpenAPI 读取 |
| `--budget <amount>` | number | 否 | 本周期账单币种下的预算 |
| `--report <file.html\|file.pdf>` | string | 否 | 将可视化报告保存为新文件，不覆盖已有文件；生成 PDF 需本机 Chrome 或 Chromium（Windows 支持 Edge） |
| `--api-key <key>` | string | 否 | API Key |
| `--base-url <url>` | string | 否 | API 基础地址 |
| `--access-key-id <key>` | string | 否 | 阿里云 AccessKey ID（环境变量：`ALIBABA_CLOUD_ACCESS_KEY_ID`） |
| `--access-key-secret <key>` | string | 否 | 阿里云 AccessKey Secret（环境变量：`ALIBABA_CLOUD_ACCESS_KEY_SECRET`） |
| `--security-token <token>` | string | 否 | 阿里云 STS Security Token（环境变量：`ALIBABA_CLOUD_SECURITY_TOKEN`） |

**示例**：预览近 7 天的分析计划

<a id="code-block-47"></a>

```bash
bl billing analyze --days 7 --dry-run
```

**示例**：询问近 7 天变化最大的因素

<a id="code-block-48"></a>

```bash
bl billing analyze --days 7 --question "What changed the most?"
```

**示例**：离线复用查询 JSON 并输出 JSON 结果

<a id="code-block-49"></a>

```bash
bl billing analyze --input - --output json
```

**示例**：生成 HTML 报告

<a id="code-block-50"></a>

```bash
bl billing analyze --days 7 --report analysis.html
```

-   一次 Chat 请求会将聚合统计（标签已脱敏）和问题发送到配置的模型端点，可能产生推理费用。
-   使用 `--report` 时 qwen4-max 使用思考模式，输出为文件回执和本地模型别名键，请对照查询结果核对模型结论。
-   分析默认模型独立于 `default_text_model`；JSON 结论会引用证据，建议的检查项不会自动执行。
-   部分解读未通过核验时不再整份失败：仅省略未核验语句，其余结论、数据与图表保留；JSON 的 `status` 为 `partial`（全部通过时为 `ok`），使用 `--report` 时 `issues` 列出省略原因。
-   实时查询需要 OpenAPI 凭证；`--input` 接受按日账单 overview/trend JSON，或同时包含 `usage`、`billing`、`previousUsage`、`previousBilling` 的组合；请传入完整模型列表。

<a id="免费额度"></a>

## 免费额度

免费额度命令使用控制台登录凭证，按账号查询和管理全部业务空间的设置。

<a id="bl-benefit-free-tier"></a>

### bl benefit free-tier

查询当前账号下各模型的免费额度余额、到期时间与用完即停状态。需要控制台登录凭证。

**语法**

<a id="code-block-51"></a>

```bash
bl benefit free-tier [--model <model,...>] [--model-type <type,...>] [--quota-status <status>] [--free-quota-only <state>] [--expiring <days>] [--sort <field>] [--page <n>] [--page-size <n>] [--all]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <model,...>` | string | 否 | 模型名称，逗号分隔 |
| `--model-type <type,...>` | string | 否 | 模型类型，逗号分隔：text、vision、multimodal、audio、embedding |
| `--quota-status <available\|used-50-to-80\|used-80-plus\|exhausted-or-expired\|all>` | string | 否 | 额度状态筛选。默认浏览仍有余额的模型；指定 all 时包含已用尽和已过期的模型 |
| `--free-quota-only <on\|off\|unsupported>` | string | 否 | 按用完即停开关状态筛选。此参数只读，不修改设置 |
| `--expiring <days>` | string | 否 | 仅显示将在 N 天内到期的额度 |
| `--sort <remaining\|expires>` | string | 否 | 排序方式：remaining（剩余比例升序）、expires（到期时间升序） |
| `--page <n>` | number | 否 | 页码，从 1 开始（默认：1） |
| `--page-size <n>` | number | 否 | 每页条数（默认：20） |
| `--all` | switch | 否 | 返回全部匹配行；不能与 `--page` 或 `--page-size` 同时使用 |

**示例**：查看有余额的免费额度

<a id="code-block-52"></a>

```bash
bl benefit free-tier
```

**示例**：查看全部已用尽或已过期的模型

<a id="code-block-53"></a>

```bash
bl benefit free-tier --quota-status exhausted-or-expired --all
```

**示例**：按模型类型和用完即停状态筛选并输出 JSON

<a id="code-block-54"></a>

```bash
bl benefit free-tier --model-type text,audio --free-quota-only off --output json
```

-   `used-50-to-80` 表示已用 50% 至不足 80%；`used-80-plus` 表示已用至少 80% 且仍有余额；`exhausted-or-expired` 包含已用尽或已过期的模型。
-   指定模型查询或筛选 `unsupported` 开关状态时，未显式设置 `--quota-status` 会包含全部额度状态。
-   JSON 输出的 `usageBand` 取值：low（已用不足 50%）、medium（已用 50% 至不足 80%）、high（已用 80% 至不足 100%）、exhausted，或 null（未知或已过期）。
-   免费额度与开关状态按每批最多 100 个模型查询，超限自动拆分。

<a id="bl-benefit-free-tier-free-quota-only"></a>

### bl benefit free-tier free-quota-only

开启免费额度用完即停（`--on`），或允许免费额度用尽后继续按量付费调用（`--off`）。需要控制台登录凭证，属于高风险操作。

**语法**

<a id="code-block-55"></a>

```bash
bl benefit free-tier free-quota-only (--model <model,...> | --all) (--on | --off) [--yes]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <model,...>` | string | 否 | 模型名称，逗号分隔；与 `--all` 二选一 |
| `--all` | switch | 否 | 应用于全部免费额度模型；与 `--model` 二选一 |
| `--on` | switch | 否 | 免费额度用尽后停止调用；与 `--off` 二选一 |
| `--off` | switch | 否 | 关闭用完即停，允许继续按量付费；与 `--on` 二选一 |
| `--yes` | switch | 否 | 确认执行此高风险操作；未指定时阻断执行（退出码 7） |

> **警告**
>
> 此设置对当前控制台账号下的全部业务空间生效。开启后，免费额度用尽时调用会失败；关闭后，免费额度用尽后会产生按量付费调用。

**示例**：预览指定模型开启用完即停的影响

<a id="code-block-56"></a>

```bash
bl benefit free-tier free-quota-only --model qwen-plus --on --dry-run
```

**示例**：确认后为指定模型开启用完即停

<a id="code-block-57"></a>

```bash
bl benefit free-tier free-quota-only --model qwen-plus --on --yes
```

-   修改前先用 `--dry-run --output json` 预览影响范围。若 `models_resolved` 为 false，预览尚未列出全部目标。
-   执行修改时须显式指定 `--on` 或 `--off`，确认范围和方向后传入 `--yes`。写入命令的 `--all` 不继承查询时的筛选条件。

<a id="已弃用命令"></a>

## 已弃用命令

以下 `bl usage` 命令仍可使用，CLI 会提示迁移方向。新脚本请改用对应新命令。

<a id="bl-usage-free"></a>

### bl usage free

已弃用，请改用 `bl benefit free-tier`。

**语法**

<a id="code-block-58"></a>

```bash
bl usage free [--model <model>[,model2,...]] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <model>` | string | 否 | 要查询的模型名称；多个名称以逗号分隔，省略时查询全部模型 |
| `--expiring <days>` | string | 否 | 仅显示将在 N 天内到期的额度 |
| `--sort <field>` | string | 否 | 排序方式：remaining（剩余额度升序）、expires（到期时间升序） |
| `--all` | switch | 否 | 显示全部模型，而不只显示前几行 |

**示例**：查询指定模型的免费额度

<a id="code-block-59"></a>

```bash
bl usage free --model qwen3-max
```

<a id="bl-usage-stats"></a>

### bl usage stats

已弃用：合计请改用 `bl usage overview`，模型列表请改用 `bl usage models`。保留原业务空间范围需显式传入 `--workspace-id`。

**语法**

<a id="code-block-60"></a>

```bash
bl usage stats [--model <model>] [--days <days>] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <model>` | string | 否 | 模型名称，多个名称以逗号分隔；省略时查看概览 |
| `--days <days>` | string | 否 | 天数（默认：7） |
| `--type <type>` | string | 否 | 模型类型：Text、Vision、Multimodal、Audio、Embedding |

**示例**：查询指定天数的模型用量统计

<a id="code-block-61"></a>

```bash
bl usage stats --days 30
```

<a id="bl-usage-summary"></a>

### bl usage summary

已弃用：免费额度请改用 `bl benefit free-tier`，用量请改用 `bl usage overview --workspace-id <id>`。

**语法**

<a id="code-block-62"></a>

```bash
bl usage summary [--days <days>] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--days <days>` | string | 否 | 用量概览的天数（默认：7） |

**示例**：预览最近指定天数的用量摘要

<a id="code-block-63"></a>

```bash
bl usage summary --days 30
```

<a id="bl-usage-freetier"></a>

### bl usage freetier

已弃用，请改用 `bl benefit free-tier free-quota-only`，并显式指定 `--on` 或 `--off`。此命令属于高风险操作，执行时需传入 `--yes`；未指定时阻断执行（退出码 7）。

**语法**

<a id="code-block-64"></a>

```bash
bl usage freetier <--model <model>[,model2,...] | --all> [--off] [--yes] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <model>` | string | 否 | 模型名称，多个名称以逗号分隔 |
| `--all` | switch | 否 | 应用于全部免费额度模型 |
| `--on` | switch | 否 | 启用自动停止（默认行为） |
| `--off` | switch | 否 | 停用自动停止 |
| `--yes` | switch | 否 | 确认执行此高风险操作 |

**示例**：确认后停用指定模型的免费额度自动停止

<a id="code-block-65"></a>

```bash
bl usage freetier --model qwen3-max --off --yes
```

<a id="限流管理"></a>

## 限流管理

<a id="bl-quota-list"></a>

### bl quota list

查看模型限流配置（QPM/TPM，账号级和 Workspace 级）。需要 API Key 鉴权。

**语法**

<a id="code-block-66"></a>

```bash
bl quota list [--model <model>] [--name <name>] [--page <n>] [--page-size <n>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <model>` | string | 否 | 模型名称，多个以逗号分隔（精确匹配） |
| `--name <name>` | string | 否 | 按模型名称模糊搜索 |
| `--page <n>` | number | 否 | 页码（默认：1） |
| `--page-size <n>` | number | 否 | 每页结果数（默认：20） |

**示例**：查看指定模型的限流配置

<a id="code-block-67"></a>

```bash
bl quota list --model qwen3-max
```

-   用量与限流压力检查位于 `quota check`（Console 鉴权）。

<a id="bl-quota-check"></a>

### bl quota check

根据限流额度检查当前用量。

**语法**

<a id="code-block-68"></a>

```bash
bl quota check [--model <model>] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <model>` | string | 否 | 模型名称，多个名称以逗号分隔 |
| `--period <minutes>` | string | 否 | 查询最近 N 分钟的用量（默认：2） |

**示例**：检查指定模型的当前用量是否超出限流额度

<a id="code-block-69"></a>

```bash
bl quota check --model qwen3.6-plus
```

<a id="bl-quota-update"></a>

### bl quota update

更新模型限流配置（QPM/TPM）。需要 API Key 鉴权。

**语法**

<a id="code-block-70"></a>

```bash
bl quota update --model <model> [--rpm <n>] [--tpm <n>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <model>` | string | 是 | 模型名称 |
| `--rpm <n>` | number | 否 | 每分钟最大请求数（QPM） |
| `--tpm <n>` | number | 否 | 每分钟最大 Token 数（TPM） |

**示例**：确认执行指定模型的限流配置更新

<a id="code-block-71"></a>

```bash
bl quota update --model qwen-plus --rpm 60 --tpm 100000
```

-   未指定的字段将保留当前值（服务端 OVERLAY 合并）。清除全部自定义限流配置请改用 “quota delete” 命令。
-   若当前没有 QPM 限制，单独设置 TPM 会被服务端拒绝——请先设置 --rpm，或同时传入。
-   旧别名 `bl quota request` 仍可用（自 1.15.1 起更名为 `bl quota update`）。

<a id="bl-quota-delete"></a>

### bl quota delete

清除模型的所有自定义限流配置（QPM/TPM）。需要 API Key 鉴权。

**语法**

<a id="code-block-72"></a>

```bash
bl quota delete --model <model>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <model>` | string | 是 | 模型名称 |
| `--yes` | switch | 否 | 确认执行此高风险操作 |

> **警告**
>
> 该操作会永久清除指定模型的所有自定义 QPM/TPM 限流配置，且无法撤销。

**示例**：确认执行指定模型的限流配置清除

<a id="code-block-73"></a>

```bash
bl quota delete --model qwen-plus
```

<a id="bl-quota-history"></a>

### bl quota history

查看额度变更历史。

**语法**

<a id="code-block-74"></a>

```bash
bl quota history [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--page <n>` | string | 否 | 页码（默认：1） |
| `--page-size <n>` | string | 否 | 每页数量（默认：10） |
| `--model <model>` | string | 否 | 按模型名称筛选 |

**示例**：预览第 2 页的额度变更历史

<a id="code-block-75"></a>

```bash
bl quota history --page 2
```

<a id="模型权限管理"></a>

## 模型权限管理

<a id="bl-permission-grant"></a>

### bl permission grant

授予模型权限（推理 / 微调 / 部署）。需要 API Key 鉴权。

**语法**

<a id="code-block-76"></a>

```bash
bl permission grant --model <models> [--action <actions>] | --all
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <models>` | string | 否 | 模型 ID，多个以逗号分隔（最多 20 个） |
| `--action <actions>` | string | 否 | 权限操作，多个以逗号分隔：inference、finetune、deploy（默认：inference） |
| `--all` | switch | 否 | 一键授予 Workspace 中所有模型的推理权限（包括未来新增模型） |

**示例**：授予指定模型的权限

<a id="code-block-77"></a>

```bash
bl permission grant --model qwen-plus
```

-   授权将应用于 API Key 所属的业务 Workspace。
-   \--all 对应服务端一键授权开关（access\_all\_entities: OPEN），仅涵盖推理权限。
-   未指定的操作将保留当前授权状态（服务端三态增量更新）。

<a id="bl-permission-list"></a>

### bl permission list

列出 Workspace 中的模型权限（推理 / 微调 / 部署）。需要 API Key 鉴权。

**语法**

<a id="code-block-78"></a>

```bash
bl permission list [--scope <scope>] [--model <model>] [--name <name>] [--page <n>] [--page-size <n>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--scope <scope>` | string | 否 | 授权范围：authorizable（默认，完整目录）、authorized（已授权） |
| `--model <model>` | string | 否 | 模型 ID（精确匹配） |
| `--name <name>` | string | 否 | 按模型名称或 ID 模糊搜索 |
| `--page <n>` | number | 否 | 页码（默认：1） |
| `--page-size <n>` | number | 否 | 每页结果数（默认：20） |

**示例**：列出指定模型的权限信息

<a id="code-block-79"></a>

```bash
bl permission list --model qwen-plus
```

-   默认范围为 `authorizable`（完整可授权目录）；使用 `--scope authorized` 仅查看已授权模型。
-   默认输出 JSON；传入 `--output text` 可查看表格。权限值为三态：true / false / null（从未设置）。
-   这些值原样反映 API Key 所绑定 Workspace 的服务端授权记录。显示 false/null 的模型仍可能可以调用（访问权限可能来自其他渠道）；准确语义请参阅百炼模型授权文档。

<a id="bl-permission-revoke"></a>

### bl permission revoke

撤销模型权限（推理 / 微调 / 部署）。需要 API Key 鉴权。

**语法**

<a id="code-block-80"></a>

```bash
bl permission revoke --model <models> [--action <actions>] | --all [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <models>` | string | 否 | 模型 ID，多个以逗号分隔（最多 20 个） |
| `--action <actions>` | string | 否 | 权限操作，多个以逗号分隔：inference、finetune、deploy（默认：inference） |
| `--all` | switch | 否 | 关闭一键授权并清除所有历史推理授权 |
| `--yes` | switch | 否 | 确认执行此高风险操作 |

> **警告**
>
> 该操作会撤销模型权限，可能导致推理、精调或部署任务中断；使用 --all 时会清除全部历史推理授权。

**示例**：确认执行撤销模型权限

<a id="code-block-81"></a>

```bash
bl permission revoke --model qwen-plus --yes
```

-   授权将应用于 API Key 所属的业务 Workspace。
-   所有撤权操作均需使用 --yes；可通过 --dry-run 免确认预览请求。
-   \--all 对应服务端一键授权开关（access\_all\_entities: CLOSE）：它会清除所有历史推理授权且无法撤销，因此必须同时传入 --yes。
-   未指定的操作将保留当前授权状态（服务端三态增量更新）。

<a id="token-plan"></a>

## Token Plan

<a id="bl-token-plan-list-seats"></a>

### bl token-plan list-seats

列出 Token Plan 订阅席位详情。

**语法**

<a id="code-block-82"></a>

```bash
bl token-plan list-seats [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--page-no <n>` | number | 否 | 页码（默认：1） |
| `--page-size <n>` | number | 否 | 每页数量（默认：10） |
| `--caller-uac-account-id <id>` | string | 否 | 调用方 UAC 账号 ID |
| `--namespace-id <id>` | string | 否 | 产品 Namespace ID（Token Plan 默认：namespace-1） |
| `--status <status>` | array | 否 | 席位状态筛选（可重复）：CREATING、NORMAL、LIMIT、RELEASE、STOP、REFUNDED |
| `--status-list-str <json>` | string | 否 | JSON 字符串格式的 StatusList，例如 '\["NORMAL"\]' |
| `--seat-id <id>` | string | 否 | 按席位 ID 筛选 |
| `--seat-type <type>` | string | 否 | 席位档位：standard、pro 或 max |
| `--query-assigned <bool>` | string | 否 | 按分配状态筛选：true=已分配，false=未分配 |

**示例**：列出 Token Plan 席位详情

<a id="code-block-83"></a>

```bash
bl token-plan list-seats --page-size 20 --status NORMAL
```

<a id="bl-token-plan-add-member"></a>

### bl token-plan add-member

向 Token Plan 组织添加成员。

**语法**

<a id="code-block-84"></a>

```bash
bl token-plan add-member --account-name <name> --org-id <id> [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--account-name <name>` | string | 是 | 成员显示名称 |
| `--org-id <id>` | string | 是 | 组织 ID |
| `--org-role-code <code>` | string | 否 | 组织角色：ORG\_ADMIN 或 ORG\_MEMBER（默认：ORG\_MEMBER） |
| `--spec-type <type>` | string | 否 | 创建时分配的席位档位：standard、pro 或 max |
| `--caller-uac-account-id <id>` | string | 否 | 调用方 UAC 账号 ID |
| `--namespace-id <id>` | string | 否 | 产品 Namespace ID（Token Plan 默认：namespace-1） |

**示例**：向组织添加成员

<a id="code-block-85"></a>

```bash
bl token-plan add-member --account-name dev_user --org-id org_123
```

<a id="bl-token-plan-assign-seats"></a>

### bl token-plan assign-seats

批量向成员分配 Token Plan 席位。

**语法**

<a id="code-block-86"></a>

```bash
bl token-plan assign-seats --workspace-id <id> --seat-type <type> --account-id <id> [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--workspace-id <id>` | string | 否 | Workspace ID（环境变量：BAILIAN\_WORKSPACE\_ID，配置项：workspace\_id） |
| `--seat-type <type>` | string | 是 | 席位档位：standard、pro 或 max |
| `--account-id <id>` | array | 否 | 目标成员账号 ID（可重复） |
| `--caller-uac-account-id <id>` | string | 否 | 调用方 UAC 账号 ID |
| `--namespace-id <id>` | string | 否 | 产品 Namespace ID（Token Plan 默认：namespace-1） |
| `--locale <locale>` | string | 否 | 语言：zh-CN 或 en-US |

**示例**：批量分配席位给成员

<a id="code-block-87"></a>

```bash
bl token-plan assign-seats --workspace-id ws_456 --seat-type standard --account-id acc_123
```

<a id="bl-token-plan-create-key"></a>

### bl token-plan create-key

为席位创建 Token Plan API Key。

**语法**

<a id="code-block-88"></a>

```bash
bl token-plan create-key --account-id <id> --workspace-id <id> [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--account-id <id>` | string | 是 | 目标成员账号 ID |
| `--workspace-id <id>` | string | 否 | Workspace ID（环境变量：BAILIAN\_WORKSPACE\_ID，配置项：workspace\_id） |
| `--description <text>` | string | 否 | API Key 描述 |
| `--caller-uac-account-id <id>` | string | 否 | 调用方 UAC 账号 ID |
| `--namespace-id <id>` | string | 否 | 产品 Namespace ID（Token Plan 默认：namespace-1） |

**示例**：为席位创建 API Key

<a id="code-block-89"></a>

```bash
bl token-plan create-key --account-id acc_123 --workspace-id ws_456
```
