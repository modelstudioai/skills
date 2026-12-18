# 复跑已有 RL 任务

先在原站点、原空间查原 ID。只读核查、配置预演、本地执行、云端付费是不同动作。查状态或恢复断线，先[查原任务](rl-operations.md#按原任务止损和清理)，不重复创建。完整训练日志[从偏移量 0 读取](rl.md#查训练日志)，判断是否更新权重另读[训练有效性](rl-acceptance.md)。

## 找回原始材料

- 用 `bl finetune get --config "$profile" --job-id "$job_id" --output json` 核实 ID、训练方式、基模、训练和验证文件角色、超参及资源。依据原提交记录核对各处理器路径、依赖、仿真资产、打包清单、评分项与权重。只输出必要的脱敏字段。
- Files ID 可在原空间复用时先核实，无需重新上传。只有轨迹或文件元数据时，不反推数据正文。只有启动日志里的类名、没有原包时，用项目提交、归档及打包摘要找回匹配版本。缺少的源码和资源列成清单，交付只读结果和能比较的配置。不得用示例或独立组件替代原函数验收。
- 要为下一次复现保留材料，在获准的私有位置登记版本、包摘要、类路径、数据版本、依赖、排除规则和脱敏配置。密钥仅记录绑定方式。

## 区分已有参数与当前约束

原任务实际回显看 `hyper_parameters`，其中可能包含服务端补值。核实新提交的可编辑项、取值范围及资源布局，按[目标模型和规格查参数](../mtu/commands.md)分别查 hyper 和 resource。普通 params 拒绝 reinforcement 时不要改传 SFT。空数组只说明该次查询没有列出约束。继续查同模型、同方式、同地域的官方配置和资源布局。历史值可用于对照，不能替代当前约束。影响提交的必需参数仍不可核实时，列缺项并停在预演。

按原值复跑时，逐项拼 `--hp` 可能把字符串转为数值、布尔或 null。优先使用原始配置。若用任务回显恢复，先确认所取字段均为普通训练参数且不含敏感值。以下例子仅用于原后付费 MTU、训练和验证各一份、单 Rollout 和单 Reward 的配置对照。在原目录执行，变量取自已核实的提交记录，`reward_spec` 为 `名称=模块.类名`。在同一次预演中不要再混入其他超参覆盖。预付实例、特殊布局或额外函数另按原资料核对。

```bash
(
set -eu -o pipefail
training=$(bl finetune get --config "${profile:?}" --job-id "${job_id:?}" --output json |
  jq -ce --arg id "$job_id" '(.output // .)
    | select(.job_id==$id and .training_type=="reinforcement" and .charge_type=="mtu_postpaid")
    | select((.hyper_parameters|type)=="object" and (.hyper_parameters|length)>0)
    | {type:.training_type,hyper_parameters,resources:{charge_type,mtu_spec_code,mtu_capacity}}')
bl finetune rl run --config "$profile" --model "${base_model:?}" \
  --train-file-id "${train_file_id:?}" --validation-file-id "${validation_file_id:?}" \
  --code-dir "${code_dir:?}" --requirements requirements.txt \
  --rollout "${rollout_class:?}" --reward "${reward_spec:?}" \
  --set "training=$training" --dry-run --output json |
  python3 -IB "${skill_dir:?}/scripts/check_rl_preview.py" --config "$profile" --job-id "$job_id"
)
```

## 检查目录和预演结果

在与预演相同的工作目录，把完整 JSON 预演通过管道传入[本地检查脚本](../../../scripts/check_rl_preview.py)。只检查首次使用的本地 Python 函数时省略 `--config` 和 `--job-id`。脚本不导入业务代码。检查失败时先修正缺项，不能把 CLI 返回的 `has_functions=true` 作为放行依据。

| 结果 | 下一步 |
|---|---|
| `file_errors` 非空 | 依据函数序号核对源码模块、依赖清单与打包路径。第三方模块、已注册函数或其他布局须另验来源和可加载性。 |
| `config_errors` 非空 | 比对基模、文件及角色、资源、全部超参。核查缺失、多余的键和值或类型差异。只比较预演时不要顺手改原文件。 |
| 退出码 0，`static_only` | 仅所列静态项目通过。还要核对原代码版本、类、打包排除项、依赖安装、运行参数、评分权重和资源。 |

使用可信原包在隔离环境按预演中的每个 `fcmodel.classpath` [实际启动、健康检查、真实推理与联合评分](rl-functions.md#提交前逐级验证)。无法加载、模型拒绝或只有独立对照时分别列明。授权、计费、资源及所有必需检查满足后再按[原提交流程](rl.md#预演与提交-rl-训练)办理。

[官方提交前自检](https://help.aliyun.com/zh/model-studio/rl-pre-submission-checklist) · [官方训练配置](https://help.aliyun.com/zh/model-studio/rl-training-config-monitoring)
