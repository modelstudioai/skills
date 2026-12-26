# 等原任务、接续 OPD 回执

用户要“盯到结束”时，根据原受理回执的对象选择等待入口。用户问“刚才的蒸馏提交成功了吗”且没有拿到任务 ID 时，走下方 OPD 对账。两条路径只查询。先核对本机 `bl`、Python 3、原地域及已经验证属于原空间的 `profile`。将 `skill_dir` 设为本次安装的 `bailian-ft` 目录。通用列表、快照、训练及部署详情均通过原 profile 确定模型面身份；`--workspace-id` 用于 OPD 专用查询，不能把其他空间的 profile 切换到原空间。

## 等原对象

输入训练任务 ID 或部署返回的 ModelCode。训练填 `kind=training`，纯模型 OPD 填 `kind=opd`，部署填 `kind=deployment`。若只要求单次状态，按[原训练查询](jobs.md#查询和接续)或[原部署查询](../deployment/lifecycle.md)直接读取。

```bash
python3 "$skill_dir/scripts/wait_job.py" "$kind" "$id" --config "$profile" \
  --workspace-id "$workspace_id" --interval 15 --poll-timeout 300
```

状态变化写标准错误，标准输出是一份含原 ID、最近状态和 `result` 的 JSON。成功返回 0；等待窗口用尽返回 5，沿用相同 ID 接着查，云上任务仍可能计费。查询失败或终态失败返回非零，先记录已确认状态。训练 `PARTIALLY_SUCCEEDED` 交付部分成功，进一步核对实际产物和缺项。部署 `RUNNING` 时如同时回显配置容量和就绪容量，脚本等到就绪容量达到配置容量。只有状态时，报告服务状态；实际调用按[部署试用和费用授权](../deployment/overview.md)执行。

OPD 返回 FAILED 或 CANCELED 时，查询退出 1 仍可能附带可核对的终态。若失败详情明确列出学生、教师和已声明容量，脚本回报这些数值；重新开训前按新配置重做预检、核价与授权。OPD 用 `bl finetune opd watch` 只读轮询，终态成功后用原 profile 查 `bl finetune checkpoints`。快照查询失败或为空时交付“任务成功、产物待核”，返回非零，继续查原任务。结果中的 `checkpoints` 是实际列到的快照；按状态和模型 ID 核实发布情况后继续[选择并导出](export.md)。终态失败时按[OPD 失败和日志](methods/opd.md#查训练日志)查原记录。

## OPD 创建超时或回执丢失

已有训练任务 ID 时直接用原 ID。**按原预检的 `body_preview.training_type` 传 `--training-type`**。`pg_opd_lora` 用原空间的 OpenAPI 分页对账，`pg_opd` 沿用 CLI。两者的同名任务不能互认。使用 Python SDK 的 Agentic OPD LoRA 另加 `--agentic`，传原 YAML 的任务名前缀和 `opd-attempt.json` 的两组文件 ID。脚本仅匹配 SDK 追加八位十六进制后缀的名称和带 Rollout 的任务。候选仍须核对组件 ID、创建时间和配置。未取得 ID 时保留原授权、提交窗口和已确认发送的请求。取逐次预演里显式给定的精确任务名、学生、教师和两组 Files ID。多文件按原顺序逐个重复相应选项。确实没有验证文件时省略 `--validation-file-id`。若原输入是本地路径，先按[上传对账](../data/files.md)找出上传所产生的 Files ID。没有确切任务名或 Files ID 时，按[创建请求超时](jobs.md#创建请求超时后核对原任务)手动对账，保留未知项。

```bash
python3 "$skill_dir/scripts/reconcile_opd.py" --training-type "${training_type:?}" --config "$profile" --workspace-id "$workspace_id" \
  --base-model "$student_model" --teacher-model "$teacher_model" --job-name "$job_name" \
  --train-file-id "$train_file_id" --validation-file-id "$validation_file_id"
```

脚本按学生模型分页列训练任务，到原空间逐条查候选详情，核对 OPD 类型、精确名称、师生和训练/验证文件角色。只要有证据不足、总数变化、重复页、提前空页、查询失败、多个候选或没有精确匹配，交付 `duplicate_check=unknown`、原因和已读页数，退出 1。仅有唯一匹配时返回 `possibly_created` 和候选任务 ID；继续用全量收据核对提交时间和实际参数，再决定是否接续该任务。已经核实的候选允许只读跟踪。所有结果均为 `resubmit=false`，空表、超时或候选列表不会授予再次付费创建的权限。
