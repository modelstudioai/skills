# 从现有配置启动 RL，以及停止和清理任务

## 从样例或已有 YAML 开始

已有用户的 `job.yaml` 时沿用它。用户想先走通流程且没有数据或代码时，从[官方 RL 概述的“准备数据与代码”](https://help.aliyun.com/zh/model-studio/rl-training-overview/)取得当前算术 Demo。在解压目录找到 `job.yaml`、`data/calc_train_min.jsonl`、`data/calc_validation_min.jsonl`、`functions/` 和 `requirements.txt`。核对两份文件的用途和有效题数，用一条正确和一条错误轨迹试评分。样例里的模型、容量和超参都应在本次空间复核；下载示例或预演的授权只覆盖准备工作。

从样例启动时，打开 `job.yaml` 和 `functions/reward/reward.py` 对照函数名称与指标。若前者使用 `reward_metric_weightA/B` 等模板键，而后者在 `reward_metrics` 返回 `test1/test2`，先按下文校正映射；从其他版本下载的包以实际返回为准。

在项目根目录工作，先核对 YAML 里相对路径的实际文件。将 `job_yaml` 设为已核实的 YAML 绝对路径；`--config` 选择原空间的 CLI profile，`--config-file` 指定训练配置。YAML 中函数配置只使用可展示的占位符或经核实的运行时绑定，避免把凭证带入预演输出。

```bash
bl finetune rl run --config "$profile" --config-file "$job_yaml" --dry-run --output json
```

本地代码包先按[检查原任务与提交目录](rl-replay.md#检查目录和预演结果)校验。空目录、缺依赖文件也可能生成预演。

逐项比对 `spec.model.name`、`spec.datasets` 的训练/验证角色、`spec.functions` 的名称和类、`spec.training` 的超参和 MTU。显式命令行字段覆盖 YAML 同名值。YAML 包含相对文件名或 `zipdir: ./` 时，在已核实的同一项目根目录预演及提交；`requirements` 路径相对于函数代码目录。预演成功仍需完成数据、函数与[预算和授权检查](rl.md#预演与提交-rl-训练)。

**多指标评分。** 先读取本轮 Reward 实际返回的 `reward_metrics` 键及含义，核对正反样例回包，再分配权重。函数之间的权重用 `--reward-weight`，同一函数内部用 `--reward-metric 函数名.指标名=权重`。例如已核实 `judge` 返回 `correct`、`format`，两者约定分别占 75%、25%，在同一份配置上预演：

```bash
bl finetune rl run --config "$profile" --config-file "$job_yaml" \
  --reward-metric judge.correct=0.75 --reward-metric judge.format=0.25 \
  --exclude '.git' --exclude 'data' --exclude '__pycache__' --dry-run --output json
```

按函数名从 `spec.functions[]` 读 `reward_metric_weight`，核对整个键集合和每个值。CLI 对已有映射按键合并：原 YAML 的陈旧指标在追加新键后可能仍在。遇到模板键与运行的 Reward 不一致，在本轮配置副本修正相应映射，重新预演；保留原文件和其他函数配置。`--clear-functions` 会清空 YAML 的全部函数，不能用来只删一个旧指标。

从 `spec.bailian.package.exclude` 核对本次交付的排除模式。先检查代码目录，排除数据、缓存、凭证和无关文件；保留处理器及其依赖。预演回显的是打包规则。提交前按[函数包启动检查](rl.md#预演与提交-rl-训练)核对实际包文件、必要模块、依赖和大小；官方函数压缩包上限为 200 MB。[RL 函数开发](https://help.aliyun.com/zh/model-studio/rl-function-development-guide)

**本机运行条件。** RL 托管沙箱需在支持的 macOS/Linux 执行机准备。Windows 如报 `Not supported on Windows yet`，将相同代码、数据和配置交给已获准的支持平台，沿用原空间和预算。首装下载出现连接级 `EPERM`、`EACCES` 或 `ENETUNREACH` 时，先看 `bl finetune runtime doctor --output json` 的必需项及 `host-network-reachability` 明细；后者为提示项。按执行机现有出网/代理权限修正，或在已具备访问权限的终端执行 `runtime prepare` 后复查。仅缺少本地运行时且已有任务 ID 时，可先用 `rl watch` 查状态。[RL 命令](https://help.aliyun.com/zh/model-studio/cli/finetune)

有关异常根因请在核对停止状态后[查原任务证据](rl-diagnostics.md)。

## 按原任务止损和清理

1. **提交前。** 记录原账号、站点、空间、配置名、任务唯一名称、计价、开始和截止时间（含时区）、预算，以及取消授权的范围与触发条件。区分硬上限和接受延迟风险的止损目标。先验证监控能独立于当前会话持续运行、原身份能查状态、取消所需运行时就绪，准备监控失效时的告警与接管方式。轮询超时和本地计时器都不保证云端封顶。硬上限无法保证时只做预演。
2. **受理后。** 单次提交，先保留任务 ID 和时间，再按原 ID 接续。约定立即取消时预先准备执行器，核对本次受理 ID 和取消预演后立即按原授权执行，不等待首步或另一个客户端。请求返回不明时[先对账](../jobs.md#创建请求超时后核对原任务)，不重复开训，不能对近似名称或他人任务执行取消。
3. **断线恢复。** 停止新提交，恢复同一配置后首先用下方单次 watch 重查原 ID，对比上次进度、截止时间、监控是否存活和取消回执。若监控失联且仍可能计费，立即告知用户当前风险、最后观测时间和原任务接管方式。达到已授权的取消条件就按下方执行，已终态不再发取消。无授权时只报告风险和预演。
4. **对账。** 分开报告取消请求是否受理、实际终态、资源停止或释放证据、[实际用量和账单](../costs.md#核对已结束任务的实际费用)。账单尚未出现时标待出账，不能填零。多个客户端复核同一笔任务只读原 ID。

**已取消且用量为零。** 例如 watch 返回 CANCELED，计量接口返回 FINAL、isFinal=true、训练秒数和 MTU·秒均为 0。此时只确认已取消和训练计量为零。没有独立的资源回收记录时，资源释放仍待核。没有匹配的费用中心账单和额外调用费用记录时，实付总额仍待核。即便两项计量为零，也不能据此确认已收到释放回执或确认全部实付为零。


| 用户目标 | Agent 的下一步 |
| --- | --- |
| 等待超时，想知道是否还在运行 | 单次 `watch` 查原 ID。等待超时结束本次轮询，云端任务可能继续运行和计费。 |
| 取消正在计费的训练 | 锁定原账号、地域、空间、RL 任务 ID 和运行状态，说明进度损失，提供取消预演。已有授权须明确覆盖该任务的取消。 |
| 删除历史记录 | 核实任务已到终态、所需回执及产物已保存，取得针对该 ID 的永久删除授权，再执行删除。 |
| 清理本机磁盘 | 只检查运行时清理计划，按待移除项与用户授权决定是否执行。云上计费单独通过原任务或部署回执核对。 |

已有任务 ID 先单次查询。只有要找回 ID 才使用列表，从 `page=1` 开始逐页核对。共享任务列表可能同时含 OPD，结合原回执的 ID、方式、模型、时间和空间唯一匹配。列表或 `rl get` 返回 `RUNTIME_UNAVAILABLE` 时，有原 ID 用 `rl watch`；没有 ID 时从[同空间通用任务列表](../jobs.md#查询和接续)找回。候选不唯一时停在只读核对。

```bash
bl finetune rl list --config "$profile" --page "$page" --size 20 --output json
bl finetune rl watch --config "$profile" --job-id "$job_id" --output json
```

取消和删除使用不同的授权。按本轮意图只运行其中一条预演：

```bash
bl finetune rl cancel --config "$profile" --job-id "$job_id" --dry-run --output json
```

```bash
bl finetune rl delete --config "$profile" --job-id "$job_id" --dry-run --output json
```

核对预演的 `action` 与原 `job_id`。获准后把选中命令的 `--dry-run` 换成 `--yes`，只提交一次。取消遇到本地运行时未就绪时先用 `watch` 查原状态，再按原授权恢复执行环境；删除记录无法停止训练。取消受理或响应中断后用同一 `watch` 回读；仍在运行或未到终态时按原等待窗口复查，只有 `terminal=true` 且 `status=CANCELED` 才报告已取消。此时 CLI 可能用非零退出码返回已取消的终态。若已自然成功/失败，报告实际终态和计量，保留原记录。删除受理后按原 ID 和权限核对不可再检索；查询失败或列表不全时保留待核。

```bash
bl finetune runtime clean --ttl-hours "$ttl_hours" --dry-run --output json
```

默认阈值为 24 小时。有本地清理需求才设置 `ttl_hours`，在原执行机上看 `dryRun` 和 `entries` 的清理计划。这会处理超过阈值的残留运行目录和已替换的运行时版本，当前基线、开发运行时和下载缓存保留。空计划即可结束。有待删项且已取得对这些本地目录的授权时，保留原阈值将 `--dry-run` 换成 `--yes`；读回实际移除数，必要时再次预演核对剩余项。
