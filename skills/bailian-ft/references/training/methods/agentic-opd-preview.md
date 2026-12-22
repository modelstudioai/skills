# 预演官方 Agentic OPD 工具意图示例

用户给的是官方示例包里的 `tool_intent_agentic_opd`，先读原始 ZIP，核对拟用的学生、教师、数据和资源。此步只需 Python 3 标准库。无需登录、读取 CLI 配置或安装包内 wheel。Agentic OPD 使用自定义 Rollout，Reward 按任务需要加入。[官方示例说明](https://help.aliyun.com/zh/model-studio/opd-agentic-development-guide)

```bash
python3 -I -S -B "${skill_dir:?}/scripts/preview_agentic_opd.py" \
  --package "${example_zip:?}" --student "${student_model:?}" \
  --teacher "${teacher_model:?}" --mtu-count "${requested_mtu:?}"
```

读取标准输出的 JSON。学生、教师和 `requested_mtu` 来自本次方案。`resources` 取自包内提交脚本，`datasets` 列出包内两份数据的条数及摘要。核对 wheel 摘要时请使用从官方入口取得的 ZIP。若准备执行的是修改后的脚本，须另核其实际资源、文件和组件。

| 结果 | 接下来做什么 |
| --- | --- |
| 退出 0，`blockers` 为空 | 交付本地清单。向用户列明本次拟上传的两份数据、拟注册或复用的 Rollout/Reward、空间、资源、费用与提交次数。取得相应授权后再操作。 |
| JSON 含 wheel 摘要阻断，退出 2 | 给出包内 README 声明的摘要和实际摘要，缺失的标为未知。向示例发布方核实版本或重新取得可核验的原包，复查通过后才安装。 |
| 退出 2，脚本容量与本次方案不符 | 同时展示两个值，例如用户选 16、脚本实际传 24。按该师生组合核实布局，复核准备执行的脚本和对应容量的报价，再请用户确认。 |
| 退出 1，包损坏或脚本结构无法识别 | 交付无法读取的项目，向用户取原包或按源码人工核查。保留静态核对范围。 |

**询价与授权。** 按原空间、规格、计费方式和容量[查 MTU 价格](../mtu/commands.md#查规格预付实例和报价)。遇到 `INVALID_COMPONENT` 等业务拒绝，记录报价待核。参考小时价可用于注明假设的估算；函数费另列。已有文件或组件只按原空间可验证的回执复用，避免正式提交时重复上传或重复注册。

**需要验证 SDK 最终请求时。** `AgenticRL.run()` 可能在创建训练之前先注册函数和上传数据。仅拦截最后一次创建仍会写云资源。使用无云凭证、禁止外网的隔离环境，将注册、上传及创建全部接到本地替身，检查最终请求的师生方向、资源、数据角色和组件。合成 ID 仅用于此项验证。缺少隔离条件时，以静态清单交付。正式运行才按[组件提交与回读](opd.md)取得真实回执。

## Agentic OPD LoRA

使用自定义 Rollout 和可选 Reward 时，用 [SDK 脚本](../../../scripts/agentic_opd_lora.py) 读取 [工具意图示例配置](../../../assets/opd/tool-intent-agentic-lora.yaml)。仅有教师监督、由平台采样时改走[纯模型 LoRA](opd-preflight.md#lora-蒸馏)。原示例 `submit_job.py` 没有显式设置 LoRA，直接运行可能创建全参任务。

**准备示例和环境**

1. 先核对上方 ZIP、来源和 wheel 摘要。使用新的示例副本作为 `demo_dir`。本例配套 `dashscope-2.1.7+g81f0f8d`，在隔离环境安装核实的 wheel 和 `requirements.txt`。检查使用该环境的 Python，凭证仅通过环境安全注入。别把虚拟环境、密钥或调试脚本放进 `functions/`。
2. 先按[函数预检](rl-functions.md#提交前逐级验证)验证选定源码。若旧版 `tool_call_rollout.py` 在鉴权失败时仍生成 `NO_TOOL: rollout failed` 和零分，在示例副本里检查并应用[失败分支修补](../../../assets/opd/tool-intent-failure.patch)，再测正反例和 401。已修正或不匹配的版本不套用。确认失败时消息为空、没有分数。只验证工具选择与参数生成，示例不会执行真实订单操作。
3. `recipe` 使用本轮核准的 SDK YAML。显式设置 `training.type: pg_opd_lora`、精确师生 ID、训练资源及超参。示例为 Qwen3.5-27B 向 qwen3.8-flash 学习，24 MTU4 后付费，600 条训练、200 条验证、1 轮、每批 128 题，每题采样 2 次，预估 4 步。换模型或数据后重新核对资源和保存间隔。`datasets` 使用相对目录中的训练和可选验证 JSONL。`functions` 包含一个 Rollout，可选 Reward，类路径、超时、权重和运行规格按实际组件填写。脚本只打包 `functions/` 下的 Python 文件、依赖清单及已核实的 wheel。
4. 原空间 `bl` profile 用于探测准入，模型面通过环境注入同空间 `DASHSCOPE_API_KEY`。当前脚本用于中国站北京生产。SDK 注册、上传和提交使用同一个空间专属网关。用独立的新进程，不沿用示例终端中的 `FC_*` 或 `BAILIAN_FILE_API`，脚本会在导入 SDK 前固定 wheel 与函数层。

```bash
agentic_args=(--config "${profile:?}" --workspace-id "${workspace_id:?}"
  --workspace-dir "${demo_dir:?}" --recipe "${recipe:?}" --wheel-sha256 "${verified_sha256:?}"
  --run-dir "${run_dir:?}")
python3 "$skill_dir/scripts/agentic_opd_lora.py" preflight "${agentic_args[@]}"
```

**核对后仅提交一次**

预检只读，检查 `agentic-preflight.json` 的师生、`scope.training_type`、两组数据摘要、组件和运行规格、`artifacts`、资源和步数。核实上传、注册、推理预检、[训练与函数费用](rl.md#算清本轮费用)的批准范围。按本页前文用隔离网络替身验证 SDK 最终请求。批准摘要取该报告的 `digest`。同一目录同一命令参数执行以下操作。

```bash
python3 "$skill_dir/scripts/agentic_opd_lora.py" submit "${agentic_args[@]}" \
  --approved-digest "${approved_digest:?}" --approval-ref "${approval_ref:?}"
```

脚本依次调用 `AgenticRL.register_functions`、`upload_datasets` 和 `submit_job`，分阶段记录回执。`opd-attempt.json` 存在时不得重投。注册或上传中断时先核对已经创建的组件和文件。提交回执丢失时按[原任务对账](../job-recovery.md#opd-创建超时或回执丢失)处理。

取得 ID 后用 `bl finetune opd get --config "$profile" --workspace-id "$workspace_id" --job-id "$job_id" --output json` 回读 `output`。核对 `pg_opd_lora`、师生、两组文件、`rollout`、`rewards` 的实体与权重、LoRA 设置和 MTU 容量。跟踪同一 ID，检查实际采样、非零更新、函数错误和[产物导出](../export.md)。需要部署时核对选定 checkpoint 的[共享 LoRA 方案](../../deployment/lora.md)。
