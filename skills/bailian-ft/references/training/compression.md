# 压缩已微调模型

用户要通过量化降低部署所需的 MU 时，先核对[百炼已发布的全参微调模型](export.md)和原工作空间。LoRA 产物和已量化的模型不能作为源。压缩 API 仅开放北京地域，以下 CLI 步骤限该地域。其他地域只核对原空间控制台是否提供该源和模板，保留用户选定的站点。保留原模型，量化产物不能继续微调或再次压缩。[适用范围](https://docs.bailian.console.aliyun.com/zh/model-studio/model-compression-introduction) · [API 地域与回执](https://docs.bailian.console.aliyun.com/zh/model-studio/model-compression-api)

## 核对源和模板

在本次操作的私有目录，沿用已绑定的 `profile` 和 `workspace_id`，`source_model` 取发布回执的模型 ID。模板清单和任务请求均使用该 profile 的训练凭证与端点。只查询有哪些选项时，到模板清单为止。

```bash
bl finetune compress templates --config "$profile" --model "$source_model" --output json > templates.json
jq -es --arg model "$source_model" '
  select(length==1) | .[0].output.custom_models
  | map(select(.model==$model)) | select(length==1) | .[0].templates
  | select(type=="array" and length>0)' templates.json
```

`base_models` 仅列基模。原模型没有匹配行或模板列表为空时，告诉用户该空间尚未查到此模型的压缩模板；同一基模下其他微调产物的候选不能代用。

### 读懂量化模板

每个候选列一行，给出卡片名称、已披露的量化方式或位宽、目标 MU 规格和压缩 `template_id`。控制台卡片展示 `template_name` 和 `description`，Agent 从这两处逐项取值。例如官方卡片标题写有 **W4A4 NVFP4** 和 **MU5/MU8/MU9**，表示该压缩模板采用这项量化方案，列出的三个 MU 是目标部署规格。若卡片只写 MU5，就只填 MU5，量化方式标「待核」；反之亦然。`compress_type=quantization` 只表示任务类型，技术 ID 用来提交所选压缩模板。不能靠 ID 的拼写、MU 编号或同系列模型补出缺项。[控制台卡片示例](https://help.aliyun.com/zh/model-studio/model-compression-introduction) · [压缩模板字段](https://help.aliyun.com/zh/model-studio/model-compression-api/)

已有目标 MU 或指定量化方式时，先筛明确符合的卡片，单列条件待核的候选。若客户关心“哪种最省且效果达标”，保留原模型的评测基线，在获准试部署后用同一批业务样本比较质量，再对达标方案按[同一负载和保留窗口比价](../deployment/mu.md#多份后付模板都可用时怎么选)。卡片里的“高性能”等描述不能当作实测质量、吞吐或报价。只咨询时交付候选和已知差异；压缩后的部署模板 ID 要等新产物出现在部署目录里才能给出。

客户要求用自己的开发文件校准时，先看模板是否支持校准输入。标明免校准的模板，即使已有后付 MU，也不能验收这项要求。核实本次压缩任务回执中的自定义校准文件 ID，并保留原空间、源模型及量化输出的对应关系。[压缩 API](https://help.aliyun.com/zh/model-studio/model-compression-api/)

原量化产物缺部署模板时，先核对客户是否允许换基模，再决定交付内容。

- 限原产物时，交付原任务 ID、量化输出、缺失的目录行和待验指标。备选基模和历史模板留空，即使同一份材料里列有其他型号的成功实验。
- 明确允许另换基模时，可从有权读取的成功同模态全参训练追到其精确压缩源、实际模板和自定义校准文件，再查该源当前列出的模板，以及源与量化输出各自的后付 MU 目录行。这样的历史配对可用于选型。获准另训后，重核新基模参数和费用，用客户自己的数据与新产物查模板并实际评分。

准备压缩时核对所选模板的 `hyper_parameters`。若需要校准数据，用与目标场景相近的已核实 Files ID。按当期公告核对压缩任务费用，试部署的 MU 另行核费。

## 预演与创建

将获选模板 ID 设为 `template_id`，本次唯一任务名设为 `job_name`。下面两段在同一 Bash 会话执行。若模板需要已确认的参数或校准数据，在 `args` 中追加对应的 `--hparam key=value` 或 `--calibration-files`。

```bash
set -e -o pipefail
jq -es --arg m "$source_model" --arg t "$template_id" '
  length==1 and ([.[0].output.custom_models[] | select(.model==$m)] |
    length==1 and ([.[0].templates[] | select(.template_id==$t)]|length==1))' templates.json >/dev/null
args=(--config "$profile" --model "$source_model" --template-id "$template_id" --job-name "$job_name")
bl finetune compress create "${args[@]}" --dry-run --output json > preview.json
jq -cen --arg p "$profile" --arg w "$workspace_id" 'select(($p|length)>0 and ($w|length)>0) |
  {profile:$p,workspace:$w}' > compression-scope.json
jq -es --arg m "$source_model" --arg t "$template_id" --arg n "$job_name" '
  select(length==1) | .[0] | select(.action=="finetune.compress.create" and .request.model==$m
    and .request.template_id==$t and .request.job_name==$n) | .request' preview.json
```

只询价或准备方案时交付预演。预算和预演中的模型、模板、参数及校准数据均已获准后，再使用同一组参数提交一次。若已有发送记录，用原空间、源模型、任务名以及发送时间对账。

```bash
set -e -o pipefail
jq -es --arg p "$profile" --arg w "$workspace_id" '.==[{profile:$p,workspace:$w}]' compression-scope.json >/dev/null
bl finetune compress create "${args[@]}" --dry-run --output json | jq -es --slurpfile approved preview.json '
  length==1 and .==$approved and .[0].action=="finetune.compress.create"' >/dev/null
(set -C; jq -es 'select(length==1) | .[0].request' preview.json > compression-attempt.json) || exit 1
bl finetune compress create "${args[@]}" --output json > compression-created.json
jq -er '.output.job_id | strings | select(length>0)' compression-created.json
```

创建响应失联时用 `bl finetune compress list --config "$profile" --model "$source_model" --template-id "$template_id" --search "$job_name" --search-field job_name --page 1 --page-size 100 --output json`。按 `page_no`、`page_size`、`total` 翻页，从 `items` 找精确同名且在发送时间段内的候选。按候选 `job_id` 用下文的 `get` 复核原模型和模板 ID。仍不能唯一对应时，保留发送记录和待核项。

## 查询原任务与产物

沿用创建回执的 `job_id`。等原任务终态成功，取该回执的 `quantized_output` 作为下一步查询[部署目录](../deployment/overview.md)的模型 ID。`model` 是压缩前的源模型。可部署模板和容量还须从产物自己的目录项读取。

```bash
(
  read_dir=$(mktemp -d .compression-read.XXXXXXXX) || exit 1
  trap 'rm -rf -- "$read_dir"' EXIT
  bl finetune compress get --config "$profile" --job-id "$job_id" --output json > "$read_dir/raw.json" &&
  jq -es --arg id "$job_id" --arg m "$source_model" --arg t "$template_id" '
    select(length==1) | .[0] | select(.output | .job_id==$id and .model==$m and .template_id==$t
      and (.status|type=="string" and length>0))' "$read_dir/raw.json" > "$read_dir/job.json" &&
  mv "$read_dir/job.json" compression-job.json &&
  jq -e '.output | select(.status=="SUCCEEDED" and (.quantized_output|type=="string" and test("\\S"))
      and .quantized_output!=.model) | {job_id,model,template_id,quantized_output}' \
    "$read_dir/raw.json" > "$read_dir/handoff.json" &&
  mv "$read_dir/handoff.json" compression-handoff.json &&
  cat compression-handoff.json
)
```

为每个原任务使用独立工作目录。若查询断连、退出非零或只返回空响应，保留上次已核的状态，沿原 ID 继续查询。将文件的模型、模板和任务 ID 对回本单，再以同一份成功态回执中的产物交接；旧文件或预分配的输出名都不能证明本次读取已发布。

`PENDING`、`QUEUING`、`RUNNING`、`CANCELING` 沿原 ID 复查。失败时读取原回执的 `error`，用 `bl finetune compress logs --config "$profile" --job-id "$job_id" --tail 100 --output json` 定位原因。失败、已取消或成功却缺产物时保留原模型与任务 ID。在获准的部署上，对原模型和压缩版用同一批业务样本评测，再决定上线。需要换模板时，从原全精度模型重新核对。

用户明确要求停止原任务时，仅在 `PENDING`、`QUEUING` 或 `RUNNING` 执行 `bl finetune compress cancel --config "$profile" --job-id "$job_id" --output json`，再用 `get` 核实是否已到 `CANCELED`。若要永久删除任务记录，先核对终态和原 ID，保存仍需的产物 ID；获得删除授权后执行 `bl finetune compress delete --config "$profile" --job-id "$job_id" --yes --output json`。删除记录后量化模型仍保留。

## 给量化产物选部署模板

在原空间按[部署目录的分页规则](../deployment/overview.md#查精确产物和模板)运行 `bl deploy models --config "$profile" --source custom --catalog-version v1.0 --page "$page" --page-size 100 --output json`。将本次每页的 JSON 保存到私有目录，按页码将文件路径放入 Bash 数组 `catalog_pages`（例如 `catalog_pages=(page-1.json page-2.json)`）。需要原模型时，按压缩任务的 `model` 查原行。需要量化版时，使用上一步已核实的 `quantized_output`，从量化产物自己的目录行取 MU 候选。

```bash
quantized_model=$(jq -er '.quantized_output | strings | select(length > 0)' compression-handoff.json) &&
jq -es --arg model "$quantized_model" '
  [.[].items[] | select(.model_name == $model)] | select(length == 1) | .[0]
  | {model_name, templates: [.plans[]? | select(.plan == "mu") | .templates[]?]}
  | select(.templates | length > 0)' "${catalog_pages[@]:?缺少本次部署目录分页}"
```

从返回的候选核对付费方式、规格和容量，有多份合格模板时按[MU 选型规则](../deployment/mu.md#多份后付模板都可用时怎么选)推荐。预演沿用这里的 `model_name` 和[所选部署模板对应的规格标识](../deployment/mu.md#核对规格容量并预演)。若只找到原模型、压缩版尚未匹配到部署模板，保存压缩任务 ID、量化产物名、目录页数、总数及请求号，按[工单指引](../deployment/support.md#准备工单)请平台核对该产物的部署适配。复用成功的压缩任务，等模板可查后再接续；量化侧实际回答数为零时，质量和时延均待验。[模型部署 API](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference)
