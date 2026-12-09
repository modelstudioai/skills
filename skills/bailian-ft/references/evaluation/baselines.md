# 平台基线评测

平台基线用预设题库和评分标准测模型通用能力。比较微调对业务样本的影响，走[自定义评测](console.md)。基线目前仅在中国站北京地域开放。沿用用户选定的 profile，原地域没有入口时告知可用范围，跨地域重新部署或评测须由用户决定。[创建基线评测任务](https://help.aliyun.com/zh/model-studio/create-baseline-evaluation-task)

先[绑定原工作空间](console.md#绑定原工作空间)，在私有运行目录使用其中的 `eval_call` 和 `eval_data`。以下调用使用 `bl console call`，先在本机帮助中核对所需选项，再按当前控制台页面确认操作与字段。当前基线库的创建、统计与逐页报告已在北京生产实跑通过；旧版基线榜在同次实跑中受理后即失败，见该节。根据原任务类型或当前创建页选一条路径；某次创建超时或失败时，先在原空间对账，避免在另一入口重复提交。

## 当前基线库 · GRADER_BENCHMARK

文本生成可查文本题库，视觉理解可查带图片的客观题库。用户要评图像或视频生成质量时，转为[自定义评测与人工维度](inputs.md#复用或发布评分维度)。[基线评测的模态范围](https://docs.bailian.console.aliyun.com/zh/model-studio/create-baseline-evaluation-task)

此入口已按控制台评测页面 `0.0.137` 核对。先选择用户要测的能力。文本生成传 `text_generation`，已确认支持视觉理解的模型可传 `visual_understanding`。将所选值设为 `scenario`。目录按类别分组，从非空组读取实际 `code`、名称和题量。

`bl eval benchmark list --scenario text-generation` 在 2.18.1 和 2.18.2 可浏览题库。若控制台同时返回题库数据与业务拒绝码，这两个版本仍可能返回分组目录并成功退出。为创建任务选库时直接用下例取得完整回执，只有查询成功并唯一匹配题库代码才继续。

```bash
catalog_request=$(jq -cn --arg s "$scenario" '{reqDTO:{evalScenario:$s}}')
eval_call zeldaEasy.broadscope-eval.benchmarkService.listBenchmarks "$catalog_request" > catalog.json || exit 1
eval_data catalog.json | jq -e '[.[][] | {code,name,itemCount}] | select(length > 0)' || exit 1
```

将用户选定的代码设为 `benchmark_code`。每个任务只选一个目标，`model_id` 用可调用的部署 ModelCode 或评测目录中的官方模型 ID，`model_category` 对应 `DEPLOYED` 或 `OFFICIAL`。示例跑一个题库的全部子维度，`sample_percent` 用获准的整数采样比例（1–100，100 为全量）。根据目录题量、模型价格与部署方式核对费用，确认 `task_name` 及授权后提交一次。小比例采样的实际题数可能高于按比例算出的值，例如 GSM8K 的 1319 题按 1% 抽样实得 50 题；预算按可能的上限估算，创建后以详情中该库的 `sampledTotal` 为准，与授权不符时先停下核对。

```bash
eval_data catalog.json | jq -es --arg b "$benchmark_code" 'length == 1 and ([.[0][][] | select(.code == $b)] | length == 1)' >/dev/null \
  || { printf '%s\n' '题库代码未在本次目录回执中唯一匹配，请先查询目录再创建。' >&2; exit 1; }
request=$(jq -cen --arg n "$task_name" --arg s "$scenario" --arg m "$model_id" --arg c "$model_category" \
  --arg b "$benchmark_code" --argjson p "$sample_percent" '
  select($n != "" and $m != "" and $b != "" and ($c == "OFFICIAL" or $c == "DEPLOYED")
         and ($s == "text_generation" or $s == "visual_understanding")
         and ($p | type == "number" and . == floor and . >= 1 and . <= 100))
  | {reqDTO:{taskName:$n,taskType:"GRADER_BENCHMARK",evaluationTaskConfig:{benchmarkConfig:{
      evalScenario:$s,evalTargetList:[{type:"model",config:{modelConfig:{modelId:$m,modelCategory:$c}}}],
      benchmarks:[{code:$b,selectedLevelPaths:[]}],samplePercentEnabled:true,samplePercent:$p,targetConcurrency:1}}}}') \
  || { printf '%s\n' '任务名、场景、模型、类别或采样比例不合法，未提交。' >&2; exit 1; }
eval_call zeldaEasy.broadscope-eval.modelEvalService.create "$request" > baseline-create.json
task_id=$(eval_data baseline-create.json | jq -ce '.id | select(type == "number" and . > 0)')
```

已有任务直接用原 `task_id`。按详情确认模型、题库、回填的 `targetCode`，再看 `benchmarkStatistics[]`。每库的 `sampleCount` 是评分成功数，`failedCount`、`abortedCount` 单列；最终 `score` 以成功评分项为分母，需同时报告实际覆盖。只在同一库版本、子维度范围和采样比例下比较两个模型的结果。

```bash
lookup=$(jq -cn --argjson id "$task_id" '{reqDTO:{id:$id}}')
eval_call zeldaEasy.broadscope-eval.modelEvalService.get "$lookup" > baseline-detail.json
eval_data baseline-detail.json | jq -e --argjson id "$task_id" 'select(.id == $id and .taskType == "GRADER_BENCHMARK")
  | {status,targets:[.evaluationTaskConfig.benchmarkConfig.evalTargetList[] | {targetCode,modelId:.config.modelConfig.modelId}],
     benchmarks:[.evaluationTaskConfig.benchmarkConfig.benchmarks[] | {code,comparisonKey,sampledTotal}]}'
eval_call zeldaEasy.broadscope-eval.modelEvalService.getEvalStatistic "$lookup" > baseline-stats.json
eval_data baseline-stats.json | jq '{progress,totalCount,finishCount,benchmarkStatistics}'
```

**查原题库或下钻层级。** 在每个目标、库、层级的独立目录运行[读报告命令](console.md#逐页核对报告)。先设置以下变量。`baseline_detail` 指向上一步原任务的完整详情，`benchmark_code`、`target_code` 来自该详情；全库省略 `level_path`，下钻时取该库 `sampledLevelCounts` 中的原路径。命令将库和可选层级带入请求，并按冻结的全库或该层题数核对每页。拿不到快照时，先从原库统计核对范围，保留待核项。

```bash
report_view=benchmark
page=1
# baseline_detail 指向已取得的 baseline-detail.json
# benchmark_code 和 target_code 取自该任务；例如 level_path=ZH_CN/anatomy
```

读完全部 `benchmark-<页码>.json` 后，用所选范围的冻结题数（`sample_count`）校验总数和记录码；下钻时追加 `--level-path "$level_path"`。

```bash
python3 "$skill_dir/scripts/check_eval_report.py" --scope "$(eval_scope)" --task-id "$task_id" \
  --target "$target_code" --benchmark "$benchmark_code" --cases "$sample_count" \
  --level-path "${level_path:-}"
```

创建受理不明时，设 `task_type=GRADER_BENCHMARK`，回原空间[分页对账](console.md#准备并创建自定义任务)，逐一核对原类型、模型、库、层级与采样设置。目录为空或库下架时仍可查询原任务，重新选库创建需确认。

## 旧版基线榜 · BENCHMARK_LEADERBOARD_V2

旧版 BASELINE 创建页（已核对页面版本 `0.0.62`）从榜单目录取 `type`。仅当原空间实际显示该流程时使用。2026-11 北京生产实测：榜单目录仍可列出，`gsm8k` 榜的创建也返回任务 ID，但约 10 秒后任务转为 `FAILED`，详情 `error` 为 `BenchmarkPlatform.Error.TaskFail`，`evaluationDataList` 的条数为 0。需要标准题库成绩时优先走上面的当前基线库；旧榜遇到同样的失败时，交付原任务 ID 和错误，不在旧入口重试。先读当前可选榜单，将用户所选的 `type` 设为 `board_type`。

```bash
eval_call zeldaEasy.broadscope-eval.taskRpcService.listBenchmarkLeaderboard '{}' > boards.json
eval_data boards.json | jq -e '[.[] | {type,name}] | select(length > 0)'
```

从旧版选择器核实一个可调用模型的 `model_id`，展示名 `model_name` 缺省时沿用该 ID。此版本的创建页将所选模型的来源设为 `DASH_SCOPE`。榜单会发起在线推理，按该榜单范围和模型核准费用后提交一次。

```bash
eval_data boards.json | jq -es --arg b "$board_type" 'length == 1 and ([.[0][] | select(.type == $b)] | length == 1)' >/dev/null \
  || { printf '%s\n' '榜单类型未在本次榜单回执中唯一匹配，请先查询榜单再创建。' >&2; exit 1; }
request=$(jq -cen --arg n "$task_name" --arg m "$model_id" --arg display "${model_name:-$model_id}" \
  --arg b "$board_type" '
  select([$n,$m,$b] | all(. != ""))
  | {taskDTO:{source:"EVALUATION",taskName:$n,taskType:"BENCHMARK_LEADERBOARD_V2",
      modelConfigList:[{modelId:$m,modelName:$display,source:"DASH_SCOPE"}],
      evaluationTaskConfig:{taskModeConfig:{mode:"ONLINE"},leaderboardConfig:{typeList:[$b]},
      evaluationDataList:[],dimensionConfig:{},aiEvalMethodList:[],modelEvalResultConfigList:[],
      aiEvalModelConfigList:[],subjectConfig:{}}}}') \
  || { printf '%s\n' '任务名、模型或榜单类型为空，未提交。' >&2; exit 1; }
eval_call zeldaEasy.broadscope-eval.taskRpcService.create "$request" > board-create.json
task_id=$(eval_data board-create.json | jq -ce '.id | select(type == "number" and . > 0)')
```

已有旧任务时直接按原 ID 读状态。任务完成后以顶层 `taskId` 读取榜单得分，核对返回项的模型、榜单类型和 `resultScore`。结果为空或失败时保留原 ID 与可见错误；只有任务级得分时，逐样本覆盖率仍待核对。旧榜单的创建受理不明时，设 `task_type=BENCHMARK_LEADERBOARD_V2`，在原空间[分页对账](console.md#准备并创建自定义任务)，核对原类型、模型与榜单。保留旧版入口直至确认原请求。

```bash
lookup=$(jq -cn --argjson id "$task_id" '{id:$id}')
eval_call zeldaEasy.broadscope-eval.taskRpcService.get "$lookup" > board-detail.json
eval_data board-detail.json | jq -e --argjson id "$task_id" 'select(.id == $id and .taskType == "BENCHMARK_LEADERBOARD_V2")
  | {status,models:[.modelConfigList[] | {modelId,modelName}],boards:.evaluationTaskConfig.leaderboardConfig.typeList}'
```

等原榜单任务返回 `FINISH` 后读取评分。`FAILED` 时保留原 ID、任务错误码和 `evaluationTaskConfig.leaderboardConfig.jobId`，用该子任务号排查。错误详情可在本地查看；无评分时保留空值。

```bash
eval_data board-detail.json | jq -es --argjson id "$task_id" \
  'length == 1 and (.[0] | .id == $id and .taskType == "BENCHMARK_LEADERBOARD_V2" and .status == "FINISH")' >/dev/null \
  || { printf '%s\n' '原榜单任务尚无成功终态回执，评分未查询。' >&2; exit 1; }
scores=$(jq -cn --argjson id "$task_id" '{taskId:$id}')
eval_call zeldaEasy.broadscope-eval.taskAutomatedMetricsRpcService.listTaskAutomatedMetrics "$scores" > board-scores.json
eval_data board-scores.json | jq '[.[] | {taskId,modelId,type,resultScore}]'
```
