# 继续人工标注

含人工维度的任务等待标注时，任务详情可能仍显示 `SCORING`，报告行显示 `MARKING`、该人工维度为 `WAITING`；全部行标注后任务直接转为 `FINISH`。以行和维度的状态为准。自定义任务处于 `MARKING`，或处于 `SCORING` 且目标行为 `MARKING` 时，在原空间打开任务明细，让评测人员查看指定模型的该次输出并选择标签。记录原任务 `task_id`、目标 `target_code`、该条输出的 `row_code`、人工维度键 `dimension_key` 和评测人员选定的原文 `manual_label`。同题多次采样使用各自的输出编码。只查询状态或尚无人选择标签时，交付待标注项和原任务入口。[人工标注评测](https://help.aliyun.com/zh/model-studio/evaluation-manual-annotation)

以下命令沿用[原空间调用](console.md#绑定原工作空间)，依赖控制台评测页面 `0.0.137`。沿用同一私有运行目录，每行每维度单独操作。`row_number` 是原目标报告中该条输出的序号（从 1 起，每页一条）。用户首次授权提交用 `manual_action=submit`；查询上次提交是否落库用 `manual_action=check`。

```bash
set -euo pipefail
case "$manual_action" in submit|check) ;; *) exit 2 ;; esac
manual_api=zeldaEasy.broadscope-eval.modelEvalService
task_query=$(jq -cen --argjson id "$task_id" 'select(($id|type)=="number" and $id>0 and $id==($id|floor)) | {reqDTO:{id:$id}}')
eval_call "$manual_api.get" "$task_query" > manual-task.json
eval_data manual-task.json | jq -e --argjson id "$task_id" --arg target "$target_code" '
  select(.id==$id and .taskType=="GRADER" and (.status=="MARKING" or .status=="SCORING" or .status=="FINISH")
         and ($target|length)>0)
  | .evaluationTaskConfig.graderTaskConfig as $c
  | select(([$c.evalTargetList[] | select(.targetCode==$target)]|length)==1)
  | {status,columns:($c.columnConfig.graderColumns // [])}' > manual-task-info.json

row_query=$(jq -cen --argjson id "$task_id" --arg target "$target_code" --argjson n "$row_number" '
  select(($n|type)=="number" and $n>0 and $n==($n|floor)) | {reqDTO:{taskId:$id,evalTargetCode:$target,pageNum:$n,pageSize:1}}')
eval_call "$manual_api.getEvalReport" "$row_query" > manual-page.json
eval_data manual-page.json | jq -e --arg row "$row_code" '
  select(($row|length)>0 and (.data|type)=="array" and (.data|length)==1 and .data[0].code==$row)' >/dev/null
item_query=$(jq -cn --arg row "$row_code" '{reqDTO:{code:$row,realTime:true}}')

manual_field() {
  eval_call "$manual_api.getEvalReportItem" "$item_query" > manual-item.json || return 1
  eval_data manual-item.json | jq -e --slurpfile task manual-task-info.json \
    --arg row "$row_code" --arg key "$dimension_key" --arg chosen "$manual_label" '
    select(.code==$row and ($key|length)>0 and ($chosen|length)>0)
    | [.graderFields[] | select(.key==$key)] | select(length==1) | .[0] | select(.isAuto==false)
    | . as $field | [$task[0].columns[] | select(.key==$key)] as $cols
    | select(($cols|length)<=1) | $cols[0].options as $opts | $field.graderConfig.labels as $labels
    | select($opts==null or $labels==null or ($opts|sort)==($labels|sort))
    | ($opts // $labels) as $allowed | select(($allowed|type)=="array" and
        ($allowed|all(.[]; type=="string" and length>0)) and ([$allowed[]|select(.==$chosen)]|length)==1)
    | {status,value}'
}

field=$(manual_field)
if jq -e --arg chosen "$manual_label" '.status=="SUCCEED" and .value==$chosen' <<<"$field" >/dev/null; then
  printf '%s\n' '该行的人工标签已核实。'
elif [[ "$manual_action" == submit && ! -e manual-intent.json ]]; then
  jq -e '.status=="MARKING"' manual-task-info.json >/dev/null ||
    { jq -e '.status=="SCORING"' manual-task-info.json >/dev/null &&
      eval_data manual-page.json | jq -e '.data[0].status=="MARKING"' >/dev/null; }
  jq -e '.status=="WAITING" and .value==null' <<<"$field" >/dev/null
  manual_request=$(jq -cn --arg row "$row_code" --arg key "$dimension_key" --arg chosen "$manual_label" \
    '{reqDTO:{code:$row,graderFields:[{key:$key,value:$chosen}]}}')
  (set -C; printf '%s\n' "$manual_request" > manual-intent.json)
  if eval_call "$manual_api.submitManualGraderResult" "$manual_request" > manual-submitted.json; then
    eval_data manual-submitted.json | jq -e '.==true' >/dev/null || printf '%s\n' '提交回执待核。' >&2
  fi
  manual_field | jq -e --arg chosen "$manual_label" 'select(.status=="SUCCEED" and .value==$chosen)'
else
  printf '%s\n' '待核：保留原行、维度、标签与写入记录。' >&2
  exit 1
fi
```

回读同一行、维度、状态和标签后，只确认这一项。其他样本或维度仍可使原任务处于 `MARKING`。结果失联、仍待标、已有不同标签或页面版本变化时，保留记录并用 `check` 在原任务只读核对；已有不同结果须由评测人员核实。全部标注后回到[按原任务核对结果](console.md#逐页核对报告)。[人工评分维度](https://help.aliyun.com/zh/model-studio/evaluation-dimension-manual)
