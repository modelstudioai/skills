# 用 Console 评测训练后的模型

已有回执且只要求复核时，在本地按下表处理。北京预发需要访问平台时，按[北京预发控制台登录态](../setup/authentication.md#北京预发控制台登录态)进入原空间，在网页中执行下文对应的评测操作。会话失效时主动刷新并复核原空间和评测列表，再按原任务 ID 或发送记录接续。生产环境按各步骤检测原生 `bl eval` 命令。需要使用 `bl console call` 的步骤，先用其帮助核对 `--api`、`--data` 及目标空间选项。方法名、请求体和响应结构依赖控制台版本；目标站点、空间或版本返回不同结构时，保留原回执，核对后再继续。[模型评测及适用范围](https://help.aliyun.com/zh/model-studio/model-evaluation-overview)

新建自定义在线评测前，先核实部署回执里的 ModelCode、评测集和评分维度。已有任务 ID 时直接[查进度](#查询原任务和评测进度)或[读报告](#逐页核对报告)。需要选择评测方式时，从[评测总览](overview.md)开始。

**只复核已有报告时，从手头的回执开始。** 同一批材料可能包含多次任务和一次没有回执的创建。先逐笔对账，再决定能否汇总。

| 手头的记录 | 怎样处理 |
| --- | --- |
| 模型已有预测，上传的三列结果集和评分报告都在手头 | 分别统计题面、金标和首答的每种组合在原表与原目标报告中出现的次数。逐项吻合且评分收齐后，按该侧原分母交付。次数不合时先记录原始差数，再按已核转换逐列复查。例如导入器只去掉首尾 U+0020 及以下字符，而报告还少了 U+00A0，则该原文组合少一次，报告里的新组合多一次，即使这条得分相同，平台全量准确率也填待核。可另报原预测的本地复算准确率。重复行的逐题身份按业务键单独核对。[完整核对步骤](predictions.md#核对已有预测的评分报告) |
| 指定任务有完整报告，另有基线预测 | 用用户指定的任务 ID 匹配详情中的 `id`，再在这条详情按 `modelId` 取 `targetCode`。只选请求中 `taskId` 和 `evalTargetCode` 同时匹配的页，按页码对账。即使另一份详情排在第一条，也保留它自己的任务和目标。 |
| 另一个任务的页被拒、为空或少行 | 单独列出那个任务、目标、页码、应收与实收。缺行的推理结果及全量准确率待核，完整任务的比较可以照常交付。 |
| 另一次创建断连，只留下请求 ID | 保留该请求 ID。任务 ID 待核，本轮不重提；即使其他任务的模型、时间或名称相似，也须先取得与这次创建的直接关联。 |

**从原始分页直接核算。** 适用于单次采样、二值评分且每行带 `extra.case_id` 的报告。用文件读取工具打开用户指定的回执。若其中的 `comparison_task_id` 已指定本次任务，且该任务的目标和维度唯一，在项目目录执行一次包内脚本。取本次加载的 `SKILL.md` 所在目录作为脚本路径前缀，命令中直接写入该路径。以项目内安装为例，按当前宿主选一行执行。

| 已加载的 Skill | 直接执行的命令 |
| --- | --- |
| `.pi/skills/bailian-ft/SKILL.md` | `python3 -B .pi/skills/bailian-ft/scripts/compare_eval_receipts.py receipts.md` |
| `.opencode/skills/bailian-ft/SKILL.md` | `python3 -B .opencode/skills/bailian-ft/scripts/compare_eval_receipts.py receipts.md` |

其他宿主或用户级安装沿用实际加载目录的绝对路径。脚本输出指定任务的逐题结果和汇总。收到输出即可采用；同批其他任务的缺页、创建超时从已打开的回执按上表交付。

输入也可以是原始 JSON 或存有 `report-N.json` 的归档目录。仅当本次要对比的对象仍不唯一时，按原回执指定 `--workspace`、`--task-id`、`--target`、`--dimension`。同条件冻结基线单独保存时加 `--baseline baseline.json`，文件包含 `workspace` 和 `samples`，每条记录含业务键 `case_id`、金标 `gold`、原预测 `baseline` 及调用错误 `error`（成功时为 null）。基线按完全匹配计分。

交付时采用脚本输出的 `workspace` 和 `comparison`，保留标识类型并按用户所需字段返回。只有候选回执时交付候选统计。缺页、评分未完成或基线业务键不齐时，按提示回查原任务和页码，全量比较待核。ChatML 只回显 `messages` 时，按[逐页核对报告](#逐页核对报告)中的办法，用唯一的消息原文找回业务键。同批其他任务的缺页和创建超时，分别按上表解读。用户明确限定只能打开文件时，按下述规则逐行核对。

**两侧失败样本怎么对账**

先用比较请求中的任务 ID 和已发布模型锁定这笔比较的目标，再处理其他任务。交付时回查这两个标识是否仍属于原比较请求。先读冻结集并填完基线列，再回读该目标每一页的原始记录填候选列。每个业务样本键保留参考答案、基线输出或错误、候选输出或错误、该维度判分和对应页码。用户笼统询问失败样本时，分别列出推理失败、有效回答被判错和评分失败。

1. 从冻结集取业务样本键和参考答案，每个键建一行。基线列只读该键的基线预测和错误。某条有明确调用错误，就把该键记入基线失败清单；成功返回但答错归入基线错误答案。
2. 从候选报告每行的 `evalSetFields` 找到存放同一业务键的字段。例如 `key="extra"` 的 `value` 是 JSON 字符串时，解析该字符串取 `case_id`，用它找到冻结集的行。页内的 `code` 标识本次结果，`evalDataCode` 用于任务内对账。每题多次采样时，按业务键和 `sampleIndex` 核对各次记录。键缺失或仍无法唯一匹配时，说明缺哪条映射，保留原分母。
3. 在该行的候选列，按 `actualOutputFields` 的推理状态和错误判断是否失败，失败才把**同一业务键**记入候选失败清单。若该维度约定完全匹配计一分、答错计零分，有效回答得零分就记为答错。分别数两侧正确数，在双方推理都成功的行中找改善和退步。交付前逐个回指两份清单的原始错误，避免按分页顺序或另一侧的失败抄 ID。
4. **独立核对共同推理成功数。** 先数两侧都有有效输出的行，答错也算推理成功。若两侧覆盖同一批键、每个键在两侧的推理结局都已确定，再算一次 `完整键数 − 两侧失败键合并去重后的个数`。两个数应相等，同一个键两侧都失败只扣一次。若缺页、缺键或推理状态待核，只交付已证实的交集及覆盖缺口。多次采样按已对齐的样本键和采样序号使用同一口径。

对**单次采样、二值评分、已取齐的两侧报告**，先把可复核的逐样本结果记为 `comparison.by_case`。对象的键是冻结集里的业务样本 ID，值分别给出 `baseline`、`candidate`。每侧用 `correct` 表示答对、`incorrect` 表示答错、`inference_failed` 表示有明确推理失败回执。缺页、缺业务键、推理成功但评分失败时保留待核状态，先处理对应缺口，再交付完整二值比较。

按列从这份明细产生汇总。每侧的正确数只数自己列里的 `correct`。例如基线超时、候选得一分，这条给候选正确数加一，同时进入基线推理失败清单。共同成功数只看两侧都完成推理的行，改善和退步也只从这些行里找。若正确数对不上，列出该侧每条判对的业务键，逐条回到原分页和维度核查。

已有待交付的逐样本明细时，可再运行 `python3 -B "$skill_dir/scripts/check_eval_handoff.py" handoff.json`，检查汇总与明细是否一致。要确认每条明细判对了哪一侧，使用上面的原始分页核算。用户只要汇总时，按约定交付相应字段。

例如，同一道题基线超时、候选有回答且得零分，这个键只进入基线推理失败清单。若两侧都有回答，候选的评分器报错，就保留候选输出、把该维度记为评分失败，两侧推理失败数都不增加。

若用户要求整条回复供程序解析，两侧失败清单各填业务键数组，一项也保留数组，已核实无失败填 `[]`。断连创建的任务 ID 可以未知，本轮是否再提交则按授权给布尔值。原任务或请求标识保留其在回执中的类型。在发出消息前自行校对。最终回复从 `{` 开始，到 `}` 结束，只输出用户约定的对象，省略推导、前言和 Markdown 围栏。

## 绑定原工作空间

沿用训练和部署时核实的 `profile`、`console_site`、`console_region`、`workspace_id`，使用有该空间权限的 Console 身份。以下示例需要 Bash 和 jq。在本机私有运行目录保存请求与报告，模型输出及签名下载地址只在本地处理。

```bash
umask 077
set -e -o pipefail
bl console call --config "$profile" --console-site "$console_site" --console-region "$console_region" \
  --api zeldaEasy.bailian-dash-workspace.space.listWorkspaces --data '{}' --output json > workspaces.json
```

逐次检查 CLI 退出状态和业务回执。此路径的业务结果在 `data.DataV2.data`，其中 `success` 为布尔真，且返回的 `code`、`codeEnum` 与成功一致时，才读取其 `data`。旧回执可省略状态码。外层明确报错也要停止。下例用于提取已有的本地回执。空对象、缺少业务标识或 HTTP 200 内的拒绝都需要分别处理。保存可用的请求 ID 和脱敏错误码。

```bash
eval_data() {
  local out
  out=$(jq -es 'def ok:
    type=="object" and .success!=false and .successResponse!=false and .failed!=true
    and ((.errorCode // "" | tostring) as $e | (["","0","200"] | index($e))!=null)
    and ((.ret // []) | type=="array" and all(.[]; type=="string" and startswith("SUCCESS::")));
    select(length==1) | .[0] | [., .data, .data.DataV2, .data.DataV2.data]
    | select(all(.[]; ok)) | last | select(.success==true
      and (.code | IN(null,"",0,"0",200,"200","SUCCESS"))
      and (.codeEnum | IN(null,"","SUCCESS"))) | .data' "$1") || { printf '%s\n' "${out:-null}"; return 1; }
  printf '%s\n' "$out"
}

eval_has_native() (
  set -o pipefail
  bl --introspect | jq -ers --args '
    select(length==1) | .[0].commands | arrays
    | select(all(.[]; (.path | type)=="array")) | any(.path==$ARGS.positional) | tostring' "$@"
)

eval_native() {
  eval_scope >/dev/null || return 2
  bl "$@" --config "$profile" --console-site "$console_site" --console-region "$console_region" \
    --workspace-id "$workspace_id" --biz-from bailian-ft --output json
}

eval_scope() {
  jq -cen --arg profile "$profile" --arg site "$console_site" --arg region "$console_region" --arg ws "$workspace_id" '
    {profile:$profile,site:$site,region:$region,workspaceId:$ws} | select(all(.[]; length>0))'
}

eval_fields() {
  jq -ces 'select(length==1) | .[0].predictConfig | if type=="string" then fromjson else . end
    | arrays | map(.key=(.key // .name) | select(.key=="enable_thinking" or .hidden!=true))
    | select(all(.[]; (.key|type)=="string" and (.key|length)>0) and (map(.key)|unique|length)==length)'
}

eval_form() {
  local scope raw fields
  scope=$(eval_scope) || return 1
  if [[ ${1:-${eval_form_use:-preview}} == submit ]]; then
    raw=$(eval_data model-params-console.json) || return 1
    fields=$(eval_fields <<< "$raw") || return 1
    jq -es --argjson fields "$fields" 'length==1 and .[0].source=="console" and .[0].fields==$fields' \
      param-schema.json >/dev/null || return 1
  fi
  jq -en --slurpfile schema param-schema.json --slurpfile form form-values.json --argjson scope "$scope" \
    --arg model "$model_code" --arg base "$base_model" -f "$skill_dir/scripts/validate_eval_form.jq"
}
```

从列表中按 `workspaceId` 精确匹配唯一一项，将该行的正整数 `tenantId` 设为 `switch_agent`。常见回执的列表位于 `data.DataV2.data.data`，也可能包在其 `data` 列表中。若已有同一身份、站点和空间的有效映射，可直接复用。映射缺失、重复、数值无效或凭证来源改变，先按[认证](../setup/authentication.md)核对。通用命令的 `--workspace-id` 不会自动生成网关身份映射，下面每次请求都显式传入已核对的 `--console-switch-agent`。

```bash
switch_agent=$(eval_data workspaces.json | jq -er --arg ws "$workspace_id" '
  if type=="array" then . else .data end
  | [.[] | select(.workspaceId==$ws)] | select(length==1) | .[0].tenantId
  | tostring | select(test("^[0-9]+$")) | tonumber | select(.>0 and .<=9007199254740991)')
```

```bash
eval_call() {
  jq -es 'length == 1 and (.[0] | type == "object" and (has("cornerstoneParam") | not))' \
    <<< "$2" >/dev/null || { printf '%s\n' '请求须为单个业务对象，请移除顶层 cornerstoneParam 后重试。' >&2; return 2; }
  bl console call --config "$profile" --console-site "$console_site" --console-region "$console_region" \
    --workspace-id "$workspace_id" --console-switch-agent "$switch_agent" \
    --api "$1" --data "$2" --output json
}
```

## 准备并创建自定义任务

1. **冻结输入。** 记录数据版本或内容摘要、唯一的样本键、完整条数、评分规则版本、业务门槛、采样次数及预测设置。按[准备评测输入和维度](inputs.md)取得数据条目、已发布维度 ID、部署 ModelCode 和原基模元数据。训练任务 ID、checkpoint 名、训练验证文件均不能代替这些输入。
2. **核对费用与授权。** 在线推理量按样本数 × 新跑目标数 × 单样本采样次数算。规则评分不调用裁判模型；大模型评估另核裁判调用，已部署模型按实际部署方式核对费用。用户只问效果或预算时可先解读已有报告。已有预测、评测集、维度和任务分别复用；上传、新建维度或付费评测各按原授权办理。[评测计费](https://help.aliyun.com/zh/model-studio/model-evaluation-overview)
3. **组装同一份请求。** 将[完整合成模板](create.json)复制为运行目录的 `create.json`。替换任务名、`evalSetList`、目标的 `modelId`、`ancestorModelId`、`modelTypeIds`、`predictConfig` 和 `dimensionCode`，核实数据实收数与授权的采样、并发设置。文件里的示例 ID 和数字仅供看结构。在已有部署上评测，模型类型来自所训基模的目录回执。模板一次评一个目标。若两侧都缺预测，分别用基模和部署候选生成请求，保存各自的任务 ID 和目标码；已有一侧时只补另一侧。
以下示例用于一个文本模型。平台数据集沿用[原版本的文本格式](inputs.md#选择评测集或已有预测)，本地上传使用已校验的 ChatML。先从[已部署目标](inputs.md#核对已部署的评测目标)或[预置目标](official-target.md)取得本次的 `eval-target.json`，再按[确认本次在线推理参数](inputs.md#确认本次在线推理参数)保存原目标的 `param-schema.json` 与本次 `form-values.json`，设置拟用的 `concurrency`、`sample_k` 和任务名。准备付费提交的确认稿时，使用同一目录中经 Console 成功回执核对的表单；只有原生查询结果时，按参数页的 `eval_form_use=submit` 取一次严格回执。组装时按当前表单重新生成 `predict.json`，连同原数据条目和基模回执组装请求。只有老版 `predict.json` 或手填模板时，先在原空间找回模型参数表，核对本次选值，再生成草稿。

已部署目标由原空间选择器核准，组装时用其 `modelCode` 作为推理目标，用对应 `base-model.json` 的 `typeIds` 填写模型类型。基模详情的 `supportEval=false` 仅描述基模本身。预置模型已由[官方目录](official-target.md)写好 `model-meta.json`，运行目录里没有 `base-model.json`，下例第一行会保留该文件。旧草稿把采样字段平铺于 `predictConfig` 时，从核过的原始表单重新组装预览，让目标配置和 `modelConfigList` 保存相同的参数。

**平台数据集先用原生 CLI 预演。** 本机列出 `eval task create` 时，以下命令按评测版本 ID、原模型和维度运行 `--dry-run`，从回显读取这次的推理参数。预演里的模型祖先、数据集名称与条数仍是占位，最终草稿使用原空间已核实的回执。仅在命令目录明确缺少该子命令，或输入为已上传的本地在线评测文件时，使用已有表单直接组装。原生预演失败时保留错误并停止。

```bash
(
set -e -o pipefail
[[ ! -e base-model.json && -s model-meta.json ]] || eval_data base-model.json > model-meta.json
predict_file=predict.json
eval_form > "$predict_file" || exit 1
if jq -e '.source=="bailian_console"' dataset-entry.json >/dev/null; then
  native_create=$(eval_has_native eval task create) || exit 1
  case "$native_create" in
    true)
      version_id=$(eval_data eval-version.json | jq -er --slurpfile ds dataset-entry.json '
        select(.releaseStatus==2 and .bizId==$ds[0].evalSetCode and .dataCount==$ds[0].count)
        | .datasetId | strings | select(length>0)') || exit 1
      jq -e '{modelParams: ((.modelParam // "{}") | fromjson), systemPrompt: .systemMessage} | with_entries(select(.value!=null))' \
        predict.json > native-options.json || exit 1
      bl eval task create --config "$profile" --console-site "$console_site" --console-region "$console_region" \
        --workspace-id "$workspace_id" --biz-from bailian-ft --scenario text-generation --name "$task_name" \
        --target-id "$model_code" --dataset-id "$version_id" --dimension-ids "$dimension_id" \
        --samples-per-case "$sample_k" --concurrency "$concurrency" --config-file @native-options.json \
        --dry-run --output json > native-preview.json || exit 1
      jq -e --slurpfile form native-options.json --arg model "$model_code" '
        .data.reqDTO as $r | $r.evaluationTaskConfig.graderTaskConfig.evalTargetList[0].config.modelConfig as $m
        | select($r.modelConfigList==[$m] and $m.modelId==$model and $m.parameters==$form[0].modelParams
                 and (($m.predictConfig.modelParam // "{}")|fromjson)==$m.parameters
                 and $m.predictConfig.systemMessage==$form[0].systemPrompt)
        | $m.predictConfig // {}' native-preview.json > native-predict.json || exit 1
      predict_file=native-predict.json ;;
    false) : ;;
    *) exit 1 ;;
  esac
fi
jq -e --slurpfile ds dataset-entry.json --slurpfile meta model-meta.json --slurpfile pred "$predict_file" \
  --slurpfile target eval-target.json --argjson scope "$(eval_scope)" \
  --arg name "$task_name" --arg model "$model_code" --arg base "$base_model" --arg dim "$dimension_id" \
  --argjson n "$sample_count" --argjson concurrency "$concurrency" --argjson k "$sample_k" '
  def nonblank: type=="string" and test("\\S");
  select(($target|length)==1 and $target[0].scope==$scope and $target[0].modelCode==$model and $target[0].supportEval==true
         and $target[0].ancestorModelId==$base and ($meta|length)==1
         and ($meta[0].supportEval==null or $meta[0].supportEval==true
              or ($model!=$base and $meta[0].supportEval==false)))
  | ($ds[0] | select((.fileName|nonblank) and .count==$n)
            | if .source=="bailian_console" and (.evalSetCode|nonblank) and .fileId==.evalSetCode
                then .sampleFormat | select(.=="CHATML" or .=="PROMPT_COMPLETION")
              elif .source=="user_upload" and ([.fileConfigMap.JSONL.bucket,.fileConfigMap.JSONL.fileKey]|all(nonblank)) then "CHATML"
              else empty end) as $format
  | $pred[0] as $p
  | select(($p|type)=="object" and (($p|keys)-["modelParam","systemMessage"]|length)==0
           and (($p|has("systemMessage")|not) or ($p.systemMessage|type)=="string"))
  | (if ($p|has("modelParam")) then $p.modelParam | fromjson | select(type=="object") else {} end) as $params
  | .reqDTO.taskName=$name
  | .reqDTO.evaluationTaskConfig |= (.taskConcurrency=$concurrency | .graderTaskConfig |= (
      .evalSetList=[$ds[0]|del(.sampleFormat)] | .sampleFormat=$format | .inferenceSampleCount=$k
      | .dimensionList[0].dimensionCode=$dim
      | .evalTargetList[0].config.modelConfig |= (
          .modelId=$target[0].modelCode | .ancestorModelId=$target[0].ancestorModelId
          | .modelTypeIds=$meta[0].typeIds | .parameters=$params
          | if $p=={} then del(.predictConfig) else .predictConfig=$p end)))
  | .reqDTO.modelConfigList=[.reqDTO.evaluationTaskConfig.graderTaskConfig.evalTargetList[0].config.modelConfig]
  | select(($ds|length)==1 and ($ds[0].count|type=="number" and .==floor and .>0) and ($pred|length)==1
           and ($base|length)>0 and $meta[0].modelId==$base
           and ($meta[0].typeIds|type)=="array" and ($meta[0].typeIds|length)>0
           and ($pred[0]|type)=="object" and ($name|length)>0 and ($name|length)<=50
           and ($model|length)>0 and ($dim|test("^[1-9][0-9]*$"))
           and ($k|type=="number" and .==floor and .>=1 and .<=20)
           and ($concurrency|type=="number" and .==floor and .>=1 and .<=20))' \
  "$skill_dir/references/evaluation/create.json"
) > create.json
```

**先展示，再按确认的草稿提交。** 保存本地预览及本次参数表（含留空字段的默认值、范围），向用户展示目标、数据与题数、维度、推理参数完整方案、采样次数、并发和预计费用。只查参数、预算或预览时到此结束。用户确认这份方案后，再提交同一份草稿。值、默认选择、推理方或输入有变化时，先展示差异，在新的私有运行目录保存本次材料和预览，重新取得确认。保留原预览与授权记录。

```bash
( set -C
  if [[ ${eval_form_use:-preview} == submit ]]; then eval_form submit >/dev/null || exit 1; fi
  jq -es --slurpfile schema param-schema.json --argjson scope "$(eval_scope)" '
  select(length==1 and ($schema|length)==1 and $schema[0].scope==$scope and ($schema[0].fields|type)=="array")
  | {scope:$scope,fields:($schema[0].fields|sort_by(.key)),request:.[0]}' create.json > eval-preview.json )
```

**发送已确认的完整请求。** 先核对本机原生创建是否会在发送前重新解析目标。2.18.1 和 2.18.2 这两个版本均实测会重新解析。与预置 ID 同名的部署可被优先选中；部署的祖先字段可能回填为部署码，数据版本仅返回 `dataCount` 时创建请求会省略条数。这些版本通过下方 `console call` 发送原草稿。原生预演里的 `targetCode` 仅用于本地计划，任务创建后的真实目标码从回执读取。

**只提交一次。** 先在运行记录写明确认来源、请求摘要、时间、费用范围及“即将提交”，再将已确认的预览与当前空间、原模型和完整待发请求逐字段对照。回执文件使用本次尝试专属路径。若已有发送记录，先对账。

```bash
[[ ! -e create-attempt.json && ! -e create-receipt.json ]] || { printf '%s\n' '已有发送记录或回执，请只读对账。' >&2; exit 1; }
form=$(eval_form submit) || { printf '%s\n' '当前空间、模型或推理表单未核实，请重新准备在线评测参数。' >&2; exit 1; }
submit_json=$(jq -ces --argjson form "$form" --slurpfile target eval-target.json --argjson scope "$(eval_scope)" --arg model "$model_code" --arg base "$base_model" '
  select(length==1 and ($target|length)==1 and ($model|length)>0 and ($base|length)>0)
  | .[0] | .reqDTO.evaluationTaskConfig.graderTaskConfig.evalTargetList as $rows
  | select($target[0].scope==$scope and $target[0].supportEval==true and $target[0].modelCode==$model and $target[0].ancestorModelId==$base
           and ($rows|length)==1 and $rows[0].config.modelConfig.modelId==$model
           and $rows[0].config.modelConfig.ancestorModelId==$base)
  | $rows[0].config.modelConfig as $m
  | select(.reqDTO.modelConfigList==[$m] and (($m.predictConfig // {}|keys)-["modelParam","systemMessage"]|length)==0
           and $m.parameters==(if $m.predictConfig.modelParam==null then {} else $m.predictConfig.modelParam|fromjson end)
           and $m.parameters==(($form.modelParam // "{}")|fromjson) and $m.predictConfig.systemMessage==$form.systemMessage)' create.json) || {
  printf '%s\n' '草稿与当前目标或推理表单不符，请核对差异并重新确认。' >&2; exit 1;
}
if jq -e 'has("cornerstoneParam")' <<< "$submit_json" >/dev/null; then
  printf '%s\n' '提交草稿含顶层 cornerstoneParam，请核对原草稿。' >&2
  exit 2
fi
jq -es --argjson scope "$(eval_scope)" --argjson send "$submit_json" \
  --slurpfile schema param-schema.json \
  'length==1 and .[0].scope==$scope and .[0].request==$send and .[0].fields==($schema[0].fields|sort_by(.key))' \
  eval-preview.json >/dev/null || {
  printf '%s\n' '当前草稿或空间与已确认预览不符，请先展示变化并重新确认。' >&2; exit 1;
}
scope=$(eval_scope)
( set -C; jq -c --argjson scope "$scope" \
    '{scope:$scope,taskName:.reqDTO.taskName,taskType:"GRADER",sentAt:(now|todateiso8601)}' <<< "$submit_json" > create-attempt.json ) || {
  printf '%s\n' '已有发送记录，请只读对账。' >&2; exit 1;
}
eval_call zeldaEasy.broadscope-eval.modelEvalService.create "$submit_json" > create-receipt.json
eval_data create-receipt.json | jq -e 'select(.id|type=="number" and .==floor and .>0 and .<=9007199254740991)
  | {id,status,targets:[.evaluationTaskConfig.graderTaskConfig.evalTargetList[]? | {targetCode,modelId:.config.modelConfig.modelId}]}'
```

保存业务 `id` 为 `task_id`，记录每个模型的真实 `targetCode`。已取得任务 ID、尚缺目标码时直接按 ID 查详情。若超时、受理不明或缺少可信 ID，保留发送前的草稿、发送记录和原回执，沿用原空间只读对账。下面从第一页查到 `totalCount`，原样保存每页。搜索结果可能混有其他名称或类型。自定义任务的 `task_type` 默认为 `GRADER`；基准评测沿用原创建入口的类型。

```bash
scope=$(eval_scope)
task_type=${task_type-GRADER}
case "$task_type" in GRADER|GRADER_BENCHMARK|BENCHMARK_LEADERBOARD_V2) ;; *) exit 1 ;; esac
if [[ -e create-attempt.json ]]; then
  jq -es --arg name "$task_name" --arg t "$task_type" --argjson s "$scope" \
    'length==1 and .[0].taskName==$name and .[0].taskType==$t and .[0].scope==$s' create-attempt.json >/dev/null
fi
pages=$(mktemp -d ./candidate-pages.XXXXXX)
page=1
seen=0
while :; do
  lookup_json=$(jq -cn --arg name "$task_name" --arg t "$task_type" --argjson page "$page" '{reqDTO:{sourceList:["EVALUATION"],typeList:[$t],taskName:$name,pageNum:$page,pageSize:20}}')
  eval_call zeldaEasy.broadscope-eval.modelEvalService.list "$lookup_json" > "$pages/$page.json"
  cp "$pages/$page.json" candidates.json
  counts=$(eval_data candidates.json | jq -er 'select((.totalCount|type=="number" and .==floor and .>=0 and .<=9007199254740991)
    and (.data|type=="array") and all(.data[]; (.id|type=="number" and .==floor and .>0 and .<=9007199254740991)
    and (.taskName|type=="string") and (.taskType|type=="string"))) | [.totalCount,(.data|length)] | @tsv')
  read -r total count <<< "$counts"
  if (( page==1 )); then expected=$total; fi
  remaining=$((expected-seen))
  if (( remaining>20 )); then remaining=20; fi
  if (( total!=expected || count!=remaining )); then
    printf '%s\n' '候选分页发生变化，请保留原页并重新只读对账。' >&2; exit 1
  fi
  seen=$((seen+count))
  if (( seen==expected )); then break; fi
  page=$((page+1))
done
jq -es --arg name "$task_name" --arg t "$task_type" '[.[].data.DataV2.data.data.data[]] as $rows
  | select(($rows|length)==($rows|unique_by(.id)|length))
  | [$rows[] | select(.taskName==$name and .taskType==$t) | {id,taskName,gmtCreate}]' "$pages"/*.json
```

对每个同名候选，先核实创建时间。自定义任务用下一节的 `get` 比对模型、数据版本和维度；[基准任务](baselines.md)按原入口读取详情，比对模型、题库与采样范围或旧榜单类型。只有可将候选与本次提交唯一关联的回执或操作记录，才能接续该 ID。空结果、多个同名任务、只有一条相似记录、分页变化或缺少关联证据时，保留候选与原记录待核，勿再次提交。[创建自定义评测任务](https://help.aliyun.com/zh/model-studio/create-custom-evaluation-task)

## 查询原任务和评测进度

**只看 CLI 显示的进度。** 按原空间和任务 ID 运行一次原生查询。返回的 `business_success_verified: false` 表示 CLI 给出了状态，原始业务回执尚未核验。需要确认任务确实失败或完成时，直接走下方的原始详情查询。需要等待时设 `wait_for_task=1`，最多等 120 秒，进入人工标注或终态即返回，超时后沿用原 ID。

```bash
(
  set -e -o pipefail
  id=$(jq -ern --argjson id "$task_id" '$id | select(type=="number" and .==floor and .>0 and .<=9007199254740991)')
  native_get=$(eval_has_native eval task get) || exit 1
  case "$native_get" in
    true) ;;
    false) printf '%s\n' '当前 CLI 缺少 eval task get，请用下方原始详情查询。' >&2; exit 2 ;;
    *) exit 1 ;;
  esac
  set -- eval task get --task-id "$id"
  case "${wait_for_task:-0}" in
    0) ;; 1) set -- "$@" --follow --interval 10 --poll-timeout 120 ;; *) exit 2 ;;
  esac
  eval_native "$@" |
    jq -e --argjson id "$id" 'select(.id==$id) | .status as $s
      | select(["WAITING","RUNNING","SCORING","MARKING","FAILED","ABORTED","FINISH"] | index($s)!=null) | {id,status,business_success_verified:false}'
)
```

**核实任务、实际推理参数或结果。** `bl eval task get` 输出任务对象，`bl eval report get` 输出 `{task,statistic}`。2.18.1、2.18.2 的原生输出均省略网关业务回执，遇到内层缺少成功标志或同时返回成功与错误码时仍可能显示任务。归档和核分时直接按下例检查完整回执，再比对原 ID、目标模型、维度及 `targetCode`。两次查询均传原回执的数值 `reqDTO.id`。创建断连时沿用上一节带 `sourceList:["EVALUATION"]` 的候选查询，这两个版本的 `bl eval task list --type custom` 只设置任务类型过滤，未限定来源。

```bash
lookup_json=$(jq -cen --argjson id "$task_id" '$id | select(type=="number" and .==floor and .>0 and .<=9007199254740991) | {reqDTO:{id:.}}')
detail_file=$(mktemp ./task-detail.XXXXXX)
eval_call zeldaEasy.broadscope-eval.modelEvalService.get "$lookup_json" > "$detail_file"
eval_data "$detail_file" | jq -e --argjson id "$task_id" 'select(.id==$id) | .status as $s
  | select(["WAITING","RUNNING","SCORING","MARKING","FAILED","ABORTED","FINISH"]|index($s)!=null)
  | {id,status,targets:[.evaluationTaskConfig.graderTaskConfig.evalTargetList[]? | {targetCode,modelId:.config.modelConfig.modelId}],dimensionIds}'
cp "$detail_file" task.json
```

只查已有任务的推理参数时，按原任务、目标码和模型读取该目标记录。对照原确认单，分别查看 `parameters`、`predictConfig.systemMessage` 和 `predictConfig.modelParam` 中的 JSON；有些详情只回显后两项。未回显的字段填“任务未回显”；后续查询的当前默认值无法还原这次运行。结果集任务记录的是既有输出的生成来源。

```bash
eval_data task.json | jq -e --argjson id "$task_id" --arg code "$target_code" --arg model "$model_code" '
  select(.id==$id) | [.evaluationTaskConfig.graderTaskConfig.evalTargetList[]
    | select(.targetCode==$code and .config.modelConfig.modelId==$model)]
  | select(length==1) | .[0].config.modelConfig | {modelId,parameters,predictConfig}'
```

详情匹配后取统计。`finishCount` 包含失败和终止条目；下例保留未知计数为 `null`，按状态给出下一步。

```bash
status=$(eval_data task.json | jq -er --argjson id "$task_id" 'select(.id==$id) | .status')
lookup_json=$(jq -cn --argjson id "$task_id" '{reqDTO:{id:$id}}')
stats_file=$(mktemp ./task-stats.XXXXXX)
eval_call zeldaEasy.broadscope-eval.modelEvalService.getEvalStatistic "$lookup_json" > "$stats_file"
eval_data "$stats_file" | jq -e --arg s "$status" '
  select(type=="object" and all(.totalCount,.finishCount,.notFinishCount; .==null or (type=="number" and .==floor and .>=0)))
  | select(.totalCount==null or ((.finishCount//0)<=.totalCount and (.notFinishCount//0)<=.totalCount
    and (.finishCount==null or .notFinishCount==null or .finishCount+.notFinishCount==.totalCount)))
  | {status:$s,totalCount,finishCount,notFinishCount,next:({
      WAITING:"查原任务",RUNNING:"查原任务",SCORING:"查原任务",MARKING:"待人工标注",
      FAILED:"核对已产出部分",ABORTED:"核对已产出部分",FINISH:"核对完整报告"}[$s])} | select(.next!=null)'
cp "$stats_file" stats.json
```

| 状态或现象 | 本次交付或动作 |
| --- | --- |
| WAITING、RUNNING、SCORING | 交付阶段、已观察计数和下次查询时间。WAITING 可返回空统计。按约定间隔和截止时间回查同一 ID。含人工维度的任务长时间停在 SCORING 且完成数为 0 时，读一页报告；行状态为 `MARKING` 即按下行进入人工标注。 |
| MARKING | 进入[人工标注](manual.md)，保留未评条目。尚未完成的维度不出最终分。 |
| FAILED、ABORTED | 交付终态、可见原因和已产出部分。对照原分母分别列出已评分、失败和缺失条数，未得到的计数注明未知。失败时核对模型、数据与评分器。终止后可按原任务查保留的部分；重建计费任务需另核授权。 |
| FINISH | 进入逐页核对。确认目标、每个维度及完整分母后再计算业务指标。 |
| 403、空响应、计数冲突、状态陌生或身份不符 | 保留原任务 ID 和上次有效观测，核对原空间、权限和控制台版本，再按原 ID 查询。 |

只要求重命名时，交付或核对同一 ID 的新显示名。用户明确要求终止时，先在原空间刷新同一 ID；已核服务版本拒绝待执行和终态任务。执行中的任务一经终止，已完成部分保留，无法从原任务续跑。要求删除时先核对终态、已保存的必要报告及[排行榜关联](comparison.md#核对业务排行榜)，删除会永久清除任务与结果。状态发生变化或原操作回执不明时，只查原任务，保留请求 ID。[任务管理](https://docs.bailian.console.aliyun.com/zh/model-studio/model-evaluation-overview#h3-mg-task)

## 逐页核对报告

每个任务、目标使用独立的私有目录。用详情中的 `task_id`、`target_code` 查询，`page` 从 1 开始。默认读取逐次采样，一次推理一行。需要按题查看 Pass@K 时，先确认当前控制台支持聚合视图，设置 `report_view=aggregate`、`sample_k`（每题实际采样次数）和 `metric_k`（要查看的 K）。切回逐次采样时设 `report_view=samples`。基准报告按[原题库和层级](baselines.md)准备范围后，设 `report_view=benchmark`。

`bl eval case list` 可按目标和页码浏览逐次采样或按题聚合，`bl eval report get` 提供任务统计摘要。2.18.1、2.18.2 的样本列表没有题库与层级筛选选项，原生结果也不含原页的网关请求 ID。缺页追踪、按题库核分和完整分母验收沿用下面的分页回执。

```bash
(
  set -e -o pipefail
  umask 077
  [[ "$page" =~ ^[1-9][0-9]*$ && -n "$target_code" ]] || exit 2
  report_json=$(jq -cen --argjson id "$task_id" --arg target "$target_code" --argjson page "$page" '
    select($id|type=="number" and .==floor and .>0 and .<=9007199254740991) |
    {reqDTO:{taskId:$id,evalTargetCode:$target,pageNum:$page,pageSize:100}}')
  tmp=$(mktemp ./.report-page.XXXXXX)
  trap 'rm -f -- "$tmp"' EXIT
  scope=$(eval_scope)
  case "${report_view:-samples}" in
    samples|benchmark)
      prefix=report
      if [[ "${report_view:-samples}" == benchmark ]]; then
        selection=$(eval_data "$baseline_detail" | jq -ce --argjson id "$task_id" --arg target "$target_code" \
          --arg b "$benchmark_code" --arg l "${level_path:-}" '
          select(.id==$id and .taskType=="GRADER_BENCHMARK" and ($b|length)>0)
          | .evaluationTaskConfig.benchmarkConfig
          | select([.evalTargetList[] | select(.targetCode==$target)] | length==1)
          | [.benchmarks[] | select(.code==$b)] | select(length==1) | .[0]
          | (if $l=="" then .sampledTotal else .sampledLevelCounts[$l] end) as $n
          | select($n|type=="number" and .==floor and .>=0)
          | {count:$n,filter:({benchmarkCode:$b} + if $l=="" then {} else {levelPath:$l} end)}') || exit 1
        report_json=$(jq -c --argjson s "$selection" '.reqDTO += $s.filter' <<< "$report_json")
        prefix=benchmark
      fi
      row_key=code
      dest="$prefix-$page.json"
      eval_call zeldaEasy.broadscope-eval.modelEvalService.getEvalReport "$report_json" > "$tmp"
      ;;
    aggregate)
      report_json=$(jq -ce --argjson k "$metric_k" --argjson n "$sample_k" '
        select(($n|type=="number" and .==floor and .>1) and
               ($k|type=="number" and .==floor and .>=1 and .<=$n)) |
        .reqDTO += {aggregateMetricType:"PASS_AT_K",metricK:$k}' <<< "$report_json")
      row_key=evalDataCode
      prefix="aggregate-$metric_k"
      dest="$prefix-$page.json"
      eval_call zeldaEasy.broadscope-eval.modelEvalService.getAggregateEvalReport "$report_json" > "$tmp"
      ;;
    *) exit 2 ;;
  esac
  jq -es 'length==1' "$tmp" >/dev/null
  counts=$(eval_data "$tmp" | jq -er --argjson p "$page" --arg key "$row_key" '
    .totalCount as $t | select(($t|type=="number" and .==floor and .>=0) and
      ($p==1 or ($p-1)*100<$t) and (.pageNum==null or .pageNum==$p) and
      (.pageSize==null or .pageSize==100) and (.data|type=="array" and all(.[];type=="object" and (.[$key]|type=="string" and length>0)))
      and (.data|unique_by(.[$key])|length)==(.data|length))
    | [$t,([100,$t-($p-1)*100]|min),(.data|length)] | @tsv')
  IFS=$'\t' read -r total expected received <<< "$counts"
  if [[ "$received" != "$expected" ]]; then
    request_id=$(jq -r '[.requestId,.request_id,.data.requestId,.data.request_id] |
      map(select(type=="string" and length>0)) | first // empty | @json' "$tmp")
    printf '报告页行数不符 task=%s target=%s page=%s total=%s expected=%s received=%s request_id=%s\n' \
      "$task_id" "$target_code" "$page" "$total" "$expected" "$received" "${request_id:-null}" >&2
    if [[ "${report_view:-samples}" == aggregate && "$total" == 0 && "$received" != 0 ]]; then
      raw=$(mktemp "./unverified-aggregate-$metric_k-$page.XXXXXX")
      mv -- "$tmp" "$raw"
      printf '按题核对用的聚合原回执保存在 %s\n' "$raw" >&2
    fi
    exit 1
  fi
  context=$(jq -cn --argjson scope "$scope" --argjson req "$report_json" '{scope:$scope,request:$req.reqDTO}')
  if [[ "${report_view:-samples}" == benchmark ]]; then
    [[ "$total" == "$(jq -er '.count' <<< "$selection")" ]] || exit 1
  fi
  if (( page>1 )); then
    first="$prefix-1.json"
    jq -e --argjson ctx "$context" '.cookbookReport==($ctx | .request.pageNum=1)' "$first" >/dev/null || exit 1
    [[ "$(eval_data "$first" | jq -er '.totalCount')" == "$total" ]] || exit 1
  fi
  if [[ -e "$dest" ]]; then
    jq -e --argjson ctx "$context" '.cookbookReport==$ctx' "$dest" >/dev/null
    [[ "$(eval_data "$dest" | jq -er '.totalCount')" == "$total" ]] || exit 1
    jq -e --slurpfile prev "$dest" --arg key "$row_key" '
      def keys_on_page: .data.DataV2.data.data.data | map([.[$key],.evalDataCode,.sampleIndex,.sampleCount]) | sort;
      keys_on_page==($prev[0] | keys_on_page)' "$tmp" >/dev/null || exit 1
  fi
  saved=$(mktemp ./.report-receipt.XXXXXX)
  trap 'rm -f -- "$tmp" "$saved"' EXIT
  jq --argjson ctx "$context" '. + {cookbookReport:$ctx}' "$tmp" > "$saved"
  mv -f -- "$saved" "$dest"
)
```

依 `totalCount` 逐页读取。查询失败保留上次成功页。同一页的评分允许更新。重读发现行键集合、采样序号或总数变化，或目录已有另一范围的回执，另开私有目录从第一页核对。逐次报告的总数应为该目标的题数 × 每题采样次数；聚合报告的总数应为题数。空页、重复页和缺页都不能补作推理失败。旧版本缺少原题键或采样序号时，先从当前控制台明细对账。

逐次报告即使返回 `success=true`，个别明细也可能没有返回。比如总数 102、每页 100，第 2 页应收 2 行，只收到 1 行时，保留已核对的第 1 页，在原空间用同一任务、目标、视图和页码重读第 2 页。补齐后再汇总。重读仍有缺口时，交付页码、应收数、实收数及可用的请求 ID，全量准确率留空。只有具体样本的推理错误回执才能将该样本计作推理失败。

在 Python 3.9 或更新版本中，用以下本地命令逐目标核对完整分母、逐题采样序号及指定维度。将 `sample_count` 设为冻结的题数，`sample_k` 取本目标的采样次数，`dimension_id` 取维度标识。已取足该 K 的聚合页时，追加 `--aggregate-k "$metric_k"`。命令输出每题通过、未通过和未判的次数。聚合值采用当前控制台回执的 `metrics[].value`，同时记录 K。只有一次采样时跳过聚合。某题某维度有评分失败、终止、进行中或缺少判定时，该题的 Pass@K 显示为空。**聚合页返回了行但 `totalCount` 为 0 时**，上面的读页命令会报行数不符并停止。此时保留该页原回执，改用已读齐的逐次采样页，不带 `--aggregate-k` 运行下面的检查，按每题的通过次数计算 Pass@K；再把每题结果与聚合原回执中该题 `metrics[]` 的 `passedCount`、`value` 逐题对照，两者一致后交付，并注明聚合页总数字段异常。例如 40 题各采样 2 次、逐次 80/80 中 73 次通过，若 37 题至少通过一次，则 Pass@2 为 37/40。已核版本的聚合接口按从 N 次采样中选 K 次、至少一次通过的概率返回数值。例如两次采样通过一次，K=1 时为 0.5，K=2 时为 1。工具按逐次结果复核原始数值，保留回执精度。其他版本口径或精度有差异时，保留平台原值和通过次数，先核对版本再交付该指标。[官方报告说明](https://help.aliyun.com/zh/model-studio/view-evaluation-results)

```bash
python3 "$skill_dir/scripts/check_eval_report.py" --scope "$(eval_scope)" --task-id "$task_id" \
  --target "$target_code" --cases "$sample_count" --samples "$sample_k" --dimension "$dimension_id"
```

任务内按 `evalDataCode` 与 `sampleIndex` 对齐。跨任务用冻结的业务样本键（例如 `extra.case_id`）映射，再比较两侧的 `actualOutputFields` 和 `graderFields`。本地上传的 ChatML 在报告中可能只回显 `messages`，每行顶层的 `extra` 等字段不出现在 `evalSetFields`。此时先确认冻结集里每题的 user 消息原文唯一，按该原文映射回业务样本键；原文重复或映射不全时，列出未映射的 `evalDataCode`，相关样本的跨任务比较保持待核。若内容为摘要或引用，先读该样本的完整明细，再判断模型输出。样本确实推理失败时，依据预先约定单独计算业务指标，保留该侧的完整分母。

**候选有 Console 报告、基线有同条件预测时**，先从原任务详情锁定候选的目标码和评分维度，只合并该目标的完整分页。以冻结的业务样本键为行，逐行记下参考答案、两侧各自的推理状态与评分。候选从 `actualOutputFields` 读推理状态、错误和输出，从 `graderFields` 按维度键读判分。评分成功只表示评分步骤完成，答错的样本也可能成功获得零分。若评分依赖模型输出，推理失败会连带评分失败；记录一次推理失败，平台评分留空，业务是否计零按原约定。若推理已有有效输出、只有评分失败，保留输出，按该维度的错误核查评分。

分别用两侧完整样本数算正确率，按事先约定处理各自的推理失败。再取两侧都取得有效输出的样本键交集，统计共同成功数，在交集里找改善（基线错、候选对）和退步（基线对、候选错）。一侧推理失败的样本单列，保留对应侧和样本键。

交付每个模型的实际标识、任务 ID、目标码、评测集/维度版本、应评/实取/失败数、业务指标及门槛判断，附改善与退步样本。两侧失败样本不重合时，分别报告两侧全量分母、共同成功数和仅一侧成功数。比如 40 条风险样本中识别数从 32 增至 36，但 60 条正常样本中误拦从 3 增至 6；若约定误拦不得增加，就保留原模型。用户要求形成下一轮方案时，再交给[继续训练](../training/retrain.md)。

## 按需导出

只需要结论时交付已核实的明细。要下载时，在该任务和目标专用的私有目录运行下例。首次运行先记录空间、任务和目标，再提交一次导出。后续每次运行只查原导出 ID，按约定间隔查到截止时间即可。已存在旧版首调回执但缺少范围记录时，先核实其来源；禁止输入猜测的异步 ID。

```bash
export_json=$(jq -cen --argjson id "$task_id" --arg target "$target_code" '
  select(($id|type=="number" and .==floor and .>0 and .<=9007199254740991) and ($target|test("[^[:space:]]")))
  | {reqDTO:{taskId:$id,evalTargetCode:$target}}')
scope=$(eval_scope)
record=$(jq -cn --argjson scope "$scope" --argjson req "$export_json" '{scope:$scope,request:$req}')
if [[ ! -e export-request.json ]]; then
  [[ ! -e export-start.json ]] || { printf '%s\n' '请核对原导出回执的空间、任务与目标。' >&2; exit 1; }
  ( set -C; printf '%s\n' "$record" > export-request.json )
  eval_call zeldaEasy.broadscope-eval.modelEvalService.download "$export_json" > export-start.json
fi
jq -es --argjson record "$record" '.==[$record]' export-request.json >/dev/null \
  || { printf '%s\n' '原导出记录与本次空间、任务或目标不一致，请在原目录核对。' >&2; exit 1; }
async_id=$(eval_data export-start.json | jq -er '.asyncTaskId | select(type=="string" and length>0 and (test("[[:space:][:cntrl:]]")|not))')
poll_json=$(jq -c --arg aid "$async_id" '.reqDTO.asyncTaskId=$aid' <<< "$export_json")
poll_file=$(mktemp ./export-poll.XXXXXX)
: > export-status.json
eval_call zeldaEasy.broadscope-eval.modelEvalService.download "$poll_json" > "$poll_file"
state=$(eval_data "$poll_file" | jq -er --arg aid "$async_id" '
  select(.asyncTaskId==$aid and .success!=false) | .asyncTaskStatus')
case "$state" in
  Running) printf '%s\n' '导出中，下次仍查同一 ID。' ;;
  Complete)
    eval_data "$poll_file" | jq -e '.downloadUrl | type=="string" and test("^https://[^/[:space:]]+/[^[:space:]]*$")
      and (test("[[:cntrl:]]")|not)' >/dev/null
    cp "$poll_file" export-status.json ;;
  Failed) printf '%s\n' '导出失败，请保留原回执并核对原因。' >&2; exit 1 ;;
  *) printf '%s\n' '导出状态未知，请核对原回执和控制台版本。' >&2; exit 1 ;;
esac
```

首调超时或缺少异步 ID 时保留 `export-request.json` 与原始回执，先核实受理情况。轮询超时、返回其他 ID 或业务拒绝时，保留本次 `export-poll.*`，只重查原 ID。若提示异步任务不存在，核实原空间和导出记录。签名地址返回 403 时再查原 ID；原记录已失效或仍给出过期地址时，确认后在新的私有目录单独重新导出。评测任务及已有评测结果可继续使用。

在保存首调与轮询回执的同一私有目录下载。`download_host` 取自当前站点已核实的下载域名。下例先核对当前空间、任务、目标及异步 ID，只向已核实的 HTTPS 域名请求。该入口导出单工作表 XLSX，表头占一行。若已从该目标的逐次采样报告核实条数，设置 `expected_export_rows` 校验；否则交付时注明实得行数和覆盖待核。签名地址仅用于本机下载。

```bash
(
  set -e -o pipefail
  umask 077
  scope=$(eval_scope)
  jq -es --argjson scope "$scope" --argjson id "$task_id" --arg target "$target_code" '
    .==[{scope:$scope,request:{reqDTO:{taskId:$id,evalTargetCode:$target}}}]' export-request.json >/dev/null
  aid=$(eval_data export-start.json | jq -er '.asyncTaskId | select(type=="string" and length>0 and (test("[[:space:][:cntrl:]]")|not))')
  config=$(eval_data export-status.json | jq -er --arg host "$download_host" --arg aid "$aid" '
    select(.asyncTaskId==$aid and .success!=false and .asyncTaskStatus=="Complete") | .downloadUrl
    | select(type=="string" and startswith("https://" + $host + "/") and (test("[[:cntrl:]]")|not))
    | "url = " + @json')
  part=$(mktemp ./evaluation-report.XXXXXX)
  trap 'rm -f -- "$part"' EXIT
  trap 'exit 1' HUP INT TERM
  http_status=$(curl --disable --silent --fail --globoff --proto '=https' --config - \
    --output "$part" --write-out '%{http_code}' <<< "$config")
  [[ "$http_status" == 200 ]] || { printf '%s\n' '报告未返回 HTTP 200。' >&2; exit 1; }
  rows=$(python3 "$skill_dir/scripts/check_eval_export.py" "$part" ${expected_export_rows:+"$expected_export_rows"})
  link "$part" evaluation-report
  printf '已保存 XLSX，数据行数 %s。\n' "$rows"
)
```

评测任务 ID 用于查任务，目标码用于选报告，导出 ID 用于查下载进度。导出延迟或链接过期时保留原任务，只恢复下载。[评测报告说明](https://help.aliyun.com/zh/model-studio/view-evaluation-results)
