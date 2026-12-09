# 对比评测任务与回流难例

## 比较多个已有任务

在原工作空间按各自任务 ID [查详情和报告](console.md#查询原任务和评测进度)。多任务对比一次最多 5 个任务，含当前任务，须为同一模态。再对齐评测集版本、样本范围、维度版本和采样口径。能展示在一张图上但样本或维度不同时，只分别解读各自结果。基线任务另核题库、子维度和采样比例。只问历史表现时交付现有报告，新增推理为零。[查看评测结果](https://docs.bailian.console.aliyun.com/zh/model-studio/view-evaluation-results)

## 核对业务排行榜

业务排行榜按绑定维度给多个任务排名；要跑标准题库时另走[基线评测](baselines.md)。沿用[原空间调用](console.md#绑定原工作空间)，把原榜 ID 设为 `board_id`。只有榜名时，先用 `eval_call zeldaEasy.broadscope-eval.leaderboardService.list '{"reqDTO":{"pageNum":1,"pageSize":20}}'` 按 `totalCount` 翻页列出本空间的榜，按名称唯一匹配后取其 `leaderboardId`；同名或查无结果时停下核对。下例按控制台评测页 `0.0.137` 的榜单详情合约只读查询，在本次核对专属目录运行。

`bl eval ranking get --ranking-id` 在 2.18.1 和 2.18.2 可读榜单。若控制台同时返回榜单数据与业务拒绝码，这两个版本仍可能输出该榜的数据并成功退出。交付分数时直接用下例核验完整回执，再按原榜 ID 取维度和分数。

```bash
board_query=$(jq -cen --argjson id "$board_id" '
  select($id|type=="number" and .==floor and .>0 and .<=9007199254740991) | {reqDTO:{leaderboardId:$id}}') || exit 1
eval_call zeldaEasy.broadscope-eval.leaderboardService.detail "$board_query" > board-result.json || exit 1
eval_data board-result.json | jq -e --argjson id "$board_id" '
  select(.leaderboardId==$id and (.dimensionDTOList|type)=="array" and (.leaderboardItemDTOList|type)=="array")
  | {leaderboardId,name,dimensions:[.dimensionDTOList[] | {dimensionId,version}],
     tasks:[.leaderboardItemDTOList[] | {taskId,taskStatus,overallScore}]}'
```

用原任务 ID 找参评项，空榜或缺少该任务只能报告“当前未列入”。榜上缺分时保留空值并查原任务的完成范围。页面展示 0–100 榜分，维度原始分和详情回执的数值尺度应分别注明。新建榜需选定维度，创建后维度锁定。关联历史任务前核对已完成、使用相同评测维度、尚未上榜；使用同一数据集再解释名次。创建评测默认不参与排行，指定参评时须确认榜 ID 和非空绑定维度。当前常规创建示例只交付独立任务；要参评时，等任务完成后按下文加入原榜并回读。[排行榜](https://docs.bailian.console.aliyun.com/zh/model-studio/evaluation-leaderboard)

**新建榜并加入已完成任务。** 以下写入已在北京生产实跑：建榜、加入、回读、退出排行和删榜各一次。建榜要给维度 ID 及其维度组编码，即[维度回读](inputs.md#复用或发布评分维度)中的 `dimensionId` 和 `groupCode`；榜名不超过 100 字。只加入已完成、含该维度且尚未上榜的评测任务，任务 ID 放进 JSON 数组 `task_ids`。每个写入只发一次并保存回执。

```bash
board_req=$(jq -cen --arg n "$board_name" --argjson d "$dimension_id" --arg g "$group_code" '
  select(($n|length)>0 and ($n|length)<=100 and ($g|length)>0) | {reqDTO:{name:$n,dimensionIds:[$d],dimensionGroupCodes:[$g]}}')
eval_call zeldaEasy.broadscope-eval.leaderboardService.saveOrUpdate "$board_req" > board-create.json
board_id=$(eval_data board-create.json | jq -er --arg n "$board_name" 'select(.name==$n) | .id | numbers')
bind_req=$(jq -cen --argjson b "$board_id" --argjson t "$task_ids" '
  select(($t|type)=="array" and ($t|length)>0) | {reqDTO:{leaderboardId:$b,taskIds:$t}}')
eval_call zeldaEasy.broadscope-eval.leaderboardService.bind "$bind_req" > board-bind.json
eval_data board-bind.json | jq -e '.==true'
```

加入后用上面的详情查询核对。详情的 `overallScore` 和各维 `dimensionScoreList[].score` 是 0–1 的通过率，同时给出 `totalCount`、`passCount`、`failCount`；详情不含名次，按分数排序得名次。实测两个任务分别为 0.95（38/40）和 0.7（28/40），与各自报告一致。退出排行用 `leaderboardService.unbind`，请求体与加入相同；删榜用 `leaderboardService.delete`，请求体为 `{"leaderboardId":…}`，不包 `reqDTO`。删榜后详情返回记录不存在，原任务仍为 FINISH。

只移出参评项可再加入，删除榜仍保留原任务与报告。删除任务会永久删除结果，须先从榜移除且任务处于完成、失败或终止状态。用户只要退出排行时保留原任务。

## 按分桶回流难例

仅已完成的报告可分桶。先核对任务、目标、视图和指标；按题聚合还须核对 K。控制台文档写作区间含下限、不含上限；经接口建桶时，`BETWEEN` 的 `min`、`max` 两端都包含（见下文实测）。重叠时从上到下首个命中生效；未命中归入“其他”，聚合指标为短横线的题不参与该指标的分桶。未应用规则时只可导出全部。[分桶与导出](https://docs.bailian.console.aliyun.com/zh/model-studio/view-evaluation-results#h2-vr-bucket)

已有分桶时，用原任务 `task_id`、目标 `target_code`、`bucket_view`（逐次 `SAMPLING` 或按题 `AGGREGATE`）、所选桶编码 JSON 数组 `selected_buckets` 核对。聚合视图还要设原 `metric_k`。此扩展依赖目标控制台版本，方法或回执不匹配时保留原范围，停在核对环节。

```bash
bucket_query=$(jq -cen --argjson id "$task_id" --arg t "$target_code" --arg v "$bucket_view" --arg k "${metric_k:-}" '
  select(($id|type=="number" and .==floor and .>0 and .<=9007199254740991) and ($t|length)>0)
  | {reqDTO:({taskId:$id,evalTargetCode:$t,viewType:$v} +
      (if $v=="SAMPLING" then {} elif $v=="AGGREGATE" and ($k|test("^[1-9][0-9]*$"))
       then {aggregateMetricType:"PASS_AT_K",metricK:($k|tonumber)} else empty end))}')
eval_call zeldaEasy.broadscope-eval.modelEvalService.getEvalBucketConfig "$bucket_query" > bucket-result.json
eval_data bucket-result.json | jq -e --argjson q "$bucket_query" --argjson selected "$selected_buckets" '
  $q.reqDTO as $r | select(.taskId==$r.taskId and .evalTargetCode==$r.evalTargetCode and .viewType==$r.viewType
    and .aggregateMetricType==$r.aggregateMetricType and .metricK==$r.metricK and .status=="ACTIVE"
    and (.bucketConfigCode|type=="string" and length>0) and (.totalCount|type=="number" and .==floor and .>=0)
    and .processedCount==.totalCount and (.buckets|type)=="array")
  | select(($selected|type=="array" and length>0 and all(.[]; type=="string" and length>0))
    and ($selected|length)==($selected|unique|length))
  | [.buckets[] | select(.bucketCode as $c | $selected|index($c)!=null) | {bucketCode,count}] as $picked
  | select(($picked|map(.bucketCode)|sort)==($selected|sort)
    and ($picked|all(.[]; .count|type=="number" and .==floor and .>=0)))
  | {taskId,evalTargetCode,viewType,metricK,bucketConfigCode,buckets:$picked}'
```

该目标尚未应用分桶规则时，接口返回成功但业务 `data` 为空，上例会停止。此时交付“未配置分桶”，可选择导出全部或先在控制台设置规则。只查难例数量时交付各桶计数即可。下载全量到本地走[原目标 XLSX 导出](console.md#按需导出)。指定桶或回流平台数据集时，保留原桶编码、视图、目标和用途。平台回流会创建新的数据集，需确认目标空间、名称、训练或评测用途及所选桶。

**应用分桶规则。** 用户授权后，对已完成任务的一个目标和一个视图应用一次规则。先按上例查询现行配置；该作用域已有 `ACTIVE` 规则时，先确认是否替换。`bucket_rules` 是 JSON 数组，每项含不重复的 `bucketName`、不重复的正整数 `order` 和 `conditions`。条件的 `dimensionKey` 是任务所含维度 ID 的字符串，同一桶内不重复。逐次视图的 `operator` 为 `PASS` 或 `FAIL`；按题视图为 `BETWEEN`，`min`、`max` 在 [0,1] 内，且 `min` 不大于 `max`。例如 `[{"bucketName":"失败","order":1,"conditions":[{"dimensionKey":"10013719","operator":"FAIL"}]}]`。

```bash
apply_req=$(jq -cen --argjson id "$task_id" --arg t "$target_code" --arg v "$bucket_view" --arg k "${metric_k:-}" --argjson b "$bucket_rules" '
  select(($id|type=="number" and .==floor and .>0) and ($t|length)>0 and ($b|type=="array" and length>0))
  | {reqDTO:({taskId:$id,evalTargetCode:$t,viewType:$v,buckets:$b} +
      (if $v=="SAMPLING" then {} elif $v=="AGGREGATE" and ($k|test("^[1-9][0-9]*$"))
       then {aggregateMetricType:"PASS_AT_K",metricK:($k|tonumber)} else empty end))}')
eval_call zeldaEasy.broadscope-eval.modelEvalService.applyEvalBucket "$apply_req" > bucket-apply.json
eval_data bucket-apply.json | jq -e 'select(.bucketConfigCode|type=="string" and length>0) | {bucketConfigCode,status}'
```

回执 `status` 为 `APPLYING`。用上面的查询轮询到 `ACTIVE` 后读各桶计数，平台另生成编码为 `OTHER` 的“其他”桶。要取某个桶的样本明细，在[报告分页请求](console.md#逐页核对报告)中加 `queryMode:"BUCKET"`、`bucketConfigCode` 和 `bucketCodes`。北京生产实测：逐次视图按 `FAIL`、`PASS` 分桶得 2、38、0，与报告一致；按桶取得的 2 条正是报告中的两条错答。按题视图 K=1 时，取值 0.5 的题同时命中 [0,0.5] 和 [0.5,1]，归入前一个桶；取值 1 的题落在 [0.5,1]，说明两端都包含。要表达“不含上限”时，把相邻桶的边界错开，或调整桶的先后顺序。

**按桶回流平台数据集。** 回流只带命中样本的原始题面和参考答案，不带本次模型输出。用户确认目标空间、名称、所选桶和数据集类型后提交一次。文本对话（ChatML）任务的 `dataset_type` 为 `17`，提示与参考答案任务为 `2`。下例沿用[原导出](console.md#按需导出)的异步 ID 轮询方式，在本次回流专属目录运行。

```bash
reflow_json=$(jq -cen --argjson id "$task_id" --arg t "$target_code" --arg c "$bucket_config_code" \
  --argjson b "$selected_buckets" --argjson dt "$dataset_type" --arg n "$dataset_name" '
  select(($id|type=="number" and .==floor and .>0) and ($t|length)>0 and ($c|length)>0
         and ($b|type=="array" and length>0) and ($n|test("\\S")))
  | {reqDTO:{taskId:$id,evalTargetCode:$t,viewType:"SAMPLING",exportMode:"BUCKET",bucketConfigCode:$c,
             bucketCodes:$b,exportDestination:"PLATFORM_DATASET",datasetType:$dt,datasetName:$n}}')
[[ ! -e reflow-start.json ]] || { printf '%s\n' '已有回流首调回执，只查原异步 ID。' >&2; exit 1; }
( set -C; printf '%s\n' "$reflow_json" > reflow-request.json )
eval_call zeldaEasy.broadscope-eval.modelEvalService.download "$reflow_json" > reflow-start.json
eval_data reflow-start.json | jq -e 'select(.asyncTaskId|type=="string" and length>0) | {asyncTaskId,asyncTaskStatus}'
```

之后把 `asyncTaskId` 加进同一请求体轮询。完成时回执给出 `datasetGroupId`、`datasetId`；业务失败时轮询回执的 `success` 为 `false`，原因在同层 `message`，按原文交付。2026-11-29 北京生产实测：请求受理并返回异步 ID，随后业务失败，消息为“当前业务空间的数据集数量超过限制，上限100个，已有177个”。这个上限是空间的数据集组配额，计数为同一账号下训练集和评测集的组数合计，用户新建数据集也会遇到。遇到时保留异步 ID 和原消息，不要重复提交；请用户清理不再使用的数据集组，或申请提额后再回流。成功回流的返回字段尚未在本 Skill 实跑核对。用户已有回流回执时，取返回的 `datasetGroupId`、`datasetId`，在原空间[查新版本](../data/versions.md#查询已有数据集版本)核对用途、实收数及发布状态。只有异步任务 ID 时先沿原回执查结果。冻结用于最终评测的样本应与下一轮训练隔离。
