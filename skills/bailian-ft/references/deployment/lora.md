# 文本模型的共享 LoRA 部署

共享 LoRA 将选中的微调产物作为按 Token 计费的服务提供。先判断用户要改的是哪一步。只问参数含义就直接解释；问某个模型的实际值时才查原记录。

| 用户问什么 | Agent 去哪里核对 | 交付什么 |
| --- | --- | --- |
| “这版的 rank、alpha 是多少？能换 rank 吗？” | [查生成该产物的训练任务](#查这份产物的训练超参)。 | 给出实际回显值、缺项和换参数的路径。 |
| “用这个 checkpoint 共享部署，需要配几张卡？能保多少并发？” | 核对[该产物支持的方案和吞吐条件](#核对支持范围和调用费)，再看[创建预演](#预演及验收)。 | 给出要部署的模型、CLI 会发送的字段、预计调用费，以及有无依据满足吞吐要求。 |
| “共享部署能设上下文、思考模式或量化精度吗？详情里的值算生效了吗？” | 查[共享 LoRA 与 MU 的可配项](#共享-lora-与-mu-的可配项)。已有服务回执时，区分记录值和运行时证据。 | 逐项说明创建时能否设置，指出哪些实际值仍待核实。 |
| “我只想让回答更稳定，或限制这一次的输出长度” | 已有服务时直接看[单次推理参数](#为一次推理设置参数)。 | 给出调用参数或预演。只要求解释或预演时在此停止。 |

## 查这份产物的训练超参

从已选 checkpoint 的发布回执找到同一空间的源任务。已有原任务详情时直接读取；需要补查时用原 `job_id`。用[模型导出](../training/export.md)中的 checkpoint 列表核对所选行的 `model_name`。同一任务的最后一次导出与用户选定的中间 checkpoint 可能不同。

**OPD 高效训练**用 `bl finetune opd get --config "$profile" --workspace-id "$workspace_id" --job-id "$job_id" --output json`。核对 `output.training_type=pg_opd_lora`、师生模型及 `output.hyper_parameters`，同时记录 `lora_target_modules`。训练成功或到达保存步数后，仍需确认指定 checkpoint 已发布、未删除且有 `model_name`。用 `bl deploy models --config "$profile" --source custom --output json` 逐页精确匹配这份产物，确认支持 `lora`。保留源训练类型，禁止改写为 `efficient_sft` 或自动改用 MU。

其他普通文本任务用以下命令。

```bash
bl finetune get --config "$profile" --job-id "$job_id" --output json
```

读取 CLI 详情顶层的 `hyper_parameters`（原始 API 回执在 `output.hyper_parameters`）。其中 `lora_rank` 是适配器低秩矩阵的秩，`lora_alpha` 是适配器修正量的缩放系数，`lora_dropout` 是训练时的丢弃概率。要复现训练时，同样从原记录取 `learning_rate`、`n_epochs` 等。

详情只承诺回显显式声明的超参。某项缺失时可核对同一任务的已提交请求，并标明“提交值”；仍无记录则标“未回显”。`bl finetune params` 用来查当前组合开放的参数与取值范围，无法据此还原旧任务。仅要求部署已选产物时，缺少某个历史值可以继续；若用户指定了必须满足的 rank，则先拿到该产物的证据。[训练任务详情](https://help.aliyun.com/zh/model-studio/get-fine-tuning-job-api) · [确定训练超参](../training/params.md#文本训练)

改变上述三个 LoRA 参数会改变训练所得的适配器。优先找具有目标配置的已有产物；确需新训时，从支持该组合的原始基模另行[确认训练参数与费用](../training/confirm.md)。在已高效微调的模型上继续做高效微调，这三个值须与原任务保持一致。[文本调优参数约束](https://help.aliyun.com/zh/model-studio/create-fine-tuning-job-api)

## 核对支持范围和调用费

在原空间的[可部署模型目录](overview.md#查精确产物和模板)中精确匹配已发布的 `model_name`，确认该行列出 `lora`，并核对训练方式、基模版本和地域。官方按量价表明确覆盖部分 SFT 高效微调产物。DPO-LoRA 等产物的目录也可能列出 `lora`，此时保留目录的支持结论，按[部署前询价](costs.md#部署前询价)用 `bl deploy price --plan lora` 查该产物的两侧费率。缺少费率时只给计算公式。按预计的输入、输出 Token 分别[估算调用费](costs.md#lora-共享部署按调用量估价)。[官方按量价表](https://help.aliyun.com/zh/model-studio/model-deployment-token)

共享服务的吞吐、并发和生成速度由平台预置。创建时无需选择显卡、MU 规格、副本数或购买输入/输出 TPM。已有服务的限流可从详情读取每分钟请求数与 Token 数（如 `qpm_limit`、`tpm_limit`）。

用户有硬性并发、时延或吞吐要求时，写出目标和已有的限额或压测结果。更高额度需[申请并核实审批结果](lifecycle.md#停止调用停用服务与解除订阅)，有额度也要在约定负载下验证性能。尚无依据时交付待核条件，保留原预算和方案。[共享方案与扩容](https://help.aliyun.com/zh/model-studio/model-deployment-token)

## 共享 LoRA 与 MU 的可配项

**文本共享 LoRA 在创建部署时，用户不能设置最大上下文长度、思考模式或量化精度。** 北京常规控制台和 `bl deploy text create --plan lora` 都没有这三个设置入口。平台把训练产物挂到已有共享底座，创建共享服务不会按用户传入的这三个值重配底座。通用部署 API 的字段表覆盖多种方案，请求受理也不能证明这些值生效。[部署 API 字段](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference)

| 用户要设置的参数 | 共享 LoRA | MU 创建时按所选模板核对 |
| --- | --- | --- |
| 最大上下文长度（`max_context_length`） | 创建时不能覆盖底座窗口。`--max-tokens` 只控制单次调用的输出上限。 | 所选模板是否开放上下文长度，以及目标值是否在允许范围内。 |
| 思考模式（`enable_thinking`） | 创建时不能设服务级开关。模型支持时，可在[单次推理](#为一次推理设置参数)中指定。 | 所选模板列出的模式，例如 `instruct` 或 `thinking`。 |
| 量化精度（`quantization_precision`） | 创建时不能指定精度或切换量化底座。 | 所选模板列出的精度，例如 `none` 或 `fp8`。 |

只有用户考虑 MU 时才查[原空间、具体模型与规格的 MU 模板](mu.md#核对规格容量并预演)。按该模板逐项核对字段、范围和枚举。完整模板未开放的项不能自选；缺少模板明细时标记待核。需要实际提交时，再核对本机 CLI 帮助和预演能否表达目标值。用户把某项列为硬要求时，先取得能证明该服务满足要求的依据；切换到 MU 前另核预算和授权。

**如何解读已有服务的回显？** 用 [`bl deploy get`](overview.md#查找可复用服务) 查原 ModelCode。这三个字段来自部署记录，查询不会探测共享推理引擎。返回 `enable_thinking=false` 时，只能报告“部署记录为关闭”；缺少 `quantization_precision` 时，报告“精度未回显”。上下文长度同理。没有针对该服务的运行时证据时，三项实际值均留待核实；型号说明只能佐证该型号支持的能力。[部署详情字段](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference)

## 预演及验收

先[查找可复用服务](overview.md#查找可复用服务)。原空间已有同一产物且方案匹配时沿用其 ModelCode；需要新建时，预演使用所选 checkpoint 发布后的实际 `model_name` 和本次服务的展示名。

```bash
bl deploy text create --config "$profile" --model-name "$model_name" \
  --display-name "$display_name" --plan lora --dry-run --output json
```

逐项核对预演的 `body`：`model_name` 对应源产物，`name` 对应展示名，`plan=lora` 选择按量共享，CLI 填入的 `capacity=1` 是协议占位。即使给该方案传入更大的 `--capacity`，也要以请求体为准；不能据此向用户承诺副本数或并发数。按[提交前交付](overview.md#提交前交付)列出原空间、源任务和 checkpoint、实际模型 ID、复用或新建、两侧用量和预算，以及尚未满足的硬性要求。需要创建且配置、预算和授权均吻合时提交一次，保存返回的 `deployed_model`（ModelCode），用它[回查就绪状态](overview.md#检查就绪并试用)。

用创建回执的 ModelCode 查服务详情。`PENDING`、`DEPLOYING` 时继续查询同一服务。若转为 `FAILED`，保存空间、源 checkpoint、ModelCode、`fail_reason`、查询时间和 `request_id`。`Internal server error` 只说明部署失败。要定位具体原因，可凭这些标识查询部署事件或联系支持。候选未就绪时记录已收到的回答数与待验分母，缺失的候选成绩留空。[部署详情与失败原因](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference)

若创建时即返回 `429 StockLimit`，另记该模板和容量的库存拒绝，并按原展示名对账。只有精确产物的目录同时列出后付 MU 模板，且授权覆盖对应规格与费用时，才按该模板做替代实验。服务已受理后若需释放，按原 ModelCode 处置并回查。槽位已满时查现有服务和可用槽位，方案不支持时核对模型版本、训练方式及适配器。若目录只提供其他方案，说明资源及费用差异，原选择交回用户决定。共享服务按调用收费，涉及闲置、停用或提额时按[已有服务的处置条件](lifecycle.md#停止调用停用服务与解除订阅)核实。

共享方案受阻且已有原始回执时，按[首选部署受阻后的判断](overview.md#首选部署受阻后怎么办)核对后付 MU 是否满足同一组要求。需要平台确认共享资源恢复或模型准入时，带原请求号[准备工单](support.md#准备工单)。

## 为一次推理设置参数

用原业务空间的 API Key 和该地域的 DashScope 原生端点调用。请求的 `model` 填已就绪部署返回的 `deployed_model`。从部署详情或原训练回执核对 `base_model`，按它选择消息格式；ModelCode 的名字和用户只发文字都不足以确定接口。[调优产物的调用限制](https://help.aliyun.com/zh/model-studio/my-model-center) · [文本与多模态原生接口](https://help.aliyun.com/zh/model-studio/text-generation)

| 已核实的基模 | 原生 POST 路径 | 系统消息和用户消息的 `content` | 读取回答 |
| --- | --- | --- | --- |
| `qwen3-8b` | `/api/v1/services/aigc/text-generation/generation` | 字符串 | `output.choices[0].message.content` 字符串 |
| Qwen3.5 系列，如 `qwen3.5-9b` | `/api/v1/services/aigc/multimodal-generation/generation` | 即使只发文字也用 `[{"text":"原文"}]` | 按顺序读取 `content` 列表中各项的 `text` |

以下是两种首题的非流式请求示例。填写原空间部署的 ModelCode，逐字保留约定的系统词和用户输入。`temperature` 和 `top_p` 控制采样，`max_tokens` 限制本次输出长度。用原方案的值替换示例，并按基模支持情况传 `enable_thinking`。其他基模先核实其原生调用方式。

```http
POST /api/v1/services/aigc/text-generation/generation
Content-Type: application/json

{"model":"<ModelCode>","input":{"messages":[{"role":"system","content":"仅输出数字。"},{"role":"user","content":"一加一等于几？"}]},"parameters":{"result_format":"message","temperature":0.2,"max_tokens":16,"enable_thinking":false}}
```

```http
POST /api/v1/services/aigc/multimodal-generation/generation
Content-Type: application/json

{"model":"<ModelCode>","input":{"messages":[{"role":"system","content":[{"text":"仅输出数字。"}]},{"role":"user","content":[{"text":"一加一等于几？"}]}]},"parameters":{"temperature":0.2,"max_tokens":16,"enable_thinking":false}}
```

只需预演时交付路径和请求体。获准实调后，使用该空间的原生端点及 Bearer 鉴权发送一题。若当前 `bl text chat` 发往 `/compatible-mode/v1/chat/completions`，它的预演可用于检查 CLI 参数，实际试用走上表对应的原生接口。[CLI 文本对话](https://help.aliyun.com/zh/model-studio/cli/text-chat)

**首题和批量预测共用同一推理入口。** 使用 `bl` 时显式指定已核实的 profile。另写 HTTP 或 SDK 脚本时，由宿主在启动子进程时提供原业务空间的 `DASHSCOPE_API_KEY`，以及按[所选 profile、站点与地域核对](../setup/authentication.md)的 HTTPS 推理源站 `DASHSCOPE_BASE_URL`（仅协议和域名）。缺任一项即停止发题。脚本不得读取 CLI 配置文件取 Key、回退到默认账号或写死国内域名。日志和逐题回执只保留业务结果及请求号，排除鉴权头。

有 `curl` 时可按下面的方式发送已授权的一题。`native_path` 取自上表，`request_file` 只含该题已确认的 JSON 请求体。鉴权头通过标准输入交给 `curl`。

```bash
(
  set +x
  : "${DASHSCOPE_API_KEY:?请由宿主注入原空间的模型 Key}"
  : "${DASHSCOPE_BASE_URL:?请提供原空间已核对的推理源站}"
  : "${native_path:?请指定基模的原生请求路径}" "${request_file:?请指定首题 JSON 文件}"
  printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
    curl --disable --proto '=https' --silent --show-error --fail-with-body --max-time 90 --header @- \
      --header 'Content-Type: application/json' --data-binary "@$request_file" \
      --write-out '%{stderr}HTTP %{http_code}\n' "${DASHSCOPE_BASE_URL%/}${native_path}"
)
```

记录 HTTP 状态、`request_id`、原始回答及可见用量。遇到 `InvalidParameter: url error`，核对基模、路径和消息结构后用同一题复验。若正确路径返回 `BalanceError` 且错误详情为 `There are no suitable services in forward clusters`，保留 ModelCode、请求号、时间及原错误，查原服务状态并交平台核实转发集群。服务尚未给出回答时保留实际请求数和待评题数。

**先确认首题属于选定的候选。** 用部署详情的源 `model_name` 对照已发布 checkpoint 的精确模型 ID，用登记基模对照源训练任务的基模。调用与响应可能使用部署 ModelCode，这是服务别名。若回执明确报告了另一基模或另一源快照，保留冻结基模、实际登记或返回的模型名、源快照、ModelCode、请求号和原回答，先在原空间核查身份。这条回答计入已收响应，候选有效题数仍为零。等身份核实后再做配对评分。源快照、登记基模与服务身份一致且首题有效时，复用这条回答，接着跑剩余留出题。 [我的模型](https://help.aliyun.com/zh/model-studio/my-model-center)
