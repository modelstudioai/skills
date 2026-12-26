# 纯模型 OPD 的七阶段预检

用户要准备或运行纯模型蒸馏时，从已确认的学生、教师、原空间、训练文件及预算开始。只查已有任务直接[查原任务](../job-recovery.md)。组件式蒸馏回[OPD 方法页](opd.md)。以下命令用 [opd_preflight.py](../../../scripts/opd_preflight.py) 执行。全参默认走本机 `bl`。北京生产的 LoRA 蒸馏在脚本上指定 `--training-type pg_opd_lora`，复用 `bl` 准入探测，查参和创建直接走 OpenAPI。把本次输入、回执和用户授权保存在同一个私有运行目录。预检只查询准入与参数、全量校验本地文件并组装预演，可在没有付费授权时执行。

| 阶段 | Agent 要核对的结果 | 条件不满足时 |
| --- | --- | --- |
| 1. 输入 | profile、空间、师生、唯一任务名、超参和资源 JSON 属于本次任务。显式 `--hp` 优先于文件。 | 修正原输入。已有任务名沿用以便对账。 |
| 2. 数据 | 训练与验证分列，记录本地文件摘要、全量校验结果和题数。已有 Files ID 沿用原空间、原用途的上传回执。 | 补齐错误行或核对旧文件；预演中的 `pending_uploads` 是提交才会上传的本地路径。 |
| 3. 准入 | 原空间执行只读 `bl finetune opd authorize`，逐项读必需角色和业务状态。 | 缺服务角色或开通条件时按[认证](../../setup/authentication.md)与[MTU 申请](../mtu.md)处理，再按原 profile 复查。 |
| 4. 参数 | 分别带同一学生、MTU 规格和空间查询 `hyper`、`resource`。 | 失败或空列表保留缺证据状态。推荐值不能确认选定教师的默认值。 |
| 5. 容量 | 用下列两种布局分别估算。模式未知且两种估算不同，就保留两个结果。 | 核实本组合实际布局；不要用一次可能计费的创建试模式。 |
| 6. 步数 | `floor(有效训练题数 × n_epochs / batch_size)` 至少为 1；`ppo_mini_batch_size ≤ batch_size × n_rollouts`。 | 零步数要补题或改批次；Files ID 只有文件名或上传成功时仍缺实收条数。本地原始行数在预处理过滤后可能减少。 |
| 7. 完整预演 | 保留 `body_preview`、CLI 警告和 `pending_uploads`，对照师生、输入角色、教师长度、保存间隔、资源和费用。 | 按原告警修正并重验。脚本退出 0 表示本次预检通过，付费提交仍需用户批准。 |

## 两种教师布局

以下是容量估算，用于检出会在任务受理后才出现的容量错误。设学生训练、采样各有节点数和每节点 GPU 数。教师卡数等于教师节点数 × 每节点教师 GPU 数 × 教师副本数。

- 外部教师 Worker 模式：学生使用（训练节点数 + 采样节点数）× 每节点训练卡数，再加教师卡数。
- 内部教师模式：学生使用训练节点数 × 每节点训练卡数 + 采样节点数 × 每节点采样卡数，再加教师卡数。

例如训练、采样、教师各 1 节点，分别 8、4、8 卡，教师 1 副本，两种结果是 **24 和 20 MTU**。原生预演可能对两个数量都返回成功。两种都不匹配时修正布局或容量；只匹配一种时核实教师模式；两种相等时可按共同值核对容量。教师模式和缺省值只能取同一空间、模型对与规格的有效配置或平台确认。保留来源；仅有历史示例时交付预演和待核项。

## LoRA 蒸馏

用户指定 OPD 高效训练时，用本节构造 `opd_args`，预检通过后直接进入[批准与提交](#批准与提交)。仅给 `bl finetune opd run` 增加 LoRA 超参仍可能发出全参请求。不要将脚本选项转交给旧版 CLI。

1. 核实中国站北京生产、学生与教师组合、MTU 后付费及[原空间身份](../../setup/authentication.md)。用同一空间的隔离 `bl` profile，通过环境变量安全注入 `DASHSCOPE_API_KEY`。不把凭证放在命令、配置样例或报告里。预发、其他地域或身份冲突时停止。
2. 使用原空间的训练 Files ID。多份按顺序用逗号分隔，有验证集时另传 `--validations`。本地文件先按[文件全量校验与上传](../../data/files.md#全量校验并上传)取得回执。预检不上传文件。
3. 按下方[依据文件示例](#全参预检和依据文件)准备 `--evidence`。在 `scope` 中增加 `"training_type":"pg_opd_lora"` 并替换师生、规格、profile、空间。`training_inputs` 和 `effective_records` 取本轮训练文件及实收题数。七项资源布局、批大小和轮数中，未显式提交的值须有同组合有效依据，放入 `defaults` 仅用于估算。换教师要重新核对容量。
4. 下例展示四个可选覆盖项，按本轮选择保留。省略时用服务端默认值。可另加 `--hyper-parameters-file` 传入超参 JSON，重复的 `--hp` 优先。`--hp learning_rate=5e-6`、`--hp rollout_is=token`、`--hp opd_rollout_enable_thinking=false` 只在本轮确认采用且查参支持时添加。

```bash
opd_args=(--training-type pg_opd_lora --config "${profile:?}" --workspace-id "${workspace_id:?}"
  --base-model "${student_model:?}" --teacher-model "${teacher_model:?}"
  --datasets "${train_file_id:?}" --job-name "${job_name:?}" --run-dir "${run_dir:?}"
  --mtu-spec "${mtu_spec:?}" --mtu-count "${mtu_count:?}" --evidence "${evidence_json:?}"
  --hp lora_rank=64 --hp lora_alpha=64 --hp lora_dropout=0 --hp lora_target_modules=all-linear)
if [[ -n "${validation_file_id:-}" ]]; then opd_args+=(--validations "$validation_file_id"); fi
python3 "$skill_dir/scripts/opd_preflight.py" preflight "${opd_args[@]}"
```

检查 `parameters` 阶段里的 `constraints` 与 `body_preview`。脚本用 `GET /api/v1/fine-tunes/fine-tunes-params` 分别查询 `hyper`、`resource`。确认 `training_type=pg_opd_lora`、师生方向、训练与验证分组、显式值和后付容量；核对 `0` 和 `false` 保留，省略的超参没有被推荐值覆盖。预演是本地组包，服务端最终以创建回执和任务详情为准。授权后按下方同一提交命令向 `POST /api/v1/fine-tunes` 发送已核准的请求体。取得任务 ID 后沿用 [OPD 查询与导出](opd.md#预演与提交纯模型蒸馏)，选定已发布的 checkpoint 后按[共享 LoRA](../../deployment/lora.md)部署。

## 全参预检和依据文件

`skill_dir` 指安装后的 Skill。把 `run_dir` 指向本次任务唯一的私有目录，跨会话继续沿用。下面的 `hp_json`、`resource_json` 来自本次方案。只需要历史起点时，可从 [9B←397B 超参](../../../assets/opd/baseline-9b-from-397b.hyper_parameters.json)和[对应资源](../../../assets/opd/baseline-9b-from-397b.resource_config.json)，或 [9B←Flash 超参](../../../assets/opd/baseline-9b-from-flash.hyper_parameters.json)和[对应资源](../../../assets/opd/baseline-9b-from-flash.resource_config.json)复制一份。397B 示例显式指定教师资源；Flash 示例留有服务端缺省值。重新核对当前可用师生组合、数据、布局和价格。[阿里云 OPD 训练配置](https://help.aliyun.com/zh/model-studio/opd-training-config)

```bash
opd_args=(--config "${profile:?}" --workspace-id "${workspace_id:?}" --base-model "${student_model:?}"
  --teacher-model "${teacher_model:?}" --job-name "${job_name:?}" --run-dir "${run_dir:?}"
  --datasets "${train_input:?}" --validations "${validation_input:?}"
  --hyper-parameters-file "${hp_json:?}" --resource-config-file "${resource_json:?}")
python3 "$skill_dir/scripts/opd_preflight.py" preflight "${opd_args[@]}"
```

本地文件取实际路径，Files ID 取原上传回执。多份输入按 CLI 用逗号分隔。已有明确验证集时保留它。缺少实收条数、有效默认值或教师模式时，下面是可选 `--evidence` 文件的结构示例；替换成**核实后的本轮值**。训练 Files ID 或本地 SHA-256 按输入顺序填写。只记录业务字段和依据编号，不写凭证、签名链接或原始日志。根据已核实项提供字段，默认值只用于计算，实际覆盖仍通过超参文件或 `--hp` 进入请求。

```json
{
  "scope": {"profile":"example","workspace_id":"example-space","student":"qwen3.5-9b","teacher":"qwen3.5-397b-a17b","mtu_spec":"MTU4"},
  "source":"本轮有效配置和文件回执编号",
  "teacher_mode":"external",
  "training_inputs":["file-example"],
  "effective_records":128,
  "defaults":{}
}
```

```bash
opd_args+=(--evidence "${evidence_json:?}")
python3 "$skill_dir/scripts/opd_preflight.py" preflight "${opd_args[@]}"
```

## 批准与提交

沿用本轮选定的 `opd_args`，不要重新构造或切换训练类型。把报告的完整配置、所有警告、待上传列表、MTU 数量 × 时长上界、计费方式和估价交给用户；确认其授权覆盖这些数据的上传和**一次**付费训练。若还需要处理警告，修正后重新预检。使用原批准报告的 `digest` 和能指回用户同意的消息或审批编号。报告文件本身不能授予写权限。

```bash
python3 "$skill_dir/scripts/opd_preflight.py" submit "${opd_args[@]}" \
  --approved-digest "${approved_digest:?}" --approval-ref "${approval_ref:?}"
```

脚本重新预检，核对本轮输入摘要、请求体与告警，并在调用前占用运行目录中唯一的提交记录 `opd-attempt.json`。超时、中断、5xx 或拿不到任务 ID 时，保留此目录，按[OPD 创建对账](../job-recovery.md)只读核对。另起目录重投可能重复付费。有 ID 即[等待同一任务](../job-recovery.md)，交付终态和快照的各自回执。新的一轮需新的业务意图、预算和授权。
