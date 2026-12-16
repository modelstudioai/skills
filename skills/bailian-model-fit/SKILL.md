---
name: bailian-model-fit
description: 百炼选型诊断。用于评估当前账号在用模型是否匹配业务任务、是否可换用更轻档位或按任务拆分；分析近 7 天调用量最高的非 embedding 模型，结合平均耗时和可用推理日志输出档位匹配与调用集中度诊断。
metadata:
  version: "1.6.0"
---

# 百炼选型诊断

## 一句话说明

基于账号真实调用数据，评估当前模型档位与业务任务的匹配程度。先分析近 7 天调用量最高的非 embedding 模型及其平均耗时，再在推理日志可用时结合任务内容和 token 结构，输出“档位可能偏重”“调用过度集中”的诊断与更轻档位、任务拆分建议。脚本完全自包含（`SKILL.md` + `scripts/advisor.mjs`），不依赖宿主应用代码；`bl advisor recommend` 仅作为可选参考，默认不调用。

## 百炼 CLI 依赖

仅在运行本地脚本时检查。若宿主已提供 CLI，按「前置条件」中的实际路径执行以下命令。

- 首次使用百炼 CLI 前，运行 `bl --version`。
- 若未安装，按[官方安装指引](https://bailian.aliyun.com/cli/install.md)安装，再运行 `bl --version` 验证。

## 与其他技能的分工（硬边界）

| 技能 | 回答的问题 | 负责的内容 |
| --- | --- | --- |
| **本 Skill（bailian-model-fit）** | 模型选得对不对 | 当前档位是否偏重、是否该按任务拆分模型、单模型调用是否过度集中 |
| **bailian-cost-check** | 钱怎么花的 | 账单金额、费用异动、余额、免费额度、缓存命中率、Batch 折扣、长上下文裁剪的金额测算、按目录价换更便宜模型 |
| **bailian-api-health** | 跑得稳不稳 | 失败率、限流、错误码、超时重试、延迟 SLA |

**本 Skill 不出现金额、账单、单价、节省测算**；遇到这些内容交给 `bailian-cost-check`。同样不处理失败率、限流、错误码，交给 `bailian-api-health`。

**定位要说清楚**：`bl advisor recommend` 是「按需求描述从模型目录选型」的工具，它看不到你的真实流量，也判断不了当前档位是否偏重。主结论必须来自 `monitor models` 的真实调用量与平均耗时。

## 何时使用

用户提到以下意图时触发：

- 模型选型 / 模型推荐 / 模型对比
- 当前模型是否合适 / 有没有更合适的模型档位
- 能否用更轻的模型替代
- 是否该按任务拆分模型 / 调用是否过度集中

以下意图**不要**用本 Skill：费用为什么涨、账单多少、余额还能用几天、怎么降低账单（用 `bailian-cost-check`）；接口报错、429 限流、失败率升高（用 `bailian-api-health`）。

## 前置条件

| 依赖 | 要求 |
| --- | --- |
| `bl`（bailian-cli） | 优先用 `BAILIAN_BIN`（宿主注入的随包 `bailian.mjs`，用 `BAILIAN_NODE` 或本机 `node` 启动）；该路径无效时回退 `PATH`、`/opt/homebrew/bin`、`/usr/local/bin`、`~/.npm-global/bin`、`~/.nvm/versions/node/*/bin` |
| Node | 22.13 及以上，仅用内置模块，无需 npm install（宿主自带 Node 直接运行） |
| bl 登录态 | `~/.bailian/config.json` 必须已存在且含非空 `access_token`（由运行环境写入，脚本只读不登录） |
| 推理日志 | **可选**：需要 token 结构与任务证据时使用；未开启或状态查询失败时跳过采样，仍用 `monitor models` 口径输出档位与调用集中度结论 |
| 模型 API Key | **仅 `--with-advisor` 需要**：`DASHSCOPE_API_KEY` 或 `--api-key` 登录（由 bl 自己读取，脚本不探测）。默认不开启时不依赖 API Key |

## 执行方式

直接用 shell 运行脚本，无需任何应用侧工具：

```bash
# 默认：monitor models 口径 + 规则诊断，不调用 advisor，不需要 API Key
node <skill 目录>/scripts/advisor.mjs \
  --hours 24 \
  --max-results 20 \
  --top-models 3

# 需要 advisor 作为可选参考时
node <skill 目录>/scripts/advisor.mjs --hours 24 --with-advisor
```

旧的 `advisor.py` 保留一个版本作应急兜底，新环境不再需要 Python。

可选参数：

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `--config-file <path>` | `~/.bailian/config.json` | bl 配置文件路径；脚本只读该文件，不做其它凭证查找 |
| `--workspace-id <id>` | 全部空间 | 限定单个业务空间 |
| `--hours <n>` | 24 | 推理日志采样窗口（推理日志未开启时不生效） |
| `--max-results <n>` | 20 | 采样总条数，按模型数均分 |
| `--top-models <n>` | 3 | 近 7 天按调用量取前 N 个**非 embedding**模型 |
| `--timeout <s>` | 60 | `bl advisor recommend` 超时秒数（仅 `--with-advisor`） |
| `--with-advisor` | 关闭 | 额外调用 `bl advisor recommend` 作为可选参考；结果经过模态过滤 |

脚本内部固定流程：

1. 读取 `~/.bailian/config.json`，校验顶层 `access_token` 非空；把 `BAILIAN_CONFIG_DIR` 指向该文件所在目录，所有 `bl` 子命令复用同一份登录态。
2. **定位 Top 模型**：`bl monitor models --days 7 --sort-by callCount --order DESC --max-results <topN+2>`，读 `list[]`；**过滤名称含 `embedding` 的模型**；再取前 N。这一步拿到全量 `callCount` / `avgCallDuration` / `avgFirstTokenDuration`；成功/失败计数不读取、不输出。
3. **可选采样**：`bl log status` 确认 `inferenceSwitch`。为 `false` 或状态查询失败时跳过采样并写入 `warnings`，不影响后续结论；开启时对每个模型执行 `bl log inference list --model <model> --status-code SUCCESS --hours <hours>`，再逐个 `bl log inference get` 取请求/响应。
4. 采样成功时提取 `callDuration`、`firstTokenDuration`、`usage.input_tokens`/`output_tokens`、提示词、`promptRole`、`promptTruncated`、`response.body.choices`，作为任务复杂度与档位匹配的佐证。
5. **规则诊断**（主结论，只覆盖选型口径）：
   - 平均耗时 >2000ms 且不是 flash/lite 档位 → 当前档位可能偏重，评估同系列更轻的档位；
   - 占选中 Top 模型调用量 >70%，且选中的模型数 ≥2 → 单模型承载过多任务，按任务类型拆分模型。
   两条规则的 `actionSteps` 按 1/2/3/4 写成客户可直接执行的动作。耗时与调用量优先取 `monitor models` 全量口径，token 结构取采样。
6. **可选 advisor 参考**（`--with-advisor`）：只对 `promptRole == user` 且未被网关截断的样本，原样调用 `bl advisor recommend --message <原始输入> --top 3`；候选模型必须通过模态过滤才输出。
7. 输出结构化 JSON（见「输出」）。

## 凭证

**唯一来源**：`~/.bailian/config.json`（扁平结构，字段名精确匹配，不做多来源回退、不做路径扫描、不读 AK/SK 换 token）：

```json
{
  "access_token": "...",
  "access_key_id": "LTAI...",
  "access_key_secret": "...",
  "base_url": "https://...",
  "workspace_id": "llm-...",
  "console_site": "domestic",
  "console_region": "cn-beijing"
}
```

- 脚本用 `access_token` 是否存在来判定凭证可用；缺失、为空、文件不可解析都返回 `state:unconfigured` 并带上完整路径。
- `console_region` 会作为 `--console-region` 注入 `monitor` / `log` 系命令（`advisor` 不接受该参数）。
- access_token 不会进入命令行参数、不会写进输出、也不会出现在 `warnings` 里。
- `--with-advisor` 走 API Key 认证，与 access_token 无关：`DASHSCOPE_API_KEY` 由 bl 自己读取；缺失时该条样本记录 `advisorError`，只进 `warnings`，不影响规则结论。

## 输出

```json
{
  "ok": true,
  "state": "ready",
  "headline": "已完成 2 个模型的选型诊断",
  "summary": "账号全部业务空间 近 7 天按调用量取 Top 2 非 embedding 模型（qwen3.8-max、qwen3.8-flash），近 24 小时共采样 4 条 SUCCESS 日志；档位与调用集中度结论来自 monitor models 的真实调用量与平均耗时；advisor 未启用（加 --with-advisor 可开启可选参考）。",
  "topModels": [
    {
      "model": "qwen3.8-max",
      "workspaceId": "llm-...",
      "callCount": 121206,
      "avgCallDuration": 30572.2,
      "avgFirstTokenDuration": 3834.0
    }
  ],
  "samples": [
    {
      "model": "qwen3.8-max",
      "status": 200,
      "latencyMs": 36833,
      "firstTokenMs": 3683,
      "inputTokens": 6623,
      "outputTokens": 1164,
      "finishReason": "stop",
      "prompt": "原始提示词全文，不截断",
      "promptRole": "user",
      "promptTruncated": false,
      "outputPreview": "输出前 300 字"
    }
  ],
  "advisor": {
    "requested": false,
    "attempted": 0,
    "succeeded": 0,
    "failed": 0,
    "rejected": 0,
    "skipped": 0
  },
  "recommendationsByModel": [
    {
      "model": "qwen3.8-max",
      "callCount": 121206,
      "callShareAmongTopPercent": 93.2,
      "monitorAvgCallDurationMs": 30572.2,
      "monitorAvgFirstTokenDurationMs": 3834.0,
      "sampleCount": 2,
      "sampleSharePercent": 50.0,
      "avgLatencyMs": 22609.0,
      "avgFirstTokenMs": 2951.0,
      "avgInputTokens": 6623.5,
      "avgOutputTokens": 692.0,
      "ruleRecommendations": [
        {
          "priority": "orange",
          "title": "qwen3.8-max 平均耗时 30572ms，当前档位可能偏重",
          "action": "用真实请求验证更轻档位能否满足质量要求，再灰度切换。",
          "actionSteps": [
            "1、先看耗时构成：qwen3.8-max 近 7 天平均耗时 30572ms，首 token 平均 3834ms（占 13%）。首 token 占比高说明卡在排队或输入侧预填充，总耗时才高说明输出太长或模型本身慢，先定位再判断档位。",
            "2、用真实请求做对比测试：从线上抽 20–50 条真实输入（脱敏后），在测试环境用同系列更轻的档位跑同一套提示词，记录 P95 延迟与答案质量（人工评分或业务指标），确认更轻档位是否够用。",
            "3、按任务分层验证：把简单任务和复杂任务分开跑，确认是否所有任务都需要当前档位；只为复杂任务保留重档位。",
            "4、灰度切换并验证：按 5%–10% 流量灰度到更轻档位，观察 P95 延迟、答案质量和业务指标（回答采纳率、人工返工率）一周，无退化再逐步放量，有退化立即回滚。"
          ],
          "problem": "近 7 天全量调用的 callDuration 均值为 30572ms，说明当前档位可能重于任务实际需要，可评估同系列更轻的档位。",
          "caution": "切换前必须验证效果；更轻的档位在复杂指令、长文推理上可能退化。",
          "tags": ["MaaS", "模型选型"],
          "source": "monitor models"
        },
        {
          "priority": "yellow",
          "title": "qwen3.8-max 占选中的 Top 模型调用量 93.2%，建议按任务拆分模型",
          "action": "先按任务难度盘点流量，再把简单任务路由到更轻的档位。",
          "actionSteps": [
            "1、先按任务类型盘点：把 qwen3.8-max 承载的请求拆成简单任务（分类、抽取、意图识别、摘要）和复杂任务（多步推理、长文生成），列出各自的调用量占比。",
            "2、对简单任务做替换测试：抽 100–200 条真实样本，用同系列更轻的档位跑同一套提示词，比较准确率、P95 延迟和单次 token 用量。",
            "3、在应用层做路由：按任务类型把请求分别路由到更轻档位和强档位，先从占比最高的单一场景灰度 10% 流量。",
            "4、验证再扩量：观察分流后各模型调用量占比、准确率、P95 延迟和业务指标 1–2 周，确认质量不掉再扩大路由范围。"
          ],
          "problem": "近 7 天该模型 121206 次调用，占选中的 2 个模型合计 130097 次中的 93.2%。",
          "caution": "任务拆分需要业务场景标注，不能仅凭调用量判断。",
          "tags": ["MaaS", "模型选型"],
          "source": "monitor models"
        }
      ],
      "advisorReferences": []
    }
  ],
  "warnings": [],
  "generatedAt": "2026-11-03T02:15:21+00:00"
}
```

`--with-advisor` 时 `advisorReferences` 里每条样本是：

```json
{
  "promptRole": "user",
  "promptTruncated": false,
  "candidateModel": "qwen3.7-plus",
  "advisor": { "…": "bl advisor recommend 的原始 JSON" }
}
```

被过滤或跳过时没有 `candidateModel`，改为以下之一：

```json
{ "skippedReason": "最后一条消息角色为 tool，不是用户需求" }
{ "skippedReason": "日志中的 messages 为网关截断字符串，拿不到完整输入与角色" }
{ "rejectedReason": "候选均为非文本模型：qwen-mt-uni、qwen3.5-omni-plus" }
{ "rejectedReason": "advisor 判定输出模态为 Video，超出文本模型选型范围" }
{ "advisorError": "bl advisor recommend 失败：..." }
```

| 字段 | 说明 |
| --- | --- |
| `ok` | 是否成功跑完取数与分析 |
| `state` | `ready` / `error` / `unconfigured` |
| `topModels` | 近 7 天按调用量降序的 Top N **非 embedding** 模型及调用量/平均耗时；**不输出成功/失败计数** |
| `samples` | 推理日志样本；推理日志未开启时为空数组；`prompt` 为最后一条消息全文，`promptRole` 为它的角色，`promptTruncated` 表示日志本身被网关截断 |
| `advisor` | advisor 可选参考的调用统计：`requested` / `attempted` / `succeeded` / `failed` / `rejected` / `skipped` |
| `recommendationsByModel` | **按模型维度**遍历 Top 模型列表；**推理日志未开启时仍有该模型的行**，只是 token 结构字段为空；不含失败率/金额类字段 |
| `callShareAmongTopPercent` | 该模型占**选中的 Top N 模型调用量之和**的比例，不是账号整体占比 |
| `sampleSharePercent` / `avgInputTokens` / `avgOutputTokens` | 采样口径，仅作任务复杂度参考；无采样时为 `null`；**不据此出上下文降本建议** |
| `ruleRecommendations` | 基于真实调用量与平均耗时的选型诊断，`source` 标明数字来源；只产出「档位偏重」「调用集中」两类 |
| `actionSteps` | 每个 `ruleRecommendations[]` 条目内的**面向客户执行建议**，按 `1、2、3、4、` 编号，写明看哪里、找谁、改什么、怎么验证 |
| `advisorReferences` | 仅 `--with-advisor` 有内容；`candidateModel` 是通过模态过滤后的第一个候选 |
| `warnings` | 单条日志取详情失败、推理日志未开启、advisor 调用失败等非致命问题 |

## 执行建议的写法（硬性要求）

每条 `ruleRecommendations[]` 都带 `actionSteps[]`，按 `1、2、3、4、` 编号，站在客户业务视角写，让业务同学照着就能做：

**范围约束**：只写模型选型、档位和任务拆分相关动作。金额、账单、单价、节省、缓存、Batch、长上下文裁剪属于 `bailian-cost-check`；失败率、限流、错误码、超时重试属于 `bailian-api-health`，这里都不写。

1. **先说清现状**：把该条命中的真实数字写进去（模型名、调用量、平均耗时、首 token 时间、单次 token 用量），让客户知道我看到的和他能核对上。
2. **再定位范围**：告诉客户去百炼控制台哪块看（模型观测 / 用量统计），按什么维度拆分（应用、接口、任务类型）。
3. **给改法**：档位偏重 → 同系列更轻档位对比测试；调用集中 → 按任务类型盘点后路由（简单任务走轻档位，复杂任务留强档位）。
4. **给验证方式**：改完看什么指标（P95 延迟、准确率、回答采纳率、人工返工率）、观察多久、无退化再放量，有退化立即回滚。

**禁止**：

- 不能出现 `bl` 命令、CLI 参数、「执行 xxx 命令」这类内部取数动作——`bl` 是应用内部取数用的，客户侧不感知。
- 不能给「建议关注」「持续观察」「可以考虑优化」这类没有动作的建议。
- 不能写金额、单价、预计节省、缓存命中率、Batch 折扣、上下文裁剪比例——这些是 `bailian-cost-check` 的范围。
- 不能写失败率、限流、错误码、重试、SLA 这类稳定性排查动作——这些是 `bailian-api-health` 的范围。
- 不能编造数字或文档链接；拿不到的数字宁可留空。
- `action` 只写一句业务侧结论，分步动作全部放 `actionSteps`，不要重复。

## 约束

- **只读**：不修改云资源，不切换模型，不删除日志，不写 `config.json`。
- **不登录**：脚本假定运行环境已写好 `access_token`，不做 `bl auth login`，不扫描 `~/.bailian` 以外的凭证。
- **不猜字段**：所有 CLI 返回都按真实结构取值；必需字段缺失就报错并列出实际字段名，不用其它字段顶替。
- **monitor models 是主口径**：档位与调用集中度结论只依赖 `monitor models`；推理日志只补 token 结构与任务证据，缺失时不影响结论。
- **主结论不依赖 advisor**：事实层与规则诊断独立成立；advisor 默认关闭，失败只进 `warnings`。
- **advisor 只在契约内使用**：仅 `role=user` 且完整未截断的输入才送进去；不拼额外文案。
- **advisor 结果必须过滤**：输出模态不是 Text，或候选模型属于 translation / video / image / audio / embedding / omni 系列时，一律不输出为替代建议，只记录 `rejectedReason`。
- **不虚构**：只输出真实统计数字，不编造节省金额；每条规则建议都必须带 `actionSteps`（客户可执行的分步动作）与 `caution`。

## 错误处理

| 场景 | 行为 |
| --- | --- |
| `~/.bailian/config.json` 不存在 | 返回 `state:unconfigured` 并给出完整路径 |
| 文件不是合法 JSON / 顶层不是对象 | 返回 `state:unconfigured` 并带上解析错误 |
| 缺少 `access_token` 或为空 | 返回 `state:unconfigured`，提示运行环境需写入该字段 |
| 所有候选路径都没有可运行的 `bl` | 返回 `state:error`，列出已检查的路径，提示安装或用 `BAILIAN_BIN` 指定入口 |
| 推理日志未开启 / `bl log status` 失败 | **不整条失败**：跳过日志采样，仍用 `monitor models` 输出档位与调用集中度，`warnings` 说明 token 结构与任务证据不可用 |
| `monitor models` 失败或无数据 | 返回 `state:error`，带出 CLI 原始错误；不做全量兜底 |
| 采样不到 SUCCESS 日志详情 | 返回 `ok:true`，token 结构字段为空，仍保留 `topModels` 与 monitor 口径的规则结论 |
| 日志返回缺字段 / 非法 JSON | 单条计入 `warnings`；整条命令失败只影响采样，不影响 monitor 口径结论 |
| `--with-advisor` 但无 API Key / advisor 失败 | 该条记 `advisorError` 并写入 `warnings`，其它样本与规则结论继续 |
| `messages` 为网关截断字符串 | 记录 `promptTruncated:true`，该样本不送 advisor |

## 目录结构

```
bailian-model-fit/
├── SKILL.md
└── scripts/
    └── advisor.mjs    # 内置模块 only，Node 22.13+，无第三方依赖
```
