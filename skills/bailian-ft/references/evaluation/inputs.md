# 准备评测输入和评分维度

以下示例沿用[原工作空间的 Console 调用](console.md#绑定原工作空间)。已有相同空间、内容版本和授权的回执就直接复用。生成 `create.json` 前，分别核实待测模型、评测集和评分维度。

## 核对已部署的评测目标

用户给了部署回执或 ModelCode，要确认它能否做自定义在线文本评测时，在原 profile、站点和工作空间只读查询。把原部署回执的调用标识设为 `model_code`，把对应训练回执的基模 ID 设为 `base_model`。只有任务 ID 或 checkpoint 时先[核实发布产物和部署](../deployment/overview.md#查找可复用服务)。用户指定百炼预置文本模型时走[预置模型目录](official-target.md)；只给已有预测评分时走[结果集评分](predictions.md)。

以下命令沿用[绑定原空间](console.md#绑定原工作空间)的调用和回执函数，每次核验使用新的私有运行目录。按控制台评测页面 `0.0.137` 的文本模型选择器，搜索字段 `modelName` 传原 **ModelCode**。请求只取评测场景可选的已部署模型。

```bash
selector_json=$(jq -cen --arg model "$model_code" 'select($model|length>0) |
  {input:{modelName:$model,modelType:"TM",page:1,itemsPerPage:100,
          capabilities:["TG","QwQ","Reasoning"],supports:{eval:true}}}')
eval_call zeldaEasy.broadscope-platform.modelInstance.listDeployedModel.m_efm "$selector_json" > deployed-options.json
```

```bash
(
  set -e -o pipefail
  target_json=$(eval_data deployed-options.json | jq -ce --argjson scope "$(eval_scope)" --arg model "$model_code" --arg base "$base_model" '
  select(($model|length)>0 and ($base|length)>0 and (.records|type)=="array")
  | [.records[] | select(.modelCode==$model)] | select(length==1) | .[0]
  | select(.supportEval==true and .ancestorModelId==$base and .plan!="mr")
  | {modelCode,ancestorModelId,supportEval,scope:$scope}') || exit 1
  printf '%s\n' "$target_json" > eval-target.json
)
```

| 查询结果 | 怎样接续 |
| --- | --- |
| 唯一一项精确匹配，支持评测且祖先模型与训练回执一致 | 可以准备创建。早先的创建被拒不改变这一结论，以本次选择器回执为准，提交前按同一 ModelCode 复核。只问是否可评时交付该 ModelCode 和核对结果。要实际发起推理时，再用同一服务的[就绪与试用回执](../deployment/overview.md#检查就绪并试用)，并核对下文的推理设置。 |
| 可评列表中没有原 ModelCode | 按[在线评测找不到原部署时](#在线评测找不到原部署时)查原服务。空列表只说明本次筛选没有命中。 |
| 原码重复、祖先不符、评测资格缺失或该行是模型路由 | 回查原空间、所选 checkpoint 和评测创建页，记录待核原因。切换目标需与用户核对。 |
| 原部署唯一匹配且 `supportEval=false` | 只问资格时，报告该空间内该部署当前不可选。还要完成文本评测时，按下节核对用户接受的推理方式。 |
| 业务拒绝、凭证变化或回包结构不符 | 保留脱敏错误和原目标。先前的回执仅供对账。回到[原空间认证](../setup/authentication.md)或当前创建页核对，恢复后重新读取选择器。 |

交接时分别写清原空间、模型调用标识、当前可评状态和恢复条件。例如原部署不可评时，保留该部署的当前值；恢复条件写明同一调用标识应取得什么结果。用户指定机读格式时，按其字段和类型交付。

### 在线评测找不到原部署时

可评列表查询成功、原 ModelCode 缺席时，用同一空间和调用标识再查一次已部署模型，去掉评测和模型类型筛选。该回执只用于诊断。业务报错、结果不唯一、祖先不符或资格缺失时，保留待核状态，到原空间创建页复核。

```bash
(
  set -e -o pipefail
  eval_data deployed-options.json | jq -e --arg model "$model_code" '
    select((.records|type)=="array") | [.records[] | select(.modelCode==$model)] | length==0' >/dev/null || exit 1
  diagnostic_json=$(jq -cen --arg model "$model_code" 'select($model|length>0) |
    {input:{modelName:$model,page:1,itemsPerPage:100}}') || exit 1
  eval_call zeldaEasy.broadscope-platform.modelInstance.listDeployedModel.m_efm "$diagnostic_json" > deployed-diagnostic.json || exit 1
  eval_data deployed-diagnostic.json | jq -ce --arg model "$model_code" --arg base "$base_model" '
    select(($model|length)>0 and ($base|length)>0 and (.records|type)=="array")
    | [.records[] | select(.modelCode==$model)] | select(length==1) | .[0]
    | select(.ancestorModelId==$base and .plan!="mr" and (.supportEval|type)=="boolean")
    | {modelCode,ancestorModelId,supportEval}'
)
```

- **用户要求平台在线推理。** 保留原 ModelCode 和资格回执。若用户要等，在约定窗口内复查上方带评测筛选的选择器，到期仍不可选就交付阻塞原因。只有该选择器唯一命中原码且符合准入条件，才可准备在线任务。
- **用户接受原部署推理、百炼评分。** 只适用于文本。先说明推理由原部署执行、结果集由百炼评分，以及补推、裁判和保留部署的费用。原授权已覆盖就继续；原约定仅限平台在线推理时，先确认是否改用此路线。[自定义评测的数据来源](https://help.aliyun.com/zh/model-studio/create-custom-evaluation-task)
- **补齐预测并交付报告。** 按冻结样本键、原 ModelCode、提示模板和采样设置核对已有输出。只需评分时直接[复用预测](predictions.md)；仍缺输出时先核对[原端点、凭证和就绪状态](../deployment/overview.md#检查就绪并试用)，按[逐题回执](local.md)只补缺项，保存每题输出或失败。沿用所选站点和 profile，由宿主注入同空间的模型 Key。结果固定后按授权的窗口[停用或释放原服务](../deployment/lifecycle.md#停止调用停用服务与解除订阅)，评分可独立继续。按[结果集评分](predictions.md)核对原任务和逐题报告，分别交付冻结题数、复用数、补推数、平台实收及评分数，缺项保留在原分母中。

## 模型与推理设置

预置文本模型已由[官方目录](official-target.md)生成 `model-meta.json`，跳过下面的基模查询，只核对推理设置。调优模型从部署回执取实际可调用的 ModelCode，填 `modelId`；从训练回执取其基模 ID，向目录查询基模的能力。用下列命令核对基模的 `modelId` 和 `typeIds`。已部署目标的评测资格取自原空间选择器中唯一匹配该 ModelCode 的记录。当该记录为 `supportEval=true` 且祖先与训练回执一致时，即使基模详情为 `supportEval=false`，也可用基模的类型准备该部署的在线评测。基模单独送评时，按预置目录核实它自己的资格。再核对适用任务类型及推理设置，将原基模和实际类型分别填入 `ancestorModelId`、`modelTypeIds`。平台明确不支持该目标时暂停。对照用的预置模型单独核对；只比较已有预测时保留生成它们的模型标识和原配置。

```bash
model_json=$(jq -cn --arg model "$base_model" '{input:{modelId:$model}}')
eval_call zeldaEasy.broadscope-platform.modelCenter.getModelDetails "$model_json" > base-model.json
eval_data base-model.json | jq -e --arg id "$base_model" 'select(.modelId==$id and (.typeIds|type)=="array" and (.typeIds|length)>0) | {modelId,typeIds,supportEval}'
```

### 确认本次在线推理参数

在原空间用 `bl eval target get` 只读查询参数表。部署产物查已核对的祖先模型 ID，预置模型查自身 ID。评测对象仍取原 ModelCode；参数表只说明怎样配置推理，在线准入另按上文选择器核对。返回的可见项、类型、默认值、范围和枚举随模型而变。[自定义评测任务配置](https://help.aliyun.com/zh/model-studio/create-custom-evaluation-task)

沿用[原空间](console.md#绑定原工作空间)的 profile、站点和地域。仅查询或预演时使用默认的 `eval_form_use=preview`，原生命令按 `--workspace-id` 解析空间身份；缺少该子命令的版本使用控制台兼容调用。准备让用户确认并实际提交时设 `eval_form_use=submit`，直接取得控制台评测页 `0.0.137` 的原始业务回执。先检查本机原生命令是否保留完整网关回执。实测 2.18.2 可在内层缺少成功标记或还带错误码时输出字段，正式提交需要核对原始成功标记与错误码。本次同一私有目录已有原空间、原目标的有效严格回执时直接复用。更换身份、目标或重新授权后重新查询。

```bash
(
  set -e -o pipefail
  scope=$(eval_scope)
  : "${model_code:?请核实评测目标}" "${base_model:?请核实基模}"
  case "${eval_form_use:-preview}" in
    submit) native=false ;;
    preview) native=$(eval_has_native eval target get) || exit 1 ;;
    *) exit 1 ;;
  esac
  case "$native" in
    true) source=native
          bl eval target get --config "$profile" --console-site "$console_site" --console-region "$console_region" \
            --workspace-id "$workspace_id" --target-id "$base_model" --biz-from bailian-ft --output json > model-params.json || exit 1 ;;
    false) source=console
           params_query=$(jq -cn --arg model "$base_model" '{modelId:$model}') || exit 1
           eval_call zeldaEasy.broadscope-eval.modelPredictRpcService.getMultiModelPredictConfig "$params_query" > model-params-console.json || exit 1
           eval_data model-params-console.json > model-params.json || exit 1 ;;
    *) exit 1 ;;
  esac
  eval_fields < model-params.json | jq -e --arg source "$source" --argjson scope "$scope" --arg model "$model_code" --arg base "$base_model" '
    {source:$source,scope:$scope,modelCode:$model,ancestorModelId:$base,fields:.}'
) > param-schema.json &&
jq '.fields' param-schema.json
```

向用户逐项展示「参数 / 当前模型的默认值与范围 / 本次拟用值或留空 / 选择依据」。展开高级参数。思考开关 `enable_thinking` 与多轮思考保留 `preserve_thinking` 分列；采样核对 `temperature`、`top_p`、`top_k`；停止条件核对 `stop`；重复与出现惩罚分列 `repetition_penalty`、`presence_penalty`。仅将参数表中的可编辑项列为可设置。用户点名但表中缺失的标为“本模型未列出”；默认值、范围或端点开闭未获证实时写“未返回”。连同实际可用的 System Prompt、其他模型专属字段、每题采样次数、并发、费用及推理方一起确认。

按核过的表单准备 `form-values.json`。采用界面已填的默认值时照录；决定留空、不传的选填项省略或填 null，并说明实际默认取决于服务。必填项留空时，展示允许的候选值，等用户选定。显式 `false`、数值 `0`、`stop` 的空数组或多个字符串均保留原 JSON 类型和顺序。范围、枚举和可编辑性按原表核对。枚举未返回候选值时，只能采用已声明的默认值或留空；要改选先在原模型创建页核实。把 `skill_dir` 设为当前安装的 `SKILL.md` 所在目录。下例按[原空间与目标](console.md#绑定原工作空间)核验两份输入并生成本地预览。System Prompt 单列，其他设置编码为 `modelParam`。保存 `param-schema.json` 与 `form-values.json` 供组装和提交时复核。

```bash
eval_form > predict.json
```

用户只要求核对参数、调整方案或看预算时，交付本地预览。正式提交前按[确认本次草稿](console.md#准备并创建自定义任务)取得授权。已有预测的参数取自原生成记录，按[结果集评分](predictions.md)交接。

## 选择评测集或已有预测

| 材料 | 可执行路径 |
| --- | --- |
| 已发布的平台评测集 | 确认用途为 EvaluationSet、模态与任务相符。用[版本回执](../data/versions.md#查询已有数据集版本)核对目标版本的评测文件标识、发布状态和实收数。以原空间可回读的评测版本构造 `bailian_console` 条目。 |
| 本地独立的文本 ChatML JSONL | 每行保留原始输入消息，将参考答案放在最后一条 assistant 消息，保留稳定的样本键。已有同一文件的 Console 上传回执时直接复用；已授权上传时按下文取得 `user_upload` 条目。 |
| 冻结的基模预测，或两个模型都已有输出 | 先核对样本键、提示、模型、采样与推理配置。只缺候选就只跑候选。两侧都齐且只需评分时，按[评分已有预测](predictions.md)提交推理结果集，或用[本地评分](local.md)。 |
| 多模态数据 | 使用该场景的已发布评测集和人工维度。本文实测的文本 ChatML 上传与自动规则示例不能表达该组合。 |

**平台文本评测集。** 用原版本的 `datasetId` 设置 `eval_version_id`，用冻结条数设置 `sample_count`。控制台评测页 `0.0.137` 将类型 2 作为提示与参考答案（`PROMPT_COMPLETION`），类型 17 作为对话（`CHATML`）。两种都用已发布版本的 `bizId` 填报评测请求中的 `evalSetCode` 和 `fileId`。版本、用途、模态或实收数不符时，返回原空间核对该版本。多轮、system 或工具消息要用代表样本比对评测端实际看到的上下文和参考答案。

```bash
version_json=$(jq -cen --arg id "$eval_version_id" 'select($id|test("\\S")) | {input:{datasetId:$id}}')
eval_call zeldaEasy.broadscope-platform.dataset.queryByDatasetId "$version_json" > eval-version.json
eval_data eval-version.json | jq -e --arg id "$eval_version_id" --argjson n "$sample_count" '
  select(.datasetId==$id and ($id|test("\\S")) and (.datasetType==2 or .datasetType==17)
         and .releaseStatus==2 and .dataCount==$n and ($n|type=="number" and .==floor and .>0)
         and ([.bizId,.datasetName]|all(type=="string" and test("\\S"))))
  | {source:"bailian_console",evalSetCode:.bizId,fileId:.bizId,fileName:.datasetName,count:.dataCount,
     sampleFormat:(if .datasetType==2 then "PROMPT_COMPLETION" else "CHATML" end)}' > dataset-entry.json
```

**本地文本文件。** 把 `skill_dir` 设为当前项目安装的 `bailian-ft` 目录。工具先验证文件、条数和摘要，用当前身份通过 `bl console call` 取得短期上传授权，再将原始字节传到该授权指定的 OSS 端点。成功回执包含 `bucket`、`fileKey`、文件名、条数和摘要。签名字段不经过会话。本次尝试出现异常时保留原目录和 `upload-error.txt`，按[上传回执异常的处理](predictions.md#上传回执异常时怎么接续)核对原桶和对象键，再决定能否继续。[支持的评测集格式](https://help.aliyun.com/zh/model-studio/create-custom-evaluation-task)

```bash
(umask 077; set -C
 python3 "$skill_dir/scripts/upload_eval_file.py" --file "$eval_file" --config "$profile" \
   --console-region "$console_region" --console-site "$console_site" --workspace-id "$workspace_id" \
   --console-switch-agent "$switch_agent" --expected-count "$sample_count" --expected-sha256 "$eval_sha256" \
   > uploaded.json 2> upload-error.txt) &&
jq -e --arg sha "$eval_sha256" --argjson n "$sample_count" '
  select(.sha256==($sha|ascii_downcase) and ($sha|test("^[a-fA-F0-9]{64}$"))
         and .count==$n and ($n|type=="number" and .==floor and .>0)
         and ([.fileName,.bucket,.fileKey]|all(type=="string" and test("\\S"))))
  | {source:"user_upload",fileName,count,fileConfigMap:{JSONL:{bucket,fileKey}}}' uploaded.json > dataset-entry.json
```

把上述选定的一条数据配置放入 `reqDTO.evaluationTaskConfig.graderTaskConfig.evalSetList`。只上传或只查版本到此可结束。若要创建，再核对评分维度。

**任务实收数对上，个别 ChatML 样本仍失败。** 文本任务按 `CHATML` 读取上传的 JSONL 时跳过空行。非空行若无法解析或消息结构不合要求，平台仍把该行计入实收，在调用待测模型前将该样本记为失败。明细出现 `[DATA_NORMALIZE]` 时，用摘要匹配原上传文件，按错误原因逐行检查 JSON 和消息字段，记录从 1 开始的物理行号（含空行）。例如错误指出 `messages` 应为数组，就定位写成字符串或对象的行。按冻结的样本键对账；只有平台生成的样本码时，不能按报告顺序推算源行。

对已核实摘要的 `eval_file`，下面的本地检查只输出 JSON 无效或 `messages` 不是数组的非空行号。报错指向具体消息内容时，还需核对相应字段。

```bash
jq -Rn 'inputs | input_line_number as $line | select(test("\\S"))
  | (try fromjson catch null)
  | select((if type=="object" then .messages else null end | type)!="array") | $line' "$eval_file"
```

保留原任务的实收数、失败数和已完成结果。修正对应行后另存文件并记录新摘要，按缺口和授权范围准备补评。只有总数时，先[查询原任务明细](console.md#逐页核对报告)。

## 复用或发布评分维度

先确定业务口径、传给评分器的变量、取值范围、通过阈值和版本。文本可用规则、大模型裁判或人工维度；有参考答案的确定性任务可选规则评分，语义质量可用已授权的裁判。多模态任务目前使用人工维度。复用已发布维度时，按原 ID 查询并核对规则配置，多个候选不能只凭名字选第一个。历史任务详情里 `source` 为 `template` 的系统模板维度（例如“精确匹配”）按其 ID 用下例查询会返回 0 行，无法据此核对配置；需要同等规则时按下文自建维度并发布。[评测方式与限制](https://help.aliyun.com/zh/model-studio/model-evaluation-overview)

| 需要判什么 | 选择与核对 |
| --- | --- |
| 有标准答案，要检查相等、包含或文本相似度 | 字符串匹配先确认比较方向和大小写规则；文本相似度先选算法并冻结通过阈值。两者均可用参考答案验证正反例，无裁判模型调用。[规则评估](https://docs.bailian.console.aliyun.com/zh/model-studio/evaluation-dimension-rule) |
| 需要语义评分 | 大模型数值型要指定整数评分范围和阈值；分类型要定义各标签和通过标签。裁判 Prompt 至少引用一个实际输入变量，可用 `${messages}`、`${completion}`、`${output}`。先以有代表性的已知答案试运行，记录裁判模型、Prompt 与费用口径。[大模型评估](https://docs.bailian.console.aliyun.com/zh/model-studio/evaluation-dimension-llm) |
| 需要专业人员判断，或使用多模态自定义评测 | 采用自定义人工分类型，定义互斥的通过与未通过标签，再按[人工标注](manual.md)核对原行。预置规则和大模型模板不能用于多模态任务。[人工评估](https://docs.bailian.console.aliyun.com/zh/model-studio/evaluation-dimension-manual) |

可从预置模板起草规则及裁判维度。变更前记录原维度及版本；评分器类型创建后不可修改，换类型应另建并核对新维度。删除会永久移除模板；先核对任务引用及业务排行榜依赖，仍被任务引用时停止，榜失去绑定维度后无法新建参评任务。[评测维度](https://docs.bailian.console.aliyun.com/zh/model-studio/evaluation-metrics)

```bash
grader_json=$(jq -cn --argjson id "$dimension_id" '{reqDTO:{dimensionIds:[$id],pageNum:1,pageSize:20}}')
eval_call zeldaEasy.broadscope-eval.modelGraderService.listGraders "$grader_json" > grader.json
eval_data grader.json | jq -e --argjson id "$dimension_id" '
  [.data[] | select(.dimensionId==$id and .status=="PUBLISHED")] | select(length==1) | .[0] | {dimensionId,groupCode,version,graderType,graderConfig}'
```

缺少维度且用户授权创建时，把已经审过的名称、类型、完整评分配置和用于校验的样例组装为 `grader-create.json`，根部为 `reqDTO`，字段包括 `name`、`graderType`、`graderConfig`。例如脚本规则需明确语言、代码、变量、数值范围和通过阈值。用代表性正反例验明：满分样本通过、错答失败、模型响应缺失按约定计分。创建或发布会改变工作空间里的评分维度。

例如已确认评分器的 `completion`、`output` 两个参数都是纯文本，按原文严格相等评分，可用以下本地示例生成请求。把 `grader_name` 换成本次维度名。若入口送入的是序列化消息，先按实际格式解析为末条助手文本，再用相同正反例核对业务规则。

```bash
jq -n --arg name "$grader_name" --arg code 'def evaluate(params):
    gold = params.get("completion")
    if not isinstance(gold, str) or not gold.strip():
        raise ValueError("missing reference")
    predicted = params.get("output")
    matched = isinstance(predicted, str) and predicted == gold
    return {"score": int(matched), "reason": "match" if matched else "mismatch"}' '
  {reqDTO:{name:$name,graderType:"rule_script",graderConfig:{
    type:"rule_script",name:$name,language:"python",code:$code,variables:["completion","output"],
    timeout_ms:30000,range:[0,1],pass_threshold:1}}}' > grader-create.json
```

**大模型数值型与人工分类型。** 下面两份 `grader-create.json` 已在北京生产创建、发布并用于评测，替换名称与提示后沿用同一结构。大模型数值型由 `model` 指定裁判模型，`input` 的提示引用 `${messages}`、`${completion}`、`${output}` 等变量，`range` 和 `pass_threshold` 决定通过；每条样本另产生一次裁判调用。人工分类型列出互斥的 `labels` 和其中的 `passing_labels`，任务推理完成后按[人工标注](manual.md)逐行录入。

```json
{"reqDTO":{"name":"label-judge","graderType":"score_model","graderConfig":{"type":"score_model","name":"label-judge",
  "input":[{"role":"user","content":"若模型输出与参考类别是同一类别名，给 1 分，否则给 0 分。只输出分数。\n<对话>${messages}</对话>\n<参考类别>${completion}</参考类别>\n<模型输出>${output}</模型输出>"}],
  "range":[0,1],"pass_threshold":1,"model":"qwen3.8-flash","sampling_params":{"temperature":0}}}}
```

```json
{"reqDTO":{"name":"manual-label","graderType":"manual","graderConfig":{"type":"manual","name":"manual-label",
  "manual_subtype":"categorical","labels":["Pass","Fail"],"passing_labels":["Pass"],
  "valid_variables":["messages","completion","output"]}}}
```

**首版。** 控制台评测页面 `0.0.137` 首次建组即发布 V1，创建回执给出同组的下一版草稿。使用本次操作的私有目录，保留写入记录。收到创建和首版发布的授权后只创建一次。

```bash
set -euo pipefail
grader_request=$(jq -ce '.reqDTO as $r | select(($r.name|length)>0 and ($r.graderConfig|type)=="object")' grader-create.json)
(set -C; printf '%s\n' "$grader_request" > grader-create-intent.json)
eval_call zeldaEasy.broadscope-eval.modelGraderService.createGraderGroup "$grader_request" > grader-created.json
group_code=$(eval_data grader-created.json | jq -er '.groupCode | strings | select(length>0)')
```

用以下函数核对**同组、同一版本、完整配置**。首版按组和发布状态查，已知修订 ID 时按该 ID 查。把本次已审请求保存在 `grader-create.json`；修订时该文件放本次已审配置。

```bash
read_grader_version() {
  local id=$1 version=$2 state=$3 query
  query=$(jq -cen --arg group "$group_code" --argjson id "$id" --arg state "$state" '
    select(($group|length)>0) | {reqDTO:({pageNum:1,pageSize:20,statuses:[$state]} +
      (if $id==null then {groupCode:$group} else {dimensionIds:[$id]} end))}') || return 1
  eval_call "zeldaEasy.broadscope-eval.modelGraderService.listGraders" "$query" > grader-versions.json || return 1
  eval_data grader-versions.json | jq -e --slurpfile approved grader-create.json \
    --arg group "$group_code" --argjson id "$id" --argjson v "$version" --arg state "$state" '
    $approved[0].reqDTO as $a | select((.data|type)=="array" and .totalCount==(.data|length))
    | [.data[] | select(.groupCode==$group and .version==$v and .status==$state
        and (.dimensionId|type)=="number" and .dimensionId>0 and ($id==null or .dimensionId==$id))]
    | select(length==1) | .[0]
    | select(.name==$a.name and .graderType==$a.graderType and .graderConfig==$a.graderConfig)
    | {groupCode,version,status,dimensionId,graderType,graderConfig}'
}
```

```bash
read_grader_version null 1 PUBLISHED > grader-verified.json
```

首版回读唯一匹配时将 `grader-verified.json` 的 `dimensionId` 转成字符串填到 `dimensionList[].dimensionCode`。回读失败时保留原组编码。建组失联且没有组编码时，在原空间的评测维度页按原名、类型和创建时间查候选，核对版本与完整配置；同名或查无结果时保留待核，避免重复创建。

**发布已审核的修订。** 从原组记录取 `group_code`、当前草稿 ID `draft_dimension_id` 和版本号 `draft_version`。用户明确批准发布该草稿后，先对照其实际内容，再发布一次。每次修订用自己的私有目录。

```bash
set -euo pipefail
read_grader_version "$draft_dimension_id" "$draft_version" DRAFT > grader-draft.json
publish_json=$(jq -ce '{reqDTO:{dimensionId:.dimensionId}}' grader-draft.json)
(set -C; printf '%s\n' "$publish_json" > grader-publish-intent.json)
if eval_call zeldaEasy.broadscope-eval.modelGraderService.publishGrader "$publish_json" > grader-published.json; then
  eval_data grader-published.json >/dev/null || printf '%s\n' '发布回执待核，回读原版本。' >&2
fi
```

```bash
read_grader_version "$draft_dimension_id" "$draft_version" PUBLISHED > grader-verified.json
```

发布返回成功、超时或业务响应不明，都以最后这次只读核对为准。原 ID 仍是草稿、版本或规则不符、重复、跨页未取全时保留待核，用原 ID 再查；完成前保留写入记录。

按[创建文本评测任务](console.md#准备并创建自定义任务)检查完整请求。若任务刚创建但维度或目标不符，先保留原任务 ID 并核实详情，暂停继续推理或另建任务的动作。
