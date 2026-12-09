# 给已有文本输出评分

基模或候选模型已经生成了每条样本的答案时，选择“推理结果集”。平台直接评分表格中的 `Output`，候选模型新增推理次数为零。使用大模型裁判仍会产生裁判调用。多模态评测和只有提示、尚待生成答案的任务请走[在线评测](console.md)。[官方操作与适用范围](https://help.aliyun.com/zh/model-studio/create-custom-evaluation-task)

## 准备或复用结果集

- **已有任务或报告**。核对原空间、输出文件摘要、产出模型、完整样本清单以及评分维度版本。全部一致就按原任务 ID 和目标码[读取报告](console.md#逐页核对报告)。仅缺另一侧的评分时，复用已完成一侧。
- **已有上传回执**。核实同一空间的对象键、文件摘要和样本数，复用原 `result_file_key`。控制台成功上传的文件条目可取 `key`、`response.key` 或 `data.key`。
- **核对评分对象**。平台按第一张工作表的列位置读取，跳过表头。A 列放 `Prompt`，B 列放参考答案 `Completion`，C 列放模型答案 `Output`。A 或 C 去除首尾空白后为空，整行跳过。评分器允许无参考答案时，B 可以留空。B、C 颠倒会拿参考答案当模型输出评分，即使行数完全一致。每份表对应一个产出模型，按原样本键逐行比对 A、B、C 与冻结的提示、参考答案、预测。
- **表格使用公式时**。读取公式可能得到工作簿上次保存的计算值，取值失败时也可能读到公式文本。若 C 列显示旧答案、引用 B 列或为空，按样本键从冻结预测恢复 C，将三列另存为文本值，再核对覆盖数、行映射和新文件摘要。已有预测可直接复用。比如本地有 17 条，1 条 C 为空，另 1 条 C 的缓存与冻结预测不符，则 16 条通过 A/C 非空检查，其中仍有 1 条评分对象错误。平台实收和评分数需在原任务对账。原对象键只用于原文件，新文件需匹配自己的上传回执。

**从本地上传**。使用已有结果表或模板，按上面的表头和列顺序准备第一张工作表。核对表格内容后，把路径、核过的 SHA-256、数据行数分别设为 `result_file`、`result_sha256`、`sample_count`。若仅允许 `bl` 本身发出请求，复用已核实的对象键；缺键时停在本地备表。若已授权辅助脚本向签名目标上传文件，沿用[原工作空间](console.md#绑定原工作空间)，从安装的 `bailian-ft` 目录运行以下命令。脚本检查 Excel 容器、2 MiB 上限和摘要，通过 `bl` 取得上传表单，再通过 HTTPS 直接把同一份文件发送到该表单授权的 OSS 路径，保留扩展名。回执中的 `reviewedCount` 记录你已核对的行数，平台实收数要在任务中查。

```bash
unset result_file_key
(umask 077; set -C
 python3 "$skill_dir/scripts/upload_eval_file.py" --format predictions --file "$result_file" \
   --config "$profile" --console-region "$console_region" --console-site "$console_site" \
   --workspace-id "$workspace_id" --console-switch-agent "$switch_agent" \
   --expected-sha256 "$result_sha256" --expected-count "$sample_count" \
   > predictions-uploaded.json 2> predictions-upload-error.txt) &&
  result_file_key=$(jq -er --arg sha "$result_sha256" --argjson n "$sample_count" '
    select(.sha256==($sha|ascii_downcase) and .reviewedCount==$n) | .fileKey | select(type=="string" and length>0)' predictions-uploaded.json)
```

该命令只处理网关下发的标准 HTTPS OSS 表单。若站点需要额外字段或专有端点、未返回可用前缀，交付原空间、文件摘要、样本数和具体缺项，停在上传阶段。

### 上传回执异常时怎么接续

脚本请求 OSS 在写入成功时返回 HTTP 200 和空正文。200 带登录页或错误 XML、其他 2xx、5xx 或发送后断连，都要保留本次尝试目录，在 `predictions-upload-error.txt` 找原桶和对象键。先核对原空间的上传记录和文件内容，再决定是否能复用。只有候选键、文件名或本地行数时，交付待核实的对象及本地摘要，暂停评分和补传。403 时先核对原身份和上传授权。上述命令会保护旧文件，再次运行遇到已有回执就读取原记录。已有评分任务 ID 时直接[回查原任务](console.md#查询原任务和评测进度)。[OSS 表单上传回执](https://help.aliyun.com/zh/oss/developer-reference/postobject)

## 创建只评分的任务

沿用[原空间的 Console 函数](console.md#绑定原工作空间)。准备任务名 `task_name`、上传的对象键 `result_file_key`、产出模型的 `model_code`、其 `base_model` 和[已发布的评分维度](inputs.md#复用或发布评分维度) `dimension_id`。将原生成回执里已知的参数存为 `generation.json`，例如 `{"temperature":0,"enable_thinking":false,"stop":[]}`。无显式参数时用 `{}`；原始配置缺失时另记“生成参数未知”，保留原预测。当前模型的默认值仅用于新推理。确认单注明百炼只给已有输出评分，被测模型新增推理 0 次；若希望新参数生效，先核对重新推理的范围与授权。下列请求按控制台评测页面 `0.0.137` 核对，使用一个文本目标、一个维度、并发 1。

```bash
predictions_request() {
  jq -en --arg name "$task_name" --arg key "$result_file_key" --arg model "$model_code" \
    --arg base "$base_model" --arg dim "$dimension_id" --slurpfile gen generation.json '
    select(($gen|length)==1 and ($gen[0]|type)=="object"
           and ($name|length)>0 and ($model|length)>0 and ($base|length)>0
           and ($key|test("\\.(xls|xlsx)$";"i")) and ($dim|test("^[1-9][0-9]*$")))
    | ($key | split("/") | last) as $file
    | ($gen[0] | del(.systemMessage) | with_entries(select(.value!=null))) as $p
    | ({} + (if ($p|length)>0 then {modelParam:($p|tojson)} else {} end)
          + (if ($gen[0].systemMessage // "")!="" then {systemMessage:$gen[0].systemMessage} else {} end)) as $predict
    | ({modelId:$model,modelName:$model,modelType:"BM",source:"DASH_SCOPE",ancestorModelId:$base,parameters:$p}
       + (if ($predict|length)>0 then {predictConfig:$predict} else {} end)) as $m
    | {reqDTO:{taskName:$name,taskType:"GRADER",source:"EVALUATION",modelConfigList:[$m],
        bindLeaderboard:false,leaderboardList:[],evaluationTaskConfig:{
          taskModeConfig:{mode:"OFFLINE"},taskConcurrency:1,graderTaskConfig:{
            evalScenario:"text_generation",evalTaskType:"TG",targetConcurrency:1,inferenceSampleCount:1,
            evalSetList:[{source:"user_upload",fileName:$file,fileId:$file,fileConfigMap:{CUSTOM:{fileKey:$key}}}],
            evalTargetList:[{type:"system",targetCode:("target-"+$model),config:{modelConfig:$m}}],
            dimensionList:[{configSource:"DIMENSION",dimensionCode:$dim}]}}}}'
}
```

在本次评分专属的私有目录生成草稿，记录原 profile、站点、地域和工作空间。核对这份草稿中的结果集、模型、维度和费用。只评分的条目应当只有 `fileConfigMap.CUSTOM`。沿用旧草稿时若还带 `JSONL`，平台会优先读取 JSONL。先用原 Excel 对象键重新组装草稿，有发送记录时先回查原任务，再决定是否授权提交修正草稿。

```bash
predictions_request > predictions-create.json && eval_scope > predictions-scope.json
```

获得本次评分授权后，沿用上述函数、已核实的输入和原目录。提交时用同一组输入重新组装只评分请求，逐字段比对已复核草稿和原空间；匹配才发送一次。草稿、空间或输入变化时，核对变化项再决定是否重新授权。接续旧记录而缺少空间回执时，在原空间用已确认的输入重建草稿并核对。首次发送前在私有目录独占写入 `create-attempt.json`。已有发送记录、旧版创建回执或创建响应丢失时，设 `task_type=GRADER`，按[原空间任务对账](console.md#准备并创建自定义任务)查找候选，再比对结果集对象键、产出模型、维度和发送时间。

```bash
umask 077
scope=$(eval_scope)
submit_json=$(predictions_request | jq -ces --argjson scope "$scope" \
  --slurpfile origin predictions-scope.json --slurpfile draft predictions-create.json '
  if length==1 and .==$draft and $origin==[$scope] then .[0]
  else error("只评分草稿与当前输入或空间不符，请核对原记录。") end') || exit 1
if [[ -e predictions-created.json || -e create-receipt.json ]]; then
  printf '%s\n' '请先核对已有创建回执。' >&2; exit 1
fi
( set -C; jq -c --argjson scope "$scope" \
    '{scope:$scope,taskName:.reqDTO.taskName,taskType:.reqDTO.taskType,sentAt:(now|todateiso8601)}' \
    <<< "$submit_json" > create-attempt.json ) || {
  printf '%s\n' '已有发送记录，请只读对账。' >&2; exit 1
}
eval_call zeldaEasy.broadscope-eval.modelEvalService.create "$submit_json" > predictions-created.json || exit 1
task_id=$(eval_data predictions-created.json | jq -er '.id | select(type=="number" and .>0 and .==floor and .<=9007199254740991)')
```

## 核对已有预测的评分报告

按[原任务查询](console.md#查询原任务和评测进度)用 `task_id` 取回 `task.json`，核对唯一目标的模型和类型，使用**详情返回的** `targetCode` [逐页读取报告](console.md#逐页核对报告)。按原文件逐条对照实际输出和评分，交付原始、实收、已评分、跳过及失败条数。

结果集原表只有 `Prompt`、`Completion`、`Output` 三列时，对每个模型分别核对。取齐原目标的报告页和完整字段，把这三列原文组合作为键，分别统计原表和报告中每个键出现多少次。出现两次的相同记录应保留两次。逐键次数一致后，核对该维度全部判分，再按原分母交付该模型的指标。次数有差异时，即使总行数相等，也要列出缺少和多出的记录数，该报告对冻结集的全量准确率填待核。原表仍可按预注册规则独立复算本地准确率。交付时将本地复算和平台报告分列，分别注明分母。报告内用 `evalDataCode` 和 `sampleIndex` 识别记录。重复行缺少可区分的业务键时，逐题配对仍待核，不能从页内顺序推定两侧的对应关系。[官方报告说明](https://help.aliyun.com/zh/model-studio/view-evaluation-results)

若原文次数不合，先定位差异列，从原表与同一任务的完整明细核实实际变化。只有在当前导入路径的转换规则也有依据时，才可按该规则重核受影响的列。例如某次 XLSX 导入去掉了题面开头的换行；已核的文本读取只去掉两端码值不高于 U+0020 的字符，题中的空格和不换行空格 U+00A0 仍有意义。把差异处的字符打印为 Unicode 码位，例如 U+000A 和 U+00A0，视觉上相似的空白可能采用不同的导入规则。保留原值、报告回显及两次核对的差数，其他列按原字节比对。还须核实金标、模型输出与原评分规则逐条相符。三列组合的次数全部吻合后，可交付该模型的完整指标；转换后重合的两条应分别保留次数，将它们可能对应的原题作为一组交付。若差异超出已核转换，或转换改变了判分，平台对原冻结集的全量指标继续待核。例如原题首字符是 U+00A0，这次转换保留它；若报告里这个字符消失，则原组合少一条、另一组合多一条。即使两者金标、输出、分数相同，也只交付原表独立算出的准确率。

```bash
target_code=$(eval_data task.json | jq -er --argjson id "$task_id" --arg model "$model_code" '
  select(.id==$id) | .evaluationTaskConfig.graderTaskConfig.evalTargetList
  | select(length==1) | .[0] | select(.type=="system" and .config.modelConfig.modelId==$model)
  | .targetCode | select(type=="string" and length>0)')
```
