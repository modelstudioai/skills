# 查 RL 轨迹、指标与日志

要解释失败、401、异常零分或漏损，按[异常诊断](rl-diagnostics.md)的顺序选择以下查询。要判断权重是否更新或异常数据是否参与训练，按[有效性核验](rl-acceptance.md)逐层交付。

**先确认要看哪一层。** 例如“第二步为什么只训练了一部分”先按 Step 分开数训练、验证和筛选通过的记录。“这条为什么没分”再追到具体尝试和 Reward 实例。只查已有任务，无需安装训练沙箱或重新提交。

| 用户要看什么 | 先查哪里 |
|---|---|
| 成功、失败、是否还在跑 | `bl finetune rl watch --config "$profile" --job-id "$job_id" --output json`，默认单次。只有控制台身份时按下文查 `job/list`。 |
| 训练器报错、卡住 | [查训练日志](#查哪种日志) |
| Rollout 启动、Reward 判分异常、函数 HTTP 访问记录 | [按身份查函数日志](#按身份查函数日志)，仅有 API Key 也可查北京原任务。 |
| 第几步、轨迹数、验证奖励、参与训练数、丢弃原因 | [核对奖励与参与训练的数量](#核对奖励与参与训练的数量) |
| 某一道题的多次采样、实际生成、奖励分项或工具调用 | [从一步定位到一次调用](#从一步定位到一次调用) |
| 已保存的模型 | `bl finetune checkpoints --config "$profile" --job-id "$job_id" --output json` 或控制台 `checkpoint/list`。查到快照后按[导出指南](../export.md)核实发布状态。只查产出时停止。 |

## 绑定原任务

从链接的 `id` 或原回执取 `job_id`。链接路径可指示地域，空间和身份仍按[站点与账号](../../setup/site-routing.md)确认。生产环境中，原生 `bl finetune` 使用同空间模型 API Key，`bl console call` 使用该空间已授权的 OAuth 或 RAM 控制台身份。只查函数日志时直接用[按身份查函数日志](#按身份查函数日志)，仅有 Key 时跳过控制台准备。轨迹明细、分步奖励和漏损需控制台权限。预发先查[网关限制](../../setup/pre-release.md)。

以下是中国站北京控制台的只读查询。其他站点或地域先核实支持范围，不能切到北京代查。使用 Bash、jq 和本机 `bl console call --help` 所列参数。先按[取得原空间的管理面身份](../../setup/authentication.md#取得原空间的管理面身份)核对 `profile`、`console_site`、`console_region`、`workspace_id` 和 `switch_agent`。换号或跨站后遵守[生产命令路由](../../setup/site-routing.md#用脚本核对并执行生产命令)，将下方的 `bl console call` 交给路由脚本执行。

在同一 Bash 会话中定义以下函数。它只发送列出的查询，按接口补齐 `input` 或 `reqDTO`，检查网关和业务层，返回 `.data.DataV2.data.data`。不要单独打印原始回包。后续示例只选需要的字段。

```bash
set -o pipefail
rl_read() {
  local op=${1:?} args=${2:-'{}'} api wrapper=reqDTO body
  local base=zeldaHttp.dashscopeFinetune./zelda/api/v1/finetune/
  case "$op" in
    job/list|log/list|metric/list|checkpoint/list) api=$base$op; wrapper=input ;;
    query_trajectory_stats|query_step_stats|query_trajectory_records|query_sample_ids|query_rollout_ids|query_sample_stats|query_rollout_llm_calls_detail|decode_token_ids|query_reward_metrics|query_reward_metrics_by_sample|query_reward_metrics_by_rollout|query_rollout_metrics|query_faas_runtimes|query_faas_log|query_pipeline_funnel|query_pipeline_funnel_stage_stats|query_pipeline_funnel_dropped_stats|query_pipeline_funnel_dropped_records|query_pipeline_funnel_train_count)
      api=${base}reinforcement/$op ;;
    getAgenticRLStatistic|getTraceWithOss) api=zeldaEasy.bailian-telemetry.trace.$op ;;
    *) return 2 ;;
  esac
  body=$(jq -cen --arg op "$op" --arg key "$wrapper" --arg job "${job_id:?}" \
    --arg ws "${workspace_id:?}" --argjson args "$args" '
    {($key): ($args + (if ($op=="getAgenticRLStatistic" or $op=="getTraceWithOss")
      then {workspaceId:$ws} elif $op=="query_faas_log" then {} else {jobId:$job} end))}') || return
  bl console call --config "${profile:?}" --console-site "${console_site:?}" \
    --console-region "${console_region:?}" --workspace-id "$workspace_id" \
    --console-switch-agent "${switch_agent:?}" --api "$api" --data "$body" --output json |
    jq -ce 'def ok: type=="object" and .success!=false and .successResponse!=false and .failed!=true
      and (.errorCode | IN(null,"",0,"0",200,"200"))
      and ((.ret // []) | type=="array" and all(.[]; startswith("SUCCESS::")));
      [.,.data,.data.DataV2,.data.DataV2.data] | select(all(.[];ok)) | last
      | select(.success==true and (.code|IN(null,"",0,"0",200,"200","SUCCESS"))
        and (.codeEnum|IN(null,"","SUCCESS"))) | .data | select(type=="object" or type=="array")'
}
rl_read job/list '{"page":1,"itemsPerPage":1}' |
  jq -e --arg job "$job_id" 'select(.items==1 and (.records|length)==1) | .records[0]
  | select(.jobId==$job and .trainingType=="reinforcement") | {jobId,trainingType,status}'
```

只有命中同一空间、同一 ID 的 RL 任务才继续。零行、多行、命令失败、业务失败或关键字段缺失时停止对应查询。鉴权失败[核对原身份](../../setup/authentication.md#鉴权失败后继续原任务)，记录脱敏错误码和请求号。HTTP 200 仍可能有业务错误。成功空页只说明本次范围没有可见记录。保留查询所用的步骤、分组和分页条件。

## 查哪种日志

**训练器日志**记录任务进展。已有运行时分段读取时，先打开 [rl.md 的查训练日志](rl.md#查训练日志)，核对专用命令的起点与分页方式。遇到 `RUNTIME_UNAVAILABLE`，直接用下列普通日志分页读取。只有控制台身份时用第二条。两种查询都从第 1 页开始，和专用命令的行号 `offset` 分开处理。

```bash
bl finetune logs --config "$profile" --job-id "$job_id" --page 1 --page-size 20 --output json |
  jq -e '.output | {total,returned:(.logs|length)}'
rl_read log/list '{"page":1,"itemsPerPage":20,"logType":"TRAIN"}' |
  jq -e '{items,page,pageCount,returned:(.records|length)}'
```

具体行在 `output.logs[]` 或 `records[]`。查报错时在本机筛选相应时间、步骤和错误类型，先去掉凭证、签名链接及样本内容，再给出必要的短摘录。不要把原文直接送入模型。按[普通日志分页](../jobs.md#查训练日志)或 `pageCount` 续读。仅有运行状态不能说明日志为空。

## 按身份查函数日志

**北京生产的 Rollout 和 Reward 用同一个脚本。** 先核对原任务地域和空间。按已确认的授权选择下表参数。用户指定渠道时只用该渠道。不要把宿主模型的 Key、上次登录的账号或另一个空间的凭证用于本次查询。其他地域、预发不能套用北京地址。

| 可用身份 | 交给脚本的参数 | 自动选择的渠道 |
|---|---|---|
| 仅有原空间模型 API Key | 只向本次进程安全注入 `DASHSCOPE_API_KEY`，省略两项控制台参数，无需 bl | `openapi` |
| 仅有 OAuth 或 RAM | 指定已核实的 `--config` 和 `--switch-agent`，由 bl 使用原登录 | `zelda` |
| 两者都有 | 同样传齐控制台参数，优先沿用原控制台身份，子进程移除模型 Key | `zelda` |

从 Skill 根目录用 Python 3 执行。将 `console_site`、`console_region`、`workspace_id`、`job_id` 绑定到已核实的原任务。只有控制台路径需要按[原空间映射](../../setup/authentication.md#取得原空间的管理面身份)确认 `profile` 和 `switch_agent`。下面两条选一条。

```bash
# 仅 Key，或用户明确指定 OpenAPI
python3 -B scripts/read_rl_faas.py --site "${console_site:?}" --region "${console_region:?}" \
  --workspace-id "${workspace_id:?}" --job-id "${job_id:?}"

# 控制台可用，含双凭证
python3 -B scripts/read_rl_faas.py --site "${console_site:?}" --region "${console_region:?}" \
  --workspace-id "${workspace_id:?}" --job-id "${job_id:?}" \
  --config "${profile:?}" --switch-agent "${switch_agent:?}"
```

**核对回执的 `source`、`startTime`、`endTime` 和每个实例的 `total`、`returned`。** 默认从任务创建时间查到结束后 8 小时，运行中的任务查到当前时刻。北京时间按 UTC+8 转 Unix 秒。OpenAPI 省略时间可能把历史日志查成 0。用户指定区间时用 `--start-time`、`--end-time` 覆盖对应端点，翻页固定首屏的起止秒数。空结果先核对实例、时间和过滤条件，不能直接断言函数未运行。

- 默认每个实例取第 1 页 10 条。只查判分加 `--function reward`，生成用 `--function rollout`。用 `--page` 和 `--page-size` 翻页。加 `--keyword POST` 可筛 HTTP 访问行，命中数不能当作完整调用数，无法保证请求体、响应体或延迟齐全。
- 默认只输出摘要。确需查原文且获准保存时，用 `--save-page` 指定用户私有目录中的新文件，仅在本机检查 `entries[].message`。不回显密钥、签名链接或样本原文。认证失败、身份不全或原任务不匹配时停止，按[原身份恢复](../../setup/authentication.md#鉴权失败后继续原任务)，不自动换账号重试。仅在 bl 内保存了 Key 时，不能导出配置取值，请从可信凭证工具给脚本单独注入或使用已核实的控制台登录。

**OpenAPI 接口。** 在 `https://dashscope.aliyuncs.com/api/v1/fine-tunes` 下，先 `GET /{jobId}` 校验 `job_id`、`workspace_id`、`training_type=reinforcement`，读取 `create_time/end_time`。再 `GET /query/faas/list/{jobId}` 按 `instances[].func_type` 取 `instance_id`。最后 `POST /query/faas/log/{instanceId}`，请求顶层直接放 `startTime,endTime,pageNumber,pageSize` 和可选 `keywords`，读取 `output.total_count` 和 `output.log_entries`。只查任务总日志仍用上面的普通训练日志命令。

**控制台逐实例查询。** 如需查关键词上下文，按上面的 `rl_read` 查询。Rollout 和 Reward 函数日志分别解释生成与判分。先按任务查 `instances[]`，核对 `funcType`、`name` 和 `instanceId`。多个同类实例要按目标函数和时间逐个定位。请求的 `instanceId` 只取本次任务列表中的函数实例。返回的 `logEntries[].instanceId` 来自沙箱日志，可能与请求 ID 不同。保留两者，翻页仍用原函数实例 ID。

```bash
rl_read query_faas_runtimes | jq -e '.instances | map({funcType,name,instanceId})'
rl_read query_faas_log "$(jq -cn --arg id "${instance_id:?}" \
  '{instanceId:$id,pageNumber:1,pageSize:10,contextLines:0}')" |
  jq -e '{totalCount,pageNumber,pageSize,rows:[.logEntries[]|{instanceId,timestamp}]}'
```

在本机检查 `logEntries[].message`。可加 `keywords` 字符串数组、秒级 Unix 时间 `startTime/endTime`。需要上下文时必须提供非空 `keywords` 数组，`contextLines` 取 1–100，每页最多 20 条，从 `logEntries` 读命中行，从对应的 `contexts[].before/after` 读上下文。按实际 `pageSize` 和 `totalCount` 翻页。函数日志行数不能当作失败数或样本数。

## 核对奖励与参与训练的数量

先看总览的 `max_step` 和 `total_steps`，按用户指定或实际存在的步骤设置数字 `step`。逐步查时用 `steps` 数组，明细和筛选计数用单个 `step`。以下查询相互独立，只运行与问题相关的命令。

```bash
rl_read query_trajectory_stats | jq -e '{max_step,total_steps,current_epoch,total_epoch}'
rl_read query_step_stats "$(jq -cn --argjson s "${step:?}" '{steps:[$s]}')" |
  jq -e --arg s "$step" '.step_statistics[$s] | select(.!=null) |
    {step,total_count,avg_reward,avg_eval_reward,success_rate,avg_tool_calls,avg_rollout_latency}'
for split in train validation; do
  rl_read query_trajectory_records "$(jq -cn --argjson s "$step" --arg split "$split" \
    '{step:$s,split:$split,pageNumber:1,pageSize:1}')" |
    jq -e --arg split "$split" '{split:$split,total_count}' || break
done
rl_read query_pipeline_funnel_train_count "$(jq -cn --argjson s "$step" '{step:$s}')" |
  jq -e '{step,rollout_id_count,total_count}'
rl_read metric/list '{"page":1,"itemsPerPage":100}' |
  jq -e '{items,page,pageCount,rows:[.records[]|{step,train:."critic/rewards/mean",validation:."validation/data/reward/mean@1"}]}'
```

| 要说明的量 | 读取口径 |
|---|---|
| 轨迹记录数 | `query_trajectory_records.total_count` 按本次条件计行。分别用 `split=train` 和 `validation` 查。省略 split 会包含不同分组。一次 Rollout 可能对应多次尝试，同一次尝试也可能有多行。 |
| 参与训练计数 | `query_pipeline_funnel_train_count.total_count` 统计该步训练批次中 `filter` 阶段的 `succeeded` 事件。`rollout_id_count` 是关联 Rollout ID 数。不同统计对象不能直接相减得出丢弃数。 |
| 被过滤的原因 | 用同一个 `{step}` 查 `query_pipeline_funnel_stage_stats.stage_counts` 和 `query_pipeline_funnel_dropped_stats.sub_reason_counts`。用 `query_pipeline_funnel_dropped_records` 加 `pageNumber/pageSize` 及可选 `stage` 查 `list`。单条用 `query_pipeline_funnel` 加 `rolloutId` 查 `stage/event_type/attempt_id`。 |
| 轨迹页奖励 | `step_statistics` 中 `avg_reward` 是训练轨迹均值，`avg_eval_reward` 是验证轨迹均值。没有验证数据时可能用 −1 占位，先核对验证记录数。`success_rate` 按轨迹执行状态统计，不能作为答题正确率。 |
| 指标页奖励 | 也可用[普通 metrics](../jobs.md#查训练指标)读 `output.metrics[]`。同一步分别报告 `critic/rewards/mean` 和 `validation/data/reward/mean@1`。验证首答指标和验证轨迹均值的样本范围可能不同。缺失值不补零。 |

## 从一步定位到一次调用

先用前节的 `step` 小页查记录。要看验证题改为 `split=validation`。不指定分组时移除 `split`。可加 `finishReason`、`filterStatus` 或同时指定 `sortField` 和 `sortOrder`（`ASC`、`DESC`）。按 `page_number/page_size/total_count` 翻页，页大小 1–1000。要追某一次，保留同一行的 `sample_id`、`rollout_id`、`attempt_id` 和 `trace_id`，不要靠行号拼接。

例如同一页两行的四个标识完全相同，但 `end_time`、`completion_tokens` 和生成结果不同。这是两条记录，只能确认一个不同的尝试标识。要核对每一行就保留时间和长度。要统计尝试数则读完原分组的所有页，按任务、Step、分组、样本、Rollout 和尝试标识去重。标识不全时只报记录数。

```bash
rl_read query_trajectory_records "$(jq -cn --argjson s "${step:?}" \
  '{step:$s,split:"train",pageNumber:1,pageSize:5}')" |
  jq -e '{page_number,page_size,total_count,rows:[.list[] | {step,split,sample_id,rollout_id,attempt_id,
    trace_id,end_time,completion_tokens,is_last_attempt,reward,finish_reason,filter_status,num_tool_calls,agent_loop_latency_s}]}'
```

下面各操作仍用 `rl_read 操作名 'JSON对象'`。筛选时填请求字段的驼峰名称，值来自实际回包。不得用任务 ID 代替样本或轨迹 ID。

| 用户要追查什么 | 操作与附加参数 | 返回及判据 |
|---|---|---|
| 同一道题的多次尝试 | `query_sample_ids` 加 `step`，再用 `query_rollout_ids` 加 `step,sampleId`。回到 `query_trajectory_records` 加 `step,sampleId,rolloutId` | 看 `sample_id_counts`、`rollout_ids` 和记录的 `attempt_id`。对照 `prompt/completions`、`agent_success/reward_success`、完成原因和工具结果。仅展示授权范围内的脱敏要点。 |
| 哪项拉低了奖励 | `query_reward_metrics`、`query_rollout_metrics` 加 `steps` 数组。按题用 `query_sample_stats`、`query_reward_metrics_by_sample` 加 `sampleIds` 数组。按轨迹用 `query_reward_metrics_by_rollout` 加 `rolloutIds` 数组 | 按返回的 `step_metrics`、`step_statistics`、`sample_metrics` 或 `rollout_metrics` 查目标键，保留实际分项和可用权重。按题汇总可能跨步，单步问题回到该步明细。 |
| 最后一次模型调用 | `query_rollout_llm_calls_detail` 加 `rolloutId`。按需用 `decode_token_ids` 加非空整数数组 `ids` | 只取命中记录的末次调用 `prompt_token_ids/completion_token_ids`，解码结果在 `text`。同一 Rollout 若有多个尝试，单凭它不能指定哪一次，也不能还原完整对话。 |
| 工具失败位置 | 下方的工具统计和调用链。缺少 Trace 时回到该次轨迹及 Rollout 函数日志 | 核对工具、时间、状态和回包是否支持结论。采集未开启、链路不全或无权限时，注明未能核实。 |

工具统计走控制台的遥测接口。下例用同一条轨迹的四个标识。先核实 `sample_id` 确属这条任务。统计请求只有空间、样本和 `spanKind`，不限定 `jobId` 或步骤。判定某次失败时以匹配到的调用链为准。

```bash
rl_read getAgenticRLStatistic "$(jq -cn --arg s "${sample_id:?}" '{spanKind:"TOOL",sampleId:$s}')" |
  jq -e '{totalCallCount,successCallCount,avgDuration}'
rl_read getTraceWithOss "$(jq -cn --arg t "${trace_id:?}" --arg s "${sample_id:?}" \
  --arg r "${rollout_id:?}" --arg a "${attempt_id:?}" \
  '{traceId:$t,version:"V2",enableAsync:true,appendWorkspaceId:false,
    filters:({rolloutId:$r,attemptId:$a,sampleId:$s}|to_entries|map({fieldName:.key,filterOperator:"eq",values:[.value]}))}')" |
  jq -e --arg t "$trace_id" '.originData | select(.traceId==$t) | {traceComplete,spanKind,children:(.children|length)}'
```

只在本地解析 `originData.children`。异步结果尚未就绪、`traceComplete` 未确认或明细为空时，保留原筛选条件重查或在原任务「轨迹 → 工具调用分析」核对。缺失段不能判成“没有调用”。不输出完整请求、工具参数、签名地址或原始日志。[RL 可观测配置](https://help.aliyun.com/zh/model-studio/observable-configuration-for-reinforcement-learning)
