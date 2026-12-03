# 核对预置文本模型

需要百炼为官方模型生成新预测时，沿用原身份、站点、地域和工作空间，把约定的精确模型 ID 设为 `model_id`。已有同口径输出时可直接[给已有预测评分](predictions.md)。先[绑定空间](console.md#绑定原工作空间)，在本次目标专用的空目录中使用 `eval_call`、`eval_data`。以下方法和字段按控制台评测页 `0.0.137` 核对。[选择评测模型](https://help.aliyun.com/zh/model-studio/create-custom-evaluation-task)

**查询模型目录。** 从第 1 页开始，固定文本能力、评测和推理条件。按顶层目录条目数翻页；同一模型组的各版本在 `items[]` 中。页码、总数或实收条目不符时，保留已读页，重新核对目录。

```bash
set -eu -o pipefail
: "${model_id:?请指定原预置模型 ID}"
page=1
size=10
total=
pages=()
while :; do
  query=$(jq -cn --argjson p "$page" --argjson s "$size" '{input:{
    capabilities:["TG","QwQ","Reasoning"],supports:{inference:true,eval:true},
    queryApplyStatus:true,queryPermissions:true,queryActivationStatus:true,
    group:true,queryPrice:true,pageNo:$p,pageSize:$s}}')
  eval_call zeldaEasy.broadscope-platform.modelCenter.listFoundationModels "$query" > "official-raw-$page.json"
  file="official-page-$page.json"
  eval_data "official-raw-$page.json" | jq -e --argjson p "$page" --argjson s "$size" '
    select(.pageNo==$p and .pageSize==$s and (.list|type)=="array")
    | select(.total|type=="number" and .==floor and .>=0)
    | select((.list|length)==([$s, .total-($p-1)*$s]|min))' > "$file"
  next_total=$(jq -r '.total' "$file")
  [[ -z "$total" || "$total" == "$next_total" ]] || exit 1
  total=$next_total
  pages+=("$file")
  (( page * size < total )) || break
  page=$((page+1))
done
jq -se --arg id "$model_id" '
  [.[] | .list[] | if (.items|type)=="array" and (.items|length)>0 then .items[]
                    else select(.group!=true) end | select(.model==$id)]
  | select(length==1) | .[0]
  | select(.supports.eval==true and .supports.inference==true)' "${pages[@]}" > official-model.json
```

**核对推理权限。** 使用具体模型自己的 `supports` 和 `permissions`。组名、近似名、父组的权限或另一个版本的权限均不足以确定目标。若目录明确拒绝推理，先处理原空间权限。目录缺少权限字段时，只在已有同一身份、空间和精确模型的成功调用回执且仍适用时，将 `verified_inference_model` 设为该回执的模型 ID。信息不足时交付待核项，停在创建前。

```bash
target=$(jq -ce --arg id "$model_id" --argjson scope "$(eval_scope)" --arg verified "${verified_inference_model:-}" '
  select(.model==$id and .supports.eval==true and .supports.inference==true)
  | select(.permissions.inference==true or (.permissions.inference==null and $verified==$id))
  | {modelCode:.model,ancestorModelId:.model,supportEval:.supports.eval,scope:$scope}' official-model.json)
printf '%s\n' "$target" > eval-target.json
model_code=$model_id
base_model=$model_id
jq -ce --arg id "$model_id" 'select(.model==$id and (.capabilities|type)=="array" and (.capabilities|length)>0
  and all(.capabilities[]; type=="string" and length>0))
  | {modelId:.model,typeIds:.capabilities,supportEval:.supports.eval}' official-model.json > model-meta.json
```

**预置模型的类型取自目录行。** `getModelDetails` 只登记可训练基模，查 `qwen3.8-flash` 等预置模型会返回业务码 `Train.NotFound.Data`。上面最后一步把这一行的 `capabilities` 写成 `model-meta.json` 的 `typeIds`，[创建任务](console.md#准备并创建自定义任务)直接使用该文件，不再查询基模详情。目录行缺少 `capabilities` 时停在创建前，保留原目录回执待核。

保留原目录回执、`eval-target.json` 与 `model-meta.json`，按[模型与推理设置](inputs.md#模型与推理设置)核对采样配置。只问能否评测时，交付该目标和依据即止。
